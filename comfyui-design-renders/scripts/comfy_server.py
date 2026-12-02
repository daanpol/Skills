"""Start, check, stop and unload ComfyUI servers. Machine-specific paths come from environment variables.

  comfy_server.py status                 -> which of ports 8188 (desktop ComfyUI) and 8189 (headless) answer
  comfy_server.py start <port> <out_dir> -> start a headless server (only if nothing answers on that port)
  comfy_server.py free <port>            -> POST /free (unload models, free memory); the server keeps running
  comfy_server.py stop <port>            -> kill the headless server on that port by PID (never 8188)
  comfy_server.py unload                 -> POST /free on every server that answers, then stop the headless 8189

Starting a headless server reads these (only then, so status, free, stop and unload work without them):
  COMFY_ROOT               the ComfyUI folder that holds main.py
  COMFY_PYTHON             the python.exe of ComfyUI's environment
  COMFY_EXTRA_MODEL_PATHS  optional: an extra_model_paths YAML, passed as --extra-model-paths-config
  COMFY_INPUT_DIR          optional: the input folder to use, passed as --input-directory
The desktop ComfyUI on 8188 (Comfy Desktop in the original setup) is only ever freed, never stopped, and its launch
settings are left alone. Comfy Desktop keeps one extra_model_paths YAML per install (in the original setup under the
roaming app-data folder, in Comfy Desktop\\instance-model-paths\\); point COMFY_EXTRA_MODEL_PATHS at it to use the
same models. server_up and start_server were proven in the 22-24 Nov 2026 batches; stop_server and unload were
written on 24 Nov 2026 and first ran against a live headless 8189 on 25 Nov 2026 (freed it, stopped both PIDs).
"""

import os
import sys
import time

import requests

DESKTOP_PORT, HEADLESS_PORT = 8188, 8189
REQUIRED = {"COMFY_ROOT": "the ComfyUI folder that holds main.py",
            "COMFY_PYTHON": "the python.exe of ComfyUI's environment"}
OPTIONAL = {"COMFY_EXTRA_MODEL_PATHS": "--extra-model-paths-config", "COMFY_INPUT_DIR": "--input-directory"}


class ConfigError(RuntimeError):
    """A machine-specific setting is missing or points nowhere."""


def setting(name, environ):
    value = environ.get(name, "").strip()
    if not value:
        raise ConfigError(f"{name} is not set: set it to {REQUIRED[name]} (see SKILL.md, 'Set up for your machine')")
    return value


def check_exists(path, name):
    if not os.path.isfile(path):
        raise ConfigError(f"{path} does not exist: check {name} (see SKILL.md, 'Set up for your machine')")


def server_command(port, server_out, environ=None):
    """The headless server's command line and working folder, from the environment.
    It runs '<folder name>/main.py' from the parent folder, as the original setup did."""
    environ = os.environ if environ is None else environ
    root = os.path.normpath(setting("COMFY_ROOT", environ))
    python = setting("COMFY_PYTHON", environ)
    check_exists(python, "COMFY_PYTHON")
    check_exists(os.path.join(root, "main.py"), "COMFY_ROOT")
    cmd = [python, "-s", os.path.join(os.path.basename(root), "main.py"), "--port", str(port)]
    for name, flag in OPTIONAL.items():
        if environ.get(name, "").strip():
            cmd += [flag, environ[name].strip()]
    return cmd + ["--output-directory", server_out], os.path.dirname(root)


def server_up(server):
    try:
        return requests.get(f"{server}/system_stats", timeout=5).ok
    except requests.RequestException:
        return False


def start_server(server, server_out):
    """Start a headless ComfyUI on the server's port (only when nothing answers there) and wait until it is up."""
    import subprocess
    port = server.rsplit(":", 1)[1]
    cmd, cwd = server_command(port, server_out)
    log = open(os.path.join(os.path.dirname(server_out.rstrip("/\\")), f"comfy{port}_auto.log"), "a")
    proc = subprocess.Popen(cmd, cwd=cwd, stdout=log, stderr=log, creationflags=0x08000000 | 0x00000200)
    for _ in range(120):
        time.sleep(2)
        if server_up(server):
            print(f"server started, PID {proc.pid}")
            return proc.pid
    raise RuntimeError("server did not come up")


def is_server_cmdline(cmdline, port):
    """True for a ComfyUI main.py started with --port <port> (the venv launcher and its child both match)."""
    args = list(cmdline or [])
    if not any(a.replace("\\", "/").endswith("main.py") for a in args):
        return False
    return any(a == "--port" and i + 1 < len(args) and args[i + 1] == str(port) for i, a in enumerate(args))


def output_dir_of(cmdline):
    args = list(cmdline or [])
    return next((args[i + 1] for i, a in enumerate(args[:-1]) if a == "--output-directory"), None)


def server_processes(port, procs):
    return [p for p in procs if is_server_cmdline(p.info["cmdline"], port)]


def python_processes():
    """python*.exe processes with their command line (reading every process's command line took ~12 s in the
    original setup)."""
    import psutil
    for p in psutil.process_iter(["name"]):
        if (p.info["name"] or "").lower().startswith("python"):
            try:
                p.info["cmdline"] = p.cmdline()
            except psutil.Error:
                continue
            yield p


def stop_server(port):
    """Kill the headless server on <port> by PID. Many unrelated python.exe may run, so match the command line."""
    if int(port) == DESKTOP_PORT:
        raise ValueError("8188 is Comfy Desktop: free it with /free, never kill it")
    import psutil
    found = server_processes(port, python_processes())
    for proc in found:
        proc.kill()
    psutil.wait_procs(found, timeout=15)
    print(f"port {port}: stopped PIDs {[p.pid for p in found]}" if found else f"port {port}: no server process")
    return [p.pid for p in found]


def free(server):
    r = requests.post(f"{server}/free", json={"unload_models": True, "free_memory": True}, timeout=30)
    print(f"{server}: /free -> {r.status_code}")


def free_port(port):
    """Unload the models of the server on <port>, if one answers; the server keeps running."""
    server = f"http://127.0.0.1:{port}"
    if server_up(server):
        free(server)
    else:
        print(f"{server}: not running")


def unload():
    for port in (DESKTOP_PORT, HEADLESS_PORT):
        free_port(port)
    stop_server(HEADLESS_PORT)


def status():
    """Up or down per port; for the headless port also the output folder its scripts must be given."""
    for port in (DESKTOP_PORT, HEADLESS_PORT):
        server = f"http://127.0.0.1:{port}"
        print(f"{server}: {'up' if server_up(server) else 'down'}")
    folders = {output_dir_of(p.info["cmdline"])
               for p in server_processes(HEADLESS_PORT, python_processes())}
    for folder in folders:
        print(f"  {HEADLESS_PORT} writes to: {folder}")


def start(port, out_dir):
    server = f"http://127.0.0.1:{port}"
    if server_up(server):
        print(f"{server} already answers")
        return
    os.makedirs(out_dir, exist_ok=True)
    start_server(server, out_dir)


COMMANDS = {"status": status, "start": start, "free": free_port, "stop": lambda port: stop_server(int(port)),
            "unload": unload}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    command, *rest = sys.argv[1:] or ["status"]
    COMMANDS[command](*rest)

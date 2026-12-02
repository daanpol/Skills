"""Offline tests for the machine-specific configuration of comfy_server.py (environment variables)."""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import comfy_server  # noqa: E402
from comfy_server import ConfigError, server_command  # noqa: E402

VARIABLES = ("COMFY_ROOT", "COMFY_PYTHON", "COMFY_EXTRA_MODEL_PATHS", "COMFY_INPUT_DIR")


def touch(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").close()
    return path


class Install:
    """A fake ComfyUI folder with main.py and a fake python, laid out like the original setup."""

    def __init__(self):
        self.base = tempfile.mkdtemp()
        self.root = os.path.join(self.base, "ComfyUI")
        touch(os.path.join(self.root, "main.py"))
        self.python = touch(os.path.join(self.root, ".venv", "Scripts", "python.exe"))

    def env(self, **extra):
        return {"COMFY_ROOT": self.root, "COMFY_PYTHON": self.python, **extra}


class MissingSettings(unittest.TestCase):
    def test_unset_root_gives_a_clear_error(self):
        with self.assertRaises(ConfigError) as e:
            server_command("8189", "out", {"COMFY_PYTHON": "python.exe"})
        self.assertIn("COMFY_ROOT is not set", str(e.exception))
        self.assertIn("main.py", str(e.exception))

    def test_unset_python_gives_a_clear_error(self):
        with self.assertRaises(ConfigError) as e:
            server_command("8189", "out", {"COMFY_ROOT": Install().root})
        self.assertIn("COMFY_PYTHON is not set", str(e.exception))

    def test_a_blank_value_counts_as_unset(self):
        with self.assertRaises(ConfigError) as e:
            server_command("8189", "out", {"COMFY_ROOT": "  ", "COMFY_PYTHON": "python.exe"})
        self.assertIn("COMFY_ROOT is not set", str(e.exception))

    def test_a_path_that_does_not_exist_names_its_variable(self):
        install = Install()
        with self.assertRaises(ConfigError) as e:
            server_command("8189", "out", install.env(COMFY_PYTHON=os.path.join(install.base, "nope.exe")))
        self.assertIn("COMFY_PYTHON", str(e.exception))
        with self.assertRaises(ConfigError) as e:
            server_command("8189", "out", install.env(COMFY_ROOT=install.base))
        self.assertIn("COMFY_ROOT", str(e.exception))

    def test_starting_a_server_without_settings_fails_before_anything_starts(self):
        out = os.path.join(tempfile.mkdtemp(), "8189")
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch("subprocess.Popen") as popen:
            with self.assertRaises(ConfigError):
                comfy_server.start_server("http://127.0.0.1:8189", out)
        popen.assert_not_called()


class SettingsInUse(unittest.TestCase):
    def test_set_values_make_the_original_command_line(self):
        """Same arguments, order and working folder as the original setup's fixed paths."""
        install = Install()
        env = install.env(COMFY_EXTRA_MODEL_PATHS="models.yaml", COMFY_INPUT_DIR="shared_input")
        cmd, cwd = server_command("8189", "server_out", env)
        self.assertEqual(cmd, [install.python, "-s", os.path.join("ComfyUI", "main.py"), "--port", "8189",
                               "--extra-model-paths-config", "models.yaml", "--input-directory", "shared_input",
                               "--output-directory", "server_out"])
        self.assertEqual(cwd, install.base)

    def test_optional_settings_are_left_out_when_unset(self):
        install = Install()
        cmd, _ = server_command("8189", "server_out", install.env(COMFY_INPUT_DIR=""))
        self.assertNotIn("--extra-model-paths-config", cmd)
        self.assertNotIn("--input-directory", cmd)
        self.assertEqual(cmd[-2:], ["--output-directory", "server_out"])

    def test_a_trailing_separator_on_the_root_is_ignored(self):
        install = Install()
        cmd, cwd = server_command("8189", "o", install.env(COMFY_ROOT=install.root + os.sep))
        self.assertEqual((cmd[2], cwd), (os.path.join("ComfyUI", "main.py"), install.base))

    def test_the_environment_is_read_by_default(self):
        install = Install()
        cleared = {name: "" for name in VARIABLES}
        with mock.patch.dict(os.environ, {**cleared, **install.env(COMFY_INPUT_DIR="in")}):
            cmd, _ = server_command("8189", "o")
        self.assertEqual(cmd[0], install.python)
        self.assertEqual(cmd[cmd.index("--input-directory") + 1], "in")


class StartingAServer(unittest.TestCase):
    def setUp(self):
        self.install = Install()
        self.out = os.path.join(tempfile.mkdtemp(), "8189")
        os.makedirs(self.out)
        self.patches = [mock.patch.dict(os.environ, self.install.env()),
                        mock.patch.object(comfy_server.time, "sleep", lambda s: None)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in reversed(self.patches):
            p.stop()

    def test_the_configured_server_is_started_and_logs_next_to_its_output(self):
        answers = iter([False, True])
        with mock.patch("subprocess.Popen") as popen, \
                mock.patch.object(comfy_server, "server_up", lambda server: next(answers)):
            popen.return_value.pid = 4321
            self.assertEqual(comfy_server.start_server("http://127.0.0.1:8189", self.out), 4321)
        args, kwargs = popen.call_args
        self.assertEqual(args[0][0], self.install.python)
        self.assertEqual(kwargs["cwd"], self.install.base)
        kwargs["stdout"].close()
        self.assertTrue(os.path.exists(os.path.join(os.path.dirname(self.out), "comfy8189_auto.log")))

    def test_a_server_that_never_answers_is_reported(self):
        with mock.patch("subprocess.Popen") as popen, \
                mock.patch.object(comfy_server, "server_up", lambda server: False):
            with self.assertRaises(RuntimeError):
                comfy_server.start_server("http://127.0.0.1:8189", self.out)
        popen.call_args[1]["stdout"].close()


if __name__ == "__main__":
    unittest.main()

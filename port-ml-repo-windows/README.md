# port-ml-repo-windows

A method for porting a Linux-and-CUDA-pinned machine-learning research repository to Windows and a new NVIDIA GPU, proving the port is exact, and integrating a model with imperfect output as "experimental".

- Source: written from one working session in November and December 2026; the numbers are from that session. The worked example is [LATO](https://github.com/TianhaoZhao668/LATO) (a mesh VAE, MIT) on an RTX 5090.
- No licence chosen yet.

## Install

Copy this folder to `~/.claude/skills/port-ml-repo-windows/`. It appears in a new session.

## What it needs

- Windows with an NVIDIA GPU and a current driver (`nvidia-smi` ships with it).
- git and uv; PowerShell 5.1 for the install script pattern.
- Network access to the official sources only: PyPI, download.pytorch.org, data.pyg.org, GitHub and Hugging Face.

## Files

| File | What |
| --- | --- |
| `SKILL.md` | the method |
| `references/lato-worked-example.md` | versions, environment variables, patch, install steps, parity tables, size study, exit codes, open points |

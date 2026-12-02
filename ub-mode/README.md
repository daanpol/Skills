# ub-mode

Uncle Bob's reduced engineering principles for coding agents: First Make it Work, Then Make it Right, then Practice.

- Source: [unclebob/ub-mode](https://github.com/unclebob/ub-mode) at commit `3da62bf`, unchanged.
- License: MIT, Robert C. Martin (see [LICENSE](LICENSE)).

## Install

Copy this folder to `~/.claude/skills/ub-mode/`, then run `/ub-mode`. To use it for all coding, add to `~/.claude/CLAUDE.md`:

```
For ANY task that writes or changes code, invoke the ub-mode skill first and follow it.
```

## Companion tools

The "Make it Right" gates use [crapper](https://github.com/unclebob/crapper), [dryer](https://github.com/unclebob/dryer) and [mutator](https://github.com/unclebob/mutator). They need Python 3.11 or newer:

```
uv tool install --python 3.12 git+https://github.com/unclebob/crapper
uv tool install --python 3.12 git+https://github.com/unclebob/dryer
uv tool install --python 3.12 --with git+https://github.com/unclebob/crapper git+https://github.com/unclebob/mutator
```

Rust coverage also needs `cargo install cargo-llvm-cov` and `rustup component add llvm-tools-preview`.

## Windows notes

- crapper only finds `.venv/bin/python`, so write coverage yourself to `target/coverage/<language>/lcov.info` and run `crapper --use-existing-coverage <source dirs>`.
- coverage.py's data file is SQLite and fails on Google Drive: pass `--data-file` pointing to `%TEMP%`.
- Python projects: run mutator with `--test-command "<project python> -m pytest -q"`.
- mutator makes symlinks, so real runs need Windows Developer Mode; without it only `mutator --scan` works.
- Add `.metrics/`, `target/` and `.coverage` to `.gitignore`.

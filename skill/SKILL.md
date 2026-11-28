---
name: untrusted-directory
description: Use before running any command inside a directory you did not create and have not been told to trust (a fresh clone of someone else's repository, an unpacked archive, a download, a take-home test, a shared folder). Lists which ordinary commands can be made to run code by the directory's contents, and the tested ways to look at it safely.
---

# Working in a directory you do not trust

Commands that feel read-only are not all read-only. In measured experiments
(github: the `inert` project, `docs/results/`), each of these ran a planted
program from a directory that had only been cloned: `make -n`, Tab after
`make `, `python3 -m pip --version`, `python3 -c pass` (3.13+),
`cargo metadata`, `mvn --version`, `gradle tasks`, `pnpm --version`,
`yarn --version`, `tox --version`, `flake8 --version`, `pytest --help`,
`bundle list`, `rake -T`, `uv pip list`, `git status` in a sub-directory.

Until the user says the directory is trusted, follow these rules. Each one was
tested against the mechanism it is meant to stop.

## Look first, with tools that take no configuration from the directory

`ls -la`, `cat`, `head`, `find`, `grep -r`, `file`, `tar -tf`. Read the
Makefile, the package manifest and any dot-directory before running the tool
that owns them.

## Python

- Always `python3 -I` for `-c`, `-m` and scripts on stdin (heredocs included).
  `-P` or `PYTHONSAFEPATH=1` also work. `-s` and `-E` do not.
- Never `python3 -I -m timeit` or `-m pydoc` there: they re-add the directory.
- Keep your own helper scripts outside the directory and run them by path.
- Prefer `pip`, `pytest` and other installed commands over `python -m …`.
- Do not let uv, Poetry or PDM use a `.venv` that came with the directory:
  `uv pip --system …`, `UV_PROJECT_ENVIRONMENT=<elsewhere>`,
  `POETRY_VIRTUALENVS_IN_PROJECT=false`, `PDM_USE_VENV=false`
  `PDM_IGNORE_SAVED_PYTHON=1`.
- `pip install .` runs project code, with `--dry-run` too. So does any
  linter or test runner that reads project configuration. Ask first, or use:
  `flake8 --isolated`, `pylint --rcfile <empty file>`, `mypy --config-file=`.
  For pytest, `--noconftest` stops `conftest.py` and `-o addopts=` stops
  plugins named in the ini file; collecting still imports the test modules.

## Git

- If the directory arrived with its own `.git` (not from your own `git
  clone`): do not run Git in it, with `-C`, or with `--git-dir`. Run
  `git clone --no-local <dir> <fresh>` from outside and work in the copy.
- For any clone: `git -c safe.bareRepository=explicit …`, or set it globally.
  Without it, `git status` inside a sub-directory can run a program.
- Individual switches (`--no-pager`, `--no-optional-locks`, `--no-ext-diff`,
  `--no-textconv`) each stop one mechanism only.

## JavaScript

- `npm_config_ignore_scripts=true npm install --git=git`. `--dry-run` does not
  stop scripts.
- pnpm: `npm_config_ignore_pnpmfile=true` in the environment, for every
  command including `pnpm --version` (measured on pnpm 10).
- Yarn: `YARN_IGNORE_PATH=1`; Yarn 1 also `--no-default-rc`.
- `eslint --no-config-lookup`, `prettier --no-config`, `jest --config '{}'`.

## Everything else

- Do not run `make`, with `-n` or `-q` either, before reading the Makefile.
- Do not run `mvn` (even `--version`) if `.mvn/` exists here or in a parent.
- `gradle --version` is fine; `gradle tasks` and `gradle help` run the build
  scripts.
- `rake -T`, `bundle list`, `composer show`, `nox --list`, `tox list`,
  `hatch version` load project code. Read the file instead.
- `cargo metadata` and `cargo tree` obey `.cargo/config.toml` found anywhere
  from the directory up to `/`. Look for it first.
  `RUSTUP_TOOLCHAIN=stable` ignores a `rust-toolchain.toml`.
- `GOTOOLCHAIN=local` for Go. Go's build, vet and list ran nothing.
- Do not press Tab after `make ` or `./configure --` (if you drive a shell).

## When you find something

Tell the user what the file is and which command it would affect. Finding one
of these files does not mean the repository is hostile; most are ordinary. The
decision to trust the directory is the user's.

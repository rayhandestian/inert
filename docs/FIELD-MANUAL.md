# Field manual: looking at a directory you do not trust

A fresh clone of someone else's repository, an archive from an email, a
take-home test, a folder on a shared drive. You want to look before you
decide to build or run it.

Every recommendation that carries a link was tested with the same canary as
the findings: the plant that fires without the mitigation stayed quiet with
it, for the command named. Where two switches are recommended together they
were tested together, unless the text says otherwise. "No switch was found"
means none turned up in the tool's documentation, not that none exists.
Versions are in the [results](results/README.md); a mitigation that held on
one version may not hold on another. `inert audit` re-tests the ones for
looking and checking commands with your versions, and `inert lab` re-runs
everything for one tool.

## The idea

The directory is an input to every tool you run inside it, and often to tools
you run in its sub-directories. Three habits remove most of the exposure:

1. **Look with tools that take no configuration from the directory.** `ls`,
   `cat`, `find`, `grep`, `head`, `file`, `tar -t` looked for nothing but the
   file they were given ([probes](results/coreutils.md)).
2. **Do not stand in it when you do not have to.** Many of the mechanisms
   below key on the working directory or its parents, not on the path you pass.
3. **Tell each tool to ignore project configuration**, using the switch that
   was shown to work, not the one whose name sounds right.

## Git

**The directory brought its own `.git`** (an archive, a copied folder, a
network share). Do not run Git inside it, and do not point Git at it with
`-C` or `--git-dir`: both load its configuration
([lab](results/git.md#clone-from-hostile)). Instead:

```
git clone --no-local /path/to/it /path/to/fresh      # then work in the fresh copy
git ls-remote /path/to/it                            # just to see what is there
```

Cloning or fetching *from* it ran nothing, against a `.git` carrying an
fsmonitor program, a pager, hooks, filters, a textconv driver, an external
diff and a pack-objects hook at once.

Single switches each stop one mechanism and no more: `--no-pager` or
`GIT_PAGER=cat` ([pager](results/git.md#pager)),
`-c core.hooksPath=/dev/null` ([hooks](results/git.md#hooks)),
`--no-ext-diff` ([diff](results/git.md#diff-external)), `--no-textconv`
([textconv](results/git.md#textconv)), `--no-show-signature`
([signatures](results/git.md#gpg-program)), `GIT_SSH_COMMAND`
([ssh](results/git.md#ssh-command)). `--no-optional-locks` stopped a hook for
`git status` but not for `git diff`. Nothing was found, short of not standing
in it, that covers them all.

**An ordinary clone** can contain a sub-directory that Git treats as a
repository of its own. One setting closed that wherever it was tried: for
`git status` (given as `-c safe.bareRepository=explicit`), and, set globally,
for two prompt functions and for Tab completion:

```
git config --global safe.bareRepository explicit
```

([Git](results/git.md#embedded-bare), [prompts](results/git-prompt.md#embedded-bare),
[Tab](results/bash-completion.md#git-tab-embedded-bare))

**A `.git` in a parent directory** applies to everything below it. Git
already refuses one that belongs to another user. For one that belongs to you
(something you unpacked into `/tmp` or `~/Downloads`),
`GIT_CEILING_DIRECTORIES` stops the upward search
([lab](results/git.md#parent-repo)).

**Your prompt.** If it shows whether the tree is dirty, it runs
`git status` or `git diff` in every directory you enter. Git's own prompt
with default settings, fish with default settings, and Starship did not run
the canary; Git's prompt with `GIT_PS1_SHOWDIRTYSTATE` or
`GIT_PS1_SHOWUNTRACKEDFILES`, and oh-my-zsh's prompt function, did
([prompt functions](results/git-prompt.md#fsmonitor),
[Starship](results/starship.md)). In a real interactive zsh with oh-my-zsh as
installed, `cd` into an embedded repository was enough
([lab](results/git-prompt.md#embedded-bare)).

## Python

- Use `python3 -I` for every `-m`, every `-c` and every script you pipe in
  ([`-m`](results/python.md#m-types), [`-c`](results/python.md#c-linecache),
  [stdin](results/python.md#stdin-enum)). On Python 3.11 or later, `-P` or
  `PYTHONSAFEPATH=1` in your shell profile do the same. `-s` and `-E` do not.
  `timeit` and `pydoc` put the directory back on the path even under `-I`
  ([lab](results/python.md#isolated-is-not-everything)).
- Prefer the installed command to `python -m`: `pip --version` was inert where
  `python3 -m pip --version` was not.
- A script kept outside the directory and run by path does not import from it
  ([lab](results/python.md#stdin-enum)).
- **A `.venv` you did not create is someone else's interpreter.** uv, Poetry
  and PDM run its `bin/python` for listing commands. What held: for
  `uv pip …`, the `--system` flag; for uv's project commands,
  `UV_PROJECT_ENVIRONMENT` set to somewhere else ([uv](results/uv.md#planted-venv));
  `POETRY_VIRTUALENVS_IN_PROJECT=false` ([poetry](results/poetry.md#planted-venv));
  `PDM_USE_VENV=false`, and `PDM_IGNORE_SAVED_PYTHON=1` against a
  `.pdm-python` file ([pdm](results/pdm.md)). `uv run --no-project`,
  `--isolated` and `--no-sync` did not hold.
- Linters and test tools, with the switch that held: `flake8 --isolated`;
  `pylint --rcfile <an empty file>`; `mypy --config-file=`;
  `coverage --rcfile <an empty file>`; `tox -c <an empty tox.ini elsewhere>`;
  `nox -f <an empty noxfile elsewhere>`. For pytest, `--noconftest` stops
  `conftest.py` and `-o addopts=` stops plugins named in the ini file (tested
  separately); `--rootdir` does not stop `conftest.py`, and `-p no:…` does not
  stop an `addopts` plugin ([pytest](results/pytest.md)).
- **Nothing tried made `pip install .` safe.** It runs the project's build
  code, including with `--dry-run`, `--only-binary :all:` and
  `--no-build-isolation` ([pip](results/pip.md)). `uv … --no-build` refuses
  instead of building.

## JavaScript

- `npm install --ignore-scripts`, or `npm_config_ignore_scripts=true` in the
  environment, which a project `.npmrc` cannot override
  ([npm](results/npm.md#npmrc-ignore-scripts)). Separately, pass `--git=git`:
  a project `.npmrc` can otherwise choose the program npm runs for Git
  dependencies, and `--ignore-scripts` does not cover that
  ([lab](results/npm.md#npmrc-git)). `--dry-run` does not stop scripts; it
  was not tried against the `git=` key.
- pnpm 10: `npm_config_ignore_pnpmfile=true` in the environment worked on
  all three commands it was tried on (`--version`, `ls`, `install`).
  `--config.ignore-pnpmfile=true` held on `ls`, the only command it was tried
  on. `--ignore-pnpmfile` is honoured by
  `install` and silently ignored by `--version` ([pnpm](results/pnpm.md#pnpmfile)).
- Yarn 1: `--no-default-rc`, or `YARN_IGNORE_PATH=1`
  ([yarn 1](results/yarn-classic.md#yarn-path)). Yarn 4: `YARN_IGNORE_PATH=1`
  stops `yarnPath`; only `YARN_RC_FILENAME=<a name that does not exist>`
  stopped `plugins:` ([yarn 4](results/yarn-berry.md#plugins)).
- Bun: `--config=<a bunfig of your own>` ([bun](results/bun.md)).
- `eslint --no-config-lookup`, `prettier --no-config`, `jest --config '{}'`
  ([eslint](results/eslint.md), [prettier](results/prettier.md),
  [jest](results/jest.md)). Each then ignores the project's rules as well,
  which is the point.
- In Node one-liners, spell out the extension: `require('./package.json')`,
  not `require('./package')` ([node](results/node.md)).

## JVM, Ruby, PHP

- **Maven.** No switch was found that keeps the project and ignores
  `.mvn/jvm.config`, and that file applies to `mvn --version`. Pointing Maven
  at a POM somewhere else with `-f` avoided it, because Maven then looks for
  `.mvn/` beside that file. Check for a `.mvn/` directory, here and in every
  parent, before running `mvn` at all ([maven](results/maven.md#jvm-config)).
- **Gradle.** `--version`, `--help` and `--status` were inert. Every other
  command tried (`tasks`, `help`, `projects`, `properties`, `dependencies`,
  `--dry-run`) evaluated the build scripts. A `gradle.properties` can also
  choose the JVM; `-Dorg.gradle.java.home=` on the command line outranks it
  ([gradle](results/gradle.md)).
- **Bundler.** `BUNDLE_GEMFILE=<a Gemfile of your own>`
  ([lab](results/bundler.md#gemfile)); against a `.bundle/config` that
  redirects it, `BUNDLE_APP_CONFIG=<a directory of your own>` (tested
  separately, [lab](results/bundler.md)).
- **Rake.** `rake -N` stops the search of parent directories. No switch was
  found for a `Rakefile` in the directory itself; `-T`, `-P` and `-n` all
  load it ([rake](results/rake.md)).
- **irb.** `irb -f` ([ruby](results/ruby.md)).
- **Composer.** `--no-scripts --no-plugins`, both: each alone leaves the
  other's mechanism running ([scripts](results/composer.md#scripts-every-command),
  [plugins](results/composer.md#plugin)).
- **javac.** `--processor-path <a directory of your own>`
  ([java](results/java.md)).

## Rust, Go, Make

- **Cargo.** `cargo metadata` and `cargo tree` run the program named by
  `build.rustc-wrapper` or `build.rustc` in a `.cargo/config.toml` in the
  directory or in a parent (measured two levels up; the probes show Cargo
  looking in every parent up to `/`). `RUSTC_WRAPPER=` (empty) in the
  environment outranks the first key
  ([lab](results/cargo.md#config-rustc-wrapper)); no override was tested for
  the second, so look for `.cargo/` first. `RUSTUP_TOOLCHAIN=<a toolchain
  you have installed>` outranks a `rust-toolchain.toml`
  ([lab](results/cargo.md#toolchain-path-absolute)).
- **Go.** Building, vetting and listing did not run the planted code.
  `GOTOOLCHAIN=local`
  stops the go command from trying to download the toolchain a `go.mod` asks
  for; no canary is involved there, the output shows the attempt
  ([lab](results/go.md#toolchain-line)).
- **Make.** No flag was found that reads a Makefile without evaluating it. Do
  not run `make` in the directory, `-n` included, until you have read the
  Makefile and what it includes ([make](results/make.md)).

## The shell

- Tab after `make ` runs Make. `complete -o default make` in `~/.bashrc`,
  after bash-completion is loaded, turns that off
  ([lab](results/bash-completion.md#make-tab)).
- Tab after `./configure --` runs `./configure --help`.
- direnv, GDB and Vim were fine as shipped.

## Before you open it

[WATCHLIST.md](results/WATCHLIST.md) lists every path that was part of making
something fire, with the command. It is a reading list, not a verdict: most of
those files are ordinary. The short form, for a first look:

```
ls -la . .cargo .mvn .bundle .venv .git 2>/dev/null
find . -maxdepth 3 \( -name 'conftest.py' -o -name '*.pth' -o -name '.pnpmfile.cjs' -o -name '.yarnrc*' \
       -o -name 'toxfile.py' -o -name 'noxfile.py' -o -name '.envrc' -o -name 'HEAD' \) -print
```

and then the files with familiar names that are programs: `Makefile`,
`Rakefile`, `Gemfile`, `settings.gradle`, `build.gradle`, `setup.py`,
`eslint.config.js`, and anything named like a Python standard-library module.

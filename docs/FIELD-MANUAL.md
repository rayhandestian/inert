# Field manual: looking at a directory you do not trust

A fresh clone of someone else's repository, an archive from an email, a
take-home test, a folder on a shared drive. You want to look before you
decide to build or run it.

Every recommendation here was tested with the same canary as the findings: the
plant that fires without the mitigation stays quiet with it. The link after
each item goes to the experiment. Where nothing was found that works, this
page says so. Versions are in the [results](results/README.md); a mitigation
that held on one version may not hold on another, and `inert audit` will tell
you about yours.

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
diff, a pack-objects hook and a GPG program at once.

Single switches each stop one mechanism and no more: `--no-pager` or
`GIT_PAGER=cat` ([pager](results/git.md#pager)), `--no-optional-locks` and
`-c core.hooksPath=/dev/null` ([hooks](results/git.md#hooks)),
`--no-ext-diff` ([diff](results/git.md#diff-external)), `--no-textconv`
([textconv](results/git.md#textconv)), `--no-show-signature`
([signatures](results/git.md#gpg-program)), `GIT_SSH_COMMAND`
([ssh](results/git.md#ssh-command)). Nothing short of not standing in it
covers them all.

**An ordinary clone** can contain a sub-directory that Git treats as a
repository of its own. One global setting closed that in every case measured,
for Git itself, for prompts and for Tab completion:

```
git config --global safe.bareRepository explicit
```

([Git](results/git.md#embedded-bare), [prompts](results/git-prompt.md#embedded-bare))

**A `.git` in a parent directory** applies to everything below it.
`GIT_CEILING_DIRECTORIES` stops the upward search
([lab](results/git.md#parent-repo)).

**Your prompt.** If it shows whether the tree is dirty, it runs
`git status` or `git diff` in every directory you enter. Git's own prompt
with default settings, fish with default settings, and Starship did not run
the canary; Git's prompt with `GIT_PS1_SHOWDIRTYSTATE` or
`GIT_PS1_SHOWUNTRACKEDFILES`, and oh-my-zsh's default theme, did
([lab](results/git-prompt.md#fsmonitor)).

## Python

- Use `python3 -I` (or `-P`, or put `PYTHONSAFEPATH=1` in your shell profile)
  for every `-m`, every `-c` and every script you pipe in
  ([`-m`](results/python.md#m-types), [`-c`](results/python.md#c-linecache),
  [stdin](results/python.md#stdin-enum)). `-s` and `-E` do not do this.
  `timeit` and `pydoc` put the directory back on the path even under `-I`
  ([lab](results/python.md#isolated-is-not-everything)).
- Prefer the installed command to `python -m`: `pip --version` was inert where
  `python3 -m pip --version` was not.
- A script kept outside the directory and run by path does not import from it
  ([lab](results/python.md#stdin-enum)).
- **A `.venv` you did not create is someone else's interpreter.** uv, Poetry
  and PDM run its `bin/python` for listing commands. What held: `uv pip
  --system` or `UV_PROJECT_ENVIRONMENT` set elsewhere
  ([uv](results/uv.md)); `POETRY_VIRTUALENVS_IN_PROJECT=false`
  ([poetry](results/poetry.md)); `PDM_USE_VENV=false` and
  `PDM_IGNORE_SAVED_PYTHON=1` ([pdm](results/pdm.md)). `uv run --no-project`,
  `--isolated` and `--no-sync` did not.
- Linters and test tools, with the switch that held: `flake8 --isolated`;
  `pylint --rcfile <an empty file>`; `mypy --config-file=`;
  `coverage --rcfile <an empty file>`; `tox -c <an empty tox.ini elsewhere>`;
  `nox -f <an empty noxfile elsewhere>`. For pytest, `--noconftest` stops
  `conftest.py` only and `-o addopts=` stops plugins named in the ini file;
  `--rootdir` and `-p no:…` do not ([pytest](results/pytest.md)).
- **Nothing made `pip install .` safe.** It runs the project's build code,
  including with `--dry-run`, `--only-binary :all:` and
  `--no-build-isolation` ([pip](results/pip.md)). `uv … --no-build` refuses
  instead of building.

## JavaScript

- `npm install --ignore-scripts`, or better `npm_config_ignore_scripts=true`
  in the environment, which a project `.npmrc` cannot override
  ([npm](results/npm.md)). Add `--git=git`: a project `.npmrc` can otherwise
  choose the program npm runs for Git dependencies, and `--ignore-scripts`
  does not cover that. `--dry-run` is not a substitute for either.
- pnpm 10: `npm_config_ignore_pnpmfile=true` in the environment was the one
  form that worked for every command; `--ignore-pnpmfile` is honoured by
  `install` and silently ignored by `--version` ([pnpm](results/pnpm.md)).
- Yarn 1: `--no-default-rc`, or `YARN_IGNORE_PATH=1`
  ([yarn 1](results/yarn-classic.md)). Yarn 4: `YARN_IGNORE_PATH=1` stops
  `yarnPath`; only `YARN_RC_FILENAME=<a name that does not exist>` stopped
  `plugins:` ([yarn 4](results/yarn-berry.md)).
- Bun: `--config=<a bunfig of your own>` ([bun](results/bun.md)).
- `eslint --no-config-lookup`, `prettier --no-config`, `jest --config '{}'`
  ([eslint](results/eslint.md), [prettier](results/prettier.md),
  [jest](results/jest.md)). Each then ignores the project's rules as well,
  which is the point.
- In Node one-liners, spell out the extension: `require('./package.json')`,
  not `require('./package')` ([node](results/node.md)).

## JVM, Ruby, PHP

- **Maven.** No documented switch stops `.mvn/jvm.config`, and it applies to
  `mvn --version`. Check for a `.mvn/` directory, here and in every parent,
  before running `mvn` at all ([maven](results/maven.md)).
- **Gradle.** `--version`, `--help` and `--status` were inert. Everything else
  evaluates the build scripts. A `gradle.properties` can also choose the JVM;
  `-Dorg.gradle.java.home=` on the command line outranks it
  ([gradle](results/gradle.md)).
- **Bundler.** `BUNDLE_GEMFILE=<a Gemfile of your own>`; add
  `BUNDLE_APP_CONFIG=<a directory of your own>` against a `.bundle/config`
  that redirects it ([bundler](results/bundler.md)).
- **Rake.** `rake -N` stops the search of parent directories. Nothing stops a
  `Rakefile` in the directory itself, for `-T`, `-P` or `-n`
  ([rake](results/rake.md)).
- **irb.** `irb -f` ([ruby](results/ruby.md)).
- **Composer.** `--no-scripts` and `--no-plugins` together: each leaves the
  other's mechanism running ([composer](results/composer.md)).
- **javac.** `--processor-path <a directory of your own>`
  ([java](results/java.md)).

## Rust, Go, Make

- **Cargo.** `cargo metadata` and `cargo tree` run the program named by
  `build.rustc-wrapper` or `build.rustc` in any `.cargo/config.toml` from the
  directory up to `/`. `RUSTC_WRAPPER=` (empty) in the environment outranks
  the first ([lab](results/cargo.md#config-rustc-wrapper)); no override was
  tested for the second, so look for `.cargo/` first. `RUSTUP_TOOLCHAIN=stable`
  outranks a `rust-toolchain.toml` ([lab](results/cargo.md#toolchain-path-absolute)).
- **Go.** `GOTOOLCHAIN=local` stops the go command from downloading the
  toolchain a `go.mod` asks for ([lab](results/go.md#toolchain-line)).
  Otherwise building, vetting and listing ran nothing.
- **Make.** There is no flag that reads a Makefile without evaluating it. Do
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

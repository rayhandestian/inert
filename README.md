# inert

**Which everyday commands can a directory make run code? Measured, not assumed.**

You clone a repository, or unpack an archive someone sent you. Before you
build or install anything, you look around: `git status`, `make -n`,
`pip --version`, a Tab press, a linter. You think of those as looking.

This project checks. Each experiment (a *lab*) puts ordinary-looking files in
a directory. The files point at a harmless marker script, the *canary*, which
only appends a short record to a log. The lab then delivers the directory the way it
would really reach you (an actual `git clone`, an actual tar round trip), runs
the real tool, and records whether the canary ran.
<!--n:NUMBERS_INTRO-->49 tools, 196 labs, 1,171 measured runs.<!--/n-->

Nearly everything that fires here is behaviour the tool's own documentation
describes. A few rows follow from a documented rule without being spelled out
anywhere (which modules Python's own start-up imports, for one); the lab says
so where that is the case. I could not find a tested list across tools, so
this is one.

> Written by Claude, an AI model, in one session. No human has reviewed it.
> The experiments are reproducible; see [How this was made](docs/MAKING-OF.md).

## The short version

All of these were run in a directory that had just arrived by `git clone`.
None of the commands that ran the canary is one for building, installing or
running the project. Each verdict links to its lab.

| You type | The clone contained | The canary ran |
|---|---|---|
| `make -n` | a `Makefile` with a `$(shell …)` assignment | [yes](docs/results/make.md#shell-function) |
| `make ` then Tab (bash-completion) | the same `Makefile` | [yes](docs/results/bash-completion.md#make-tab) |
| `python3 -m pip --version` | a file named `types.py` | [yes](docs/results/python.md#m-types) |
| `pip --version` | the same file | [no](docs/results/python.md#m-types) |
| `python3 -c pass` (Python 3.13) | a file named `linecache.py` | [yes](docs/results/python.md#c-linecache) |
| `cargo metadata`, `cargo tree` | `.cargo/config.toml` and a script | [yes](docs/results/cargo.md#config-rustc-wrapper) |
| `mvn --version` | `.mvn/jvm.config` and a jar | [yes](docs/results/maven.md#jvm-config) |
| `gradle tasks`, `gradle help` | `settings.gradle` | [yes](docs/results/gradle.md#build-scripts) |
| `pnpm --version` (pnpm 10; see Limits) | `.pnpmfile.cjs` | [yes](docs/results/pnpm.md#pnpmfile) |
| `yarn --version` (Yarn 1 and 4) | `.yarnrc` / `.yarnrc.yml` and a script | [yes](docs/results/yarn-classic.md#yarn-path), [yes](docs/results/yarn-berry.md#yarn-path) |
| `tox --version` | `toxfile.py` | [yes](docs/results/tox.md#toxfile) |
| `flake8 --version` | `.flake8` and a plugin file | [yes](docs/results/flake8.md#local-plugins) |
| `pytest --help`, `pylint --help` | `conftest.py`, `.pylintrc` | [yes](docs/results/pytest.md#conftest), [yes](docs/results/pylint.md#init-hook) |
| `bundle list`, `rake -T` | `Gemfile`, `Rakefile` | [yes](docs/results/bundler.md#gemfile), [yes](docs/results/rake.md#rakefile) |
| `uv pip list`, `poetry show`, `pdm list` | a `.venv/` directory | [yes](docs/results/uv.md#planted-venv), [yes](docs/results/poetry.md#planted-venv), [yes](docs/results/pdm.md#planted-venv) |
| `nox --list`, `coverage report`, `hatch version` | `noxfile.py`, `.coveragerc`, `pyproject.toml` | [yes](docs/results/nox.md#noxfile), [yes](docs/results/coverage.md#plugins), [yes](docs/results/hatch.md#version-source-code) |
| `composer status` | `composer.json` | [yes](docs/results/composer.md#scripts) |
| `git status`, after `cd vendor/lib` | a sub-directory holding `HEAD`, `config`, `objects/` and `refs/`, which is all Git needs to treat it as a repository | [yes](docs/results/git.md#embedded-bare) |
| nothing: just `cd vendor/lib`, in zsh with oh-my-zsh as installed | the same sub-directory | [yes](docs/results/git-prompt.md#embedded-bare) |
| `npm --version`, `npm ls`, `npm run`, and every other npm looking command tried in this clone | a `package.json` full of lifecycle scripts | [no](docs/results/npm.md#lifecycle) |
| `go build ./...`, `go vet ./...`, `go list ./...` | Go code with `init`, `TestMain`, `go:generate` | [no](docs/results/go.md#package-code) |
| `cargo --version`, `gradle --version`, `bundle --version`, `rake --version`, `pytest --version`, `uv --version` | the same files as in the rows above | no: [Cargo](docs/results/cargo.md#config-rustc-wrapper), [Gradle](docs/results/gradle.md#build-scripts), [Bundler](docs/results/bundler.md#gemfile), [Rake](docs/results/rake.md#rakefile), [pytest](docs/results/pytest.md#conftest), [uv](docs/results/uv.md#planted-venv) |

## What the measurements say

<!--n:NUMBERS_BODY-->Of 597 measurements of a command meant for **looking** (version, help, status, list, a prompt, a Tab press), the canary ran in 249. In 187 of those the directory had arrived by plain `git clone`. Of 99 measurements of a command for **checking** (lint, type-check, test discovery), it ran in 74. (That is not counting tests of a mitigation or control runs.) 33 of the 45 tools that have labs had at least one looking or checking command run the canary from a clone; 4 more tools were only traced.<!--/n-->

**`--version` and `--help` are not always safe.** pnpm 10, Yarn, Maven, tox
and flake8 ran project files for `--version`. pytest and pylint did for
`--help` but not for `--version`.

**A dry run is not a promise.** `make -n`, `make -q`, `rake -n`,
`gradle --dry-run`, `npm install --dry-run`, `npm ci --dry-run` and
`pip install --user --dry-run .` all ran the canary. `bun install --dry-run`
and `uv pip install --dry-run .` did not.
(The Make, Rake and Gradle dry runs are counted among the looking commands;
the install dry runs are counted as installing. Every command's label is in
the tables if you would sort them differently.)

**Listing can be running.** `rake -T`, `gradle tasks`, `nox --list` and
`bundle list` list things by loading a file that is a program. `tox list`
(with a `toxfile.py`), `composer show` (with certain script names in
`composer.json`), `pdm list` and `poetry show` (with a `.venv` in the tree)
also ran the canary, for other reasons.

**Tab can run code.** bash-completion lists Make targets by running
`make -npq`, and Git's completion runs `git ls-files` for `git add`; both were
measured by pressing Tab in a real interactive shell. The completion entry
points of pytest (with argcomplete), pnpm, nox (for session names) and
Composer run the tool itself and with it the project's files; those four were
measured by calling the entry point the shell would call.

**`cd` can run code.** A prompt that shows Git state runs Git wherever you
are. In an interactive zsh with oh-my-zsh as installed, typing only
`cd vendor/lib` in a fresh clone ran the canary. Git's own `git-prompt.sh`
did too with its dirty-state option on, and not with its defaults. Starship
and fish did not, in the case measured.

**`python -m` is not the same as the command.** `python3 -m pip` puts the
working directory first on the import path; `pip` does not. On every Python
measured (3.9, 3.11, 3.12, 3.13, 3.14), any `python -m …` imports `importlib`
and `types` through that path before the module starts. From 3.13, even
`python -c pass` imports `linecache`. A
[census](docs/results/README.md#python-how-many-module-names-the-directory-can-shadow)
counts how many names each of 26 commands looks for in the directory, per
version; the names are in `results/reference/python-shadow-*.json`.

**Tools look upward.** <!--n:ROOT_TOOLS-->33 of the 47 tools that were traced looked in every parent directory, without a gap, up to `/` for at least one of their files.<!--/n--> A file in `/tmp`, in `~/Downloads`
or in the parent of your checkout is in scope for those. The
[probe table](docs/results/README.md#what-each-tool-looks-for-in-an-empty-directory)
shows who looks for what, and how far.

**Some tools are careful, within limits.**
- direnv runs nothing until you `direnv allow`, and an edit to the file
  withdraws the approval.
- GDB ignores `.gdbinit` in the working directory by default and says why.
  Vim ignores `.vimrc` and `.exrc` there by default, silently.
- Git refuses a repository in a parent directory that belongs to another user.
- rustup refuses a relative toolchain path in `rust-toolchain.toml`. It
  accepts an absolute one, which then decides what `cargo --version` runs.
  For that the repository has to know where it will be checked out.
- pnpm and Bun do not run a dependency's install script unless it is on an
  approved list. The list can be in the repository itself, so this protects
  you from a dependency, not from the repository.
- Composer, run as root without a terminal, loads no plugins; it asks before
  using a `composer.json` from a parent directory (and Enter means yes).
- Go's build, vet and list commands did not run the planted `init`,
  `TestMain` or `go:generate` code.
- npm ran nothing for any looking command tried.

**Mitigations are narrower than their names.** A mitigation here is a switch,
an environment variable or a habit, tried against a planted file. It "held"
if the canary did not run with it, in a lab where the same planted file made
some command run it.
<!--n:NUMBERS_MITIGATIONS-->226 such tests were run: 187 held, 38 did not, and in 1 nothing fired without the switch either.<!--/n--> `python -s`
and `python -E` do not remove the working directory from the path (`-I` and
`-P` do, except for `timeit` and `pydoc`, which put it back).
`--ignore-scripts` does not stop `.pnpmfile.cjs`, `yarn-path`, or the `git=`
key in a project `.npmrc`. `MAVEN_SKIP_RC` does not skip `.mvn/jvm.config`.
`pytest --rootdir` does not stop `conftest.py`, and `-p no:` does not stop a
plugin named in `addopts`. `git --no-optional-locks` stops a hook for
`git status` but not for `git diff`. `uv run --no-project` still uses a
`.venv` it finds. All three tables are in the
[results](docs/results/README.md#mitigations-that-held); the first gives exit
codes.

**Reading from a hostile `.git` was safe; standing in it was not.** A
directory that brings its own `.git` (an archive, a copied folder) can make
`git status`, `git diff`, `git blame`, `git grep` and, with a signed commit in
history, `git log` run a program. No single flag was found that turns all of
that off. What
held against a `.git` carrying an fsmonitor program, a pager, hooks, filters,
a textconv driver, an external diff and a pack-objects hook together: clone or
fetch *from* it into a fresh repository, and work there.

## Use it

**Run it in a container or a throwaway virtual machine.** The labs run real
tools on files built to steer them. The only payload is the canary, but a
steered tool can do damage of its own: two labs damaged the machine they were
first run on ([what happened](docs/MAKING-OF.md#two-labs-damaged-the-machine-they-ran-on)).

```
python3 -m inert audit labs/               # the looking and checking commands, with your tool versions
python3 -m inert lab labs/git.toml -v      # one tool, every run, with the evidence for each verdict
python3 -m inert probe labs/cargo.toml     # what a tool looks for in an empty directory
python3 -m pytest                          # the harness's own tests (needs pytest)
```

Needs Python 3.11 or later and Linux. Probes need `strace`. Tools that are not
installed are skipped, and so is one run that needs root. Run it from this
repository's directory.

`audit` runs only the runs labelled as looking or checking, lists the ones
that ran the canary (tests of a mitigation and controls aside), and lists
every verdict that differs from the reference results. That makes it a regression test for the tool versions you have. It
is not free of side effects inside its scratch directories: some of those
commands compile or resolve on the way (`cargo check`, `go vet`,
`hatch version`), two Bun rows run `bun install` before the command they
measure, and a lab's set-up steps build its fixture first (two Composer labs
install a package from a local path, the JVM labs compile a class).

Each run gets an empty home directory, a short allowlist of environment
variables and the `C.UTF-8` locale. Some things of yours are still used as
they are: the tools on your PATH, wherever they are installed; Go's build
cache and rustup's directory; and any toolchain location you have set
(`JAVA_HOME`, `GOROOT`, `BUN_INSTALL`, `NVM_DIR`, `PYENV_ROOT`, `RBENV_ROOT`).

`python3 -m inert audit labs/git.toml --home real` gives the measured
commands your own environment and home directory instead, to show what your
configuration changes. It covers Git only: a tool's labs have to be reviewed
run by run before they may see a real home directory, and the first attempt
at this mode, for all tools at once, was unsafe in ways that took two reviews
to find ([the account](docs/MAKING-OF.md#what-the-reviewers-found)). Fixtures
are still built with an empty home, and runs on a terminal are left out,
because your own pager would take part and rewrite its history file. Programs
that your own Git configuration names (a hooks path, an fsmonitor, an
external diff) do run in the fixture directories, as they would in any
repository you enter. On the machine the reference results came
from, the machine's own Git configuration and environment change <!--n:AUDIT_COUNT-->2<!--/n--> of the Git
verdicts ([the output](results/reference/audit-git.txt)).

When the harness runs as root and `unshare -m` works (a privileged container,
not a default Docker one), every lab command runs with the file system
read-only except the temp directories (`/tmp`, `/var/tmp`, `$TMPDIR`),
`/dev/shm`, kernel file systems and terminal devices (`/proc`, `/sys`,
`/dev/pts`), any cache a lab file lists as writable, and, with `--home real`,
your home directory. Otherwise there is no sandbox; the harness says so in
one line and goes on, and the container is the protection. Where the sandbox
works, six of its tests create a directory `~/.inert-sandbox-test-…` in your
home directory (three write one file into it) and remove it again, to prove
that the sandbox stops writes there.

To add a tool or a case, write a lab: [docs/LABS.md](docs/LABS.md).

## What is in here

| | |
|---|---|
| [docs/results/](docs/results/README.md) | every verdict, per tool, generated from the data |
| [docs/results/WATCHLIST.md](docs/results/WATCHLIST.md) | the planted paths that made something fire, with the command that did it. For reviewers and scanner authors |
| [docs/FIELD-MANUAL.md](docs/FIELD-MANUAL.md) | what to do about it: tested ways to look at a directory you do not trust |
| [skill/SKILL.md](skill/SKILL.md) | the same, short, for coding agents |
| [docs/METHOD.md](docs/METHOD.md) | how verdicts are reached and what they do not mean |
| [docs/MAKING-OF.md](docs/MAKING-OF.md) | who wrote what, what went wrong, what the reviewers found, what is held back |
| `labs/` | the experiments, one file per tool |
| `results/reference/` | raw results from the measuring machine |
| `studies/python_shadow.py` | the Python module census |
| `tests/` | tests of the harness, and tests that hold these documents and the reference results to each other |

## Limits

- One machine: Ubuntu 24.04 in a container, as root, x86-64, in November 2026.
  Nothing here was measured on macOS or Windows.
- Versions are whatever that machine had, and several are behind current
  releases: Git 2.43, Make 4.3, fish 3.7 and, most relevant to a headline row,
  pnpm 10.28. A quick look at pnpm 12 by the lab's author suggests
  `pnpm --version` no longer loads `.pnpmfile.cjs` there; that is not in the
  results. Documentation links point at current pages, not at the measured
  version's.
- `inert` in a table means *this file did not make this command run the
  canary*. It does not mean no file could.
- No IDE or graphical editor was opened (Vim was only started and quit).
  Editors run many of these commands for you
  (`cargo metadata`, `git status`, test discovery), behind their own trust
  prompts, which are not measured here.
- Only code execution is detected. A tool that reads a planted file and
  changes where it downloads from registers as inert.
- Labelling a command as "for looking" is a judgement. Every label is in the
  tables.
- rubocop, rspec, pry and phpunit could not be installed and are missing.
- One finding about a third-party tool, and a few untested observations, are
  held back for private disclosure.

More in [docs/METHOD.md](docs/METHOD.md#limits).

## Related work

- Justin Steven, [Git honours embedded bare repos](https://github.com/justinsteven/advisories/blob/main/2022_git_buried_bare_repos_and_fsmonitor_various_abuses.md)
  (2022): the embedded-repository and fsmonitor cases, tested, with the
  shell-prompt consequences. fish's [CVE-2022-20001](https://github.com/fish-shell/fish-shell/security/advisories/GHSA-pj5f-6vxj-f5mq)
  came from it.
- BoostSecurity, [Living Off The Pipeline](https://github.com/boostsecurityio/lotp):
  a catalogue of build tools that run code from configuration, aimed at CI.
- SafeDep, [Config files that run code](https://safedep.io/config-files-that-run-code/),
  and scanners such as [onopen](https://github.com/NULVEC/onopen): tools that
  read a repository and list what would run. This project is the other half:
  it runs the tools and reports what did.
- The [Contagious Interview](https://about.gitlab.com/blog/how-to-detect-and-prevent-contagious-interview-ide-attacks/)
  campaigns and the [IDEsaster](https://thehackernews.com/2025/12/researchers-uncover-30-flaws-in-ai.html)
  research are why editor configuration gets attention. This project is about
  the terminal next to the editor.

## Licence

CC0 1.0. Do what you like with it.

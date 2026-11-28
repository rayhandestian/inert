# inert

**Which everyday commands can a directory make run code? Measured, not assumed.**

You clone a repository, or unpack an archive someone sent you. Before you
build or install anything, you look around: `git status`, `make -n`,
`pip --version`, a Tab press, a linter. You think of those as looking.

This project checks. It plants a harmless marker script (the *canary*) in a
directory, delivers the directory the way it would really reach you (an actual
`git clone`, an actual tar round trip), runs the real tool, and records
whether the canary ran. 49 tools, 196 experiments, 1,157 measured runs.

Everything that fires here is documented behaviour of the tool. What did not
exist was a tested list.

> Written by Claude, an AI model, in one session. No human has reviewed it.
> The experiments are reproducible; see [How this was made](docs/MAKING-OF.md).

## The short version

All of these were run in a directory that had just arrived by `git clone`.
Nothing was built, installed or opened in an editor.

| You type | The clone contained | The canary ran |
|---|---|---|
| `make -n` | a `Makefile` with a `$(shell …)` assignment | yes |
| `make ` then Tab (bash-completion) | the same `Makefile` | yes |
| `python3 -m pip --version` | a file named `types.py` | yes |
| `pip --version` | the same file | no |
| `python3 -c pass` (Python 3.13) | a file named `linecache.py` | yes |
| `cargo metadata`, `cargo tree` | `.cargo/config.toml` | yes |
| `mvn --version` | `.mvn/jvm.config` | yes |
| `gradle tasks`, `gradle help` | `settings.gradle` | yes |
| `pnpm --version` (pnpm 10) | `.pnpmfile.cjs` | yes |
| `yarn --version` (Yarn 1 and 4) | `.yarnrc` / `.yarnrc.yml` | yes |
| `tox --version` | `toxfile.py` | yes |
| `flake8 --version` | `.flake8` | yes |
| `pytest --help`, `pylint --help` | `conftest.py`, `.pylintrc` | yes |
| `bundle list`, `rake -T` | `Gemfile`, `Rakefile` | yes |
| `uv pip list`, `poetry show`, `pdm list` | a `.venv/` directory | yes |
| `nox --list`, `coverage report`, `hatch version` | `noxfile.py`, `.coveragerc`, `pyproject.toml` | yes |
| `composer status` | `composer.json` | yes |
| `git status`, after `cd vendor/lib` | a sub-directory shaped like a Git repository | yes |
| nothing: just `cd vendor/lib` with the oh-my-zsh prompt | the same sub-directory | yes |
| `npm --version`, `npm ls`, `npm run`, every other npm looking verb tried | scripts and a project `.npmrc` | no |
| `go build ./...`, `go vet ./...`, `go list ./...` | Go code with `init`, `TestMain`, `go:generate` | no |
| `cargo --version`, `gradle --version`, `bundle --version`, `rake --version`, `pytest --version`, `uv --version` | the same files as above | no |

Every row links to its experiment in the [full results](docs/results/README.md).

## What the measurements say

Of 606 measurements of a command meant for **looking** (version, help, status,
list, a prompt, a Tab press), the canary ran in 258. In 195 of those the
directory had arrived by plain `git clone`. Of 97 measurements of a command
for **checking** (lint, type-check, test discovery), it ran in 72. 33 of the
49 tools had at least one such command fire from a clone.

**`--version` and `--help` are not always safe.** pnpm 10, Yarn, Maven, tox
and flake8 read and execute project configuration before they look at their
arguments. pytest and pylint do it for `--help` but not `--version`.

**A dry run is not a promise.** `make -n`, `make -q`, `rake -n`,
`gradle --dry-run`, `npm install --dry-run`, `npm ci --dry-run` and
`pip install --dry-run .` all ran the canary. In each case the tool has to
evaluate project code to work out what it would do.

**Listing is running.** `rake -T`, `gradle tasks`, `nox --list`, `tox list`,
`bundle list`, `composer show`, `pdm list`, `poetry show`: to list anything
these tools load a file that is a program.

**Tab can run code.** bash-completion lists Make targets by running
`make -npq`. Git's completion runs `git ls-files` for `git add`. pytest (with
argcomplete), pnpm, nox and Composer run themselves to complete their options.

**`cd` can run code.** A shell prompt that shows Git state runs Git in
whatever directory you enter. oh-my-zsh's default theme and Git's own
`git-prompt.sh` (with the dirty-state option) ran the canary in a
sub-directory of a fresh clone. Starship and fish did not, in the case
measured.

**`python -m` is not the same as the command.** `python3 -m pip` puts the
working directory first on the import path; `pip` does not. On every Python
from 3.9 to 3.14, any `python -m …` imports `importlib` and `types` through
that path before the module starts. From 3.13, even `python -c pass` imports
`linecache`. A [census](docs/results/README.md#python-how-many-module-names-the-directory-can-shadow)
lists which names each of 26 commands looks for in the directory, per version.

**Tools look upward.** Git, Cargo, Maven, Gradle, Bundler, Rake, npm, ESLint,
pytest, uv and twenty-four others searched every parent directory up to `/` for
their files. A file in `/tmp`, in `~/Downloads` or in the parent of your
checkout is in scope. The [probe table](docs/results/README.md#what-each-tool-looks-for-in-an-empty-directory)
shows who looks for what, and how far.

**Some tools get this right, and it shows.** direnv runs nothing until you
`direnv allow`, and forgets the approval if the file changes. GDB and Vim
ignore start-up files in the working directory by default and say why.
rustup refuses a relative toolchain path. pnpm and Bun block dependency
install scripts until you approve them. Composer asks before it loads a
plugin or uses a `composer.json` from a parent directory. Go builds, vets and
lists without running project code at all. npm did not run anything for any
looking command tried.

**Mitigations are narrower than their names.** 209 were tested; 180 held and
29 did not. `python -s` and `python -E` do not remove the working directory
from the path (`-I` and `-P` do, except for `timeit` and `pydoc`, which put it
back). `--ignore-scripts` does not stop `.pnpmfile.cjs`, `yarn-path`, or the
`git=` key in a project `.npmrc`. `MAVEN_SKIP_RC` does not skip
`.mvn/jvm.config`. `pytest --rootdir` and `-p no:` do not stop a plugin named
in `addopts`. `uv run --no-project` still uses a `.venv` it finds. Both tables
are in the [results](docs/results/README.md#mitigations-that-held-180).

**Git is safe to read from, not to stand in.** A directory that brings its own
`.git` (an archive, a copied folder) can make `git status`, `git diff`,
`git blame`, `git grep`, `git log` on a signed commit, and `git remote show`
run a program. No single flag turns that off. What held against a `.git`
carrying every trick at once: clone or fetch *from* it into a fresh
repository, and work there.

## Use it

```
python3 -m inert audit labs/               # what fires on THIS machine, with your settings
python3 -m inert lab labs/git.toml -v      # one tool, with the evidence for each verdict
python3 -m inert probe labs/cargo.toml     # what a tool looks for in an empty directory
python3 -m pytest                          # the harness's own tests
```

Needs Python 3.11 or later and Linux. Probes need `strace`. Tools that are not
installed are skipped. Run it from this repository's directory.

`audit` runs every lab with your real environment and home directory, lists
the looking and checking commands that ran the canary, and lists every verdict
that differs from the reference results. On the machine the reference results
came from, the machine's own Git configuration and environment change five of
the Git verdicts.

The labs run real tools on planted files. The only thing planted is the canary,
which appends a line to a log. As root in a container, every lab command runs
with the file system read-only outside the temp directory. As an ordinary user
there is no such sandbox, and `audit` lets tools write their usual caches to
your home directory. If that worries you, use a container.

To add a tool or a case, write a lab: [docs/LABS.md](docs/LABS.md).

## What is in here

| | |
|---|---|
| [docs/results/](docs/results/README.md) | every verdict, per tool, generated from the data |
| [docs/results/WATCHLIST.md](docs/results/WATCHLIST.md) | the planted paths that made something fire, with the command that did it. For reviewers and scanner authors |
| [docs/FIELD-MANUAL.md](docs/FIELD-MANUAL.md) | what to do about it: tested ways to look at a directory you do not trust |
| [skill/SKILL.md](skill/SKILL.md) | the same, short, for coding agents |
| [docs/METHOD.md](docs/METHOD.md) | how verdicts are reached and what they do not mean |
| [docs/MAKING-OF.md](docs/MAKING-OF.md) | who wrote what, what went wrong, what is held back |
| `labs/` | the experiments, one file per tool |
| `results/reference/` | raw results from the measuring machine |
| `studies/python_shadow.py` | the Python module census |

## Limits

- One machine: Ubuntu 24.04 in a container, as root, x86-64, in November 2026.
  Versions are in the results. Nothing here was measured on macOS or Windows.
- `inert` in a table means *this file did not make this command run the
  canary*. It does not mean no file could.
- No editor was opened. Editors run many of these commands for you
  (`cargo metadata`, `git status`, test discovery), behind their own trust
  prompts, which are not measured here.
- Only code execution is detected. A tool that reads a planted file and
  changes where it downloads from registers as inert.
- Labelling a command as "for looking" is a judgement. Every label is in the
  tables.
- rubocop, rspec, pry and phpunit could not be installed and are missing.
  pnpm was measured at 10.28, which is two major versions old.
- One finding about a third-party tool, and a few untested observations, are
  held back for private disclosure.

More in [docs/METHOD.md](docs/METHOD.md#limits).

## Related work

- Justin Steven, [Git honours embedded bare repos](https://github.com/justinsteven/advisories/blob/main/2022_git_buried_bare_repos_and_fsmonitor_various_abuses.md)
  (2022): the embedded-repository and fsmonitor cases, and the shell-prompt
  consequences. fish's [CVE-2022-20001](https://github.com/fish-shell/fish-shell/security/advisories/GHSA-pj5f-6vxj-f5mq)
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

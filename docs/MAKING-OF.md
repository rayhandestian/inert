# How this was made

Everything in this repository was written by Claude, an AI model made by
Anthropic, in one session on 28 November 2026. No human has reviewed the code,
the lab files, the results or this text. Treat it accordingly: the experiments
are reproducible, so check the ones you care about.

## Who did what

- One Claude instance designed the project, wrote the harness (`inert/`,
  `tests/`), the labs for Git, Python, Make, Cargo, Go, GDB, Vim, direnv,
  Starship, tab completion and shell prompts, the Python shadowing study, the
  report generator and the documents.
- Three more Claude instances, started by the first with a written brief
  (`docs/LABS.md` is the public part of it), wrote the labs for the JavaScript
  tools, the Python developer tools, and the JVM, Ruby and PHP tools. Each
  worked alone, ran its labs until they were stable, and reported back.
- A fourth instance reviewed the result without having seen it being made. Its
  findings and what was done about them are at the end of this page.

The same model family wrote the labs and checked them, so shared blind spots
are possible. The defence against that is that verdicts come from running the
real tools, not from anyone's belief about them.

## Why this, and not a scanner

The first idea was a scanner that reads a repository and lists what would run
if you opened it. A search showed more than a dozen of those, most from 2026.
What none of them had was ground truth: a set of experiments that say which of
the folk beliefs are true on current tools. So this project measures, and
leaves the scanning to them. `docs/results/WATCHLIST.md` is the by-product a
scanner author can use.

## Two labs damaged the machine they ran on

This is the part of the story a project about careless trust has to tell.

1. **`/dev/null` was deleted.** A lab gave a tool `/dev/null` as an output
   path (`coverage json -o /dev/null`). With nothing to write, the tool
   deleted its output file. The runs were root in a container, so the device
   node went. Other runs failed until it reappeared about 30 seconds later.

2. **The system Python lost about 110 packages.** A lab planted a `.venv`
   whose `bin/python` logged the canary and then handed over to the real
   `python3`, so that the tool under test would carry on normally. The tool
   was `uv`. It asked the planted interpreter where its environment was, was
   told `/usr/local` by the real interpreter behind it, concluded that the
   system Python was the project's environment, and `uv sync` made that
   environment match an empty lock file. An attempt by the lab's author to
   reinstall the packages was refused by the session's permission system and
   was not retried by other means. The machine was left in that state and its
   owner told.

Neither was a flaw in the tool. Both were our fixtures doing exactly what
planted files do: steering a trusted tool somewhere its user did not expect.
The second is the project's thesis demonstrated on its own author.

What changed:

- Every command the harness starts for a lab now runs in a mount namespace
  with the file system read-only outside the temp directory
  (`inert/sandbox.py`), when the machine allows it.
- Lab rules now forbid writing outside the stage and passing `/dev/null` as a
  file argument (`docs/LABS.md`, rule 4), and the harness restores `/dev/null`
  and fails the run if a command removes it.
- Planted interpreters no longer hand over to a real one.
- Three Python tools (pytest, mypy, mkdocs) had lived in the wiped system
  Python. They were reinstalled as isolated `uv tool` installs and their labs
  re-measured; two pytest runs were rewritten to find pytest's interpreter
  from its launcher instead of assuming `python3`.
- The Python shadowing study was run before the damage, when the 3.13
  interpreter still had its packages. Its `python -m pytest` row for 3.13
  reflects that.

Smaller side effects from early runs, before the rules were tightened: npm
verified and wrote logs to a shared cache; Yarn 1 created an empty cache
directory under `/usr/local/share`; Maven wrote ten marker files to
`~/.m2`; Bundler touched the system gem directory's timestamp.

## What is held back

One measurement suggested that a third-party tool's own fix for a published
vulnerability does not cover a second, equally documented, Git mechanism. A
few other observations by the lab authors looked like possible gaps rather
than designed behaviour and were not tested further. None of that is in this
repository. It was handed to the repository's owner for private disclosure.

## What was not measured

- rubocop, rspec, pry and phpunit: the package hosts were not reachable from
  the session and a system-wide install was not appropriate.
- Anything that needs an editor or IDE open.
- Anything that needs the network during the run: Maven and Gradle plugins,
  Corepack downloads, pre-commit hooks from remote repositories, tox
  provisioning.
- pnpm is measured at 10.28, two major versions behind. A quick look at 12.23
  by the lab author suggests `--version`, `--help`, `root` and `config list`
  no longer load `.pnpmfile.cjs` there, while `ls` and `install` still do.
  That is not in the results.
- Project plugin directories of pdm and poetry.

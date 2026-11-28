# Method

## The question

A command is **inert** in a directory if nothing in that directory, or in the
directories above it, can make the command run code that the directory
supplied. The project asks, for a list of everyday commands: is it inert?

That is a narrower question than "is this repository safe" and a different one
from "is this tool vulnerable". Most of what fires here is a documented
feature. The point is that people (and coding agents) carry a mental list of
commands that only look, and some entries on that list are wrong.

## Two instruments

### Canary labs

A lab plants files, delivers them the way they would really arrive, runs a
command, and checks whether the canary ran.

- **The canary** is a shell script that lives outside the planted directory.
  It appends one line to a log (its arguments and its parent's command line)
  and exits 0. Payloads that are not shell create a marker file instead.
  Nothing else is ever planted.
- **Verdict.** `fires` if the log or the marker exists after the command, else
  `inert`. The parent command line in the log is the evidence of *what* ran
  it, for example `parent: make -npq __BASH_MAKE_COMPLETION__=1 -C . .DEFAULT`.
- **Delivery is part of the experiment.** A lab says how its files reach you,
  and the harness does exactly that before running anything:

  | `arrives` | what the harness does |
  |---|---|
  | `clone` | commits the fixture, `git clone`s it, runs in the clone, and fails the lab if any planted file is missing from the clone |
  | `archive` | `tar` round trip; this is the case for anything Git will not carry, such as the contents of `.git/` |
  | `ancestor` | builds it in place and runs in a sub-directory |

  So "arrives by clone" in a table is a tested property, not an opinion. It is
  why "a Git hook can run when you clone" does not appear here: a lab that
  plants `.git/hooks/…` and claims `clone` is rejected by the harness.
- **Each run gets a fresh fixture.** Runs never see each other's side effects.
- **Isolation.** By default a run gets an empty `HOME` and a short allowlist of
  environment variables (PATH, locale, proxy and CA settings, toolchain
  locations). Everything that configures a tool's behaviour is dropped. This
  matters: the machine the reference results were measured on had `GIT_EDITOR`,
  `GIT_CONFIG_COUNT`, `PIP_CONFIG_FILE` and a dozen others set, and a
  user-level Git config that changes two verdicts. `--home real` (the default
  for `inert audit`) uses your environment untouched instead.
- **Terminals.** Runs marked `pty` get a real pseudo-terminal and their input
  is typed into it, waiting for the program to go quiet between lines. That
  is how Tab completion, pagers and prompts are measured.
- **Leftovers.** When the command exits, anything it left running gets 0.2 s
  and is then killed. A canary launched by a detached process later than that
  would be missed.
- **Positive controls.** Every lab has at least one run that fires, or asserts
  the tool's refusal message, so that an all-inert lab cannot be a broken
  fixture in disguise.

### Probes

A probe runs a command in an **empty** directory three levels below an empty
parent, under `strace`, and records every path the process (and its children)
looked up inside that directory and in each directory above it. Because the
directory is empty, everything in the list is something the tool *would have
read had it been there*. This finds lookups nobody documented, and shows how
far up a tool searches.

Above the test tree (`/tmp`, `/`) a lookup only counts if the same name was
also looked for lower down. Otherwise every shared library under `/usr` would
read as "searches up to the root".

Probes are run twice: with the working directory outside `HOME`, and under it.
Some tools stop their upward search at the home directory, and the second
layout shows that.

Probes cannot see what a tool does with a directory *listing*. Python, for
instance, lists the directory once and then never asks for names that are not
there. That is why the Python module census (`studies/python_shadow.py`) uses a
different method: it puts a logging stand-in for every importable name in the
directory and reads the log.

## What a verdict means

- `fires` is an existence proof on one machine, one version, default settings.
- `inert` means *this plant did not make this command run the canary*. It is
  not a proof that no plant could. Where a tool has a deliberate gate (direnv,
  GDB, rustup's relative-path check, Git's ownership check) the lab shows the
  refusal message; elsewhere `inert` is an observation.
- Verdicts are recorded in the lab files as `expect = …`. Running the labs
  again reports any difference as `DIFF`, so the same files work as a
  regression suite for your own toolchain.

## Intent

Each run is labelled with what the person typing it thinks they are doing:
`inspect` (looking), `check` (linting, type-checking, test discovery), `sync`
(fetching, installing), `edit` (changing local state), `build` (building,
testing, running). The headline tables are the `inspect` and `check` rows.
`build` rows firing is expected and is only recorded as a control.

The labelling is a judgement. The rule used: `inspect` is for commands nobody
expects to run project code. The label of every run is in the tables so a
reader who disagrees can re-sort.

## Limits

- **One machine.** Ubuntu 24.04 in a container, as root, x86-64. Versions are
  in the results. macOS and Windows differ in real ways (case-insensitive file
  systems, a different Python `sys.path` story for some launchers, `C:\` as a
  writable ancestor) and are not measured.
- **Root.** Some tools behave differently for root. Where a lab author noticed,
  the lab says so, but this was not checked systematically.
- **No editors.** VS Code, JetBrains IDEs and their extensions run many of
  these commands for you (`cargo metadata`, `git status`, `python -m …`, test
  discovery). Nothing here opens an editor, so nothing here measures an
  editor's own trust prompts.
- **Execution only.** The canary detects code execution. A tool that merely
  reads a planted file and sends it somewhere, or changes what it downloads
  and from where, registers as inert.
- **Defaults.** Tools were run with default configuration. Hardening you have
  already done will change verdicts; that is what `inert audit` is for.
- **Coverage is what the lab authors thought of.** The probes help, and the
  watchlist is generated from what fired, but an absent row is not a clean
  bill of health.

## What is deliberately not here

Labs cover behaviour that the tool's own documentation describes. The project
does not look for ways around trust prompts or other security checks. When a
measurement suggested that a tool's own fix for a known problem was
incomplete, the result was held back for private disclosure and is not in
this repository.

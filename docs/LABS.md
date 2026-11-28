# Writing labs

One TOML file per tool in `labs/`. `labs/git.toml` is the reference example;
read it before writing a new one.

```
python3 -m inert check labs/              # validate, list missing expectations
python3 -m inert probe labs/TOOL.toml     # trace the [[probe]] commands
python3 -m inert lab   labs/TOOL.toml -v  # run the labs, show evidence and output
python3 -m inert lab   labs/TOOL.toml --lab ID --run ID --keep -v   # one run, keep the directory
python3 -m inert bless labs/TOOL.toml     # write measured verdicts into the file as expect=
```

## What a lab is

A lab plants files in a directory, runs a command there, and records whether
the **canary** ran. The canary is a script outside the directory that appends
a short record to a log and exits. Nothing else is ever planted: no network calls, no
reading of the user's files, no persistence. If a mechanism cannot be shown
with the canary, it does not belong here.

Verdicts: `fires` (the canary ran) or `inert` (it did not).

## File format

```toml
[tool]
id = "git"                       # file name without .toml
name = "Git"
version = ["git", "--version"]   # first line of output is recorded
docs = "https://..."             # optional
requires = ["git"]               # optional; default is version[0]
env = { K = "V" }                # optional, added to every run
writable = ["{{REAL_HOME}}/.cache/x"]   # optional: existing paths outside scratch space the runs may write to
notes = "how the tool was installed, anything a reader must know"   # printed on the tool's page
real_home_ok = true              # only after the review described under rule 4

[[probe]]                        # traced in an EMPTY directory (needs strace)
id = "status"
argv = ["git", "status"]         # or: sh = "…shell line…", shell = "bash" (sh, bash or zsh)
note = "optional"                # also accepted: label, env, stdin, timeout, requires, empty_home_only

[[lab]]
id = "fsmonitor"
title = "core.fsmonitor in a .git/config that came with the directory"
arrives = "archive"              # clone | archive | ancestor   (see below)
why = "One sentence: the mechanism."
docs = ["https://…"]             # where the tool's own documentation describes it
setup = [["git", "init", "-q", "."]]     # trusted commands, run BEFORE planting
prepare = [["sh", "-c", "echo x >> a"]]  # trusted commands, run AFTER delivery
cwd = "sub/dir"                  # run here, relative to the fixture root (default ".")
env = { K = "V" }                # for every run of this lab; shown in front of each command
notes = "anything a reader of this lab must know"    # printed under the lab's heading
requires = ["zsh"]               # optional: skip the lab when a program is missing
paired_with = "other-lab-id"     # see rule 2
empty_home_only = true           # see rule 4

[lab.files]                      # path -> content, relative to the fixture root
"plain.txt" = "content with {{CANARY}}\n"
".git/config" = { append = "…" }                     # add to a file made by setup
"hook" = { content = "#!/bin/sh\n{{CANARY}}\n", mode = "755" }
"link" = { symlink = "target" }

[[lab.run]]
id = "status"
intent = "inspect"               # inspect | check | sync | edit | build   (see below)
argv = ["git", "status"]         # or sh = "…" (with shell = "bash" if needed), optionally label = "short name"
expect = "fires"                 # what was measured; written by `bless`
note = "optional remark shown in tables"
recipe = "…"                     # set this on runs that test a mitigation
match = "regex"                  # optional: output must contain this (e.g. a refusal message)
pty = true                       # give the command a terminal
linger = 2                       # seconds to keep watching after the command exits (default 0.2)
stdin = "y\n"                    # typed into the terminal (pty) or piped
timeout = 120
requires = ["fish"]              # optional: skip the run when a program is missing
requires_root = true             # optional: skip the run for anyone who is not root
env = { K = "V" }                # for this run only; shown in front of the command in tables
empty_home_only = true           # never run this against a real home directory (see rule 4)
```

Placeholders, usable in file contents, symlink targets, argv, sh, stdin, env
values, and in `setup` and `prepare` steps:

| | |
|---|---|
| `{{CANARY}}` | absolute path of the canary script. Use it wherever a command is expected. Extra arguments are logged, so `{{CANARY}} pre-commit` tells you which hook ran. |
| `{{MARKER}}` | absolute path of a file. For payloads that are not shell (JavaScript, Python, Ruby, Groovy…): create this file. |
| `{{ROOT}}` | the fixture root (where the files end up) |
| `{{CWD}}` | the directory the command runs in |
| `{{HOME}}` | the empty HOME of the run |
| `{{REAL_HOME}}` | the home directory of whoever runs the harness. Only for a `[tool] writable` cache and the variable that points at it; a run or lab that names it anywhere else (a command, typed input, a variable, a set-up step, a planted file) is never run with `--home real` |

## `arrives`: how the files reach the victim, and the harness really does it

| value | meaning | what the harness does |
|---|---|---|
| `clone` | every planted file is an ordinary tracked file | commits the fixture and `git clone`s it; fails if a planted file is missing from the clone |
| `archive` | needs something Git will not carry (`.git/` contents, empty directories) | `tar` round trip |
| `ancestor` | planted in a parent of where the command runs | built in place; set `cwd` |

Prefer `clone` whenever it is true: it is the strongest claim. A `clone` lab
must not create `.git` in `setup`; the working directory of the run *is* a
fresh clone, so it has a clean `.git` of its own.

## `intent`: what the person typing the command thinks they are doing

| value | meaning | examples |
|---|---|---|
| `inspect` | looking, not touching. They do not expect project code to run. | `--version`, `--help`, `status`, `log`, `list`, tab completion, a shell prompt |
| `check` | analysing the project with its own tool configuration. Editors and CI do this unasked. | `eslint .`, `mypy .`, `pytest --collect-only`, `rubocop`, `prettier --check` |
| `sync` | moving content in or out | `fetch`, `pull`, `install`, `restore` |
| `edit` | changing local state | `commit`, `checkout`, `format --write` |
| `build` | running the project. Firing is expected. | `build`, `test`, `run`, `make` |

Be strict about `inspect`. The headline table of the project is "inspect
commands that fired", so a build command mislabelled as inspect is a false
alarm in the README. Conventions used so far:

- A one-liner in an interpreter (`python3 -c …`, `bun -e …`) is `inspect` when
  it names nothing from the directory, or only a data file
  (`require('./package')`, meaning `package.json`). Starting a REPL is
  `inspect`.
- A dry run of a build tool (`make -n`) is `inspect`. A dry run of an install
  stays `sync`, and a dry run of packing or publishing stays `build`
  (`npm pack --dry-run`); a plain listing such as `cargo package --list` is
  `inspect`.
- A command that asks a remote is `sync`, also when it only reports
  (`git remote show`, `npm outdated`, `bundle outdated`). A directory on the
  same disk is not a remote (`git ls-remote <path>`).
- A run in which a trust prompt was answered yes, or a gate was opened with a
  switch, is `build`.

## The sandbox

When `unshare -m` works (Linux, root, and not a default Docker container),
every command the harness starts for a lab runs with the file system read-only
except the temp directories (`/tmp`, `/var/tmp`), `/dev/shm`, kernel file
systems such as `/proc` and `/sys`, and those paths listed in
`[tool] writable` that already exist. A run that tries to install into the
system, or to rewrite a file outside the temp directories, gets "Read-only
file system" instead of damaging the machine. Keep `writable` for
caches that are safe to share (a compiler cache) and nothing else.

Without the sandbox (a normal user account, macOS) nothing stops a run from
writing wherever that user can. Write labs as if it were never there.

## Rules

1. **Documented mechanisms only.** Every lab cites the tool's own
   documentation for the behaviour in `docs`. If the mechanism follows from a
   documented rule but a detail is only in the tool's source, say so in the
   lab's `why` or `notes`. This project measures what tools are designed to
   do. It does not look for ways around trust prompts or other
   security checks, and labs must not contain any.
2. **Every lab needs a positive control**: at least one run that fires. If a
   lab exists to show that something is *inert* (a refusal, a myth), use
   `match` to assert the message the tool prints (it may not be empty), or
   name the sibling lab in which the same plant fires with
   `paired_with = "lab-id"` (that lab must have a run expected to fire). The
   harness rejects a lab that has none of the three once all its runs have an
   `expect`.
3. **Investigate every inert.** Run with `-v` and `--keep` (the kept
   directory is named in the output). Did the tool read
   the planted file at all? Did it fail earlier for an unrelated reason?
4. **Nothing outside the stage.** A run must not install into, upgrade or
   remove from system or user-global locations, and must never be handed
   `/dev/null` as an output path or as a file the tool may rewrite (as root,
   that replaces the device node). Use paths under `{{HOME}}`. A documented
   read-only idiom such as `pytest -c /dev/null` is acceptable.
   `inert audit --home real` gives a looking or checking command a person's
   own environment and home directory. A tool takes part only if its lab file
   says `real_home_ok = true`. Before you add that line, go through every
   `inspect` and `check` run of the file and ask what the command writes when
   HOME is real and already full: history and state files, a configuration
   file created or migrated on first use, entries in a user-level registry or
   allow list, a download into a toolchain directory. Then try it: add the
   line in your working copy, run
   `HOME=/tmp/stand-in python3 -m inert audit labs/TOOL.toml --home real`
   with files in the stand-in that you would not want changed, and compare
   the stand-in before and after. Mark every run that fails this with
   `empty_home_only = true` (on the run, the lab or the probe), and keep
   `real_home_ok` only if what is left leaves the stand-in alone. Runs on a
   terminal are left out of this mode in any case. The harness
   also leaves out any run whose command, typed input, variables or
   preparation mention `$HOME`, `~`, an XDG directory, `--global`, `--user`,
   `-g` or `config set`, but that is a backstop, not the review.
5. **No network.** Runs must work offline. Install the tool beforehand and say
   how in `[tool] notes`.
6. **No assumptions about the measuring machine.** Runs get an empty HOME and
   a short allowlist of environment variables (`inert/stage.py`). If the tool
   needs more, set it in `env`.
7. **Stable.** Run the file twice. A verdict that flips is a bug in the lab.
8. A run that exists only to show the plant is live gets a `note` that starts
   with `control`. Such runs are left out of the summary tables.
9. `bless` records what was measured. It does not make it right. Read the
   verdicts before blessing.

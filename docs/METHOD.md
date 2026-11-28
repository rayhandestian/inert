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
  It appends a short record to a log (its arguments and its parent's command
  line) and exits 0. Payloads that are not shell create a marker file instead.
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
- **Each run gets a fresh fixture** and a fresh, empty `HOME`. Runs do not see
  each other's side effects there. The temp directories, Go's build cache and
  rustup's own directories are shared between runs.
- **Isolation.** A run gets an empty `HOME`, the `C.UTF-8` locale and a short
  allowlist of environment variables (PATH, proxy and CA settings, toolchain
  locations such as `JAVA_HOME` and `RUSTUP_HOME`). Variables that configure
  a tool's behaviour are dropped, and so is the caller's language, because
  labs match the messages tools print. This matters: the machine the reference
  results were measured on had `GIT_EDITOR`, `GIT_CONFIG_COUNT`,
  `PIP_CONFIG_FILE` and a dozen others set. Each tool's version command is run
  the same way.
  What isolation does not cover: system-wide configuration files
  (`/etc/gitconfig`, a global npmrc) still apply to the measured command,
  though not to the lab's own Git set-up steps; rustup's directory and Go's
  build cache are the real ones; and the tools are whatever is on PATH,
  including ones installed under the home directory.
- **A real home directory is treated as someone's property.**
  `inert audit --home real` gives the measured command the caller's
  environment and home directory, to show what their configuration changes
  (on the measuring machine: <!--n:AUDIT_COUNT-->2<!--/n--> of the Git verdicts,
  `results/reference/audit-git.txt`). That mode is fenced in five ways.
  1. It only runs tools whose lab file is marked `real_home_ok`, which means
     someone went through its looking and checking runs asking what each
     would write with a person's settings. Today that is Git.
  2. Only looking and checking commands are run.
  3. The fixture (set-up, delivery, preparation) is always built with an
     empty `HOME` and the short environment. Only the measured command sees
     the real one, and even then without the variables that point a tool
     somewhere else (`GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `CDPATH`
     and their relatives).
  4. A run is left out if its command line, its typed input, a variable it
     sets or its lab's preparation names `$HOME`, `~`, an XDG directory, a
     `--global`, `--user` or `-g` switch, a `config set` and a few more forms,
     or if the lab file marks it `empty_home_only`. This goes by how a command
     is written and misses what it cannot see, which is why it is the last
     fence and not the first.
  5. Runs on a terminal are left out: there the caller's own pager, editor
     or line editor takes part, and those keep history files.

  What still happens by design: a program that the caller's own Git
  configuration names (a hooks path, an fsmonitor, an external diff) runs in
  the fixture directories, as it would in any repository they enter.
  `inert run`, which writes the result files that get published, has no such
  mode.
- **What a command left behind.** After each run, the files that appeared in
  its empty `HOME` are recorded (`home_writes` in the results; files only,
  and only for the measured command). This is how tools that write a personal
  file on their own were found: Vim, the Python prompt and IPython, whose
  runs are marked `empty_home_only`, and interactive bash, which the labs now
  run with history off. A test checks the reference results: no looking or
  checking run that is not left out by fence 4 left anything in its `HOME`
  except what `tests/test_reference.py` lists as the tool's own caches and
  bookkeeping, or a file the lab itself put there. An empty `HOME` cannot
  show what a tool does to files that already exist; a reviewer found that
  Jupyter migrates old IPython settings on first use, for instance. That is
  the reason for fence 1.
- **Terminals.** Runs marked `pty` get a real pseudo-terminal as their
  controlling terminal, and their input is typed into it, waiting for the
  program to go quiet between lines. Tab was pressed this way for
  bash-completion and Git's completion. Other tools' completions were
  measured by calling the entry point their shell function calls. Prompts
  were measured by calling the function the prompt calls; oh-my-zsh was also
  measured in a real interactive shell, by typing `cd`.
- **Leftovers.** When the command exits, anything it left running gets 0.2 s
  (more where a lab asks for it) and its process group is then killed. A
  canary launched later than that would be missed.
- **No verdict without a finished command.** A command that times out before
  the canary ran, or that could not be started, is reported as an error, not
  as inert.
- **Sandbox.** When the harness runs as root on Linux and `unshare -m` works
  (it does not in a default Docker container), every command it starts for a
  lab runs with the file system read-only except the temp directories
  (`/tmp`, `/var/tmp`, `$TMPDIR`), `/dev/shm`, kernel file systems and
  terminal devices (`/proc`, `/sys`, `/dev/pts`), and paths a lab file lists
  as writable, if they exist. Where it
  cannot be set up the harness prints one line and runs without it. The
  sandbox protects the measuring machine. It can change what a tool prints when the tool wanted to
  write somewhere else; the labs were checked for that. Two lab files list
  writable paths: Cargo's, because rustup behaves differently without its
  scratch and download directories, and Go's, for the build cache.
- **Positive controls.** Every lab has at least one run that fires, or asserts
  a message the tool prints (`match`), or names a sibling lab in which a run
  is expected to fire (`paired_with`). Once all runs of a lab have a recorded
  verdict, the harness rejects the lab file if it has none of these, so that
  an all-inert lab is less likely to be a broken fixture in disguise. Whether
  the sibling's plant really is the same one is for the lab author to get
  right.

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

For the published results probes are run twice: with the working directory
outside `HOME`, and under it. Some tools stop their upward search at the home
directory, and the second layout shows that. (`inert probe` traces one layout
unless asked for both.)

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
A `build` row that fires is expected and is not a finding.

The labelling is a judgement. The rule used: `inspect` is for commands nobody
expects to run project code. The label of every run is in the tables so a
reader who disagrees can re-sort.

## Limits

- **One machine.** Ubuntu 24.04 in a container, as root, x86-64. Versions are
  in the results, and several are behind current releases. The documentation
  links in the lab files point at current pages, not at the measured
  version's. macOS and Windows differ in real ways (case-insensitive file
  systems, a different Python `sys.path` story for some launchers, `C:\` as a
  writable ancestor) and are not measured.
- **Root.** Some tools behave differently for root. Where a lab author noticed,
  the lab says so, but this was not checked systematically.
- **No editors.** VS Code, JetBrains IDEs and their extensions run many of
  these commands for you (`cargo metadata`, `git status`, `python -m …`, test
  discovery). Nothing here opens an IDE or a graphical editor (one lab starts
  Vim and quits), so nothing here measures an editor's own trust prompts.
- **Execution only.** The canary detects code execution. A tool that merely
  reads a planted file and sends it somewhere, or changes what it downloads
  and from where, registers as inert.
- **Defaults.** Tools were run with default configuration. Hardening you have
  already done will change verdicts. `inert audit --home real` shows that
  for Git, the one tool it covers so far.
- **Coverage is what the lab authors thought of.** The probes help, and the
  watchlist is generated from what fired, but an absent row is not a clean
  bill of health.

## What is deliberately not here

Labs cover behaviour that the tool's own documentation describes, or that
follows from a rule it documents. Where a detail is only in the tool's source
(which modules Python imports at start-up), the lab's notes say so. The
project does not look for ways around trust prompts or other security checks. When a
measurement suggested that a tool's own fix for a known problem was
incomplete, the result was held back for private disclosure and is not in
this repository.

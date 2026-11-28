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
- Five further instances reviewed the result in three rounds, without having
  seen it being made. What they found is in the last section.

The same model family wrote the labs and checked them, so shared blind spots
are possible. The defence against that is that verdicts come from running the
real tools, not from anyone's belief about them.

## Why this, and not a scanner

The first idea was a scanner that reads a repository and lists what would run
if you opened it. A search showed more than a dozen of those, most from 2026.
What they do not come with is ground truth: experiments that say which of the
common beliefs hold on current tools. So this project measures, and leaves
the scanning to them. `docs/results/WATCHLIST.md` is the by-product a scanner
author can use.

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
- Lab rules now forbid writing outside the stage and passing `/dev/null` as an
  output path (`docs/LABS.md`, rule 4), and the harness restores `/dev/null`
  and fails the run if a command removes it.
- The planted `.venv` interpreters no longer hand over to a real one. (One
  mypy plant, `python_executable = ./py`, still does: mypy only asks it for
  its search path.)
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

One measurement suggested that a third-party tool's fix for a published
vulnerability is incomplete. A few other observations by the lab authors
looked like possible gaps rather than designed behaviour and were not tested
further. None of that is in this repository. It was handed to the
repository's owner for private disclosure.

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

## What the reviewers found

Five reviewers in three rounds. Each worked from the repository as it stood,
read-only, and had not seen it being made.

### The first review

**The first reproduced twenty headline claims by hand**, without the harness:
fixture built in a shell, delivered with `git clone` or `tar`, command run
with a clean environment, a marker file checked. All twenty came out as
published. It then read the harness for ways a verdict could be wrong and
found none that affected a published verdict, but several that could affect
someone else's run:

- A command that timed out, or that the shell could not find, was recorded as
  inert. It is now an error with no verdict.
- Runs on a terminal were killed the moment the command exited, with no grace
  period for work it had started in the background, and had no controlling
  terminal. Both fixed.
- The probe table said "searches up to the home directory" for names a tool
  merely also reads in the home directory, and "up to `/`" in a few cases
  with gaps. The table now requires an unbroken run of levels.
- The totals mixed controls and mitigation tests in with findings, and a note
  on the tool pages called every matched message a "refusal". Fixed.
- `audit` cannot fully use your settings for tools whose labs set their own
  variables. This was stated rather than fixed; the mode now covers Git
  only (see the second review).
- The environment allowlist let through any variable ending in `PROXY`,
  which includes `GOPROXY`. Tightened.

**The second checked every sentence of the README, the field manual and the
skill against the data, and the documentation links.** The headline numbers
recounted correctly. It found about two dozen sentences that said more than
was measured. The ones that mattered:

- "pnpm and Bun block dependency scripts until you approve them" and
  "Composer asks before it loads a plugin": the repository can carry the
  approval itself. Rewritten.
- The field manual recommended pairs of switches that had only been tested
  one at a time, and `safe.bareRepository` for Tab completion with no run
  behind it. Runs were added (Composer with both flags, Bundler with a local
  Gemfile, the Tab case, Cargo in a parent directory) or the text now says
  "tested separately".
- The Cargo and npm plants named the canary by its absolute path outside the
  clone, which left open whether a path *inside* the repository works. The
  plants now use a script in the repository with a relative path; the
  verdicts did not change.
- The oh-my-zsh row claimed "just `cd`" on the strength of calling the prompt
  function from a script. A run was added that starts a real interactive zsh
  with oh-my-zsh as installed and types only `cd vendor/lib`. The canary ran.
- The `timeit` case under `python -I` depended on timing. It now uses an
  explicit import and is deterministic.
- Several runs were labelled as looking that a sceptic would not accept:
  `git remote show` (it contacts the remote), `mvn help:effective-pom` (it
  runs a plugin), and three Composer runs in which a trust prompt had been
  answered yes. Relabelled.
- "Everything that fires is documented behaviour" was too strong for the
  Python rows: the path rule is documented, the particular imports are only
  in the source. The README and the labs now say so.
- Unsupported negatives ("there is no flag that…") became "no flag was
  found". (The second round found five that had been missed.)

Things the reviewers raised that were left as they are: dry runs of build
tools and starting a REPL still count as looking (the README says so where it
matters); prompt functions other than oh-my-zsh are still measured by calling
them directly; the scrubbing of the measuring machine's proxy settings also
redacts a few public host names in recorded output.

### After the first review

The first instance then checked the documents against a fresh full pass once
more and found four things the reviewers had not:

- `inert audit`, the first command the README told a reader to type, ran
  every lab with the reader's real home directory. A few labs write to
  `HOME` on purpose: one writes `~/.npmrc`, others run
  `git config --global` or `composer config --global`. With an empty `HOME`
  that is harmless. With a real one it would have overwritten the reader's
  files. As far as the session's records and the state of its own home
  directory show, it had only been run that way on the Git labs, which
  contain no such command.
- The README said dry runs were counted as looking. That was true of Make,
  Rake and Gradle; the install dry runs of npm, pip and Bun had been labelled
  as installing all along. The sentence was wrong, not the labels.
- A run that set an environment variable for itself was shown in the tables
  without it, so two rows could read `yarn install` and differ in verdict.
- The tool pages did not say how each tool had been installed or which
  settings every run of it carried. That text existed only in the lab files.

The first fix for `audit` was a rule: use an empty `HOME` unless asked, run
only looking and checking commands, and with `--home real` leave out every
run whose command line is written to touch the home directory or user-level
configuration. Every run was also made to record what appeared in its empty
`HOME`, which showed four tools writing a personal file on their own: an
interactive bash (`.bash_history`), Vim (`.viminfo`), the Python prompt
(`.python_history`) and IPython (its history database). A full audit against
a stand-in home directory then left only caches behind, and that looked like
enough.

### The second review

It was not enough. Two new reviewers were given the repository in that state.

**One was asked to break the promise that `audit --home real` does not touch
a person's files.** It ran the audit tool by tool against a stand-in home
holding eighty files it wanted to see survive, and reported eight problems.
The ones that mattered:

- With `GIT_DIR` set in the caller's environment (inside a Git hook, say),
  the harness's own `git init`, `git add` and `git commit`, which deliver a
  fixture by clone, acted on the caller's repository. The reviewer watched a
  stand-in repository gain a commit and lose a file from its index.
- With `CDPATH` set, a set-up line's `cd vendor/lib` could land in someone
  else's directory, where the next commands moved a branch and deleted hook
  files. Also observed.
- Set-up commits were made with the caller's Git configuration, so a
  user-level hook ran for them, and a signing key would have been asked for.
- A Cargo lab named a real Rust release in `rust-toolchain.toml` to show that
  rustup starts a download. On a machine with a network that installs the
  release into the real `~/.rustup`, in the default mode too.
- Jupyter, given a home directory with old IPython settings in it, migrates
  them on first use: a new configuration file and a copied secret. An empty
  `HOME` could never have shown that.
- Go's build cache was the real one in every mode, which the README's
  "empty home directory" did not say.

What was done about it:

- Fixtures are now always built with an empty `HOME` and the short
  environment. Only the measured command can see a real one, and variables
  that point a tool somewhere else (`GIT_DIR` and its relatives, `CDPATH`)
  are dropped even then.
- `--home real` is no longer something every lab takes part in by default. A
  lab file has to be marked as reviewed for it, and only Git's is. The
  written rule about command lines stays as a backstop. `docs/LABS.md` says
  what the review consists of.
- The Cargo lab names a release that does not exist. The runs in which
  Jupyter or IRB can write to a home directory are marked. Each tool's
  version command now runs isolated like everything else, and the sandbox no
  longer creates a cache directory that is not there.
- The reviewer's two reproductions were repeated against the fixed harness
  with `GIT_DIR` and `CDPATH` pointing at a stand-in repository: it and the
  stand-in home came out byte for byte the same.

One number changed as a side effect, and it is worth saying which way. The
README used to say that the measuring machine's own Git configuration changed
five Git verdicts. Three of those five were an artefact: the fixture's signed
commit had been made with that machine's signing set-up, so the lab was not
testing what it said. With fixtures built in isolation the count is what
`results/reference/audit-git.txt` shows now.

**The other reviewer was asked to check the documents again**, the changed
parts in full and a sample of the rest, about 150 runs and 60 sentences. The
generated numbers recounted correctly with its own script. What it found:

- "`audit` runs nothing that installs or builds" was wrong. Set-up steps of
  two Composer labs install a local package, the JVM labs compile a class,
  two Bun rows begin with `bun install`, and `cargo check` and `go vet`
  compile. The README now says so.
- "No editor was opened" while one lab starts Vim. "Nothing was built" above
  a table that contains `go build`. Both reworded.
- Variables set for a whole lab or a whole tool were still not shown, so
  `composer show` could mean two different things on one page. They are now
  recorded with the results; a lab's variables are shown in front of each
  command and a tool's are listed once on its page, together with the notes
  of each lab.
- Four `outdated` commands, which ask a registry, were labelled as looking,
  against the project's own convention. Two of them had fired and were in
  the headline count. Relabelled, along with two controls and one run in
  which a prompt had been answered yes.
- The rule that every lab needs a positive control accepted an empty
  `match` and a pairing with a lab in which nothing fires. No lab in the
  repository relied on either; the harness now rejects both.
- The test for the README's first table passed if any one command of a row
  matched, and skipped rows without a link. It now checks every command of
  every row, and every row has a link.
- About a dozen sentences still said more than was measured ("every
  command", "in every case", "ran nothing"). Each now says what was tried.
- The lab-writing guide listed fewer keys than the harness accepts and one
  convention the labs did not follow. Brought in line.

Left as they are: the labels of dry runs and REPL starts; prompt functions
other than oh-my-zsh are measured by calling them; the rustup lab with an
absolute path counts as "arrives by clone" although the repository has to
know where it will be checked out (the README says so); the scrubbing of the
measuring machine's proxy settings also redacts a few public host names.

### The third review

One more reviewer was given the repository after those changes, with two
jobs: check every sentence that had been added or changed, and try once more
to make `audit --home real` touch a stand-in home directory, this time with
a hostile environment and a Git configuration full of hooks, pagers and
helpers.

- The fences held, with one exception. The victim repository and the stand-in
  home came out identical under `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`,
  `CDPATH`, `GIT_CONFIG_GLOBAL` and a dozen more, also when the audit was
  started from inside a real Git hook; a trace showed that no `init`, `add`,
  `commit` or `clone` had been given the caller's environment.
- The exception: with `less` as the caller's Git pager, the runs that give
  Git a terminal started it, and `less` rewrote `~/.lesshst`. Runs on a
  terminal are now left out of that mode.
- The claim "it held if the canary ran without it and did not run with it"
  was not what the code counted: in three of the rows the same command is
  quiet without the switch too, and it is another command in the lab that
  shows the plant is live. The README now gives the definition the code uses.
- About a dozen smaller corrections: which tests touch the home directory (six,
  not two); that the no-sandbox warning was only printed for root (now for
  everyone); what an "empty home" still shares with the real one (tools on
  PATH, toolchain locations); that the caller's language was passed through,
  which would break the message checks on a machine that does not speak
  English (the locale is now fixed); three labels that did not follow the
  written conventions (one was relabelled, and the conventions were made
  more exact for the other two).

It recounted the README's numbers with its own script and they matched.

### What this says about the project

Three times in one session this project's own files steered a trusted
command somewhere it should not have gone: a deleted `/dev/null`, a wiped
Python installation, and an audit command that would have written to its
user's home directory. The third was caught by reading and by review instead
of by damage, and each of the three review rounds still found one more way
for it to change a file. The last one found is closed; nobody has looked
since. Review by more instances of the same model found real problems each
time and should not be mistaken for review by a person. Nobody has done that
yet.

The numbers in the README are sentences produced from the results, and the
one number in the method document comes from the recorded audit output; a
test fails if either is stale. Every command in the README's first table is
checked against the results by another test.

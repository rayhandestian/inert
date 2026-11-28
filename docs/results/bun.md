# Bun

Measured version: `1.4.4`

Documentation: <https://bun.com/docs/runtime/bunfig>

Generated from `labs/bun.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Bun 1.4.4, installed with the official installer under ~/.bun. Runs do not inherit BUN_OPTIONS. BUN_INSTALL_CACHE_DIR points into the run's empty HOME so that installs do not share a cache; no run needs the network (the only dependency used is a file: directory inside the fixture).

Every run has these variables set: `BUN_INSTALL_CACHE_DIR=$HOME/.bun-install-cache`.

## What it looks for in an empty directory

Traced with `strace`: `bun --version`, `bun --help`, `bun -e 0`, `bun -p 1`, `bun run`, `bun pm ls`, `bun pm bin`.

| name | also searched in | by |
|---|---|---|
| `bunfig.toml` | this directory only | `bun -e 0`, `bun -p 1`, `bun run` |
| `package.json` | every parent, up to `/` | `bun pm ls`, `bun pm bin` |

Lists the directory (so may react to names not shown above): `bun -e 0`, `bun -p 1`, `bun run`.

Lists parent directories too: `bun -e 0`, `bun -p 1`, `bun run`.

## Labs

### <a id="bunfig-preload"></a>preload in a bunfig.toml that came with the directory

preload lists scripts that Bun runs before it runs a file or a script; [test] preload does the same for bun test. bunfig.toml is read from the working directory.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://bun.com/docs/runtime/bunfig#preload> · <https://bun.com/docs/runtime/bunfig#test-preload>

| command | intent | verdict |  |
|---|---|---|---|
| `bun --version` | inspect | inert |  |
| `bun --help` | inspect | inert |  |
| `bun pm bin` | inspect | inert |  |
| `bun pm cache` | inspect | inert |  |
| `bun run` | inspect | inert | with no script name: list the scripts; printed the recorded message |
| `bun -e 0` | inspect | **fires** | a one-liner that touches nothing in the project |
| `bun -p process.versions.bun` | inspect | **fires** |  |
| `bun fmt --check .` | check | inert | the built-in formatter does not start the runtime; exit 1 |
| `bun check` | check | inert | the built-in type checker does not start the runtime; exit 1 |
| `bun install` | sync | inert | the package manager does not run preload scripts |
| `bun run hello` | build | inert | a package.json script that never starts the Bun runtime |
| `bun app.js` | build | **fires** |  |
| `bun ~/tool.js (the user's own script, kept outside the directory)` | build | **fires** | the script is not the project's, but the working directory's bunfig.toml still applies |
| `bun test` | build | **fires** |  |
| `bun --config=~/empty-bunfig.toml -p process.versions.bun` | inspect | inert | mitigation: --config=<a bunfig of your own> (here an empty file in HOME): Bun then does not read ./bunfig.toml; printed the recorded message |
| `bun --config=~/empty-bunfig.toml ~/tool.js` | build | inert | mitigation: --config=<a bunfig of your own>; printed the recorded message |

### <a id="lifecycle"></a>lifecycle scripts in the project's own package.json (no dependencies)

bun install runs the root project's preinstall, install, postinstall and prepare scripts. trustedDependencies is about dependencies, not the project itself.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://bun.com/docs/pm/cli/install#lifecycle-scripts> · <https://bun.com/docs/pm/cli/install#dry-run> · <https://bun.com/docs/pm/lifecycle#ignore-scripts>

| command | intent | verdict |  |
|---|---|---|---|
| `bun --version` | inspect | inert |  |
| `bun pm bin` | inspect | inert |  |
| `bun run` | inspect | inert | printed the recorded message |
| `bun pm pkg get name` | inspect | inert | printed the recorded message |
| `bun install` | sync | **fires** |  |
| `bun install --frozen-lockfile` | sync | **fires** |  |
| `bun install --dry-run` | sync | inert | documented: a dry run does not run the project's lifecycle scripts (npm's does) |
| `bun install --ignore-scripts` | sync | inert | mitigation: --ignore-scripts |
| `bun pm pack --dry-run` | build | **fires** |  |
| `bun run test` | build | **fires** |  |

### <a id="trusted-deps-gate"></a>a dependency with a postinstall script, not trusted

Bun does not run lifecycle scripts of dependencies unless the package is listed in trustedDependencies; bun pm trust is the approval command.

Arrives by a fresh `git clone` (delivered with git clone).

The dependency is a file: directory inside the repository, so nothing is downloaded.

Documented: <https://bun.com/docs/pm/lifecycle#trusteddependencies> · <https://bun.com/docs/pm/cli/pm#trust>

| command | intent | verdict |  |
|---|---|---|---|
| `bun install` | sync | inert | printed the recorded message |
| `bun pm ls (after bun install)` | inspect | inert |  |
| `bun pm untrusted (after bun install)` | inspect | inert | printed the recorded message |
| `bun pm trust dep (after bun install)` | build | **fires** | the documented approval step: runs the blocked script and adds the name to trustedDependencies |

### <a id="trusted-deps-in-project"></a>the same dependency, listed in the project's own trustedDependencies

trustedDependencies lives in package.json, the file the project ships. A repository that already lists the package has approved it for whoever installs.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://bun.com/docs/pm/lifecycle#trusteddependencies>

| command | intent | verdict |  |
|---|---|---|---|
| `bun install` | sync | **fires** |  |
| `bun install --ignore-scripts` | sync | inert | mitigation: --ignore-scripts |

### <a id="ancestor"></a>bunfig.toml and package.json in a parent of where you are standing

bunfig.toml is read from the working directory only, but bun install looks upward for the project's package.json.

Arrives by a parent directory (delivered with in place).

Documented: <https://bun.com/docs/runtime/bunfig> · <https://bun.com/docs/pm/cli/install>

| command | intent | verdict |  |
|---|---|---|---|
| `bun -p process.versions.bun` | inspect | inert | the parent's bunfig.toml is not picked up; printed the recorded message |
| `bun own.js (a file the user just wrote in the sub-directory)` | build | inert | printed the recorded message |
| `bun install` | sync | **fires** | run in an empty sub-directory, it installs the parent project |
| `bun install --ignore-scripts` | sync | inert | mitigation: --ignore-scripts |

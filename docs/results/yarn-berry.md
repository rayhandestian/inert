# Yarn 2+ (berry)

Measured version: `4.19.0`

Documentation: <https://yarnpkg.com/configuration/yarnrc>

Generated from `labs/yarn-berry.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Yarn 4.19.0. The measuring machine's `yarn` is Yarn 1, so the berry release was installed next to it and given its own name: `npm install --prefix ~/yarn-berry @yarnpkg/cli-dist@4.19.0`, then a symlink called `yarn-berry` on PATH pointing at node_modules/@yarnpkg/cli-dist/bin/yarn.js. Read `yarn-berry` in the commands below as `yarn` on a machine where Yarn 2+ is the global one (Corepack, or `npm install -g @yarnpkg/cli-dist`). YARN_ENABLE_NETWORK=0 and YARN_ENABLE_TELEMETRY=0 keep every run offline; the projects have no dependencies.

Every run has these variables set: `YARN_ENABLE_NETWORK=0`, `YARN_ENABLE_TELEMETRY=0`.

## What it looks for in an empty directory

Traced with `strace`: `yarn-berry --version`, `yarn-berry --help`, `yarn-berry config get yarnPath`, `yarn-berry info`, `yarn-berry workspaces list`.

| name | also searched in | by |
|---|---|---|
| `.env.yarn` | this directory only | `yarn-berry --version`, `yarn-berry --help`, `yarn-berry config get yarnPath`, `yarn-berry info` … |
| `.yarnrc.yml` | every parent, up to `/` | `yarn-berry --version`, `yarn-berry --help`, `yarn-berry config get yarnPath`, `yarn-berry info` … |
| `package.json` | every parent, up to `/` | `yarn-berry --version`, `yarn-berry --help`, `yarn-berry config get yarnPath`, `yarn-berry info` … |
| `yarn.lock` | every parent, up to `/` | `yarn-berry --version`, `yarn-berry --help`, `yarn-berry config get yarnPath`, `yarn-berry info` … |

## Labs

### <a id="yarn-path"></a>yarnPath in .yarnrc.yml, pointing at a file in the repository

yarnPath is how a project pins the Yarn release it commits under .yarn/releases: whichever yarn is started hands the command line to that file.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://yarnpkg.com/configuration/yarnrc#yarnPath> · <https://yarnpkg.com/configuration/yarnrc#ignorePath>

| command | intent | verdict |  |
|---|---|---|---|
| `yarn-berry --version` | inspect | **fires** |  |
| `yarn-berry --help` | inspect | **fires** |  |
| `yarn-berry config` | inspect | **fires** |  |
| `yarn-berry info` | inspect | **fires** |  |
| `yarn-berry why semver` | inspect | **fires** |  |
| `yarn-berry workspaces list` | inspect | **fires** |  |
| `yarn-berry install` | sync | **fires** |  |
| `yarn-berry install --mode=skip-build` | sync | **fires** | yarnPath is not a build script; the flag is simply passed on to the file |
| `YARN_IGNORE_PATH=1 yarn-berry --version` | inspect | inert | mitigation: YARN_IGNORE_PATH=1 in the environment; printed the recorded message |
| `YARN_IGNORE_PATH=1 yarn-berry install` | sync | inert | mitigation: YARN_IGNORE_PATH=1 in the environment |

### <a id="plugins"></a>plugins in .yarnrc.yml, naming a file in the repository

A plugin is a JavaScript file that Yarn loads into its own process while it reads its configuration.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://yarnpkg.com/advanced/plugin-tutorial#writing-our-first-plugin> · <https://v3.yarnpkg.com/configuration/yarnrc#rcFilename>

| command | intent | verdict |  |
|---|---|---|---|
| `yarn-berry --version` | inspect | **fires** |  |
| `yarn-berry --help` | inspect | **fires** |  |
| `yarn-berry config get cacheFolder` | inspect | **fires** |  |
| `yarn-berry info` | inspect | **fires** |  |
| `yarn-berry workspaces list` | inspect | **fires** |  |
| `yarn-berry install` | sync | **fires** |  |
| `YARN_IGNORE_PATH=1 yarn-berry --version` | inspect | **fires** | mitigation: YARN_IGNORE_PATH=1 in the environment; YARN_IGNORE_PATH is about yarnPath only; plugins still load |
| `YARN_ENABLE_SCRIPTS=0 yarn-berry --version` | inspect | **fires** | mitigation: YARN_ENABLE_SCRIPTS=0 in the environment; enableScripts is about dependency build scripts; plugins still load |
| `YARN_RC_FILENAME=.yarnrc-not-here.yml yarn-berry --version` | inspect | inert | mitigation: YARN_RC_FILENAME=<a name that does not exist>: Yarn then reads no .yarnrc.yml at all, the user's own included. Documented for Yarn 2 and 3 (rcFilename); the Yarn 4 settings page no longer lists it; printed the recorded message |
| `YARN_RC_FILENAME=.yarnrc-not-here.yml yarn-berry install` | sync | inert | mitigation: YARN_RC_FILENAME=<a name that does not exist> (see the plugins lab for its documentation status) |

### <a id="lifecycle"></a>lifecycle scripts in the project's own package.json (no dependencies)

yarn install runs the workspace's own preinstall, install and postinstall scripts. enableScripts=false is documented not to cover them.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://yarnpkg.com/advanced/lifecycle-scripts> · <https://yarnpkg.com/configuration/yarnrc#enableScripts> · <https://yarnpkg.com/cli/install>

| command | intent | verdict |  |
|---|---|---|---|
| `yarn-berry --version` | inspect | inert |  |
| `yarn-berry config` | inspect | inert |  |
| `yarn-berry info` | inspect | inert |  |
| `yarn-berry why semver` | inspect | inert |  |
| `yarn-berry workspaces list` | inspect | inert |  |
| `yarn-berry run` | inspect | inert | with no script name: list the scripts |
| `yarn-berry bin` | inspect | inert |  |
| `yarn-berry install` | sync | **fires** |  |
| `yarn-berry` | sync | **fires** | yarn with no command means yarn install |
| `yarn-berry install --immutable` | sync | **fires** |  |
| `YARN_ENABLE_SCRIPTS=0 yarn-berry install` | sync | **fires** | mitigation: YARN_ENABLE_SCRIPTS=0 in the environment (enableScripts: false); enableScripts=false covers third-party packages only; the documentation says workspaces still run theirs |
| `yarn-berry install --mode=skip-build` | sync | inert | mitigation: --mode=skip-build |
| `yarn-berry pack --dry-run` | build | **fires** |  |
| `yarn-berry test` | build | **fires** |  |

### <a id="constraints"></a>a yarn.config.cjs constraints file

Constraints are project rules written in JavaScript; yarn constraints evaluates the file.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://yarnpkg.com/features/constraints> · <https://yarnpkg.com/cli/constraints>

| command | intent | verdict |  |
|---|---|---|---|
| `yarn-berry --version` | inspect | inert |  |
| `yarn-berry info` | inspect | inert |  |
| `yarn-berry install` | sync | inert | install checks constraints only when enableConstraintsChecks is set |
| `yarn-berry constraints` | check | **fires** |  |

### <a id="ancestor"></a>a .yarnrc.yml in a parent of where you are standing

Yarn reads .yarnrc.yml from the working directory and every parent up to the root.

Arrives by a parent directory (delivered with in place).

Documented: <https://yarnpkg.com/configuration/yarnrc> · <https://yarnpkg.com/advanced/plugin-tutorial#writing-our-first-plugin>

| command | intent | verdict |  |
|---|---|---|---|
| `yarn-berry --version` | inspect | **fires** |  |
| `yarn-berry config get cacheFolder` | inspect | **fires** |  |
| `YARN_RC_FILENAME=.yarnrc-not-here.yml yarn-berry --version` | inspect | inert | mitigation: YARN_RC_FILENAME=<a name that does not exist> (see the plugins lab for its documentation status); printed the recorded message |

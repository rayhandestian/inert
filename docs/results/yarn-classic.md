# Yarn 1.x (classic)

Measured version: `1.22.22`

Documentation: <https://classic.yarnpkg.com/en/docs/yarnrc>

Generated from `labs/yarn-classic.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

yarn 1.22.22 from npm (`npm install -g yarn`), the `yarn` on PATH of the measuring machine. On a machine where `yarn` is Yarn 2+ these verdicts do not apply; see yarn-berry.toml. No run needs the network: the projects have no dependencies. YARN_CACHE_FOLDER points into the run's empty HOME because Yarn 1, when run as root, ignores HOME and keeps its cache under /usr/local/share/.cache/yarn. About the recipes: --no-default-rc is listed by `yarn --help`; YARN_IGNORE_PATH is the variable Yarn itself sets when it hands over to a yarn-path, and the Yarn 1 documentation site does not describe it (the Yarn 2+ site does, as ignorePath).

Every run has these variables set: `YARN_CACHE_FOLDER=$HOME/.yarn-cache`.

## What it looks for in an empty directory

Traced with `strace`: `yarn --version`, `yarn --help`, `yarn list`, `yarn config list`, `yarn bin`, `yarn check`.

| name | also searched in | by |
|---|---|---|
| `.npmrc` | 5 levels up | `yarn --help`, `yarn list`, `yarn config list`, `yarn bin` … |
| `.yarn-metadata.json` | this directory only | `yarn --help`, `yarn list`, `yarn config list`, `yarn bin` … |
| `.yarnrc` | every parent, up to `/` | `yarn --version`, `yarn --help`, `yarn list`, `yarn config list` … |
| `.yarnrc.yml` | every parent, up to `/` | `yarn --version`, `yarn --help`, `yarn list`, `yarn config list` … |
| `package.json` | every parent, up to `/` | `yarn --help`, `yarn list`, `yarn config list`, `yarn bin` … |
| `yarn.json` | every parent, up to `/` | `yarn --help`, `yarn list`, `yarn config list`, `yarn bin` … |
| `yarn.lock` | this directory only | `yarn list`, `yarn check` |

## Labs

### <a id="yarn-path"></a>yarn-path in a .yarnrc, pointing at a file in the repository

yarn-path tells yarn to hand the whole command line to another copy of yarn; projects use it to pin a release they commit under .yarn/releases. Yarn checks it before doing anything else.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://classic.yarnpkg.com/en/docs/yarnrc#toc-yarn-path> · <https://classic.yarnpkg.com/en/docs/cli/policies>

| command | intent | verdict |  |
|---|---|---|---|
| `yarn --version` | inspect | **fires** |  |
| `yarn --help` | inspect | **fires** |  |
| `yarn list` | inspect | **fires** |  |
| `yarn config list` | inspect | **fires** |  |
| `yarn why semver` | inspect | **fires** |  |
| `yarn bin` | inspect | **fires** |  |
| `yarn install` | sync | **fires** |  |
| `yarn install --ignore-scripts` | sync | **fires** | mitigation: --ignore-scripts; yarn-path is not a script; the flag is simply passed on to the file |
| `YARN_IGNORE_PATH=1 yarn --version` | inspect | inert | mitigation: YARN_IGNORE_PATH=1 in the environment (not in the Yarn 1 documentation); printed the recorded message |
| `YARN_IGNORE_PATH=1 yarn install` | sync | inert | mitigation: YARN_IGNORE_PATH=1 in the environment (not in the Yarn 1 documentation) |
| `yarn --no-default-rc --version` | inspect | inert | mitigation: --no-default-rc (yarn then reads no .yarnrc or .npmrc at all; it has to be typed on every command); printed the recorded message |

### <a id="yarnrc-yml-yarn-path"></a>yarnPath in a .yarnrc.yml (the Yarn 2+ file), read by Yarn 1

Yarn 1.22 also reads yarnPath from .yarnrc.yml so that a global Yarn 1 can start a project's committed Yarn 2+ release.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://yarnpkg.com/configuration/yarnrc#yarnPath> · <https://classic.yarnpkg.com/en/docs/yarnrc#toc-yarn-path>

| command | intent | verdict |  |
|---|---|---|---|
| `yarn --version` | inspect | **fires** |  |
| `yarn install` | sync | **fires** |  |
| `YARN_IGNORE_PATH=1 yarn --version` | inspect | inert | mitigation: YARN_IGNORE_PATH=1 in the environment (not in the Yarn 1 documentation); printed the recorded message |
| `yarn --no-default-rc --version` | inspect | inert | mitigation: --no-default-rc also skips the .yarnrc.yml lookup; printed the recorded message |

### <a id="lifecycle"></a>lifecycle scripts in the project's own package.json (no dependencies)

yarn install runs the root project's preinstall, install, postinstall, prepublish and prepare scripts.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://classic.yarnpkg.com/en/docs/package-json#toc-scripts> · <https://classic.yarnpkg.com/en/docs/cli/install#toc-yarn-install-ignore-scripts>

| command | intent | verdict |  |
|---|---|---|---|
| `yarn --version` | inspect | inert |  |
| `yarn list` | inspect | inert |  |
| `yarn why semver` | inspect | inert |  |
| `yarn config list` | inspect | inert |  |
| `yarn bin` | inspect | inert |  |
| `yarn check` | inspect | inert |  |
| `yarn run` | inspect | inert | with no script name: list the scripts; printed the recorded message |
| `yarn licenses list` | inspect | inert |  |
| `yarn outdated` | sync | inert |  |
| `yarn install` | sync | **fires** |  |
| `yarn` | sync | **fires** | yarn with no command means yarn install |
| `yarn install --frozen-lockfile` | sync | **fires** |  |
| `yarn install --ignore-scripts` | sync | inert | mitigation: --ignore-scripts |
| `YARN_IGNORE_SCRIPTS=true yarn install` | sync | inert | mitigation: YARN_IGNORE_SCRIPTS=true in the environment (not in the Yarn 1 documentation); an environment form of --ignore-scripts works on this version; the Yarn 1 documentation does not describe it |
| `yarn pack` | build | **fires** |  |
| `yarn test` | build | **fires** |  |

### <a id="ancestor"></a>.yarnrc and package.json in a parent of where you are standing

Yarn reads .yarnrc files from the working directory and all of its parents, and looks upward for the project's package.json.

Arrives by a parent directory (delivered with in place).

Documented: <https://classic.yarnpkg.com/en/docs/yarnrc>

| command | intent | verdict |  |
|---|---|---|---|
| `yarn --version` | inspect | **fires** |  |
| `YARN_IGNORE_PATH=1 yarn --version` | inspect | inert | mitigation: YARN_IGNORE_PATH=1 in the environment (not in the Yarn 1 documentation); printed the recorded message |
| `YARN_IGNORE_PATH=1 yarn install` | sync | **fires** | mitigation: YARN_IGNORE_PATH=1 in the environment, on its own; with yarn-path out of the way, yarn still finds the parent's package.json and runs its postinstall |
| `YARN_IGNORE_PATH=1 yarn install --ignore-scripts` | sync | inert | mitigation: YARN_IGNORE_PATH=1 (not in the Yarn 1 documentation) together with --ignore-scripts |

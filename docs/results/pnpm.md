# pnpm

Measured version: `10.28.0`

Documentation: <https://pnpm.io/10.x/pnpmfile>

Generated from `labs/pnpm.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

pnpm 10.28.0 from npm (`npm install -g pnpm`); the documentation cited is the 10.x edition, and pnpm 11 and 12 have since changed several of these behaviours. Two settings are forced through the environment so that no run can touch the network: update-notifier=false (with an empty HOME pnpm would otherwise look up its own latest version) and offline=true. The projects have no registry dependencies. pnpm 10 reads npm_config_* variables; the pnpm_config_* spelling had no effect on this version.

Every run has these variables set: `npm_config_offline=true`, `npm_config_update_notifier=false`.

## What it looks for in an empty directory

Traced with `strace`: `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root`, `pnpm config list`, `pnpm why semver`, `pnpm store path`.

| name | also searched in | by |
|---|---|---|
| `.npmrc` | the home directory as well (not the directories between) | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `.pnpmfile.cjs` | this directory only | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `.pnpmfile.cjs.js` | this directory only | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `.pnpmfile.cjs.json` | this directory only | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `.pnpmfile.cjs.node` | this directory only | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `_tmp_13104_5fed7bd569edf6b0ba8e14177fada91a` | this directory only | `pnpm store path` |
| `_tmp_13163_573e934e06448abf9f3dd8dd0ab2c208` | this directory only | `pnpm store path` |
| `node_modules` | this directory only | `pnpm ls`, `pnpm why semver` |
| `node_modules/.modules.yaml` | this directory only | `pnpm ls`, `pnpm why semver` |
| `node_modules/.pnpm/lock.yaml` | this directory only | `pnpm ls`, `pnpm why semver` |
| `package.json` | this directory only | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `package.json5` | this directory only | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `package.yaml` | this directory only | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `pnpm-lock.yaml` | this directory only | `pnpm ls`, `pnpm why semver` |
| `pnpm-workspace.yaml` | every parent, up to `/` | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `pnpm-workspace.yml` | every parent, up to `/` | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `pnpm-workspaces.yaml` | every parent, up to `/` | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |
| `pnpm-workspaces.yml` | every parent, up to `/` | `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root` … |

Lists the directory (so may react to names not shown above): `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root`, `pnpm config list`, `pnpm why semver`, `pnpm store path`.

Lists parent directories too: `pnpm --version`, `pnpm --help`, `pnpm ls`, `pnpm root`, `pnpm config list`, `pnpm why semver`, `pnpm store path`.

## Labs

### <a id="pnpmfile"></a>a .pnpmfile.cjs in the project root

The pnpmfile holds hooks, and one of them (updateConfig, added in 10.8) changes pnpm's configuration, so pnpm loads the file whenever it reads its configuration.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pnpm.io/10.x/pnpmfile> · <https://pnpm.io/10.x/pnpmfile#ignorepnpmfile> · <https://pnpm.io/10.x/settings#ignorescripts>

| command | intent | verdict |  |
|---|---|---|---|
| `pnpm --version` | inspect | **fires** |  |
| `pnpm --help` | inspect | **fires** |  |
| `pnpm ls` | inspect | **fires** |  |
| `pnpm why semver` | inspect | **fires** |  |
| `pnpm root` | inspect | **fires** |  |
| `pnpm bin` | inspect | **fires** |  |
| `pnpm config list` | inspect | **fires** |  |
| `pnpm store path` | inspect | **fires** |  |
| `pnpm run` | inspect | **fires** | with no script name: list the scripts |
| `pnpm <TAB> (the command the installed bash completion runs)` | inspect | **fires** | pressing TAB after `pnpm ` in a shell that has sourced `pnpm completion bash` |
| `pnpm install` | sync | **fires** |  |
| `pnpm install --ignore-scripts` | sync | **fires** | mitigation: --ignore-scripts; documented: ignoreScripts does not prevent the execution of .pnpmfile.cjs |
| `pnpm install --ignore-pnpmfile` | sync | inert | mitigation: pnpm install --ignore-pnpmfile (the ignorePnpmfile setting, as an install flag) |
| `pnpm --ignore-pnpmfile --version` | inspect | **fires** | mitigation: --ignore-pnpmfile on a command other than install; the install flag is accepted here and has no effect |
| `pnpm ls --config.ignore-pnpmfile=true` | inspect | inert | mitigation: --config.ignore-pnpmfile=true works for commands that have no --ignore-pnpmfile flag (not for --version) |
| `npm_config_ignore_pnpmfile=true pnpm --version` | inspect | inert | mitigation: npm_config_ignore_pnpmfile=true in the environment: the one form that worked for every command it was tried on; printed the recorded message |
| `npm_config_ignore_pnpmfile=true pnpm ls` | inspect | inert | mitigation: npm_config_ignore_pnpmfile=true in the environment |
| `npm_config_ignore_pnpmfile=true pnpm install` | sync | inert | mitigation: npm_config_ignore_pnpmfile=true in the environment |

### <a id="lifecycle"></a>lifecycle scripts in the project's own package.json (no dependencies)

pnpm install runs the root project's preinstall, install, postinstall and prepare scripts. The approval that pnpm 10 asks for covers dependencies, not the project itself.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pnpm.io/10.x/scripts#lifecycle-scripts> · <https://pnpm.io/10.x/cli/install#--ignore-scripts>

| command | intent | verdict |  |
|---|---|---|---|
| `pnpm --version` | inspect | inert |  |
| `pnpm ls` | inspect | inert |  |
| `pnpm why semver` | inspect | inert |  |
| `pnpm root` | inspect | inert |  |
| `pnpm config list` | inspect | inert |  |
| `pnpm run` | inspect | inert | printed the recorded message |
| `pnpm install` | sync | **fires** |  |
| `pnpm install --lockfile-only` | sync | inert |  |
| `pnpm install --ignore-scripts` | sync | inert | mitigation: --ignore-scripts |
| `npm_config_ignore_scripts=true pnpm install` | sync | inert | mitigation: npm_config_ignore_scripts=true in the environment |
| `pnpm prune` | edit | **fires** |  |
| `pnpm rebuild` | build | **fires** |  |
| `pnpm pack --dry-run` | build | **fires** |  |
| `pnpm test` | build | **fires** |  |

### <a id="dep-build-gate"></a>a dependency with a postinstall script, not approved

Since pnpm 10, build scripts of dependencies run only for packages on an approval list; anything else is skipped with a warning.

Arrives by a fresh `git clone` (delivered with git clone).

The dependency is a file: directory inside the repository, so nothing is downloaded. Positive control: the sibling lab dep-build-approved.

Documented: <https://pnpm.io/10.x/cli/approve-builds> · <https://pnpm.io/10.x/settings#onlybuiltdependencies>

| command | intent | verdict |  |
|---|---|---|---|
| `pnpm install` | sync | inert | printed the recorded message |
| `pnpm ls` | inspect | inert |  |
| `pnpm rebuild (after pnpm install)` | build | inert | the approval list applies to rebuild as well |

### <a id="dep-build-approved"></a>the same dependency, approved in the project's own pnpm-workspace.yaml

pnpm approve-builds records its answer in onlyBuiltDependencies in pnpm-workspace.yaml, a file that is meant to be committed. A repository that already lists the package has approved it for whoever installs.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pnpm.io/10.x/settings#onlybuiltdependencies> · <https://pnpm.io/10.x/cli/approve-builds>

| command | intent | verdict |  |
|---|---|---|---|
| `pnpm install` | sync | **fires** |  |
| `pnpm ls` | inspect | inert |  |
| `pnpm install --ignore-scripts` | sync | inert | mitigation: --ignore-scripts |

### <a id="ancestor"></a>.pnpmfile.cjs and package.json in a parent of where you are standing

pnpm walks up from the working directory to the nearest package.json (or pnpm-workspace.yaml) and uses the pnpmfile it finds there.

Arrives by a parent directory (delivered with in place).

Documented: <https://pnpm.io/10.x/pnpmfile> · <https://pnpm.io/10.x/pnpmfile#ignorepnpmfile>

| command | intent | verdict |  |
|---|---|---|---|
| `pnpm --version` | inspect | **fires** |  |
| `pnpm root` | inspect | **fires** |  |
| `npm_config_ignore_pnpmfile=true pnpm --version` | inspect | inert | mitigation: npm_config_ignore_pnpmfile=true in the environment; printed the recorded message |
| `pnpm install --ignore-pnpmfile` | sync | **fires** | run in an empty sub-directory, it installs the parent project and runs its postinstall |
| `pnpm install --ignore-pnpmfile --ignore-scripts` | sync | inert | mitigation: --ignore-pnpmfile together with --ignore-scripts |

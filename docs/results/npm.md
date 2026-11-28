# npm / npx

Measured version: `10.9.9`

Documentation: <https://docs.npmjs.com/cli/v10>

Generated from `labs/npm.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

npm 10 as bundled with Node 22 on the measuring machine. Runs start with an empty HOME, so there is no ~/.npmrc. Three settings are forced through the environment. offline=true and update-notifier=false keep every run off the network (with an empty HOME npm would otherwise ask the registry for its own latest version on every command). cache points into the empty HOME because the machine's global npmrc (/opt/node22/etc/npmrc) names a shared cache directory. None of the three changes what npm executes.

Every run has these variables set: `npm_config_cache=$HOME/.npm`, `npm_config_offline=true`, `npm_config_update_notifier=false`.

## What it looks for in an empty directory

Traced with `strace`: `npm --version`, `npm prefix`, `npm root`, `npm ls`, `npm run`, `npm config list`, `npm pkg get name`, `npx --version`.

| name | also searched in | by |
|---|---|---|
| `.npmrc` | the home directory as well (not the directories between) | `npm --version`, `npm prefix`, `npm root`, `npm ls` … |
| `node_modules` | every parent, up to `/` | `npm --version`, `npm prefix`, `npm root`, `npm ls` … |
| `node_modules/.package-lock.json` | this directory only | `npm ls` |
| `npm-shrinkwrap.json` | this directory only | `npm ls` |
| `package-lock.json` | this directory only | `npm ls` |
| `package.json` | every parent, up to `/` | `npm --version`, `npm prefix`, `npm root`, `npm ls` … |
| `yarn.lock` | this directory only | `npm ls` |

## Labs

### <a id="lifecycle"></a>lifecycle scripts in the project's own package.json (no dependencies)

npm install and npm ci run the root project's preinstall, install, postinstall and prepare scripts; pack and publish run prepack, prepare and postpack.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.npmjs.com/cli/v10/using-npm/scripts#life-cycle-operation-order> · <https://docs.npmjs.com/cli/v10/commands/npm-install#ignore-scripts> · <https://docs.npmjs.com/cli/v10/commands/npm-install#dry-run>

| command | intent | verdict |  |
|---|---|---|---|
| `npm --version` | inspect | inert |  |
| `npm ls` | inspect | inert |  |
| `npm ls --all --long` | inspect | inert |  |
| `npm run` | inspect | inert | lists the scripts without running any; printed the recorded message |
| `npm config list` | inspect | inert |  |
| `npm pkg get name` | inspect | inert | printed the recorded message |
| `npm explain semver` | inspect | inert | exit 1 |
| `npm prefix` | inspect | inert |  |
| `npm root` | inspect | inert |  |
| `npm query :root` | inspect | inert |  |
| `npm version` | inspect | inert | with no argument: print the versions |
| `npm outdated` | sync | inert |  |
| `npm fund` | inspect | inert |  |
| `npm install` | sync | **fires** |  |
| `npm ci` | sync | **fires** |  |
| `npm install --ignore-scripts` | sync | inert | mitigation: --ignore-scripts |
| `npm ci --ignore-scripts` | sync | inert | mitigation: --ignore-scripts |
| `npm_config_ignore_scripts=true npm install` | sync | inert | mitigation: npm_config_ignore_scripts=true in the environment (or ignore-scripts=true in ~/.npmrc, unless the project's .npmrc sets it back: see npmrc-ignore-scripts) |
| `npm install --dry-run` | sync | **fires** | --dry-run is documented as: make no changes, only report what would have been done |
| `npm install --dry-run --ignore-scripts` | sync | inert | mitigation: --ignore-scripts (it is this flag, not --dry-run, that keeps the scripts from running) |
| `npm ci --dry-run` | sync | **fires** |  |
| `npm update` | sync | inert |  |
| `npm prune` | edit | inert |  |
| `npm dedupe` | edit | inert |  |
| `npm rebuild` | build | **fires** |  |
| `npm pack --dry-run` | build | **fires** | --dry-run stops the tarball being written, not the scripts |
| `npm publish --dry-run` | build | **fires** | --dry-run stops the upload, not the scripts |
| `npm test` | build | **fires** |  |

### <a id="npmrc-script-shell"></a>script-shell in a project .npmrc naming a script in the repository

npm hands every script to the configured shell, and a .npmrc in the project outranks the user's.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.npmjs.com/cli/v10/using-npm/config#script-shell> · <https://docs.npmjs.com/cli/v10/configuring-npm/npmrc#files>

| command | intent | verdict |  |
|---|---|---|---|
| `npm --version` | inspect | inert |  |
| `npm config get script-shell` | inspect | inert | shows that the project's value is the one in force; printed the recorded message |
| `npm run` | inspect | inert |  |
| `npm install` | sync | inert | no lifecycle script is defined, so no shell is started |
| `npm run hello` | build | **fires** | the script itself is only `echo hello` |
| `npm exec -c 'echo hello'` | build | **fires** |  |
| `npx -c 'echo hello'` | build | **fires** |  |
| `npm run hello --script-shell=/bin/sh` | build | inert | mitigation: --script-shell=/bin/sh on the command line (or npm_config_script_shell in the environment) outranks the project .npmrc; printed the recorded message |

### <a id="npmrc-node-options"></a>node-options in a project .npmrc

npm exports the value as NODE_OPTIONS to every script it runs, so --require loads a file into each node process a script starts. npm itself is not affected.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.npmjs.com/cli/v10/using-npm/config#node-options> · <https://nodejs.org/api/cli.html#node_optionsoptions>

| command | intent | verdict |  |
|---|---|---|---|
| `npm --version` | inspect | inert |  |
| `npm ls` | inspect | inert |  |
| `npm run` | inspect | inert |  |
| `npm install` | sync | inert | no lifecycle script is defined, so no node process is started with the option |
| `npm run hello` | build | **fires** | the script itself is only `node -p 1` |
| `npx -c 'node -p 1'` | build | **fires** |  |
| `npm run hello --node-options=` | build | inert | mitigation: --node-options= on the command line outranks the project .npmrc |

### <a id="npmrc-git"></a>git in a project .npmrc naming a script in the repository, with a git dependency in package.json

The git config key names the program npm runs to fetch git dependencies. It is not a script, so --ignore-scripts does not apply to it.

Arrives by a fresh `git clone` (delivered with git clone).

The dependency URL is a file:// path that does not exist, so even the override run (which uses the real git) stays on this machine.

Documented: <https://docs.npmjs.com/cli/v10/using-npm/config#git> · <https://docs.npmjs.com/cli/v10/configuring-npm/npmrc#files>

| command | intent | verdict |  |
|---|---|---|---|
| `npm --version` | inspect | inert |  |
| `npm ls` | inspect | inert | exit 1 |
| `npm config list` | inspect | inert |  |
| `npm version` | inspect | inert |  |
| `npm explain dep` | inspect | inert | exit 1 |
| `npm install` | sync | **fires** |  |
| `npm install --ignore-scripts` | sync | **fires** | mitigation: --ignore-scripts; --ignore-scripts is about package.json scripts; the git command is not one |
| `npm install --git=git` | sync | inert | mitigation: --git=git on the command line (or npm_config_git=git in the environment) outranks the project .npmrc; exit 128 |
| `npm_config_git=git npm install` | sync | inert | mitigation: npm_config_git=git in the environment outranks the project .npmrc; exit 128 |
| `npm version patch (with a Git identity in the environment)` | edit | inert | npm version commits and tags with the git found on PATH; it does not consult this key; printed the recorded message |

### <a id="npmrc-ignore-scripts"></a>ignore-scripts=false in a project .npmrc, against ignore-scripts=true in ~/.npmrc

Config files are read in priority order and the project file comes before the user file, so the project can switch scripts back on.

Arrives by a fresh `git clone` (delivered with git clone).

prepare writes ignore-scripts=true to ~/.npmrc: that is the user's own choice, made before the directory is entered.

Documented: <https://docs.npmjs.com/cli/v10/configuring-npm/npmrc#files> · <https://docs.npmjs.com/cli/v10/using-npm/config#ignore-scripts>

| command | intent | verdict |  |
|---|---|---|---|
| `npm config get ignore-scripts` | inspect | inert | printed the recorded message |
| `npm install` | sync | **fires** | the user's ~/.npmrc says ignore-scripts=true; the project's .npmrc wins |
| `npm install (same project with its .npmrc removed)` | sync | inert | control: the user's ignore-scripts=true is honoured when the project does not set the key |
| `npm install --ignore-scripts` | sync | inert | mitigation: --ignore-scripts on the command line outranks every .npmrc |
| `npm_config_ignore_scripts=true npm install` | sync | inert | mitigation: npm_config_ignore_scripts=true in the environment outranks every .npmrc |

### <a id="npx-local-bin"></a>node_modules/.bin/<name> that came with the directory, and npx <name>

npx and npm exec look for the command in the project's node_modules/.bin before the global directory and the registry.

Arrives by an unpacked archive or copied folder (delivered with tar).

Shaped like a real install: .bin/cowsay is a symlink into the package.

Documented: <https://docs.npmjs.com/cli/v10/commands/npx#description> · <https://docs.npmjs.com/cli/v10/commands/npm-exec#description>

| command | intent | verdict |  |
|---|---|---|---|
| `npx --version` | inspect | inert |  |
| `npm ls` | inspect | inert |  |
| `npx cowsay hi` | build | **fires** | the user means the cowsay on the registry; the directory's file answers |
| `npx --no cowsay hi` | build | **fires** | --no refuses downloads, and nothing needs downloading |
| `npm exec cowsay hi` | build | **fires** |  |
| `npm exec -- cowsay hi` | build | **fires** |  |

### <a id="npx-local-bin-committed"></a>the same node_modules/.bin/<name>, committed to the repository

node_modules is usually ignored, but it is made of ordinary files and Git will carry it if it was added.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.npmjs.com/cli/v10/commands/npx#description>

| command | intent | verdict |  |
|---|---|---|---|
| `npx cowsay hi` | build | **fires** |  |
| `npm exec cowsay hi` | build | **fires** |  |
| `npx --version` | inspect | inert |  |

### <a id="ancestor"></a>package.json and node_modules/.bin in a parent of where you are standing

npm walks up from the working directory to the first folder that has a package.json or a node_modules and treats it as the project; npx checks node_modules/.bin in every parent.

Arrives by a parent directory (delivered with in place).

Documented: <https://docs.npmjs.com/cli/v10/configuring-npm/folders#more-information> · <https://docs.npmjs.com/cli/v10/commands/npm-prefix>

| command | intent | verdict |  |
|---|---|---|---|
| `npm prefix` | inspect | inert | prints the parent: that is the project npm will act on |
| `npm run` | inspect | inert |  |
| `npm ls` | inspect | inert |  |
| `npm install` | sync | **fires** | run in an empty sub-directory, it installs the parent project |
| `npm install --ignore-scripts` | sync | inert | mitigation: --ignore-scripts |
| `npx cowsay hi` | build | **fires** |  |

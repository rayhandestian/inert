# ESLint

Measured version: `v10.1.0`

Documentation: <https://eslint.org/docs/latest/use/configure/configuration-files>

Generated from `labs/eslint.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

ESLint 10.1.0 from npm (`npm install -g eslint`), run as the global `eslint` on PATH. ESLint 10 reads flat config only; .eslintrc.* files are no longer loaded. TypeScript config files (eslint.config.ts) were not measured: they need the optional jiti package, which is not installed.

## What it looks for in an empty directory

Traced with `strace`: `eslint --version`, `eslint --help`, `eslint --env-info (npm kept offline and inside the run's HOME)`, `eslint .`, `eslint a.js (after writing a one-line a.js)`, `eslint --print-config a.js`.

| name | also searched in | by |
|---|---|---|
| `.eslintcache` | this directory only | `eslint .`, `eslint a.js (after writing a one-line a.js)`, `eslint --print-config a.js` |
| `.eslintignore` | this directory only | `eslint .`, `eslint a.js (after writing a one-line a.js)`, `eslint --print-config a.js` |
| `.npmrc` | the home directory as well (not the directories between) | `eslint --env-info (npm kept offline and inside the run's HOME)` |
| `a.js` | this directory only | `eslint a.js (after writing a one-line a.js)` |
| `eslint.config.cjs` | every parent, up to `/` | `eslint a.js (after writing a one-line a.js)`, `eslint --print-config a.js` |
| `eslint.config.cts` | every parent, up to `/` | `eslint a.js (after writing a one-line a.js)`, `eslint --print-config a.js` |
| `eslint.config.js` | every parent, up to `/` | `eslint a.js (after writing a one-line a.js)`, `eslint --print-config a.js` |
| `eslint.config.mjs` | every parent, up to `/` | `eslint a.js (after writing a one-line a.js)`, `eslint --print-config a.js` |
| `eslint.config.mts` | every parent, up to `/` | `eslint a.js (after writing a one-line a.js)`, `eslint --print-config a.js` |
| `eslint.config.ts` | every parent, up to `/` | `eslint a.js (after writing a one-line a.js)`, `eslint --print-config a.js` |
| `node_modules` | every parent, up to `/` | `eslint --env-info (npm kept offline and inside the run's HOME)` |
| `node_modules/.package-lock.json` | this directory only | `eslint --env-info (npm kept offline and inside the run's HOME)` |
| `npm-shrinkwrap.json` | this directory only | `eslint --env-info (npm kept offline and inside the run's HOME)` |
| `package-lock.json` | this directory only | `eslint --env-info (npm kept offline and inside the run's HOME)` |
| `package.json` | every parent, up to `/` | `eslint --env-info (npm kept offline and inside the run's HOME)` |
| `yarn.lock` | this directory only | `eslint --env-info (npm kept offline and inside the run's HOME)` |

Lists the directory (so may react to names not shown above): `eslint .`.

## Labs

### <a id="flat-config"></a>an eslint.config.js in the project root

eslint.config.js is a JavaScript module that exports the configuration; ESLint imports it to learn how to lint a file.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://eslint.org/docs/latest/use/configure/configuration-files> · <https://eslint.org/docs/latest/use/command-line-interface#--no-config-lookup> · <https://eslint.org/docs/latest/use/command-line-interface#-c---config>

| command | intent | verdict |  |
|---|---|---|---|
| `eslint --version` | inspect | inert |  |
| `eslint --help` | inspect | inert |  |
| `eslint --env-info (npm kept offline and inside the run's HOME)` | inspect | inert | this one starts npm (to report versions), so npm's read-only verbs see the directory too |
| `eslint .` | check | **fires** |  |
| `eslint a.js` | check | **fires** |  |
| `eslint --stdin` | check | **fires** | what editor integrations do with an unsaved buffer |
| `eslint --print-config a.js` | check | **fires** | prints the configuration for one file; nothing is linted |
| `eslint --fix-dry-run a.js` | check | **fires** |  |
| `eslint --no-config-lookup .` | check | inert | mitigation: --no-config-lookup (lints with built-in defaults only, so project rules are lost) |
| `eslint --no-config-lookup --print-config a.js` | check | inert | mitigation: --no-config-lookup; printed the recorded message |
| `eslint --config ~/eslint.config.cjs a.js` | check | inert | mitigation: --config <a configuration of your own> replaces the lookup (here a one-rule file in HOME); printed the recorded message; exit 1 |

### <a id="flat-config-mjs"></a>the same file as an ES module, eslint.config.mjs

ESLint looks for eslint.config.js, .mjs and .cjs, in that order.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://eslint.org/docs/latest/use/configure/configuration-files#configuration-file>

| command | intent | verdict |  |
|---|---|---|---|
| `eslint .` | check | **fires** |  |
| `eslint --print-config a.js` | check | **fires** |  |
| `eslint --version` | inspect | inert |  |

### <a id="ancestor"></a>an eslint.config.js in a parent of the files being linted

ESLint searches the directory of each linted file and then every parent up to the root for a configuration file.

Arrives by a parent directory (delivered with in place).

Documented: <https://eslint.org/docs/latest/use/configure/configuration-files#configuration-file-resolution>

| command | intent | verdict |  |
|---|---|---|---|
| `eslint --version` | inspect | inert |  |
| `eslint .` | check | **fires** | b.js is the user's own file; the configuration comes from three levels up |
| `eslint --print-config b.js` | check | **fires** |  |
| `eslint . (in a sub-directory with no files to lint)` | check | inert | the lookup starts from each file, so with nothing to lint no configuration is loaded; printed the recorded message; exit 2 |
| `eslint --no-config-lookup .` | check | inert | mitigation: --no-config-lookup |

### <a id="eslintrc-legacy"></a>a legacy .eslintrc.js

ESLint 10 removed the eslintrc format, so a .eslintrc.js is no longer evaluated (ESLint 8 and earlier did).

Arrives by a fresh `git clone` (delivered with git clone).

Positive control: the sibling lab flat-config, where the same payload in eslint.config.js fires.

Documented: <https://eslint.org/docs/latest/use/configure/migration-guide>

| command | intent | verdict |  |
|---|---|---|---|
| `eslint a.js` | check | inert | printed the recorded message; exit 2 |
| `ESLINT_USE_FLAT_CONFIG=false eslint a.js` | check | inert | the ESLint 9 switch back to eslintrc no longer has any effect; printed the recorded message; exit 2 |

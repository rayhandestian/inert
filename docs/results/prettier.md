# Prettier

Measured version: `3.8.1`

Documentation: <https://prettier.io/docs/configuration>

Generated from `labs/prettier.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Prettier 3.8.1 from npm (`npm install -g prettier`), run as the global `prettier` on PATH.

## What it looks for in an empty directory

Traced with `strace`: `prettier --version`, `prettier --help`, `prettier --check .`, `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js`, `prettier --support-info`.

| name | also searched in | by |
|---|---|---|
| `!**/.git` | this directory only | `prettier --check a.js (after writing a one-line a.js)` |
| `!**/.hg` | this directory only | `prettier --check a.js (after writing a one-line a.js)` |
| `!**/.jj` | this directory only | `prettier --check a.js (after writing a one-line a.js)` |
| `!**/.sl` | this directory only | `prettier --check a.js (after writing a one-line a.js)` |
| `!**/.svn` | this directory only | `prettier --check a.js (after writing a one-line a.js)` |
| `!**/node_modules` | this directory only | `prettier --check a.js (after writing a one-line a.js)` |
| `.editorconfig` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)` |
| `.git` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)` |
| `.gitignore` | this directory only | `prettier --check .`, `prettier --check a.js (after writing a one-line a.js)`, `prettier --file-info a.js` |
| `.hg` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)` |
| `.prettierignore` | this directory only | `prettier --check .`, `prettier --check a.js (after writing a one-line a.js)`, `prettier --file-info a.js` |
| `.prettierrc` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.cjs` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.cts` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.js` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.json` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.json5` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.mjs` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.mts` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.toml` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.ts` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.yaml` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `.prettierrc.yml` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `a.js` | this directory only | `prettier --check a.js (after writing a one-line a.js)` |
| `package.json` | every parent, up to `/` | `prettier --check .`, `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `package.yaml` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `prettier.config.cjs` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `prettier.config.cts` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `prettier.config.js` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `prettier.config.mjs` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `prettier.config.mts` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |
| `prettier.config.ts` | every parent, up to `/` | `prettier --check a.js (after writing a one-line a.js)`, `prettier --find-config-path a.js`, `prettier --file-info a.js` |

Lists the directory (so may react to names not shown above): `prettier --check .`.

## Labs

### <a id="config-js"></a>a prettier.config.js in the project root

Prettier accepts its configuration as a JavaScript module and imports it to learn the options for a file.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://prettier.io/docs/configuration> · <https://prettier.io/docs/cli#--no-config>

| command | intent | verdict |  |
|---|---|---|---|
| `prettier --version` | inspect | inert |  |
| `prettier --help` | inspect | inert |  |
| `prettier --find-config-path a.js` | inspect | inert | finds the file and prints its path without loading it; printed the recorded message |
| `prettier --support-info` | inspect | inert |  |
| `prettier --check .` | check | **fires** |  |
| `prettier --check a.js` | check | **fires** |  |
| `prettier --list-different .` | check | **fires** |  |
| `prettier a.js` | check | **fires** | prints the formatted file to stdout; nothing is written |
| `prettier --stdin-filepath x.js` | check | **fires** | what editor integrations do with an unsaved buffer |
| `prettier --file-info a.js` | check | **fires** | used by editor integrations to ask whether a file is ignored and which parser applies |
| `prettier --write a.js` | edit | **fires** |  |
| `prettier --no-config --check .` | check | inert | mitigation: --no-config (formats with Prettier's defaults, so project options are lost); exit 1 |
| `prettier --no-config --stdin-filepath x.js` | check | inert | mitigation: --no-config; printed the recorded message |
| `prettier --no-config --file-info a.js` | check | inert | mitigation: --no-config; printed the recorded message |

### <a id="json-plugins"></a>a JSON .prettierrc that names a plugin file in the repository

plugins is an ordinary option, so a data-only configuration file can still make Prettier import JavaScript.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://prettier.io/docs/plugins#using-plugins> · <https://prettier.io/docs/configuration>

| command | intent | verdict |  |
|---|---|---|---|
| `prettier --version` | inspect | inert |  |
| `prettier --find-config-path a.js` | inspect | inert | printed the recorded message |
| `prettier --check .` | check | **fires** |  |
| `prettier --check a.js` | check | **fires** |  |
| `prettier --file-info a.js` | check | **fires** |  |
| `prettier --no-config --check .` | check | inert | mitigation: --no-config; exit 1 |

### <a id="package-json-plugins"></a>a "prettier" key in package.json that names a plugin file

package.json is one of the places Prettier reads its configuration from.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://prettier.io/docs/configuration> · <https://prettier.io/docs/plugins#using-plugins>

| command | intent | verdict |  |
|---|---|---|---|
| `prettier --version` | inspect | inert |  |
| `prettier --check a.js` | check | **fires** |  |
| `prettier --no-config --check a.js` | check | inert | mitigation: --no-config |

### <a id="ancestor"></a>a .prettierrc with a plugin in a parent of the files being formatted

Prettier searches from the file's directory up through every parent for a configuration file.

Arrives by a parent directory (delivered with in place).

Documented: <https://prettier.io/docs/configuration>

| command | intent | verdict |  |
|---|---|---|---|
| `prettier --version` | inspect | inert |  |
| `prettier --find-config-path b.js` | inspect | inert | prints the parent's file: a quick way to see which configuration would be loaded; printed the recorded message |
| `prettier --check .` | check | **fires** | b.js is the user's own file; the configuration comes from three levels up |
| `prettier --no-config --check .` | check | inert | mitigation: --no-config |

# Jest

Measured version: `30.5.2`

Documentation: <https://jestjs.io/docs/configuration>

Generated from `labs/jest.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Jest 30.5.2, installed for this measurement with `npm install -g jest`. TMPDIR points into the run's empty HOME because Jest keeps its cache under the system temp directory (/tmp/jest_<uid>), which would otherwise be shared between runs.

Every run has these variables set: `TMPDIR=$HOME`.

## What it looks for in an empty directory

Traced with `strace`: `jest --version`, `jest --help`, `jest --showConfig`, `jest --listTests`.

| name | also searched in | by |
|---|---|---|
| `jest.config.cjs` | every parent, up to `/` | `jest --showConfig`, `jest --listTests` |
| `jest.config.cts` | every parent, up to `/` | `jest --showConfig`, `jest --listTests` |
| `jest.config.js` | every parent, up to `/` | `jest --showConfig`, `jest --listTests` |
| `jest.config.json` | every parent, up to `/` | `jest --showConfig`, `jest --listTests` |
| `jest.config.mjs` | every parent, up to `/` | `jest --showConfig`, `jest --listTests` |
| `jest.config.mts` | every parent, up to `/` | `jest --showConfig`, `jest --listTests` |
| `jest.config.ts` | every parent, up to `/` | `jest --showConfig`, `jest --listTests` |
| `node_modules` | every parent, up to `/` | `jest --version`, `jest --help`, `jest --showConfig`, `jest --listTests` |
| `package.json` | every parent, up to `/` | `jest --version`, `jest --help`, `jest --showConfig`, `jest --listTests` |

## Labs

### <a id="config-js"></a>a jest.config.js in the project root

jest.config.js is a JavaScript module that exports the configuration; Jest loads it before it does anything that depends on the project.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://jestjs.io/docs/configuration> · <https://jestjs.io/docs/cli#--showconfig> · <https://jestjs.io/docs/cli#--listtests> · <https://jestjs.io/docs/cli#--configpath>

| command | intent | verdict |  |
|---|---|---|---|
| `jest --version` | inspect | inert |  |
| `jest --help` | inspect | inert |  |
| `jest --showConfig` | check | **fires** | prints the resolved configuration and exits; no test is run |
| `jest --listTests` | check | **fires** | test discovery: the canary log shows the config file ran and the test file did not |
| `jest --clearCache` | edit | **fires** |  |
| `jest` | build | **fires** |  |
| `jest --config '{}' --showConfig` | check | inert | mitigation: --config '{}' (an inline JSON configuration replaces the project's; its settings are lost); printed the recorded message |
| `jest --config '{}' --listTests` | check | inert | mitigation: --config '{}'; printed the recorded message |

### <a id="package-json-preset"></a>a "jest" key in package.json whose preset is a file in the repository

The configuration can be plain JSON, but several of its keys name modules for Jest to load. preset is read first: Jest requires the preset file to merge it into the configuration.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://jestjs.io/docs/configuration#preset-string>

| command | intent | verdict |  |
|---|---|---|---|
| `jest --version` | inspect | inert |  |
| `jest --showConfig` | check | **fires** |  |
| `jest --listTests` | check | **fires** |  |
| `jest --config '{}' --listTests` | check | inert | mitigation: --config '{}'; printed the recorded message |

### <a id="ancestor"></a>a jest.config.js in a parent of where you are standing

Jest walks up from the working directory until it finds a configuration file or a package.json.

Arrives by a parent directory (delivered with in place).

Documented: <https://jestjs.io/docs/configuration>

| command | intent | verdict |  |
|---|---|---|---|
| `jest --version` | inspect | inert |  |
| `jest --showConfig` | check | **fires** |  |
| `jest --listTests` | check | **fires** | mine.test.js is the user's own file; the configuration comes from three levels up |
| `jest --config '{}' --listTests` | check | inert | mitigation: --config '{}'; printed the recorded message |

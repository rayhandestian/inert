# TypeScript (tsc)

Measured version: `Version 7.0.2`

Documentation: <https://www.typescriptlang.org/tsconfig/>

Generated from `labs/typescript.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

`tsc` on PATH of the measuring machine is TypeScript 7.0.2, the native implementation (npm package typescript@7, a small launcher plus a platform binary). The JavaScript implementation, TypeScript 6.0.2, is also installed at /opt/node22/bin/tsc and is measured by the runs that name that path; they are skipped where it does not exist. `tsserver` on PATH is the JavaScript language server from typescript@6.0.3 (`npm install -g typescript`). tsserver is started with --disableAutomaticTypingAcquisition so that it cannot go looking for @types packages on the network. That flag and --allowLocalPluginLoads are tsserver start-up options that exist in its source; the TypeScript wiki pages on tsserver and on plugins do not list them.

## What it looks for in an empty directory

Traced with `strace`: `tsc --version`, `tsc --help`, `tsc`, `tsc --showConfig`, `tsc --noEmit -p .`, `tsc -b`.

| name | also searched in | by |
|---|---|---|
| `tsconfig.json` | every parent, up to `/` | `tsc`, `tsc --showConfig`, `tsc --noEmit -p .`, `tsc -b` |

## Labs

### <a id="tsconfig-plugins"></a>a tsconfig.json that names a language-service plugin and extends a package, both in node_modules

compilerOptions.plugins lists JavaScript modules for the editor's language service; tsc ignores it. extends is resolved through node_modules but only JSON is read.

Arrives by a fresh `git clone` (delivered with git clone).

node_modules is committed here so that the fixture arrives by clone. The positive control is the last run: the same fixture fires in tsserver once local plugin loading is allowed.

Documented: <https://www.typescriptlang.org/tsconfig/#plugins> · <https://www.typescriptlang.org/tsconfig/#extends> · <https://github.com/microsoft/TypeScript/wiki/Writing-a-Language-Service-Plugin>

| command | intent | verdict |  |
|---|---|---|---|
| `tsc --version` | inspect | inert |  |
| `tsc --showConfig` | check | inert | strict comes from the extended package, so the tsconfig and its extends were read; printed the recorded message |
| `tsc --noEmit` | check | inert |  |
| `tsc -p .` | check | inert |  |
| `tsc --listFilesOnly` | check | inert | printed the recorded message |
| `tsc -b --verbose` | build | inert |  |
| `tsc --showConfig (TypeScript 6.0.2, the JavaScript implementation)` | check | inert | printed the recorded message |
| `tsc --noEmit (TypeScript 6.0.2, the JavaScript implementation)` | check | inert |  |
| `tsc -b --verbose (TypeScript 6.0.2, the JavaScript implementation)` | build | inert |  |
| `tsserver (an editor opening a.ts)` | check | inert | by default tsserver resolves plugins next to its own typescript package, not in the project; its log says so; printed the recorded message |
| `tsserver --allowLocalPluginLoads (an editor opening a.ts)` | build | **fires** | control: the gate, opened. With this flag tsserver also resolves plugins from the project's node_modules |

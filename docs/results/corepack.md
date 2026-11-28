# Corepack

Measured version: `0.36.0`

Documentation: <https://github.com/nodejs/corepack#readme>

Generated from `labs/corepack.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Corepack 0.36.0 as bundled with Node 22. Runs have an empty HOME, so Corepack's cache is empty; COREPACK_ENABLE_NETWORK=0 makes it stop with an error at the point where it would download a package manager, which is after it has read the project files. No labs: once Corepack has chosen a version it hands over to yarn or pnpm, and what those read is measured in their own files.

Every run has these variables set: `COREPACK_ENABLE_DOWNLOAD_PROMPT=0`, `COREPACK_ENABLE_NETWORK=0`.

## What it looks for in an empty directory

Traced with `strace`: `corepack --version`, `corepack yarn --version`, `corepack pnpm --version`, `` yarn --version (through the shim that `corepack enable` installs) ``, `corepack yarn --version (after writing a package.json with packageManager: yarn@4.19.0)`, `corepack pnpm --version (in a project whose packageManager is yarn)`.

| name | also searched in | by |
|---|---|---|
| `.corepack.env` | every parent, up to `/` | `corepack yarn --version`, `corepack pnpm --version`, `` yarn --version (through the shim that `corepack enable` installs) ``, `corepack yarn --version (after writing a package.json with packageManager: yarn@4.19.0)` … |
| `package.json` | every parent, up to `/` | `corepack yarn --version`, `corepack pnpm --version`, `` yarn --version (through the shim that `corepack enable` installs) ``, `corepack yarn --version (after writing a package.json with packageManager: yarn@4.19.0)` … |

## Labs

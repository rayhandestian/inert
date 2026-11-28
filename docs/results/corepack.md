# Corepack

Measured version: `0.36.0`

Documentation: <https://github.com/nodejs/corepack#readme>

Generated from `labs/corepack.toml` by `python3 -m inert report`. Do not edit by hand.

## What it looks for in an empty directory

Traced with `strace`: `corepack --version`, `corepack yarn --version`, `corepack pnpm --version`, `` yarn --version (through the shim that `corepack enable` installs) ``, `corepack yarn --version (after writing a package.json with packageManager: yarn@4.19.0)`, `corepack pnpm --version (in a project whose packageManager is yarn)`.

| name | also searched in | by |
|---|---|---|
| `.corepack.env` | every parent, up to `/` | `corepack yarn --version`, `corepack pnpm --version`, `` yarn --version (through the shim that `corepack enable` installs) ``, `corepack yarn --version (after writing a package.json with packageManager: yarn@4.19.0)` … |
| `package.json` | every parent, up to `/` | `corepack yarn --version`, `corepack pnpm --version`, `` yarn --version (through the shim that `corepack enable` installs) ``, `corepack yarn --version (after writing a package.json with packageManager: yarn@4.19.0)` … |

## Labs

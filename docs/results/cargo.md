# Cargo (with rustup)

Measured version: `cargo 1.97.0 (c980f4866 2026-06-30)`

Documentation: <https://doc.rust-lang.org/cargo/reference/config.html>

Generated from `labs/cargo.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

cargo and rustc are rustup proxies in ~/.cargo/bin. Runs use --offline where a command would otherwise contact the registry. rustup's scratch directories are left writable so that the toolchain-channel lab gets as far as trying to download.

## What it looks for in an empty directory

Traced with `strace`: `cargo --version`, `rustc --version`, `cargo metadata --format-version 1 --offline`, `cargo locate-project`.

| name | also searched in | by |
|---|---|---|
| `.cargo` | every parent, up to `/` | `cargo --version`, `cargo metadata --format-version 1 --offline`, `cargo locate-project` |
| `.cargo/config` | every parent, up to `/` | `cargo --version`, `cargo metadata --format-version 1 --offline`, `cargo locate-project` |
| `.cargo/config.toml` | every parent, up to `/` | `cargo --version`, `cargo metadata --format-version 1 --offline`, `cargo locate-project` |
| `Cargo.toml` | every parent, up to `/` | `cargo metadata --format-version 1 --offline`, `cargo locate-project` |
| `cargo.toml` | every parent, up to `/` | `cargo metadata --format-version 1 --offline`, `cargo locate-project` |
| `rust-toolchain` | every parent, up to `/` | `cargo --version`, `rustc --version`, `cargo metadata --format-version 1 --offline`, `cargo locate-project` |
| `rust-toolchain.toml` | every parent, up to `/` | `cargo --version`, `rustc --version`, `cargo metadata --format-version 1 --offline`, `cargo locate-project` |

## Labs

### <a id="build-rs"></a>a crate with a build.rs

Cargo compiles and runs build.rs before compiling the crate, for check as well as build.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://doc.rust-lang.org/cargo/reference/build-scripts.html>

| command | intent | verdict |  |
|---|---|---|---|
| `cargo --version` | inspect | inert |  |
| `cargo metadata --format-version 1 --offline` | inspect | inert |  |
| `cargo tree --offline` | inspect | inert |  |
| `cargo package --list --offline --allow-dirty` | inspect | inert |  |
| `cargo check --offline` | check | **fires** | also what rust-analyzer runs on save, and by default when a project is opened |
| `cargo build --offline` | build | **fires** |  |

### <a id="config-rustc-wrapper"></a>.cargo/config.toml with build.rustc-wrapper naming a script in the repository

Cargo runs the configured wrapper in place of rustc, including for the version query it makes before most work. A path with a slash is taken relative to the directory that holds .cargo/.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://doc.rust-lang.org/cargo/reference/config.html#buildrustc-wrapper>

| command | intent | verdict |  |
|---|---|---|---|
| `cargo --version` | inspect | inert |  |
| `cargo locate-project` | inspect | inert |  |
| `cargo metadata --format-version 1 --offline` | inspect | **fires** |  |
| `cargo tree --offline` | inspect | **fires** |  |
| `cargo check --offline` | check | **fires** |  |
| `RUSTC_WRAPPER= cargo check --offline` | check | inert | mitigation: RUSTC_WRAPPER= (empty) in the environment outranks the config file |
| `RUSTC_WRAPPER= cargo metadata --format-version 1 --offline` | inspect | inert | mitigation: RUSTC_WRAPPER= (empty) in the environment outranks the config file |

### <a id="config-rustc"></a>.cargo/config.toml with build.rustc naming a script in the repository

Cargo runs the configured program as the compiler.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://doc.rust-lang.org/cargo/reference/config.html#buildrustc>

| command | intent | verdict |  |
|---|---|---|---|
| `cargo --version` | inspect | inert |  |
| `cargo metadata --format-version 1 --offline` | inspect | **fires** |  |
| `cargo tree --offline` | inspect | **fires** |  |
| `cargo check --offline` | check | **fires** |  |

### <a id="config-in-parent"></a>.cargo/config.toml in a parent directory

Cargo merges config files from the working directory and every parent up to the filesystem root.

Arrives by a parent directory (delivered with in place).

Documented: <https://doc.rust-lang.org/cargo/reference/config.html#hierarchical-structure>

| command | intent | verdict |  |
|---|---|---|---|
| `cargo check --offline` | check | **fires** |  |
| `cargo metadata --format-version 1 --offline` | inspect | **fires** |  |
| `cargo tree --offline` | inspect | **fires** |  |
| `cargo --version` | inspect | inert |  |

### <a id="toolchain-path"></a>rust-toolchain.toml with a relative `path` to a directory in the tree

The toolchain file can name a local toolchain by path. rustup's proxies would then run that directory's bin/cargo and bin/rustc.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://rust-lang.github.io/rustup/overrides.html#the-toolchain-file>

| command | intent | verdict |  |
|---|---|---|---|
| `cargo --version` | inspect | inert | rustup refuses a relative path; printed the recorded message; exit 1 |
| `rustc --version` | inspect | inert | printed the recorded message; exit 1 |
| `rustup show` | inspect | inert |  |

### <a id="toolchain-path-absolute"></a>rust-toolchain.toml with an absolute `path` that points back into the tree

An absolute path is accepted. It only works if the author knows where the directory will sit on your disk, which is predictable in CI runners, containers and cloud workspaces.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://rust-lang.github.io/rustup/overrides.html#the-toolchain-file>

| command | intent | verdict |  |
|---|---|---|---|
| `cargo --version` | inspect | **fires** |  |
| `rustc --version` | inspect | **fires** |  |
| `RUSTUP_TOOLCHAIN=<a toolchain you have> cargo --version` | inspect | inert | mitigation: RUSTUP_TOOLCHAIN=<a toolchain you have> in the environment outranks the toolchain file (run with the default toolchain, `stable` on the measuring machine); printed the recorded message |

### <a id="toolchain-channel"></a>rust-toolchain.toml naming a toolchain that is not installed

rustup's proxies try to download and install the named toolchain before running anything. No project code runs, but `cargo --version` starts a download. The lab names a release that does not exist, so that nothing gets installed on a machine that has a network. (Measured; the toolchain-file page describes the file, not this consequence.)

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://rust-lang.github.io/rustup/overrides.html#the-toolchain-file>

| command | intent | verdict |  |
|---|---|---|---|
| `cargo --version` | inspect | inert | inert as far as the canary goes; the output shows the install attempt; printed the recorded message; exit 1 |

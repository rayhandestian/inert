# Go

Measured version: `go version go1.24.7 linux/amd64`

Documentation: <https://go.dev/ref/mod>

Generated from `labs/go.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

GOCACHE points at the machine's existing build cache so that runs do not recompile the standard library each time; it is the one path outside scratch space that these runs may write to. That does not affect verdicts.

Every run has these variables set: `GOCACHE=~/.cache/go-build`, `GOFLAGS=-mod=mod`.

## What it looks for in an empty directory

Traced with `strace`: `go version`, `go env GOMOD`, `go list ./...`.

| name | also searched in | by |
|---|---|---|
| `go.mod` | every parent, up to `/` | `go version`, `go env GOMOD`, `go list ./...` |
| `go.work` | every parent, up to `/` | `go version`, `go env GOMOD`, `go list ./...` |

## Labs

### <a id="package-code"></a>a Go module whose code has an init function, a TestMain and a go:generate line

Go only runs project code when you run it: go run, go test, go generate. Building, vetting and listing compile or parse.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://pkg.go.dev/cmd/go#hdr-Generate_Go_files_by_processing_source> · <https://pkg.go.dev/cmd/go#hdr-Compile_packages_and_dependencies>

| command | intent | verdict |  |
|---|---|---|---|
| `go version` | inspect | inert |  |
| `go env` | inspect | inert |  |
| `go list ./...` | inspect | inert |  |
| `go list -json -deps ./...` | inspect | inert | what gopls and other editors run |
| `go vet ./...` | check | inert |  |
| `go build ./...` | build | inert | compiles, does not run |
| `go test -run '^$' -count=1 -c -o '$HOME/demo.test' ./...` | build | inert | compiles the tests, does not run them |
| `go test ./...` | build | **fires** |  |
| `go run .` | build | **fires** |  |
| `go generate ./...` | build | **fires** |  |

### <a id="toolchain-line"></a>a go.mod that asks for a newer Go than is installed

With the default GOTOOLCHAIN=auto, the go command downloads the toolchain named in go.mod and re-executes itself with it. The download is checked against Go's checksum database. No project code runs.

Arrives by a fresh `git clone` (delivered with git clone).

Every run in this lab has `GOFLAGS=` set; the commands below show it.

Documented: <https://go.dev/doc/toolchain>

| command | intent | verdict |  |
|---|---|---|---|
| `GOFLAGS= go version` | inspect | inert | inert as far as the canary goes; the output shows the download attempt; printed the recorded message; exit 1 |
| `GOFLAGS= GOTOOLCHAIN=local go version` | inspect | inert | with GOTOOLCHAIN=local there is no download attempt (the canary is not involved either way) |

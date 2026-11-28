# Rake

Measured version: `rake, version 13.1.0`

Documentation: <https://ruby.github.io/rake/>

Generated from `labs/rake.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

rake 13.1.0, the copy bundled with Ruby 3.3.6 (/usr/local/bin/rake). Nothing was installed for this file.

## What it looks for in an empty directory

Traced with `strace`: `rake --version`, `rake --help`, `rake -T`, `rake -N -T`, `rake -n`.

| name | also searched in | by |
|---|---|---|
| `Rakefile` | every parent, up to `/` | `rake -T`, `rake -N -T`, `rake -n` |
| `Rakefile.rb` | every parent, up to `/` | `rake -T`, `rake -N -T`, `rake -n` |
| `enumerator.so` | this directory only | `rake --version`, `rake --help`, `rake -T`, `rake -N -T` … |
| `fiber.so` | this directory only | `rake --version`, `rake --help`, `rake -T`, `rake -N -T` … |
| `rakefile` | every parent, up to `/` | `rake -T`, `rake -N -T`, `rake -n` |
| `rakefile.rb` | every parent, up to `/` | `rake -T`, `rake -N -T`, `rake -n` |
| `thread.rb` | this directory only | `rake --version`, `rake --help`, `rake -T`, `rake -N -T` … |

## Labs

### <a id="rakefile"></a>a Rakefile in the working directory

A Rakefile contains executable Ruby code. Rake loads it before it can list, describe or dry-run anything; only the task bodies wait.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://ruby.github.io/rake/doc/rakefile_rdoc.html#rakefile-format> · <https://ruby.github.io/rake/doc/command_line_usage_rdoc.html>

| command | intent | verdict |  |
|---|---|---|---|
| `rake --version` | inspect | inert |  |
| `rake --help` | inspect | inert |  |
| `rake -T` | inspect | **fires** |  |
| `rake -AT` | inspect | **fires** |  |
| `rake -P` | inspect | **fires** |  |
| `rake -D` | inspect | **fires** |  |
| `rake -W` | inspect | **fires** |  |
| `rake -n` | inspect | **fires** | the dry run skips the task bodies, not the Rakefile |
| `rake -p '1 + 1'` | inspect | inert | -e and -p run your code and exit before the Rakefile is looked for |
| `rake` | build | **fires** |  |

### <a id="rakelib"></a>an empty-looking Rakefile with the code in rakelib/*.rake

After the Rakefile, Rake imports every .rake file in the rakelib directory.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://ruby.github.io/rake/doc/rakefile_rdoc.html#multiple-rake-files> · <https://ruby.github.io/rake/doc/command_line_usage_rdoc.html>

| command | intent | verdict |  |
|---|---|---|---|
| `rake -T` | inspect | **fires** |  |
| `rake -R /nonexistent -T` | inspect | inert | mitigation: -R with a directory that does not exist: rakelib/ is not imported. The Rakefile itself still runs. |

### <a id="rakefile-parent"></a>a Rakefile in a parent of the working directory

If there is no Rakefile in the current directory, Rake searches the parent directories, changes into the one where it finds a match, and loads it.

Arrives by a parent directory (delivered with in place).

Documented: <https://ruby.github.io/rake/doc/command_line_usage_rdoc.html>

| command | intent | verdict |  |
|---|---|---|---|
| `rake --version` | inspect | inert |  |
| `rake -T` | inspect | **fires** |  |
| `rake -n` | inspect | **fires** |  |
| `rake -N -T` | inspect | inert | mitigation: rake -N (--no-search): do not search parent directories for the Rakefile; printed the recorded message; exit 1 |

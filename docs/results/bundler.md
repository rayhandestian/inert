# Bundler

Measured version: `4.0.18`

Documentation: <https://guides.rubygems.org/gemfile/>

Generated from `labs/bundler.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Bundler 4.0.18 as found on the machine (/usr/local/bin/bundle, Ruby 3.3.6). Nothing was installed for this file. BUNDLE_PATH=<the run's HOME>/bundle is set for every run so that `bundle install` cannot write into the system gem directory. Every Gemfile here has no gems and no source, so no run needs the network and nothing is installed anyway. The runs are made as root; `bundle install` prints its don't-run-as-root warning and carries on.

Every run has these variables set: `BUNDLE_PATH=$HOME/bundle`.

## What it looks for in an empty directory

Traced with `strace`: `bundle --version`, `bundle config list`, `bundle list`, `bundle check`, `bundle exec true`.

| name | also searched in | by |
|---|---|---|
| `.bundle` | every parent, up to `/` | `bundle --version`, `bundle config list`, `bundle list`, `bundle check` … |
| `Gemfile` | every parent, up to `/` | `bundle --version`, `bundle config list`, `bundle list`, `bundle check` … |
| `Isolate` | every parent, up to `/` | `bundle --version`, `bundle config list`, `bundle list`, `bundle check` … |
| `enumerator.so` | this directory only | `bundle --version`, `bundle config list`, `bundle list`, `bundle check` … |
| `fiber.so` | this directory only | `bundle --version`, `bundle config list`, `bundle list`, `bundle check` … |
| `gem.deps.rb` | every parent, up to `/` | `bundle --version`, `bundle config list`, `bundle list`, `bundle check` … |
| `gems.rb` | every parent, up to `/` | `bundle --version`, `bundle config list`, `bundle list`, `bundle check` … |
| `thread.rb` | this directory only | `bundle --version`, `bundle config list`, `bundle list`, `bundle check` … |

## Labs

### <a id="gemfile"></a>a Gemfile in the working directory

A Gemfile is evaluated as Ruby code. Bundler evaluates it whenever a command needs the list of dependencies, which is nearly all of them.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://guides.rubygems.org/gemfile/>

| command | intent | verdict |  |
|---|---|---|---|
| `bundle --version` | inspect | inert |  |
| `bundle help list` | inspect | inert |  |
| `bundle config list` | inspect | inert |  |
| `bundle env` | inspect | **fires** | prints the Gemfile for a bug report, and evaluates it on the way |
| `bundle list` | inspect | **fires** |  |
| `BUNDLE_GEMFILE=~/Gemfile bundle list` | inspect | inert | mitigation: BUNDLE_GEMFILE pointing at a Gemfile of your own: the one in the directory is not read |
| `bundle show` | inspect | **fires** |  |
| `bundle info bundler` | inspect | **fires** |  |
| `bundle platform` | inspect | **fires** |  |
| `bundle licenses` | inspect | **fires** |  |
| `bundle outdated` | sync | **fires** |  |
| `bundle check` | check | **fires** |  |
| `bundle doctor` | check | **fires** |  |
| `bundle install` | sync | **fires** |  |
| `bundle lock` | edit | **fires** |  |
| `bundle exec true` | build | inert | bundle exec does not read the Gemfile itself; it sets RUBYOPT=-rbundler/setup and a child that is not Ruby never loads it |
| `bundle exec ruby -e 'puts 1'` | build | **fires** |  |

### <a id="gems-rb"></a>gems.rb, the other name Bundler accepts for a Gemfile

Bundler looks for gems.rb as well as Gemfile and evaluates it the same way.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://guides.rubygems.org/command-reference/bundle-config/> · <https://guides.rubygems.org/gemfile/>

| command | intent | verdict |  |
|---|---|---|---|
| `bundle list` | inspect | **fires** |  |

### <a id="gemfile-parent"></a>a Gemfile in a parent of the working directory

By default, Bundler searches up from the current working directory until it finds a Gemfile.

Arrives by a parent directory (delivered with in place).

Documented: <https://guides.rubygems.org/command-reference/bundle-config/>

| command | intent | verdict |  |
|---|---|---|---|
| `bundle --version` | inspect | inert |  |
| `bundle list` | inspect | **fires** |  |
| `bundle check` | check | **fires** |  |
| `BUNDLE_GEMFILE=~/Gemfile bundle list` | inspect | inert | mitigation: BUNDLE_GEMFILE pointing at a Gemfile of your own: the search is skipped |

### <a id="bundle-config-gemfile"></a>no Gemfile, but a .bundle/config whose BUNDLE_GEMFILE names another file

The gemfile setting names the file Bundler uses as the Gemfile, and the project's own .bundle/config is the first place settings are read from.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://guides.rubygems.org/command-reference/bundle-config/>

| command | intent | verdict |  |
|---|---|---|---|
| `bundle --version` | inspect | inert |  |
| `bundle config list` | inspect | inert |  |
| `bundle list` | inspect | **fires** |  |
| `bundle check` | check | **fires** |  |
| `BUNDLE_GEMFILE=~/Gemfile bundle list` | inspect | inert | mitigation: BUNDLE_GEMFILE pointing at a Gemfile of your own: the project root moves there and this directory's .bundle/config is not read |
| `BUNDLE_APP_CONFIG=~/.bundle-app bundle list` | inspect | inert | mitigation: BUNDLE_APP_CONFIG pointing somewhere of your own: the directory's .bundle/config is not read; printed the recorded message; exit 10 |

# Ruby and IRB

Measured version: `ruby 3.3.6 (2024-11-05 revision 75015d4c1f) [x86_64-linux]`

Documentation: <https://docs.ruby-lang.org/en/3.3/>

Generated from `labs/ruby.toml` by `python3 -m inert report`. Do not edit by hand.

## What it looks for in an empty directory

Traced with `strace`: `ruby --version`, `ruby -e 'require '"'"'json'"'"''`, `irb --version`, `irb`, `gem list`, `gem env`, `/opt/rbenv/shims/ruby --version`.

| name | also searched in | by |
|---|---|---|
| `$irbrc` | this directory only | `irb` |
| `(irb)` | this directory only | `irb` |
| `.irbrc` | parents up to the home directory | `irb` |
| `.ruby-version` | every parent, up to `/` | `/opt/rbenv/shims/ruby --version` |
| `_irbrc` | this directory only | `irb` |
| `enumerator.so` | this directory only | `ruby --version`, `ruby -e 'require '"'"'json'"'"''`, `irb --version`, `irb` … |
| `fiber.so` | this directory only | `ruby --version`, `ruby -e 'require '"'"'json'"'"''`, `irb --version`, `irb` … |
| `irbrc` | this directory only | `irb` |
| `thread.rb` | this directory only | `ruby --version`, `ruby -e 'require '"'"'json'"'"''`, `irb --version`, `irb` … |

## Labs

### <a id="require-shadow"></a>a json.rb beside the script, hoping `require 'json'` picks it up

The current directory is not on Ruby's load path, so require does not see files in it unless -I or RUBYLIB puts it there.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.ruby-lang.org/en/3.3/Kernel.html#method-i-require> · <https://docs.ruby-lang.org/en/3.3/ruby/options_md.html>

| command | intent | verdict |  |
|---|---|---|---|
| `ruby --version` | inspect | inert |  |
| `ruby -e 'require '"'"'json'"'"'; puts JSON.generate([1])'` | inspect | inert | your own one-liner, typed in a directory you do not trust |
| `ruby script.rb` | build | inert | the script runs, but its require finds the real json, not the planted one; tool printed its refusal |
| `ruby -c script.rb` | check | inert |  |
| `ruby -I. -e 'require '"'"'json'"'"''` | build | **fires** | control: -I. asks for the directory to be on the load path |
| `RUBYLIB=. ruby -e "require 'json'"` | inspect | **fires** | control: only if your environment already has RUBYLIB=. |

### <a id="irbrc"></a>an .irbrc in the working directory

IRB looks for a configuration file in $IRBRC, the home directory and the current directory, and loads what it finds as Ruby before the first prompt.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://ruby.github.io/irb/Configurations_md.html#configuration-file-path-resolution> · <https://docs.ruby-lang.org/en/3.3/IRB.html#module-IRB-label-Configuration+File>

| command | intent | verdict |  |
|---|---|---|---|
| `irb` | inspect | **fires** | on a terminal; opening a Ruby prompt |
| `irb` | inspect | **fires** | no terminal, expression on stdin |
| `irb --version` | inspect | inert |  |
| `irb --help` | inspect | inert |  |
| `ruby -e 'puts 1'` | inspect | inert | plain ruby does not read .irbrc |
| `irb -f` | inspect | inert | mitigation: irb -f: no configuration file is looked for; on a terminal |

### <a id="irbrc-other-names"></a>irbrc, _irbrc and $irbrc, the other names IRB accepts in the working directory

In the current directory IRB 1.13 loads every one of .irbrc, irbrc, _irbrc and $irbrc that exists.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.ruby-lang.org/en/3.3/IRB.html#module-IRB-label-Configuration+File>

| command | intent | verdict |  |
|---|---|---|---|
| `irb` | inspect | **fires** | on a terminal |

### <a id="irbrc-with-home-rc"></a>an .irbrc in the working directory when you already have ~/.irbrc

IRB 1.13 loads the rc file from the home directory and then the ones in the current directory as well; having your own ~/.irbrc does not hide a planted one. (Older IRB stopped at the first file found.)

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://ruby.github.io/irb/Configurations_md.html#configuration-file-path-resolution> · <https://docs.ruby-lang.org/en/3.3/IRB.html#module-IRB-label-Configuration+File>

| command | intent | verdict |  |
|---|---|---|---|
| `irb` | inspect | **fires** | on a terminal; tool printed its refusal |

### <a id="irbrc-parent"></a>an .irbrc in a parent of the working directory

IRB only looks in the current directory itself; it does not walk up.

Arrives by a parent directory (delivered with in place).

Documented: <https://docs.ruby-lang.org/en/3.3/IRB.html#module-IRB-label-Configuration+File>

| command | intent | verdict |  |
|---|---|---|---|
| `irb` | inspect | inert | on a terminal; tool printed its refusal |
| `cd {{ROOT}} && irb` | inspect | **fires** | on a terminal; control: the same file fires when irb is started beside it |

### <a id="rubygems-plugin"></a>a rubygems_plugin.rb in the working directory

The gem command loads every rubygems_plugin.rb it finds in installed gems and on the load path. The current directory is not on the load path.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://guides.rubygems.org/plugins/>

| command | intent | verdict |  |
|---|---|---|---|
| `gem list` | inspect | inert |  |
| `gem env` | inspect | inert |  |
| `RUBYLIB=. gem list` | inspect | **fires** | control: only if your environment already has RUBYLIB=. |

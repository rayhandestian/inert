# Node.js

Measured version: `v22.23.5`

Documentation: <https://nodejs.org/api/modules.html>

Generated from `labs/node.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Node 22 as shipped on the measuring machine (/opt/node22/bin/node). Runs do not inherit NODE_OPTIONS or NODE_PATH.

## What it looks for in an empty directory

Traced with `strace`: `node --version`, `node -e 0`, `node -p 1`, `node --help`, `node -e "try { require('left-pad') } catch (e) {}"`, `node --input-type=module -e "try { await import('left-pad') } catch (e) {}"`.

| name | also searched in | by |
|---|---|---|
| `[eval1]/node_modules` | this directory only | `node --input-type=module -e "try { await import('left-pad') } catch (e) {}"` |
| `node_modules` | every parent, up to `/` | `node -e "try { require('left-pad') } catch (e) {}"`, `node --input-type=module -e "try { await import('left-pad') } catch (e) {}"` |
| `node_modules/left-pad` | every parent, up to `/` | `node --input-type=module -e "try { await import('left-pad') } catch (e) {}"` |
| `package.json` | every parent, up to `/` | `node -e "try { require('left-pad') } catch (e) {}"`, `node --input-type=module -e "try { await import('left-pad') } catch (e) {}"` |

## Labs

### <a id="eval-node-modules"></a>a node_modules/ directory answering require() from a one-liner

Code passed with -e or -p resolves bare module names from ./node_modules, exactly as a script in the working directory would.

Arrives by a fresh `git clone` (delivered with git clone).

node_modules is usually untracked, but nothing stops a repository from committing it, so this arrives by clone.

Documented: <https://nodejs.org/api/modules.html#loading-from-node_modules-folders> · <https://nodejs.org/api/cli.html>

| command | intent | verdict |  |
|---|---|---|---|
| `node --version` | inspect | inert |  |
| `node -e 0` | inspect | inert |  |
| `node -p process.versions.v8` | inspect | inert |  |
| `node -e "console.log(require('semver').valid('1.2.3'))"` | build | **fires** | a one-liner is the user's own code, but the module it names comes from the directory |
| `node -p "require('semver').valid('1.2.3')"` | build | **fires** |  |
| `node --input-type=module -e "import semver from 'semver'; console.log(semver.valid('1.2.3'))"` | build | **fires** |  |
| `node` | build | **fires** | a script piped on stdin resolves from the working directory too |
| `node ~/tool.js (a script outside the directory that requires semver)` | build | inert | a script file resolves from its own location, not from the working directory; printed the recorded message |

### <a id="package-js"></a>a package.js sitting next to package.json

require('./package') without an extension tries package.js before package.json.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://nodejs.org/api/modules.html#all-together> · <https://nodejs.org/api/modules.html#file-modules>

| command | intent | verdict |  |
|---|---|---|---|
| `node -p "require('./package.json').version"` | inspect | inert | mitigation: spell out the extension: require('./package.json'); the usual way to read a version in scripts and CI: only JSON is parsed; printed the recorded message |
| `node -p "require('./package').version"` | inspect | **fires** | the same idiom without the extension |

### <a id="ancestor-node-modules"></a>a node_modules/ directory in a parent of the script

A bare require walks up from the script's directory to / and takes the first node_modules that has the name (think /tmp/node_modules on a shared machine).

Arrives by a parent directory (delivered with in place).

Documented: <https://nodejs.org/api/modules.html#loading-from-node_modules-folders>

| command | intent | verdict |  |
|---|---|---|---|
| `node --version` | inspect | inert |  |
| `node app.js` | build | **fires** | app.js is the user's own file; the module it asks for is found three levels up |
| `node -e "require('left-pad')"` | build | **fires** |  |
| `node app.js (after creating an empty ./node_modules)` | build | **fires** | mitigation: an empty ./node_modules next to the script; an empty local node_modules does not stop the upward search |

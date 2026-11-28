# Composer

Measured version: `Composer version 2.8.12 2025-09-19 13:41:59`

Documentation: <https://getcomposer.org/doc/>

Generated from `labs/composer.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Composer 2.8.12 with PHP 8.3.6, as found on the machine (/usr/local/bin/composer). Nothing was installed for this file. Runs are made as root; runs labelled COMPOSER_ALLOW_SUPERUSER=1 set that variable to get the behaviour of an ordinary account (see the comment at the top of the file). No run needs the network: the projects have no dependencies, or one that comes from a path repository inside the tree with packagist.org switched off. `composer diagnose`, `audit`, `fund` and `search` are left out because they contact the network.

## What it looks for in an empty directory

Traced with `strace`: `composer --version`, `COMPOSER_ALLOW_SUPERUSER=1 composer list`, `composer show`, `composer validate`, `composer status`, `composer sh<TAB> (bash completion)`.

| name | also searched in | by |
|---|---|---|
| `composer.json` | 5 levels up | `composer --version`, `COMPOSER_ALLOW_SUPERUSER=1 composer list`, `composer show`, `composer validate` … |

## Labs

### <a id="scripts"></a>composer.json scripts for install, update, autoload-dump and status

Scripts in the root composer.json are shell commands or PHP callbacks that Composer runs when the named event happens. Most events belong to install and update; pre-status-cmd and post-status-cmd belong to `composer status`.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://getcomposer.org/doc/articles/scripts.md#command-events> · <https://getcomposer.org/doc/03-cli.md#global-options>

| command | intent | verdict |  |
|---|---|---|---|
| `composer --version` | inspect | inert |  |
| `composer validate` | check | inert |  |
| `composer show` | inspect | inert |  |
| `composer run-script --list` | inspect | inert |  |
| `composer status` | inspect | **fires** | `status` has script events of its own |
| `composer install` | sync | **fires** |  |
| `composer update` | sync | **fires** |  |
| `composer dump-autoload` | edit | **fires** |  |
| `composer test` | build | inert | root default: Composer refuses commands it would have to look up among plugins and custom scripts; printed the recorded message; exit 1 |
| `COMPOSER_ALLOW_SUPERUSER=1 composer test` | build | **fires** |  |
| `composer status --no-scripts` | inspect | inert | mitigation: --no-scripts (a global option): skips execution of scripts defined in composer.json |
| `composer install --no-scripts` | sync | inert | mitigation: --no-scripts |
| `COMPOSER_SKIP_SCRIPTS=<the six events> composer install` | sync | inert | mitigation: COMPOSER_SKIP_SCRIPTS with a list of event names. Only the events you list are skipped. |

### <a id="scripts-every-command"></a>composer.json scripts named init, command and pre-command-run

The script events include three that are not tied to a command: init (a Composer instance is done being initialized), command (before any command is executed) and pre-command-run. A script can be attached to them like to any other event, so it runs on read-only commands and on shell completion.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://getcomposer.org/doc/articles/scripts.md#plugin-events> · <https://getcomposer.org/doc/articles/scripts.md#defining-scripts> · <https://getcomposer.org/doc/03-cli.md#global-options>

| command | intent | verdict |  |
|---|---|---|---|
| `composer --version` | inspect | inert |  |
| `composer show` | inspect | **fires** |  |
| `composer validate` | check | **fires** |  |
| `composer licenses` | inspect | **fires** |  |
| `composer status` | inspect | **fires** |  |
| `composer outdated` | sync | **fires** |  |
| `composer check-platform-reqs` | check | **fires** |  |
| `composer config --list` | inspect | **fires** |  |
| `composer run-script --list` | inspect | **fires** |  |
| `composer sh<TAB> (bash completion)` | inspect | inert | pressing TAB after `composer sh`, with the completion script from `composer completion bash` installed. Root default: command names are completed without loading the project |
| `COMPOSER_ALLOW_SUPERUSER=1 composer sh<TAB> (bash completion)` | inspect | **fires** |  |
| `composer show a<TAB> (bash completion)` | inspect | **fires** | completing a package name needs the project, root or not |
| `composer list` | inspect | inert | root default: refused before the project is loaded; printed the recorded message; exit 1 |
| `COMPOSER_ALLOW_SUPERUSER=1 composer list` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer help show` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer` | inspect | **fires** |  |
| `composer show --no-scripts` | inspect | inert | mitigation: --no-scripts (a global option): skips execution of scripts defined in composer.json |
| `composer show --no-scripts --no-plugins` | inspect | inert | mitigation: --no-scripts --no-plugins together |
| `composer validate --no-scripts` | check | inert | mitigation: --no-scripts |
| `COMPOSER_SKIP_SCRIPTS=init,command,pre-command-run composer show` | inspect | inert | mitigation: COMPOSER_SKIP_SCRIPTS=init,command,pre-command-run in the environment; unlike a flag it also covers shell completion |
| `COMPOSER_ALLOW_SUPERUSER=1 COMPOSER_SKIP_SCRIPTS=init,command,pre-command-run composer sh<TAB>` | inspect | inert | mitigation: COMPOSER_SKIP_SCRIPTS=init,command,pre-command-run in the environment |
| `composer show --no-plugins` | inspect | **fires** | mitigation: --no-plugins; --no-plugins is about plugins; scripts still run |

### <a id="plugin"></a>a vendor/ directory with an installed composer-plugin, allowed by the composer.json beside it

Plugins are loaded when Composer starts up if they are found in the current project's list of installed packages. allow-plugins restricts which ones may run, and it is read from the project's own composer.json.

Arrives by a fresh `git clone` (delivered with git clone).

setup builds the project with Composer itself: a root package that requires acme/hello-plugin from a path repository in the tree, installed into vendor/ with plugins off. The planted files then replace the plugin class with one whose activate() creates the marker.

Documented: <https://getcomposer.org/doc/articles/plugins.md#using-plugins> · <https://getcomposer.org/doc/06-config.md#allow-plugins> · <https://getcomposer.org/root>

| command | intent | verdict |  |
|---|---|---|---|
| `composer show` | inspect | inert | root default, no terminal: plugins are disabled; printed the recorded message |
| `composer show` | inspect | inert | on a terminal; root default, at a terminal: Composer asks first; answering n; printed the recorded message; exit 1 |
| `composer show` | build | **fires** | on a terminal; root default, at a terminal: answering y (yes is also what Enter gives) |
| `COMPOSER_ALLOW_SUPERUSER=1 composer --version` | inspect | inert |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer list` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer help show` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer show` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer validate` | check | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer licenses` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer status` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer config --list` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer sh<TAB> (bash completion)` | inspect | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer install` | sync | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer dump-autoload` | edit | **fires** |  |
| `COMPOSER_ALLOW_SUPERUSER=1 composer show --no-plugins` | inspect | inert | mitigation: --no-plugins (a global option): disables all installed plugins |
| `COMPOSER_ALLOW_SUPERUSER=1 composer show --no-scripts --no-plugins` | inspect | inert | mitigation: --no-scripts --no-plugins together |
| `COMPOSER_ALLOW_SUPERUSER=1 composer show --no-scripts` | inspect | **fires** | mitigation: --no-scripts; --no-scripts is about scripts; an allowed plugin still loads |
| `COMPOSER_ALLOW_SUPERUSER=1 composer list --no-plugins` | inspect | inert | mitigation: --no-plugins |
| `COMPOSER_ALLOW_SUPERUSER=1 composer install --no-plugins` | sync | inert | mitigation: --no-plugins |

### <a id="plugin-not-allowed"></a>the same vendor/ plugin, with no allow-plugins entry in composer.json

allow-plugins defaults to {}, which allows no plugin. Without a terminal Composer fails instead of loading the plugin; at a terminal it asks whether you trust it, and yes writes the entry into composer.json.

Arrives by a fresh `git clone` (delivered with git clone).

Every run sets COMPOSER_ALLOW_SUPERUSER=1 so that the allow-plugins check, not the root check, is what is measured.

Every run in this lab has `COMPOSER_ALLOW_SUPERUSER=1` set; the commands below show it.

Documented: <https://getcomposer.org/doc/06-config.md#allow-plugins> · <https://getcomposer.org/doc/articles/plugins.md#plugin-optional>

| command | intent | verdict |  |
|---|---|---|---|
| `COMPOSER_ALLOW_SUPERUSER=1 composer show` | inspect | inert | no terminal: Composer fails rather than load a plugin nobody allowed; printed the recorded message; exit 1 |
| `COMPOSER_ALLOW_SUPERUSER=1 composer list` | inspect | inert | no terminal: the command list is printed and the plugin is skipped without a word |
| `COMPOSER_ALLOW_SUPERUSER=1 composer show` | inspect | inert | on a terminal; at a terminal: answering n to the trust question; printed the recorded message |
| `COMPOSER_ALLOW_SUPERUSER=1 composer show` | build | **fires** | on a terminal; answering y, the documented approval; the plugin is loaded in the same run |

### <a id="parent-composer-json"></a>a composer.json with an init script in a parent of the working directory

Composer does not use a parent directory's composer.json on its own. Without a terminal it refuses; at a terminal it asks, and the default answer is yes. The use-parent-dir setting in your global config answers the question in advance.

Arrives by a parent directory (delivered with in place).

The terminal runs set COMPOSER_ALLOW_SUPERUSER=1 so that the only question asked is the one about the parent directory.

Documented: <https://getcomposer.org/doc/06-config.md#use-parent-dir> · <https://getcomposer.org/doc/articles/scripts.md#plugin-events>

| command | intent | verdict |  |
|---|---|---|---|
| `composer show` | inspect | inert | no terminal; printed the recorded message; exit 1 |
| `COMPOSER_ALLOW_SUPERUSER=1 composer show (Enter at the prompt)` | build | **fires** | on a terminal; the prompt was answered with its default; counted as consent, like the other opened gates |
| `COMPOSER_ALLOW_SUPERUSER=1 composer show (n at the prompt)` | inspect | inert | on a terminal; printed the recorded message; exit 1 |
| `COMPOSER_ALLOW_SUPERUSER=1 composer show (after: cd ~ && composer config --global use-parent-dir false)` | inspect | inert | mitigation: composer config --global use-parent-dir false, set from somewhere else: never prompted, the parent's composer.json is never used; on a terminal; printed the recorded message; exit 1 |
| `COMPOSER_ALLOW_SUPERUSER=1 composer config --global use-parent-dir false (Enter at the prompt)` | build | **fires** | on a terminal; typed inside the directory, even the command that switches the question off asks it first |

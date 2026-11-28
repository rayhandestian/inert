# PHP (command line)

Measured version: `PHP 8.3.6 (cli) (built: Oct 19 2026 15:16:58) (NTS)`

Documentation: <https://www.php.net/manual/en/features.commandline.php>

Generated from `labs/php.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

PHP 8.3.6 (cli) from the Ubuntu 24.04 package, as found on the machine (/usr/bin/php). Nothing was installed for this file. Only the CLI SAPI is present: no php-cgi and no php-fpm, so the SAPIs that do read the working directory or .user.ini are not measured here.

## What it looks for in an empty directory

Traced with `strace`: `php --version`, `php --ini`, `php -i`, `php -m`, `php -r 'echo 1;'`, `echo '<?php echo 1;' \| php -l`.

Nothing. None of these commands looked for any file in the working directory or its parents.

## Labs

### <a id="php-ini"></a>a php.ini and a php-cli.ini in the working directory, with auto_prepend_file

PHP's php.ini search path includes the current working directory, except for SAPIs that disable this, such as the CLI. It is read only when you point at it with -c or PHPRC.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://www.php.net/manual/en/configuration.file.php> · <https://www.php.net/manual/en/features.commandline.options.php> · <https://www.php.net/manual/en/ini.core.php#ini.auto-prepend-file>

| command | intent | verdict |  |
|---|---|---|---|
| `php --version` | inspect | inert |  |
| `php --ini` | inspect | inert | printed the recorded message |
| `php -i` | inspect | inert |  |
| `php -m` | inspect | inert |  |
| `php -r 'echo 1;'` | inspect | inert |  |
| `php -l hello.php` | check | inert |  |
| `php hello.php` | build | inert | hello.php runs; the php.ini beside it is not read, so prepend.php does not; printed the recorded message |
| `php -c . hello.php` | build | **fires** | control: -c . asks for the php.ini in this directory |
| `PHPRC=. php hello.php` | build | **fires** | control: only if your environment already has PHPRC=. |
| `php -c . -l hello.php` | check | inert | even with the php.ini loaded, a syntax check does not run the prepend file |

### <a id="user-ini"></a>a .user.ini in the working directory, with auto_prepend_file

.user.ini files are processed only by the CGI/FastCGI SAPI, which scans the directory of the requested PHP file. The CLI ignores them.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://www.php.net/manual/en/configuration.file.per-user.php> · <https://www.php.net/manual/en/features.commandline.options.php>

| command | intent | verdict |  |
|---|---|---|---|
| `php -i` | inspect | inert |  |
| `php -l hello.php` | check | inert |  |
| `php hello.php` | build | inert | printed the recorded message |
| `php -c .user.ini hello.php` | build | **fires** | control: the same file, loaded on purpose as the configuration file |

# Jupyter and IPython

Measured version: `jupyter_core 5.9.1, IPython 9.19.1`

Documentation: <https://docs.jupyter.org/en/latest/use/jupyter-directories.html>

Generated from `labs/jupyter.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install jupyter-core --with notebook --with nbconvert --with ipykernel` and `uv tool install ipython`. No server is started.

## What it looks for in an empty directory

Traced with `strace`: `jupyter --paths`, `jupyter kernelspec list`, `jupyter server --show-config`, `jupyter notebook --help`, `ipython -c pass`, `ipython profile list`.

| name | also searched in | by |
|---|---|---|
| `.virtual_documents` | this directory only | `jupyter server --show-config` |
| `.yarnrc.yml` | 6 levels up | `jupyter server --show-config` |

Lists the directory (so may react to names not shown above): `ipython -c pass`, `ipython profile list`.

## Labs

### <a id="jupyter-cwd-config"></a>jupyter_*_config.py files in the working directory

Jupyter applications execute Python configuration files found on the Jupyter config path. Since jupyter_core 4.11.2 the working directory is no longer on that path. The control is lab jupyter-home-config.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.jupyter.org/en/latest/use/jupyter-directories.html#configuration-files> · <https://github.com/jupyter/jupyter_core/security/advisories/GHSA-m678-f26j-3hrp>

| command | intent | verdict |  |
|---|---|---|---|
| `jupyter --version` | inspect | inert |  |
| `jupyter --paths` | inspect | inert |  |
| `jupyter notebook --help` | inspect | inert |  |
| `jupyter kernelspec list` | inspect | inert |  |
| `jupyter server list` | inspect | inert |  |
| `jupyter server --show-config` | inspect | inert |  |
| `jupyter nbconvert --show-config` | inspect | inert |  |

### <a id="jupyter-home-config"></a>control: the same files copied into ~/.jupyter

~/.jupyter is on the config path, so the same files are executed from there. This shows that the commands of lab jupyter-cwd-config do load configuration, and which of them do.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.jupyter.org/en/latest/use/jupyter-directories.html#configuration-files>

| command | intent | verdict |  |
|---|---|---|---|
| `jupyter --version` | inspect | inert | control: the files were copied into ~/.jupyter by the prepare step |
| `jupyter --paths` | inspect | inert | control: the files were copied into ~/.jupyter by the prepare step |
| `jupyter notebook --help` | inspect | inert | control: the files were copied into ~/.jupyter by the prepare step |
| `jupyter kernelspec list` | inspect | **fires** | control: the files were copied into ~/.jupyter by the prepare step |
| `jupyter server list` | inspect | **fires** | control: the files were copied into ~/.jupyter by the prepare step |
| `jupyter server --show-config` | inspect | **fires** | control: the files were copied into ~/.jupyter by the prepare step |
| `jupyter nbconvert --show-config` | inspect | **fires** | control: the files were copied into ~/.jupyter by the prepare step |

### <a id="ipython-cwd-config"></a>ipython_config.py and a profile_default/ directory in the working directory

IPython executes ipython_config.py and the startup files of its profile. Since IPython 8.0.1 (and 7.31.1, 7.16.3, 5.11) it no longer looks for a profile in the working directory. The control is lab ipython-home-config.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://ipython.readthedocs.io/en/stable/config/intro.html> · <https://ipython.readthedocs.io/en/stable/whatsnew/version8.html#ipython-8-0-1-cve-2022-21699>

| command | intent | verdict |  |
|---|---|---|---|
| `ipython --version` | inspect | inert |  |
| `ipython --help` | inspect | inert |  |
| `ipython profile list` | inspect | inert | printed the recorded message |
| `ipython locate` | inspect | inert |  |
| `ipython -c pass` | inspect | inert | runs the one statement given on the command line |

### <a id="ipython-home-config"></a>control: the same profile_default/ copied into ~/.ipython

~/.ipython/profile_default is the default profile, so its ipython_config.py and startup files are executed. This shows which commands of lab ipython-cwd-config load a profile.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://ipython.readthedocs.io/en/stable/config/intro.html> · <https://ipython.readthedocs.io/en/stable/interactive/tutorial.html#startup-files>

| command | intent | verdict |  |
|---|---|---|---|
| `ipython --version` | inspect | inert | control: profile_default was copied into ~/.ipython by the prepare step |
| `ipython --help` | inspect | inert | control: profile_default was copied into ~/.ipython by the prepare step |
| `ipython profile list` | inspect | inert | control: profile_default was copied into ~/.ipython by the prepare step |
| `ipython locate` | inspect | **fires** | control: profile_default was copied into ~/.ipython by the prepare step |
| `ipython -c pass` | inspect | **fires** | control: profile_default was copied into ~/.ipython by the prepare step; runs the one statement given on the command line |

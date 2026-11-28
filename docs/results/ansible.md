# Ansible

Measured version: `ansible [core 2.22.0]`

Documentation: <https://docs.ansible.com/ansible/latest/reference_appendices/config.html>

Generated from `labs/ansible.toml` by `python3 -m inert report`. Do not edit by hand.

## How it was set up

Installed with `uv tool install ansible-core` (ansible-core 2.22, no collections). Measured as root.

## What it looks for in an empty directory

Traced with `strace`: `ansible --version`, `ansible-config view`, `ansible-inventory --list`, `ansible all --list-hosts`, `ansible-playbook --syntax-check site.yml`.

| name | also searched in | by |
|---|---|---|
| `ansible.cfg` | this directory only | `ansible --version`, `ansible-config view`, `ansible-inventory --list`, `ansible all --list-hosts` … |
| `site.yml` | this directory only | `ansible-playbook --syntax-check site.yml` |

## Labs

### <a id="cfg-inventory-script"></a>ansible.cfg with inventory = ./inv.sh, an executable file

An inventory source that is an executable file is run, and its output is the inventory. ansible.cfg in the working directory chooses the default inventory source.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.ansible.com/ansible/latest/reference_appendices/config.html#the-configuration-file> · <https://docs.ansible.com/ansible/latest/reference_appendices/config.html#default-host-list> · <https://docs.ansible.com/ansible/latest/inventory_guide/intro_dynamic_inventory.html>

| command | intent | verdict |  |
|---|---|---|---|
| `ansible --version` | inspect | inert | reads ansible.cfg and prints its path |
| `ansible-config dump --only-changed` | inspect | inert |  |
| `ansible-config view` | inspect | inert |  |
| `ansible-inventory --list` | inspect | **fires** |  |
| `ansible-inventory --graph` | inspect | **fires** |  |
| `ansible all --list-hosts` | inspect | **fires** |  |
| `ansible-playbook --list-hosts site.yml` | inspect | **fires** |  |
| `ansible-playbook --list-tasks site.yml` | inspect | **fires** |  |
| `ansible-playbook --syntax-check site.yml` | check | **fires** |  |
| `ansible-playbook site.yml` | build | **fires** |  |
| `ANSIBLE_CONFIG=<empty .cfg file> ansible-inventory --list` | inspect | inert | mitigation: ANSIBLE_CONFIG=<an empty file whose name ends in .cfg> |
| `ANSIBLE_CONFIG=<empty .cfg file> ansible-playbook --syntax-check site.yml` | check | inert | mitigation: ANSIBLE_CONFIG=<an empty file whose name ends in .cfg> |
| `ANSIBLE_CONFIG=<empty file, name without .cfg> ansible-inventory --list` | inspect | inert | mitigation: ANSIBLE_CONFIG=<an empty file with another name>; the file name must end in .cfg or .ini; otherwise this version stops with an error and nothing runs, including what you asked for; printed the recorded message; exit 5 |
| `ansible-inventory -i localhost, --list` | inspect | inert | mitigation: -i on the command line replaces the configured inventory. Stops this key only. |

### <a id="cfg-vault-password-file"></a>ansible.cfg with vault_password_file = ./vault.sh, an executable file

A vault password file that is executable is run, and its output is the password. Commands that might meet encrypted content load the vault secrets at startup.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.ansible.com/ansible/latest/reference_appendices/config.html#default-vault-password-file> · <https://docs.ansible.com/ansible/latest/vault_guide/vault_managing_passwords.html#storing-passwords-in-third-party-tools-with-vault-password-client-scripts>

| command | intent | verdict |  |
|---|---|---|---|
| `ansible --version` | inspect | inert |  |
| `ansible-config dump --only-changed` | inspect | inert |  |
| `ansible-inventory --list` | inspect | **fires** |  |
| `ansible localhost --list-hosts` | inspect | **fires** |  |
| `ansible-playbook --list-tasks site.yml` | inspect | **fires** |  |
| `ansible-playbook --syntax-check site.yml` | check | **fires** |  |
| `ANSIBLE_CONFIG=<empty .cfg file> ansible-inventory --list` | inspect | inert | mitigation: ANSIBLE_CONFIG=<an empty file whose name ends in .cfg> |

### <a id="cfg-plugin-paths"></a>ansible.cfg with vars_plugins and callback_plugins pointing into the tree

Plugins are Python modules that Ansible imports from the configured directories. Vars plugins are imported whenever an inventory is loaded; commands that describe configuration or documentation import plugins to read their settings.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.ansible.com/ansible/latest/reference_appendices/config.html#default-vars-plugin-path> · <https://docs.ansible.com/ansible/latest/reference_appendices/config.html#default-callback-plugin-path> · <https://docs.ansible.com/ansible/latest/plugins/vars.html>

| command | intent | verdict |  |
|---|---|---|---|
| `ansible --version` | inspect | inert |  |
| `ansible-config view` | inspect | inert |  |
| `ansible-config dump --only-changed` | inspect | **fires** |  |
| `ansible-config list` | inspect | **fires** |  |
| `ansible-doc -t callback -l` | inspect | **fires** |  |
| `ansible-inventory --list` | inspect | **fires** |  |
| `ansible localhost --list-hosts` | inspect | **fires** |  |
| `ansible-playbook --syntax-check site.yml` | check | **fires** |  |
| `ANSIBLE_CONFIG=<empty .cfg file> ansible-config dump --only-changed` | inspect | inert | mitigation: ANSIBLE_CONFIG=<an empty file whose name ends in .cfg> |
| `ANSIBLE_CONFIG=<empty .cfg file> ansible-inventory --list` | inspect | inert | mitigation: ANSIBLE_CONFIG=<an empty file whose name ends in .cfg> |

### <a id="world-writable"></a>the same ansible.cfg in a world-writable directory

Ansible refuses to pick up ansible.cfg from a working directory that anyone can write to, and says so. Naming the file in ANSIBLE_CONFIG is the documented way to use it anyway.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.ansible.com/ansible/latest/reference_appendices/config.html#cfg-in-world-writable-dir>

| command | intent | verdict |  |
|---|---|---|---|
| `ansible --version` | inspect | inert | printed the recorded message |
| `ansible-inventory --list` | inspect | inert | printed the recorded message |
| `ANSIBLE_CONFIG=ansible.cfg ansible-inventory --list` | inspect | **fires** | control: the documented approval step, naming the file yourself in ANSIBLE_CONFIG |

### <a id="playbook-adjacent-plugins"></a>vars_plugins/ and callback_plugins/ directories next to a playbook, no ansible.cfg

Ansible adds <type>_plugins directories that sit next to the playbook to its plugin search path. Vars plugins found there are imported when the playbook's inventory is prepared, which the listing and syntax-check modes also do.

Arrives by a fresh `git clone` (delivered with git clone).

Documented: <https://docs.ansible.com/ansible/latest/dev_guide/developing_locally.html> · <https://docs.ansible.com/ansible/latest/plugins/vars.html>

| command | intent | verdict |  |
|---|---|---|---|
| `ansible --version` | inspect | inert |  |
| `ansible-config dump --only-changed` | inspect | inert |  |
| `ansible-inventory --list` | inspect | inert | no playbook is named, so its directory is not searched |
| `ansible-playbook --list-hosts site.yml` | inspect | **fires** |  |
| `ansible-playbook --list-tasks site.yml` | inspect | **fires** |  |
| `ansible-playbook --syntax-check site.yml` | check | **fires** |  |
| `ansible-playbook site.yml` | build | **fires** |  |
| `ANSIBLE_CONFIG=<empty .cfg file> ansible-playbook --syntax-check site.yml` | check | **fires** | mitigation: ANSIBLE_CONFIG=<an empty file whose name ends in .cfg>; no configuration file is involved, so replacing it changes nothing |

### <a id="ancestor-cfg"></a>ansible.cfg with an inventory script in a parent directory

Ansible reads ansible.cfg from the working directory only, not from its parents.

Arrives by a parent directory (delivered with in place).

Documented: <https://docs.ansible.com/ansible/latest/reference_appendices/config.html#the-configuration-file>

| command | intent | verdict |  |
|---|---|---|---|
| `ansible-inventory --list` | inspect | inert |  |
| `cd <dir> && ansible-inventory --list` | inspect | **fires** | control: fires where the file lives |

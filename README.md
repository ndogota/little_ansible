# my little ansible (mla)

An experimental, minimal configuration-management tool written in Python. It
reads a YAML inventory and a YAML playbook, connects to remote hosts over SSH
(paramiko), and applies a small set of modules: `copy`, `template`, `service`,
`sysctl`, and `apt`. It also supports a dry-run mode that previews the tasks
without changing anything.

This is a learning-sized tool, not a replacement for Ansible. See
[Limitations](#limitations) for an honest comparison.

## Requirements

- Python 3.7+
- `paramiko`, `jinja2`, `pyyaml`

```bash
pip install paramiko jinja2 pyyaml
```

## Inventory format

The inventory lists the hosts to manage under a top-level `hosts` key. Each host
declares its address and how to connect. Use SSH key-based authentication when
you can. Never commit real passwords (see [Security](#security)).

```yaml
hosts:
    vm1:
        ssh_address: 192.0.2.11
        ssh_port: 22
        ssh_user: deploy
        ssh_key_file: ~/.ssh/id_ed25519
    vm2:
        ssh_address: 192.0.2.12
        ssh_port: 22
        ssh_user: deploy
        ssh_key_file: ~/.ssh/id_ed25519
```

Supported per-host keys:

| Key            | Required | Description                                        |
| -------------- | -------- | -------------------------------------------------- |
| `ssh_address`  | yes      | Hostname or IP of the target.                      |
| `ssh_port`     | no       | SSH port (defaults to 22).                         |
| `ssh_user`     | no       | Remote user.                                       |
| `ssh_key_file` | no       | Path to a private key for key-based auth.          |
| `ssh_password` | no       | Password for password auth. Prefer keys instead.   |

If no key file and no password are given, mla connects as the current local
user and lets the SSH agent or default keys handle authentication.

## Playbook format

A playbook is a YAML list of tasks. Each task names a `module` and provides its
`params`.

```yaml
- module: apt
  params:
    name: tree
    state: present
- module: sysctl
  params:
    attribute: vm.swappiness
    value: 10
    permanent: true
- module: copy
  params:
    src: ./public
    dest: /var/www/public
    backup: false
- module: template
  params:
    src: default.conf.j2
    dest: /var/www/
    vars:
      listen_port: 8080
      server_name: example.test
```

Both files are validated before any connection is made. Unknown modules,
missing required parameters, hosts without an `ssh_address`, and unknown
inventory keys are reported and stop the run.

## Modules

### copy

Copies a local file or directory tree to the remote host over SFTP.

| Param    | Description                                          |
| -------- | ---------------------------------------------------- |
| `src`    | Local path to copy.                                  |
| `dest`   | Remote destination path.                             |
| `backup` | `true` to copy the source into a backup folder too.  |

### template

Renders a Jinja2 template locally and uploads the result.

| Param  | Description                                                       |
| ------ | ---------------------------------------------------------------- |
| `src`  | Local `.j2` template path.                                        |
| `dest` | Remote destination directory.                                     |
| `vars` | Mapping of template variables (for example `listen_port`).        |

### service

Manages a systemd service on the remote host (`systemctl`). Requires a target
running systemd.

| Param   | Description                                                          |
| ------- | ------------------------------------------------------------------- |
| `name`  | Service name.                                                        |
| `state` | One of `started`, `restarted`, `stopped`, `enabled`, `disabled`.    |

### sysctl

Sets a kernel parameter via `sysctl`.

| Param       | Description                                                   |
| ----------- | ------------------------------------------------------------ |
| `attribute` | Sysctl key (for example `net.ipv4.ip_forward`).              |
| `value`     | Value to set.                                                |
| `permanent` | `true` appends the setting to `/etc/sysctl.conf`.            |

### apt

Installs or removes a package with `apt-get`.

| Param   | Description                          |
| ------- | ------------------------------------ |
| `name`  | Package name.                        |
| `state` | `present` to install, `absent` to remove. |

### dry-run

The `--dry-run` flag prints the tasks that would run, per host, without
executing any of them. Note that mla still opens the SSH connection to each host
in dry-run mode; it skips only the changes.

## Usage

```bash
python mla.py -i config/inventory.yml -f config/todos.yml
```

Options:

| Flag                  | Description                                  |
| --------------------- | -------------------------------------------- |
| `-i`, `--inventory`   | Path to the inventory file (required).       |
| `-f`, `--file`        | Path to the playbook file (required).        |
| `--dry-run`           | Preview tasks without executing them.        |
| `--debug`             | Print remote stderr on failures.             |

### Trying it locally

The `docker/` directory contains a disposable Debian SSH target for exercising
the modules. It is for local testing only.

```bash
docker build -t mla-test docker/
docker run -d --privileged --name mla-test-c -p 2222:22 mla-test
```

Point an inventory at `127.0.0.1:2222` and run a playbook against it.

## Security

mla is designed so that values from a playbook cannot turn into extra commands
on the remote host:

- **Validated parameters.** Package names, service names, and sysctl keys and
  values are checked against a strict character set before use. Anything with
  spaces, semicolons, backticks, or other shell metacharacters is rejected, not
  executed.
- **Quoted interpolation.** Every value that ends up in a remote command is
  passed through `shlex.quote`, so it is treated as a single literal argument.
- **Sudo password via stdin.** When a module needs privileges it runs
  `sudo -S` and writes the password to the command's standard input. The
  password is never placed on the command line, so it does not appear in the
  remote process list or shell history.
- **No credentials in the repository.** The example inventory uses placeholder
  addresses and an SSH key file. Committing passwords in an inventory is the
  wrong pattern. Prefer SSH key-based authentication. If you must use a
  password, supply it at runtime (for example from an environment variable or a
  secrets manager) rather than checking it in.

## Limitations

mla is intentionally small. Compared to a real configuration-management tool:

- **Limited idempotency.** Each module only does what it explicitly checks.
  `apt` skips an already-installed package, but `copy` and `sysctl` (permanent)
  will repeat their action on re-run and may error if the destination already
  exists.
- **Small module set.** Only `copy`, `template`, `service`, `sysctl`, and `apt`
  are supported. A low-level `command` module also exists; it runs the operator's
  own commands verbatim and offers no sandboxing, so treat its input as trusted.
- **No fact gathering.** mla does not collect information about hosts before
  running.
- **No roles, handlers, variables, loops, or conditionals.**
- **Sequential execution.** Hosts and tasks run one after another.
- **Linux/Debian oriented.** The `apt`, `service`, and `sysctl` modules assume a
  Debian-style host with systemd.

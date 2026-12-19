# tummal

Simple, stdlib-only Python 3 tunnel and network interface configurator backed by `iproute2`.

## Requirements

- Python 3.8+ (standard library only, no third-party packages)
- `iproute2` (`ip` command)

## Usage

```sh
tummal [-c|--config FILE] [-n|--dry-run]
```

- `-c`, `--config FILE`: path to the configuration file (default: `/etc/tummal.conf`)
- `-n`, `--dry-run`: print `ip` commands without executing them

You can also run it directly from a source checkout:

```sh
./bin/tummal -n -c examples/tummal.conf
python3 -m tummal -n -c examples/tummal.conf
```

## Configuration format

Each block starts with `iface <type> <name>`, followed by indented `<option> <value...>` directives. Blank lines and `#` comments are ignored. See [examples/tummal.conf](examples/tummal.conf):

```
iface lo lo
	addr 2.2.2.1/24

iface gre gre1
	local 1.1.1.1
	remote 1.1.1.2
	addr 2.2.2.1/32 peer 2.2.2.2
```

### Supported interface types

- **`lo`** (loopback)
  - `addr <args...>` (required, repeatable): arguments passed to `ip addr add <args...> dev <name>`. Already-assigned addresses (`File exists`) are ignored.
- **`gre`** (GRE tunnel)
  - `local <addr>` (required): tunnel local underlay address.
  - `remote <addr>` (required): tunnel remote underlay address.
  - `addr <args...>` (optional, repeatable): addresses assigned after the link is brought up (e.g. `2.2.2.1/32 peer 2.2.2.2`).
  - `ttl <value>` (optional): GRE TTL passed to `ip link add`.
  - `key <value>` (optional): GRE key passed to `ip link add`.
  - `mtu <value>` (optional): interface MTU set via `ip link set`.
  - `multicast <on|off>` (optional, default `on`): multicast flag on the tunnel interface.

Existing GRE interfaces with the same name are deleted and recreated on apply.

## Service files

### systemd (Fedora and other systemd distros)

`misc/tummal.service` runs `/usr/bin/tummal -c /etc/tummal.conf` as a `oneshot` service (`RemainAfterExit=yes`) after `network-online.target`, skipped if `/etc/tummal.conf` does not exist.

```sh
sudo systemctl enable --now tummal.service
```

### OpenRC (Alpine)

`misc/tummal.initd` is installed to `/etc/init.d/tummal` by the `tummal-openrc` subpackage. It runs after `net` (and `firewall`), checks that `/etc/tummal.conf` (or `$TUMMAL_CONFIG`) exists, and applies the configuration on start.

```sh
rc-update add tummal default
rc-service tummal start
```

## Packaging

`dist/Makefile` derives the package version and release from git tags:

- HEAD on a tag: `version=<tag>` (leading `v` stripped), `release=0` (`pkgrel=0` on Alpine)
- HEAD after a tag: `version=<closest tag>`, Fedora `release=<commits>.<hash>%{?dist}`; Alpine `pkgver=<closest tag>_p<commits>`, `pkgrel=0`
- No tag found: `version=0.0.0`, Fedora `release=<commits>.<hash>%{?dist}`; Alpine `pkgver=0.0.0_p<commits>`, `pkgrel=0`

```sh
make -C dist show-version
make -C dist fedora-srpm  # exports SRPM for remote builds; requires rpm-build
make -C dist fedora       # requires rpm-build
make -C dist alpine       # requires alpine-sdk
make -C dist clean
```

You can override parsed values if needed:

```sh
make -C dist fedora VERSION=0.1.0 FEDORA_RELEASE=2
```

Both packages install `/usr/bin/tummal`, the `tummal` Python package under `/usr/share/tummal/tummal`, and `examples/tummal.conf` as documentation (without overwriting `/etc/tummal.conf`). Installing to `/usr/share/tummal` avoids pinning the package to a single Python minor version (e.g. `python(abi) = 3.14`). The Fedora RPM also installs and registers `tummal.service`.

## Project layout and modules

- `bin/tummal`: executable launcher invoking `tummal.cli.main()`; prepends the repo root to `sys.path` when run uninstalled.
- `tummal/__init__.py`: package public exports (`ConfigError`, `IfaceConfig`, `parse_config`, `HANDLERS`, `apply_config`).
- `tummal/__main__.py`: entry point for `python3 -m tummal`.
- `tummal/cli.py`: `argparse` CLI definition, `ip` availability check, and top-level error/exit code handling (`0` success, `1` runtime error, `2` config error).
- `tummal/config.py`: config file parser producing `IfaceConfig` entries and raising `ConfigError` with file/line context on invalid syntax or options.
- `tummal/ip.py`: thin `subprocess.run` wrapper around `ip` (`run_ip`) with `--dry-run` support and `addr_add_args` helper.
- `tummal/handlers/__init__.py`: `HANDLERS` mapping from interface type name to handler callable, plus `apply_config()`.
- `tummal/handlers/lo.py`: idempotent loopback address configuration.
- `tummal/handlers/gre.py`: GRE tunnel creation, options (`ttl`, `key`, `mtu`, `multicast`), and address assignment.
- `misc/tummal.service`: systemd unit file.
- `examples/tummal.conf`: example configuration.
- `dist/Makefile`, `dist/fedora/tummal.spec`, `dist/alpine/APKBUILD.in`: distro packaging build definitions.

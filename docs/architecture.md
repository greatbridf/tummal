# Architecture and Modules

`tummal` is a small, stdlib-only Python 3 package invoking `iproute2` directly via `subprocess.run` (no shell or `bash` dependency).

## Layout

- `bin/tummal`: executable launcher invoking `tummal.cli.main()`; searches the repo root (source checkout) and `/usr/share/tummal` (installed layout) before importing `tummal.cli`.
- `tummal/__init__.py`: package public exports (`ConfigError`, `IfaceConfig`, `parse_config`, `HANDLERS`, `apply_config`).
- `tummal/__main__.py`: entry point for `python3 -m tummal`.
- `tummal/cli.py`: `argparse` CLI definition, `ip` availability check, and top-level error/exit code handling (`0` success, `1` runtime error, `2` config error).
- `tummal/config.py`: config file parser producing `IfaceConfig` entries and raising `ConfigError` with file/line context on invalid syntax or options.
- `tummal/ip.py`: thin `subprocess.run` wrapper around `ip` (`run_ip`) with `--dry-run` support, `addr_add_args`, and `ip addr show` parsing/normalization helpers (`normalize_addr`, `parse_ip_addr_output`, `get_iface_addrs`).
- `tummal/handlers/__init__.py`: `HANDLERS` mapping from interface type name to handler callable, plus `apply_config()`.
- `tummal/handlers/lo.py`: idempotent loopback address configuration.
- `tummal/handlers/gre.py`: GRE tunnel creation, options (`ttl`, `key`, `mtu`, `multicast`), and address assignment.
- `man/tummal.8`, `man/tummal.conf.5`: `mdoc` manual pages.
- `misc/tummal.service`, `misc/tummal.initd`: systemd and OpenRC service files.
- `examples/tummal.conf`: example configuration.
- `dist/Makefile`, `dist/fedora/tummal.spec`, `dist/alpine/APKBUILD.in`: distro packaging build definitions.

## Adding an interface handler

1. Create `tummal/handlers/<type>.py` implementing `configure_<type>(cfg: IfaceConfig, *, dry_run: bool = False) -> None`.
2. Register it in `HANDLERS` inside `tummal/handlers/__init__.py`.
3. Document its directives in `man/tummal.conf.5` and `docs/configuration.md`.

# tummal

Simple, stdlib-only Python 3 tunnel and network interface configurator backed by `iproute2`.

## Requirements

- Python 3.8+ (standard library only, no third-party packages)
- `iproute2` (`ip` command)

## Quickstart

```sh
tummal [-c|--config FILE] [-n|--dry-run]
```

Run directly from a source checkout:

```sh
./bin/tummal -n -c examples/tummal.conf
python3 -m tummal -n -c examples/tummal.conf
```

Enable at boot:

```sh
# Fedora (systemd)
sudo systemctl enable --now tummal.service

# Alpine (OpenRC)
rc-update add tummal default
rc-service tummal start
```

## Documentation

- [Configuration](docs/configuration.md) — config syntax and `lo` / `gre` options
- [Packaging and services](docs/packaging.md) — `dist/Makefile`, git-tag versioning, SRPM/APK builds, systemd & OpenRC
- [Architecture](docs/architecture.md) — module layout and adding new interface handlers
- Manual pages: `man tummal` (`man/tummal.8`) and `man tummal.conf` (`man/tummal.conf.5`)

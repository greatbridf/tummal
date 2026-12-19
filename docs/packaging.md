# Packaging and Services

## Version and release derivation

`dist/Makefile` derives package versions and releases from git tags:

- **HEAD on a tag**: `version=<tag>` (leading `v` stripped), `release=0` (`pkgrel=0` on Alpine)
- **HEAD after a tag**: `version=<closest tag>`, Fedora `release=<commits>.<hash>%{?dist}`; Alpine `pkgver=<closest tag>_p<commits>`, `pkgrel=0`
- **No tag found**: `version=0.0.0`, Fedora `release=<commits>.<hash>%{?dist}`; Alpine `pkgver=0.0.0_p<commits>`, `pkgrel=0`

Using `_p<commits>` in Alpine `pkgver` ensures snapshot builds sort newer than the base tag in `apk` while keeping `pkgrel` as an integer reserved for packaging-only rebuilds.

## Build targets

```sh
make -C dist show-version
make -C dist fedora-srpm  # exports SRPM for remote builds; requires rpm-build
make -C dist fedora       # requires rpm-build
make -C dist alpine       # requires alpine-sdk
make -C dist clean
```

Parsed values can be overridden on the command line:

```sh
make -C dist fedora VERSION=0.1.0 FEDORA_RELEASE=2
```

Both packages install `/usr/bin/tummal`, the `tummal` Python package under `/usr/share/tummal/tummal` (avoiding a versioned `site-packages` path and `python(abi)` pin), the `tummal(8)` and `tummal.conf(5)` man pages, and `examples/tummal.conf` as documentation without overwriting `/etc/tummal.conf`.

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

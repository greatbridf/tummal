"""Loopback interface handler."""

from __future__ import annotations

from ..config import ConfigError, IfaceConfig
from ..ip import addr_add_args, get_iface_addrs, normalize_addr, run_ip


def configure_lo(cfg: IfaceConfig, *, dry_run: bool = False) -> None:
    """Ensure configured addresses are present on a loopback interface.

    Inspects the addresses currently assigned to the interface and skips
    ``ip addr add`` for any address that is already present.
    """
    addrs = cfg.get_multi("addr")
    if not addrs:
        raise ConfigError(
            f"line {cfg.line_no}: iface lo {cfg.name!r} has no 'addr' entries"
        )

    existing = get_iface_addrs(cfg.name, dry_run=dry_run)
    for values in addrs:
        if normalize_addr(values[0]) in existing:
            continue
        run_ip(addr_add_args(cfg.name, values), dry_run=dry_run, check=True)

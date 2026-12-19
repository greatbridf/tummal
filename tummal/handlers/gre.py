"""GRE tunnel interface handler."""

from __future__ import annotations

from ..config import ConfigError, IfaceConfig
from ..ip import addr_add_args, run_ip


def configure_gre(cfg: IfaceConfig, *, dry_run: bool = False) -> None:
    """Recreate and configure a GRE tunnel interface."""
    local_addr = cfg.get_single("local", required=True)
    remote_addr = cfg.get_single("remote", required=True)
    ttl = cfg.get_single("ttl")
    key = cfg.get_single("key")
    mtu = cfg.get_single("mtu")
    multicast = cfg.get_single("multicast")

    if multicast is not None and multicast not in {"on", "off"}:
        raise ConfigError(
            f"line {cfg.line_no}: iface gre {cfg.name!r} invalid multicast value "
            f"{multicast!r} (expected 'on' or 'off')"
        )

    exists = run_ip(["link", "show", "dev", cfg.name], dry_run=dry_run, check=False)
    if dry_run or exists.returncode == 0:
        run_ip(["link", "del", cfg.name], dry_run=dry_run, check=True)

    add_cmd = [
        "link",
        "add",
        cfg.name,
        "type",
        "gre",
        "local",
        local_addr,
        "remote",
        remote_addr,
    ]
    if ttl is not None:
        add_cmd.extend(["ttl", ttl])
    if key is not None:
        add_cmd.extend(["key", key])
    run_ip(add_cmd, dry_run=dry_run, check=True)

    if mtu is not None:
        run_ip(["link", "set", cfg.name, "mtu", mtu], dry_run=dry_run, check=True)

    run_ip(["link", "set", cfg.name, "up"], dry_run=dry_run, check=True)
    if multicast is not None:
        run_ip(["link", "set", cfg.name, "multicast", multicast], dry_run=dry_run, check=True)

    for values in cfg.get_multi("addr"):
        run_ip(addr_add_args(cfg.name, values), dry_run=dry_run, check=True)

"""Loopback interface handler."""

from __future__ import annotations

import subprocess

from ..config import ConfigError, IfaceConfig
from ..ip import addr_add_args, run_ip


def configure_lo(cfg: IfaceConfig, *, dry_run: bool = False) -> None:
    """Ensure configured addresses are present on a loopback interface."""
    addrs = cfg.get_multi("addr")
    if not addrs:
        raise ConfigError(
            f"line {cfg.line_no}: iface lo {cfg.name!r} has no 'addr' entries"
        )

    for values in addrs:
        result = run_ip(addr_add_args(cfg.name, values), dry_run=dry_run, check=False)
        if result.returncode != 0:
            # Treat already-assigned addresses as idempotent success.
            if "File exists" in result.stderr:
                continue
            raise subprocess.CalledProcessError(
                result.returncode, result.args, result.stdout, result.stderr
            )

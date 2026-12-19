"""Minimal wrapper around iproute2 (`ip`)."""

from __future__ import annotations

import shlex
import subprocess


def run_ip(
    args: list[str], *, dry_run: bool = False, check: bool = True
) -> subprocess.CompletedProcess[str]:
    """Execute an iproute2 command, or print it when dry_run is enabled."""
    cmd = ["ip", *args]
    if dry_run:
        print("+", shlex.join(cmd))
        return subprocess.CompletedProcess(cmd, 0, "", "")

    return subprocess.run(
        cmd,
        check=check,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def addr_add_args(name: str, values: list[str]) -> list[str]:
    """Build arguments for `ip addr add <values...> dev <name>`."""
    return ["addr", "add", *values, "dev", name]

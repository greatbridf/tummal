"""Minimal wrapper around iproute2 (`ip`)."""

from __future__ import annotations

import ipaddress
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


def normalize_addr(addr: str) -> str:
    """Normalize an IPv4/IPv6 address or CIDR string for comparison."""
    try:
        return str(ipaddress.ip_interface(addr))
    except ValueError:
        return addr


def parse_ip_addr_output(output: str) -> set[str]:
    """Extract normalized interface addresses from `ip addr show` output."""
    addrs: set[str] = set()
    for line in output.splitlines():
        tokens = line.split()
        if len(tokens) >= 2 and tokens[0] in {"inet", "inet6"}:
            addrs.add(normalize_addr(tokens[1]))
    return addrs


def get_iface_addrs(name: str, *, dry_run: bool = False) -> set[str]:
    """Return the set of normalized IP addresses currently assigned to `name`."""
    if dry_run:
        return set()
    result = run_ip(["addr", "show", "dev", name], dry_run=False, check=True)
    return parse_ip_addr_output(result.stdout)

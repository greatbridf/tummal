"""Command-line interface for tummal."""

from __future__ import annotations

import argparse
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

from .config import ConfigError, parse_config
from .handlers import apply_config

DEFAULT_CONFIG = Path("/etc/tummal.conf")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tummal",
        description="Configure network interfaces and tunnels from a config file.",
    )
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        default=DEFAULT_CONFIG,
        metavar="FILE",
        help=f"path to config file (default: {DEFAULT_CONFIG})",
    )
    parser.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="print ip commands without executing them",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        interfaces = parse_config(args.config)
        if not args.dry_run and shutil.which("ip") is None:
            raise RuntimeError("'ip' command not found; please install iproute2")
        apply_config(interfaces, dry_run=args.dry_run)
    except ConfigError as exc:
        print(f"tummal: config error: {exc}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or "").strip()
        cmd = shlex.join(exc.cmd) if isinstance(exc.cmd, list) else str(exc.cmd)
        msg = f"command failed ({exc.returncode}): {cmd}"
        if detail:
            msg = f"{msg}: {detail}"
        print(f"tummal: {msg}", file=sys.stderr)
        return 1
    except Exception as exc:  # pragma: no cover - defensive top-level handler
        print(f"tummal: {exc}", file=sys.stderr)
        return 1

    return 0

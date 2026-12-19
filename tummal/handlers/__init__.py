"""Interface type handler registry and dispatcher."""

from __future__ import annotations

from typing import Callable

from ..config import ConfigError, IfaceConfig
from .gre import configure_gre
from .lo import configure_lo

Handler = Callable[..., None]

HANDLERS: dict[str, Handler] = {
    "lo": configure_lo,
    "gre": configure_gre,
}


def apply_config(interfaces: list[IfaceConfig], *, dry_run: bool = False) -> None:
    """Apply all parsed interface configurations."""
    for cfg in interfaces:
        handler = HANDLERS.get(cfg.iface_type)
        if handler is None:
            supported = ", ".join(sorted(HANDLERS))
            raise ConfigError(
                f"line {cfg.line_no}: unsupported iface type {cfg.iface_type!r} "
                f"(supported: {supported})"
            )
        handler(cfg, dry_run=dry_run)

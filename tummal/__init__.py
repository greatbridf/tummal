"""Tummal: simple declarative tunnel and interface configurator."""

from .config import ConfigError, IfaceConfig, parse_config
from .handlers import HANDLERS, apply_config

__all__ = [
    "ConfigError",
    "HANDLERS",
    "IfaceConfig",
    "apply_config",
    "parse_config",
]

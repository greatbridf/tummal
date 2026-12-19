"""Configuration file parser for tummal."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import shlex


class ConfigError(ValueError):
    """Raised when the configuration file contains invalid syntax or options."""


@dataclass
class IfaceConfig:
    iface_type: str
    name: str
    line_no: int
    options: dict[str, list[list[str]]] = field(default_factory=dict)

    def add_option(self, key: str, values: list[str]) -> None:
        self.options.setdefault(key, []).append(values)

    def get_single(self, key: str, *, required: bool = False) -> str | None:
        entries = self.options.get(key)
        if not entries:
            if required:
                raise ConfigError(
                    f"line {self.line_no}: iface {self.iface_type} {self.name!r} "
                    f"missing required option {key!r}"
                )
            return None
        if len(entries) > 1 or len(entries[-1]) != 1:
            raise ConfigError(
                f"line {self.line_no}: option {key!r} on iface {self.name!r} "
                "must be specified once with a single value"
            )
        return entries[-1][0]

    def get_multi(self, key: str) -> list[list[str]]:
        return self.options.get(key, [])


def parse_config(path: Path) -> list[IfaceConfig]:
    """Parse a tummal configuration file into interface definitions."""
    try:
        content = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"cannot read config {path}: {exc}") from exc

    interfaces: list[IfaceConfig] = []
    current: IfaceConfig | None = None

    for line_no, raw_line in enumerate(content.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        try:
            tokens = shlex.split(stripped, comments=True)
        except ValueError as exc:
            raise ConfigError(f"{path}:{line_no}: {exc}") from exc

        if not tokens:
            continue

        if tokens[0] == "iface":
            if len(tokens) != 3:
                raise ConfigError(
                    f"{path}:{line_no}: expected 'iface <type> <name>'"
                )
            current = IfaceConfig(iface_type=tokens[1], name=tokens[2], line_no=line_no)
            interfaces.append(current)
            continue

        if current is None:
            raise ConfigError(
                f"{path}:{line_no}: option {tokens[0]!r} outside of an 'iface' block"
            )

        if len(tokens) < 2:
            raise ConfigError(
                f"{path}:{line_no}: option {tokens[0]!r} requires a value"
            )

        current.add_option(tokens[0], tokens[1:])

    return interfaces

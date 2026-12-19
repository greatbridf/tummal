"""Allow running the package via `python3 -m tummal`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())

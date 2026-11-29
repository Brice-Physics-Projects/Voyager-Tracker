import os
from datetime import timedelta
from math import isfinite
from pathlib import Path
from typing import Final
from urllib.parse import urlsplit

DEFAULT_FRONTEND_ORIGIN: Final = "http://localhost:3000"
DEFAULT_CACHE_TTL_SECONDS: Final = 300.0
DEFAULT_CACHE_MAX_STALE_SECONDS: Final = 3600.0


def _normalize_origin(origin: str) -> str:
    origin = origin.strip().rstrip("/")
    parsed = urlsplit(origin)
    if (
        parsed.scheme not in ("http", "https")
        or not parsed.netloc
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
        or parsed.path
        or "*" in parsed.netloc
    ):
        raise ValueError(f"Invalid frontend origin: {origin}")
    return f"{parsed.scheme.lower()}://{parsed.netloc.lower()}"


def frontend_origins() -> tuple[str, ...]:
    raw = os.getenv("FRONTEND_ORIGIN", DEFAULT_FRONTEND_ORIGIN)
    origins = tuple(
        _normalize_origin(origin)
        for origin in raw.split(",")
        if origin.strip()
    )
    origins = tuple(dict.fromkeys(origins))
    return origins or (DEFAULT_FRONTEND_ORIGIN,)


def load_env_file(path: Path | None = None) -> None:
    if path is None:
        path = Path(__file__).resolve().parents[3] / ".env"
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(key, value)


def cache_setting(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = float(raw)
    except ValueError:
        return default
    if not isfinite(value) or value < 0:
        return default
    try:
        timedelta(seconds=value)
    except (OverflowError, ValueError):
        return default
    return value


load_env_file()

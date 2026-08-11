from datetime import datetime, timezone


def utcnow() -> datetime:
    """Return an aware UTC timestamp; centralized for deterministic tests."""
    return datetime.now(timezone.utc)


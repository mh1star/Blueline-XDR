from datetime import datetime, timezone

def now_utc() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(timezone.utc)

def to_iso_utc(dt: datetime) -> str:
    """Format timestamp as ISO-8601 UTC string."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()

def parse_to_utc(raw_str: str) -> datetime:
    """Parse generic datetime string and enforce UTC."""
    from dateutil import parser
    dt = parser.parse(raw_str)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)

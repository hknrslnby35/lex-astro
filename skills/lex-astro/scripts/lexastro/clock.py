"""Local civil time -> UT, using the bundled IANA time zone data."""
import datetime as dt
import os
from zoneinfo import ZoneInfo

from .errors import InputError

_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "zoneinfo")
_cache = {}
UTC = dt.timezone.utc
EPOCH = dt.datetime(2000, 1, 1, 12, tzinfo=UTC)
FIRST_YEAR, LAST_YEAR = 1900, 2100


def zone(name):
    """Bundled data is always used, so every operating system gives the same answer."""
    if name not in _cache:
        parts = str(name).split("/")
        if not all(p and p.replace("_", "").replace("-", "").replace("+", "").isalnum() for p in parts):
            raise InputError("unknown_timezone", f"Unknown time zone: {name}")
        try:
            with open(os.path.join(_DATA, *parts), "rb") as f:
                _cache[name] = ZoneInfo.from_file(f, key=name)
        except (OSError, ValueError):
            raise InputError("unknown_timezone", f"Unknown time zone: {name}") from None
    return _cache[name]


def parse_date(text):
    try:
        d = dt.date.fromisoformat(str(text))
    except ValueError:
        raise InputError("bad_date", f"Date must be YYYY-MM-DD: {text}") from None
    if not FIRST_YEAR <= d.year <= LAST_YEAR:
        raise InputError("date_out_of_range", f"Supported years are {FIRST_YEAR}-{LAST_YEAR}.")
    return d


def parse_time(text):
    try:
        h, m = str(text).split(":")[:2]
        return dt.time(int(h), int(m))
    except ValueError:
        raise InputError("bad_time", f"Time must be HH:MM: {text}") from None


def to_utc(date, time, tz, fold=None):
    """Return (utc datetime, warnings). Refuses to guess at clock changes."""
    z = zone(tz)
    early = dt.datetime.combine(date, time, tzinfo=z).replace(fold=0)
    late = early.replace(fold=1)
    warnings = []
    if early.utcoffset() != late.utcoffset():
        back = early.astimezone(UTC).astimezone(z).replace(tzinfo=None)
        if back != early.replace(tzinfo=None):
            raise InputError("nonexistent_time", "The clocks skipped this local time (daylight saving change).")
        if fold not in (0, 1):
            raise InputError("ambiguous_time", "The clocks showed this local time twice that day. "
                             "Set \"fold\" to 0 for the first occurrence or 1 for the second.")
    chosen = late if fold == 1 else early
    if date.year < 1970:
        warnings.append("time_zone_before_1970_less_certain")
    if chosen.tzname() == "LMT":
        warnings.append("local_mean_time_used")
    return chosen.astimezone(UTC), warnings


def days(utc):
    """Days since 2000-01-01 12:00 UT."""
    return (utc - EPOCH).total_seconds() / 86400.0


def from_days(d):
    return EPOCH + dt.timedelta(days=d)


def local_iso(d, tz):
    t = from_days(d) + dt.timedelta(seconds=30)
    return t.astimezone(zone(tz)).strftime("%Y-%m-%d %H:%M")

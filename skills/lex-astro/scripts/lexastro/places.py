"""Offline city lookup (GeoNames data, CC BY 4.0)."""
import os
import unicodedata

from . import clock
from .errors import InputError

_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "places.tsv")
_SPECIAL = str.maketrans({"ı": "i", "İ": "I", "ß": "ss", "ø": "o", "Ø": "O", "ł": "l", "Ł": "L"})


def key(s):
    s = unicodedata.normalize("NFKD", s.translate(_SPECIAL))
    return "".join(c for c in s if c.isalnum() and not unicodedata.combining(c)).lower()


def _rows():
    with open(_FILE, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("#"):
                yield line.rstrip("\n").split("\t")


def _place(r):
    return {"name": r[0], "country": r[1], "lat": float(r[3]), "lon": float(r[4]), "tz": r[5]}


def find(text):
    """All matches for 'City' or 'City, CC', largest first."""
    name, _, country = str(text).partition(",")
    k, country = key(name), country.strip().upper()
    exact, alias = [], []
    for r in _rows():
        if country and r[1] != country:
            continue
        if key(r[0]) == k:
            exact.append(r)
        elif k in r[7].split("|"):
            alias.append(r)
    hits = sorted(exact + alias, key=lambda r: -int(r[6]))
    return [dict(_place(r), population=int(r[6])) for r in hits]


def resolve(value):
    """Accept a city name or explicit {lat, lon, tz}. Never picks silently between similar cities."""
    if isinstance(value, dict):
        try:
            lat, lon, tz = float(value["lat"]), float(value["lon"]), value["tz"]
        except (KeyError, TypeError, ValueError):
            raise InputError("bad_place", "A place needs lat, lon and tz.") from None
        if not (abs(lat) <= 90 and abs(lon) <= 180):
            raise InputError("bad_place", "Latitude or longitude is out of range.")
        clock.zone(tz)
        return {"name": "coordinates", "country": None, "lat": lat, "lon": lon, "tz": tz}
    if not value:
        raise InputError("missing_place", "A city is needed.")
    hits = find(value)
    if not hits:
        raise InputError("place_not_found", "City not in the offline list. Use the nearest large city, or lat, lon and tz.")
    if len(hits) > 1 and hits[0]["population"] < 10 * hits[1]["population"]:
        raise InputError("ambiguous_place", "Several cities match. Add the country code, or give lat, lon and tz.",
                         candidates=[{k: h[k] for k in ("name", "country", "lat", "lon", "tz")} for h in hits[:8]])
    return {k: v for k, v in hits[0].items() if k != "population"}

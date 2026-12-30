"""Developer tool: save reference longitudes from NASA/JPL Horizons for the tests.

Usage: python tools/build_jpl_fixture.py tests/jpl_reference.json
"""
import json
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

DATES = [2415100.5, 2422222.25, 2430000.5, 2437777.75, 2443210.5, 2447892.0, 2451545.0, 2455555.5, 2461203.8, 2463000.5,
         2467890.5, 2474747.25, 2481234.5, 2488000.5]
BODIES = {"Sun": "10", "Moon": "301", "Mercury": "199", "Venus": "299", "Mars": "499", "Jupiter": "599", "Saturn": "699",
          "Uranus": "799", "Neptune": "899", "Pluto": "999", "Chiron": "DES=2002060;",
          "Ceres": "DES=2000001;", "Pallas": "DES=2000002;", "Juno": "DES=2000003;", "Vesta": "DES=2000004;",
          "Astraea": "DES=2000005;", "Themis": "DES=2000024;", "Justitia": "DES=2000269;", "Eris": "DES=2136199;"}


def fetch(item):
    name, code = item
    q = {"format": "text", "COMMAND": f"'{code}'", "OBJ_DATA": "NO", "EPHEM_TYPE": "OBSERVER", "CENTER": "'500@399'",
         "TLIST": " ".join(f"'{d}'" for d in DATES), "TLIST_TYPE": "JD", "TIME_TYPE": "TT", "QUANTITIES": "'31'",
         "CSV_FORMAT": "YES", "ANG_FORMAT": "DEG", "EXTRA_PREC": "YES", "CAL_FORMAT": "JD"}
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q)
    text = urllib.request.urlopen(url, timeout=60).read().decode()
    if "$$SOE" not in text:
        sys.exit(name + "\n" + text[:2000])
    rows = text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    return name, [round(float([c for c in r.split(",") if c.strip()][1]), 6) for r in rows]


with ThreadPoolExecutor(3) as pool:
    data = dict(pool.map(fetch, BODIES.items()))
with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
    json.dump({"source": "NASA/JPL Horizons, geocentric apparent ecliptic longitude of date", "jd_tt": DATES, "longitude": data}, f, indent=1)
print({k: v[:2] for k, v in data.items()})

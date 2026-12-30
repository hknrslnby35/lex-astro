"""Developer tool: build data/minor.json (asteroids and Eris) from NASA/JPL Horizons (public domain data).

Usage: python tools/build_minor.py skills/lex-astro/scripts/data/minor.json
"""
import json
import sys
import urllib.parse
import urllib.request

START, STOP = 2413300.5, 2488600.5  # TDB; about 1895-2101
# name: (SPK id, step in days). Main-belt bodies curve faster and need a finer grid.
BODIES = {"Ceres": (2000001, 50), "Pallas": (2000002, 50), "Juno": (2000003, 50), "Vesta": (2000004, 50),
          "Astraea": (2000005, 50), "Themis": (2000024, 50), "Justitia": (2000269, 50), "Eris": (2136199, 300)}


def fetch(code, step):
    q = {"format": "text", "COMMAND": f"'DES={code};'", "OBJ_DATA": "NO", "EPHEM_TYPE": "VECTORS", "CENTER": "'500@10'",
         "START_TIME": f"'JD{START}'", "STOP_TIME": f"'JD{STOP}'", "STEP_SIZE": f"'{step}d'", "REF_PLANE": "FRAME",
         "OUT_UNITS": "AU-D", "VEC_TABLE": "2", "VEC_LABELS": "NO", "CSV_FORMAT": "YES"}
    text = urllib.request.urlopen("https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q), timeout=120).read().decode()
    if "$$SOE" not in text:
        sys.exit(text[:3000])
    print([line for line in text.splitlines() if "Target body" in line])
    rows = [r.split(",") for r in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    assert all(float(b[0]) - float(a[0]) == step for a, b in zip(rows, rows[1:]))
    return float(rows[0][0]) - 2451545.0, [[round(float(x), 7 if i < 3 else 9) for i, x in enumerate(r[2:8])] for r in rows]


parts = []
for name, (code, step) in BODIES.items():
    start, states = fetch(code, step)
    parts.append(f'"{name}": {{"start_tt": {start}, "step_days": {step}, "states": [\n'
                 + ",\n".join(json.dumps(s, separators=(",", ":")) for s in states) + "\n]}")
with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
    f.write('{"source": "NASA/JPL Horizons, heliocentric ICRF, au and au/day, TDB",\n' + ",\n".join(parts) + "}\n")

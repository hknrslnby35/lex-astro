"""Developer tool: build data/chiron.json from NASA/JPL Horizons (public domain data).

Usage: python tools/build_chiron.py <output.json>
"""
import json
import sys
import urllib.parse
import urllib.request

START, STOP, STEP = 2413300.5, 2488600.5, 100  # TDB; about 1895-2101
q = {"format": "text", "COMMAND": "'DES=2002060;'", "OBJ_DATA": "NO", "EPHEM_TYPE": "VECTORS", "CENTER": "'500@10'",
     "START_TIME": f"'JD{START}'", "STOP_TIME": f"'JD{STOP}'", "STEP_SIZE": f"'{STEP}d'", "REF_PLANE": "FRAME",
     "OUT_UNITS": "AU-D", "VEC_TABLE": "2", "VEC_LABELS": "NO", "CSV_FORMAT": "YES"}
text = urllib.request.urlopen("https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q), timeout=60).read().decode()
if "$$SOE" not in text:
    sys.exit(text[:3000])
rows = [r.split(",") for r in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
assert all(float(b[0]) - float(a[0]) == STEP for a, b in zip(rows, rows[1:]))
states = [[round(float(x), 9 if i < 3 else 12) for i, x in enumerate(r[2:8])] for r in rows]
with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
    f.write('{"source": "NASA/JPL Horizons, 2060 Chiron, heliocentric ICRF, au and au/day, TDB",\n')
    f.write(f' "start_tt": {float(rows[0][0]) - 2451545.0}, "step_days": {STEP}, "states": [\n')
    f.write(",\n".join(json.dumps(s) for s in states) + "\n]}\n")
print(len(states), "states; header:", [line for line in text.splitlines() if "Target body" in line])

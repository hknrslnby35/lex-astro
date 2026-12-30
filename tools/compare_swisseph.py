"""Developer check: compare the engine with Swiss Ephemeris (pip install pyswisseph).

pyswisseph is AGPL, is used only here, and is never shipped with the skill.
Prints the largest differences in arcseconds and fails above the limits.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "lex-astro", "scripts"))
import swisseph as swe

from lexastro import clock, houses, sky

rnd = random.Random(20261230)
IDS = {b: i for i, b in enumerate(sky.PLANETS)}
IDS.update(NorthNode=swe.MEAN_NODE, TrueNode=swe.TRUE_NODE, Lilith=swe.MEAN_APOG)
CODES = {"placidus": b"P", "regiomontanus": b"R", "porphyry": b"O", "equal": b"E", "whole_sign": b"W"}
# The two libraries predict the slowing of Earth's rotation differently after about 2050,
# which moves the fast Moon (and only the Moon) by up to about 70 arcseconds in 2100.
LIMITS = {"body": 30.0, "Moon": 80.0, "TrueNode": 600.0, "houses": 10.0, "speed": 0.01}
worst, speed_worst, house_worst = {}, {}, {}
for _ in range(400):
    d = rnd.uniform(-36524, 36889)  # 1900-2100
    jd = d + 2451545.0
    for b, i in IDS.items():
        r = swe.calc_ut(jd, i, swe.FLG_MOSEPH | swe.FLG_SPEED)[0]
        worst[b] = max(worst.get(b, 0), abs(sky.diff(sky.lon(b, d), r[0])) * 3600)
        if b != "TrueNode":
            speed_worst[b] = max(speed_worst.get(b, 0), abs(sky.speed(b, d) - r[3]))
    lat, lon = rnd.uniform(-66, 66), rnd.uniform(-180, 180)
    for name, code in CODES.items():
        c, a = swe.houses(jd, lat, lon, code)
        used, mine, asc, mc = houses.cusps(name, sky.ramc(d, lon), lat, sky.obliquity(d))
        gap = max(abs(sky.diff(x, y)) for x, y in zip(list(mine) + [asc, mc], list(c) + [a[0], a[1]])) * 3600
        if gap > house_worst.get(name, (0,))[0]:
            house_worst[name] = (gap, round(lat, 1))
print("longitude, arcsec:", {k: round(v, 1) for k, v in worst.items()})
print("speed, deg/day:   ", {k: round(v, 5) for k, v in speed_worst.items()})
print("houses, arcsec:   ", {k: (round(v[0], 1), v[1]) for k, v in house_worst.items()})
polar = houses.cusps("placidus", 100.0, 69.6, 23.44)[0]
print("polar fallback:   ", polar)
bad = [k for k, v in worst.items() if v > LIMITS.get(k, LIMITS["body"])]
bad += [k for k, v in speed_worst.items() if v > LIMITS["speed"]]
bad += [k for k, v in house_worst.items() if v[0] > LIMITS["houses"]]
print("FAILED: " + ", ".join(bad) if bad else "OK")
sys.exit(bool(bad))

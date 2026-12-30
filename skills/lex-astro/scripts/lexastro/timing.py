"""Transits, progressions, solar arc, profections and solar returns to a root chart."""
import datetime as dt

from . import clock, dignity, houses, sky
from .chart import ASPECTS, aspect_list, build, fmt, sign
from .errors import InputError
from .sky import diff, norm

MAX_DAYS = 800
YEAR = 365.24219
SLOW = ("Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto")
_NAME = dict(ASPECTS)
_ANGLES = (0, 60, 90, 120, 180, 240, 270, 300)


def window(spec, tz):
    a, b = clock.parse_date(spec.get("from")), clock.parse_date(spec.get("to", spec.get("from")))
    if b < a:
        raise InputError("bad_window", "The window ends before it starts.")
    if (b - a).days > MAX_DAYS:
        raise InputError("window_too_long", f"A window may cover at most {MAX_DAYS} days.")
    z = clock.zone(tz)
    lo = clock.days(dt.datetime.combine(a, dt.time(), tzinfo=z))
    hi = clock.days(dt.datetime.combine(b, dt.time(23, 59), tzinfo=z))
    return lo, hi


def movers(span):
    out = SLOW + (("Chiron",) if sky.has_chiron() else ()) + ("NorthNode",)
    if span <= 100:
        out = ("Sun",) + out
    if span <= 45:
        out = ("Mercury", "Venus") + out
    if span <= 8:
        out = ("Moon",) + out
    return out


def transits(targets, lo, hi, tz, focus=None):
    """Exact hits, near misses at stations, stations, sign changes and eclipses."""
    span = hi - lo
    if focus:
        if not isinstance(focus, list) or set(focus) - set(targets):
            raise InputError("bad_focus", "focus must list points of the root chart.", available=sorted(targets))
        targets = {k: targets[k] for k in focus}
    targets = {k: v for k, v in targets.items() if k != "SouthNode"}
    hits, stations, ingresses = [], [], []
    for body in movers(span):
        step = 0.1 if body == "Moon" else 1.0 if span > 8 else 0.25
        n = max(2, int(span / step) + 1)
        grid = [lo + span * i / n for i in range(n + 1)]
        lons = [sky.lon(body, x) for x in grid]
        for name, target in targets.items():
            for angle in _ANGLES:
                goal = target + angle
                label = _NAME[min(angle, 360 - angle)]
                f = [diff(x, goal) for x in lons]
                for i in range(n):
                    if (f[i] < 0) != (f[i + 1] < 0) and abs(f[i] - f[i + 1]) < 90:
                        t = sky.root(lambda x: diff(sky.lon(body, x), goal), grid[i], grid[i + 1], 1e-3)
                        hits.append((t, {"transit": body, "aspect": label, "root_point": name, "exact": True,
                                         "retrograde": f[i] > f[i + 1]}))
                    elif 0 < i and abs(f[i]) <= 1 and abs(f[i]) < abs(f[i - 1]) and abs(f[i]) <= abs(f[i + 1]) \
                            and f[i - 1] * f[i + 1] > 0 and f[i] * f[i + 1] > 0 and (f[i] - f[i - 1]) * (f[i + 1] - f[i]) < 0:
                        hits.append((grid[i], {"transit": body, "aspect": label, "root_point": name,
                                               "exact": False, "closest_orb": round(abs(f[i]), 2)}))
        for i in range(n):
            if sign(lons[i]) != sign(lons[i + 1]):
                forward = diff(lons[i + 1], lons[i]) > 0
                edge = (lons[i + 1] if forward else lons[i]) // 30 * 30
                t = sky.root(lambda x: diff(sky.lon(body, x), edge), grid[i], grid[i + 1], 1e-3)
                ingresses.append((t, {"body": body, "enters": sign(edge + (1 if forward else -1))}))
        if body not in ("Sun", "Moon", "NorthNode"):
            v = [sky.speed(body, x) for x in grid]
            for i in range(n):
                if (v[i] < 0) != (v[i + 1] < 0):
                    t = sky.root(lambda x: sky.speed(body, x), grid[i], grid[i + 1], 1e-2)
                    stations.append((t, {"body": body, "turns": "retrograde" if v[i] > 0 else "direct",
                                         "position": fmt(sky.lon(body, t))}))
    ecl = []
    for t, luminary, kind in sky.eclipses(lo, hi):
        place = sky.lon("Sun" if luminary == "solar" else "Moon", t)
        near = [k for k, x in targets.items() if min(abs(diff(place, x)), abs(diff(place + 180, x))) <= 3]
        ecl.append((t, {"type": luminary, "kind": kind, "position": fmt(place), "near_root_points": near}))

    def dated(rows):
        return [dict(date=clock.local_iso(t, tz), **r) for t, r in sorted(rows, key=lambda x: x[0])]
    return {"timezone": tz, "from": clock.local_iso(lo, tz), "to": clock.local_iso(hi, tz), "moving_bodies": list(movers(span)),
            "aspects_to_root": dated(hits), "stations": dated(stations), "sign_changes": dated(ingresses), "eclipses": dated(ecl)}


def _directed(points, lons):
    rows = aspect_list({k: (v, None) for k, v in points.items()}, {k: (v, None) for k, v in lons.items()}, orb=1.0)
    return [{"moved": r["a"], "aspect": r["aspect"], "root_point": r["b"], "orb": r["orb"]} for r in rows]


def long_term(root_utc, place, target_date, lons, exact, system):
    """Day-for-a-year methods. Only meaningful once the root chart is at least a year old."""
    d0 = clock.days(root_utc)
    noon = clock.days(dt.datetime.combine(target_date, dt.time(12), tzinfo=clock.zone(place["tz"])))
    age = (noon - d0) / YEAR
    if age < 1.0:
        return {"skipped": "root_chart_younger_than_one_year"}
    names = ("Sun", "Moon", "Mercury", "Venus", "Mars") if exact else ("Sun", "Mercury", "Venus", "Mars")
    out = {"target_date": target_date.isoformat(), "age_years": round(age, 2)}
    for label, d in (("secondary_progression", d0 + age), ("converse_progression", d0 - age)):
        p = {b: sky.lon(b, d) for b in names}
        out[label] = {"positions": {k: fmt(v) for k, v in p.items()}, "aspects_to_root": _directed(p, lons)}
    arc = norm(sky.lon("Sun", d0 + age) - sky.lon("Sun", d0))
    base = {k: v for k, v in lons.items() if k not in ("NorthNode", "SouthNode", "Fortune")}
    out["solar_arc"] = {"arc": round(arc, 3), "aspects_to_root": _directed({k: norm(v + arc) for k, v in base.items()}, lons)}
    if exact:
        z = clock.zone(place["tz"])
        born = root_utc.astimezone(z).date()
        years = target_date.year - born.year - ((target_date.month, target_date.day) < (born.month, born.day))
        s = (int(lons["Asc"] // 30) + years) % 12
        out["annual_profection"] = {"completed_years": years, "house": years % 12 + 1, "sign": dignity.SIGNS[s],
                                    "lord_of_year": dignity.RULERS[s]}
        sun0 = lons["Sun"]
        guess = noon - norm(sky.lon("Sun", noon) - sun0) / 360.0 * YEAR
        t = sky.root(lambda x: diff(sky.lon("Sun", x), sun0), guess - 4, guess + 4, 1e-6)
        ret, _ = build(clock.from_days(t), place, system, extras=False)
        out["solar_return"] = dict(ret, place=place["name"], local=clock.local_iso(t, place["tz"]))
    return out


def relocate(root_utc, place, lons, system):
    """Same moment seen from another city: planets stay, angles and houses change."""
    d = clock.days(root_utc)
    used, cusps, asc, mc = houses.cusps(system, sky.ramc(d, place["lon"]), place["lat"], sky.obliquity(d))
    planets = {k: v for k, v in lons.items() if k not in ("Asc", "MC", "Fortune")}
    near = [{"body": k, "angle": n, "orb": round(abs(diff(v, a)), 2)} for k, v in planets.items()
            for n, a in (("Asc", asc), ("MC", mc), ("Dsc", asc + 180), ("IC", mc + 180)) if abs(diff(v, a)) <= 5]
    return {"place": place, "house_system": used, "angles": {"Asc": fmt(asc), "MC": fmt(mc)},
            "house_cusps": [{"house": i + 1, "position": fmt(c), "ruler": dignity.RULERS[int(norm(c) // 30) % 12]} for i, c in enumerate(cusps)],
            "houses": {k: houses.house_of(v, cusps) for k, v in planets.items()}, "bodies_near_angles": near}

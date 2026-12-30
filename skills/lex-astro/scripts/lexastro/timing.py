"""Transits, progressions, solar arc, profections and solar returns to a root chart."""
import datetime as dt

from . import clock, dignity, houses, sky
from .chart import ASPECTS, aspect_list, build, fmt, sign
from .errors import InputError
from .sky import diff, norm

MAX_DAYS = 800
YEAR = 365.24219
MONTH = 27.321582  # tropical month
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


def movers(span, focused=False):
    """Fast bodies are left out of long windows; naming focus points keeps the list short enough to add them."""
    out = SLOW + (("Chiron",) if sky.has_chiron() else ()) + ("NorthNode",)
    if span <= 100:
        out = ("Sun",) + out
    if span <= (100 if focused else 45):
        out = ("Mercury", "Venus") + out
    if span <= 8:
        out = ("Moon",) + out
    return out


def _spans(body, name, f, grid, label):
    """Stretches where a slow transit stays within one degree."""
    out, begin = [], None
    for i, gap in enumerate(f):
        if abs(gap) <= 1 and begin is None:
            begin = i
        if begin is not None and (abs(gap) > 1 or i == len(f) - 1):
            row = {"transit": body, "aspect": label, "root_point": name, "until": grid[i]}
            row.update({k: True for k, v in (("already_active", begin == 0), ("still_active", abs(gap) <= 1)) if v})
            out.append((grid[begin], row))
            begin = None
    return out


def transits(targets, lo, hi, tz, focus=None, cusps=None):
    """Exact hits, near misses at stations, active spans, house changes, lunations, stations, sign changes, eclipses."""
    span = hi - lo
    if focus:
        if not isinstance(focus, list) or set(focus) - set(targets):
            raise InputError("bad_focus", "focus must list points of the root chart.", available=sorted(targets))
        targets = {k: targets[k] for k in focus}
    targets = {k: v for k, v in targets.items() if k != "SouthNode"}
    hits, stations, ingresses, active, moves, tracks = [], [], [], [], [], {}
    group = movers(span, bool(focus))
    for body in group:
        step = 0.1 if body == "Moon" else 1.0 if span > 8 else 0.25
        n = max(2, int(span / step) + 1)
        grid = [lo + span * i / n for i in range(n + 1)]
        lons = [sky.lon(body, x) for x in grid]
        if body in SLOW:
            tracks[body] = lons
        if cusps and body in SLOW + ("Sun",):
            seat = [houses.house_of(x, cusps) for x in lons]
            moves += [(grid[i + 1], {"body": body, "enters_house": seat[i + 1], "from_house": seat[i]})
                      for i in range(n) if seat[i] != seat[i + 1]]
        for name, target in targets.items():
            for angle in _ANGLES:
                goal = target + angle
                label = _NAME[min(angle, 360 - angle)]
                f = [diff(x, goal) for x in lons]
                if body in SLOW + ("Chiron", "NorthNode"):
                    active += _spans(body, name, f, grid, label)
                for i in range(n):
                    if (f[i] < 0) != (f[i + 1] < 0) and abs(f[i] - f[i + 1]) < 90:
                        t = sky.root(lambda x: diff(sky.lon(body, x), goal), grid[i], grid[i + 1], 1e-3)
                        hit = {"transit": body, "aspect": label, "root_point": name}
                        if f[i] > f[i + 1]:
                            hit["retrograde"] = True
                        hits.append((t, hit))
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
    sky_rows, names = [], list(tracks)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for angle in _ANGLES:
                f = [diff(x, y + angle) for x, y in zip(tracks[a], tracks[b])]
                for j in range(len(f) - 1):
                    if (f[j] < 0) != (f[j + 1] < 0) and abs(f[j] - f[j + 1]) < 90:
                        t = sky.root(lambda x: diff(sky.lon(a, x), sky.lon(b, x) + angle), grid[j], grid[j + 1], 1e-3)
                        sky_rows.append((t, {"a": a, "b": b, "aspect": _NAME[min(angle, 360 - angle)]}))
    moons = []
    for t, phase in sky.lunations(lo, hi):
        spot = sky.lon("Moon", t)
        near = [k for k, x in targets.items() if min(abs(diff(spot, x)), abs(diff(spot + 180, x))) <= 2]
        row = {"phase": phase, "position": fmt(spot), "near_root_points": near}
        if cusps:
            row["house"] = houses.house_of(spot, cusps)
        moons.append((t, row))
    ecl = []
    for t, luminary, kind in sky.eclipses(lo, hi):
        place = sky.lon("Sun" if luminary == "solar" else "Moon", t)
        near = [k for k, x in targets.items() if min(abs(diff(place, x)), abs(diff(place + 180, x))) <= 3]
        ecl.append((t, {"type": luminary, "kind": kind, "position": fmt(place), "near_root_points": near}))

    def dated(rows):
        return [dict(date=clock.local_iso(t, tz), **r) for t, r in sorted(rows, key=lambda x: x[0])]
    return {"timezone": tz, "from": clock.local_iso(lo, tz), "to": clock.local_iso(hi, tz), "moving_bodies": list(group),
            "aspects_to_root": dated(hits), "active_spans": [dict(r, date=r["date"][:10], until=clock.local_iso(r["until"], tz)[:10]) for r in dated(active)],
            "house_changes": dated(moves), "sky_aspects": dated(sky_rows), "lunations": dated(moons), "stations": dated(stations), "sign_changes": dated(ingresses), "eclipses": dated(ecl)}


def _directed(points, lons):
    rows = aspect_list({k: (v, None) for k, v in points.items()}, {k: (v, None) for k, v in lons.items()}, orb=1.0)
    return [{"moved": r["a"], "aspect": r["aspect"], "root_point": r["b"], "orb": r["orb"]} for r in rows]


def long_term(root_utc, place, target_date, lons, exact, system):
    """Forward and backward symbolic timing for one target date.

    Secondary (a day for a year), solar arc and annual profection need a chart at least a year old.
    Tertiary (a day for a lunar month), minor (a lunar month for a year), converse transits and
    monthly profection also speak for young charts, which most proceedings are.
    """
    d0 = clock.days(root_utc)
    noon = clock.days(dt.datetime.combine(target_date, dt.time(12), tzinfo=clock.zone(place["tz"])))
    elapsed = noon - d0
    if elapsed < 14:
        return {"skipped": "target_less_than_two_weeks_after_root"}
    age = elapsed / YEAR
    names = ("Sun", "Moon", "Mercury", "Venus", "Mars") if exact else ("Sun", "Mercury", "Venus", "Mars")
    out = {"target_date": target_date.isoformat(), "age_years": round(age, 2)}

    def moved(d, group=names):
        p = {b: sky.lon(b, d) for b in group}
        return {"positions": {k: fmt(v) for k, v in p.items()}, "aspects_to_root": _directed(p, lons)}
    methods = [("tertiary", elapsed / MONTH), ("minor", age * MONTH)]
    if age >= 1:
        methods.insert(0, ("secondary", age))
    for label, shift in methods:
        for way, d in (("progression", d0 + shift), ("converse", d0 - shift)):
            if in_range(d):
                out[f"{label}_{way}"] = moved(d)
    if in_range(d0 - elapsed):
        out["converse_transits"] = dict(moved(d0 - elapsed, SLOW), mirror_date=clock.local_iso(d0 - elapsed, place["tz"]))
    base = {k: v for k, v in lons.items() if k not in ("NorthNode", "SouthNode", "Fortune")}
    if age >= 1:
        for label, d in (("solar_arc", d0 + age), ("converse_solar_arc", d0 - age)):
            arc = diff(sky.lon("Sun", d), sky.lon("Sun", d0))
            out[label] = {"arc": round(arc, 3), "aspects_to_root": _directed({k: norm(v + arc) for k, v in base.items()}, lons)}
    if exact:
        z = clock.zone(place["tz"])
        born = root_utc.astimezone(z).date()
        months = (target_date.year - born.year) * 12 + target_date.month - born.month - (target_date.day < born.day)
        years, rest = divmod(months, 12)

        def profected(steps):
            s = (int(lons["Asc"] // 30) + steps) % 12
            return s, steps % 12 + 1
        s, h = profected(years)
        out["annual_profection"] = {"completed_years": years, "house": h, "sign": dignity.SIGNS[s], "lord_of_year": dignity.RULERS[s]}
        s, h = profected(years + rest)
        out["monthly_profection"] = {"completed_months": rest, "house": h, "sign": dignity.SIGNS[s], "lord_of_month": dignity.RULERS[s]}
        if age >= 1:
            sun0 = lons["Sun"]
            guess = noon - norm(sky.lon("Sun", noon) - sun0) / 360.0 * YEAR
            t = sky.root(lambda x: diff(sky.lon("Sun", x), sun0), guess - 4, guess + 4, 1e-6)
            out["solar_return"] = _return(t, place, system)
        moon0 = lons["Moon"]
        x = noon - 28.0
        while x < noon:  # last lunar return before the target date
            if diff(sky.lon("Moon", x), moon0) < 0 <= diff(sky.lon("Moon", x + .5), moon0) and x + .5 <= noon:
                t = sky.root(lambda y: diff(sky.lon("Moon", y), moon0), x, x + .5, 1e-6)
                out["lunar_return"] = _return(t, place, system)
            x += .5
    return out


def _return(t, place, system):
    ret, _ = build(clock.from_days(t), place, system, extras=False)
    ret["aspects"] = [a for a in ret["aspects"] if a["orb"] <= 2]
    del ret["house_cusps"]
    ret["bodies"] = {k: {"position": v["position"], "house": v["house"]} for k, v in ret["bodies"].items() if k != "TrueNode"}
    return dict(ret, place=place["name"], local=clock.local_iso(t, place["tz"]))


def in_range(d):
    return -36524.5 <= d <= 36889.5  # 1900-2100, the span of the bundled data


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

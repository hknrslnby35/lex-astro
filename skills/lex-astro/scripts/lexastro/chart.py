"""Charts for one moment, and honest charts for a time range."""
import datetime as dt
import math

from . import clock, dignity, houses, places, sky
from .errors import InputError
from .sky import CLASSICAL, PLANETS, diff, norm

ASPECTS = ((0, "conjunction"), (60, "sextile"), (90, "square"), (120, "trine"), (180, "opposition"))
ORB = {"Sun": 15, "Moon": 12, "Mercury": 7, "Venus": 7, "Mars": 8, "Jupiter": 9, "Saturn": 9,
       "Uranus": 5, "Neptune": 5, "Pluto": 5, "Asc": 5, "MC": 5}
POINT_ORB = 2.0  # nodes, Chiron, Lilith and Fortune only count when close
KINDS = ("event", "question", "birth")


def bodies():
    return PLANETS + ("NorthNode", "SouthNode", "TrueNode", "Lilith") + (("Chiron",) if sky.has_chiron() else ())


def fmt(lon):
    m = int(math.floor(norm(lon) * 60 + 0.5)) % 21600
    return f"{(m // 60) % 30}\u00b0{m % 60:02d}' {dignity.SIGNS[m // 1800]}"


def sign(lon):
    return dignity.SIGNS[int(norm(lon) // 30) % 12]


def moment(spec, now=None):
    """Turn user input into a UT interval. precision: exact, range or unknown."""
    if not isinstance(spec, dict):
        raise InputError("bad_moment", "A moment needs date, time and place.")
    kind = spec.get("kind", "event")
    if kind not in KINDS:
        raise InputError("bad_kind", f"kind must be one of {', '.join(KINDS)}.")
    place = places.resolve(spec.get("place"))
    if spec.get("date") == "now":
        t = (now or dt.datetime.now(clock.UTC)).replace(second=0, microsecond=0)
        return {"kind": kind, "place": place, "precision": "exact", "utc": (t, t), "warnings": []}
    date = clock.parse_date(spec.get("date"))
    time = spec.get("time")
    if time is None:
        precision, pair = "unknown", None
        a, w = _day_edge(date, place["tz"])
        b, _ = _day_edge(date + dt.timedelta(days=1), place["tz"])
        pair = (a, b - dt.timedelta(minutes=1))
    elif isinstance(time, (list, tuple)):
        if len(time) != 2:
            raise InputError("bad_time", "A time range needs a start and an end.")
        precision = "range"
        a, w = clock.to_utc(date, clock.parse_time(time[0]), place["tz"], spec.get("fold"))
        b, _ = clock.to_utc(date, clock.parse_time(time[1]), place["tz"], spec.get("fold"))
        if b <= a:
            raise InputError("bad_time", "The end of the range must be later than its start.")
        pair = (a, b)
    else:
        precision = "exact"
        a, w = clock.to_utc(date, clock.parse_time(time), place["tz"], spec.get("fold"))
        pair = (a, a)
    return {"kind": kind, "place": place, "precision": precision, "utc": pair, "warnings": w}


def _day_edge(date, tz):
    for minute in range(0, 181, 30):  # some zones change their clocks at midnight
        try:
            return clock.to_utc(date, dt.time(minute // 60, minute % 60), tz, 0)
        except InputError as e:
            if e.code != "nonexistent_time":
                raise
    raise InputError("nonexistent_time", "This date does not exist in that time zone.")


def _pair_orb(a, b):
    if a in ORB and b in ORB:
        return (ORB[a] + ORB[b]) / 2.0
    return POINT_ORB


def aspect_list(first, second=None, orb=None):
    """Aspects inside one set of {name: (lon, speed)} or between two sets."""
    out = []
    names = list(first)
    for i, a in enumerate(names):
        for b in (names[i + 1:] if second is None else second):
            if second is None and {a, b} in ({"NorthNode", "SouthNode"}, {"Asc", "MC"}):
                continue
            la, va = first[a]
            lb, vb = (first if second is None else second)[b]
            sep = diff(la, lb)
            for angle, name in ASPECTS:
                gap = abs(sep) - angle
                if abs(gap) <= (orb if orb is not None else _pair_orb(a, b)):
                    item = {"a": a, "b": b, "aspect": name, "orb": round(abs(gap), 2)}
                    if va is not None and vb is not None:
                        rate = (va - vb) * (1 if sep >= 0 else -1) * (1 if gap >= 0 else -1)
                        item["phase"] = "applying" if rate < 0 else "separating"
                    out.append(item)
    return sorted(out, key=lambda x: x["orb"])


def void_of_course(d):
    """(is void, next perfecting aspect, UT when the Moon leaves its sign). Classical planets only."""
    start = sky.lon("Moon", d)
    left = 30.0 - start % 30.0
    leave = sky.root(lambda x: diff(sky.lon("Moon", x), start) - left, d, d + 3.0)
    best = None
    steps = max(2, int((leave - d) / 0.125) + 1)
    grid = [d + (leave - d) * i / steps for i in range(steps + 1)]
    moon = [sky.lon("Moon", x) for x in grid]
    for p in CLASSICAL:
        if p == "Moon":
            continue
        other = [sky.lon(p, x) for x in grid]
        for angle in (0, 60, 90, 120, 180, 240, 270, 300):
            vals = [diff(m, o + angle) for m, o in zip(moon, other)]
            for i in range(steps):
                if vals[i] < 0 <= vals[i + 1] and vals[i + 1] - vals[i] < 90:
                    t = sky.root(lambda x: diff(sky.lon("Moon", x), sky.lon(p, x) + angle), grid[i], grid[i + 1], 1e-4)
                    if best is None or t < best[0]:
                        best = (t, p, dict(ASPECTS)[min(angle, 360 - angle)])
                    break
    return best is None, best, leave


def planetary_hour(d, place):
    """Unequal planetary hour and day rulers, or None where the Sun does not rise or set."""
    day = sky.sun_altitude(d, place["lat"], place["lon"]) > -0.8333
    start = sky.rise_or_set(d, place["lat"], place["lon"], day, back=True)
    end = sky.rise_or_set(d, place["lat"], place["lon"], not day)
    dawn = start if day or start is None else sky.rise_or_set(start, place["lat"], place["lon"], True, back=True)
    if None in (start, end, dawn) or end - start > 1.0:
        return None
    n = min(11, int((d - start) / ((end - start) / 12.0))) + (0 if day else 12)
    weekday = clock.from_days(dawn).astimezone(clock.zone(place["tz"])).weekday()
    ruler = ("Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Sun")[weekday]
    first = dignity.CHALDEAN.index(ruler)
    return {"day_ruler": ruler, "hour_ruler": dignity.CHALDEAN[(first + n) % 7], "hour": n + 1}


def positions(d):
    return {b: (sky.lon(b, d), sky.speed(b, d)) for b in bodies()}


def solar_condition(name, lon, sun):
    if name in ("Sun", "Moon") or name not in CLASSICAL:
        return None
    gap = abs(diff(lon, sun))
    return "cazimi" if gap <= 17 / 60 else "combust" if gap <= 8.5 else "under_beams" if gap <= 17 else None


def build(utc, place, system, extras=True):
    """Full chart for an exact moment."""
    d = clock.days(utc)
    pos = positions(d)
    used, cusps, asc, mc = houses.cusps(system, sky.ramc(d, place["lon"]), place["lat"], sky.obliquity(d))
    day = sky.sun_altitude(d, place["lat"], place["lon"]) > -0.8333
    fortune = norm(asc + (diff(pos["Moon"][0], pos["Sun"][0]) if day else diff(pos["Sun"][0], pos["Moon"][0])))
    table = {}
    for name, (lon, speed) in list(pos.items()) + [("Fortune", (fortune, None))]:
        row = {"position": fmt(lon), "longitude": round(lon, 4), "house": houses.house_of(lon, cusps)}
        if name in PLANETS + ("Chiron",) and name not in ("Sun", "Moon"):
            row["retrograde"] = speed < 0
        if name in CLASSICAL:
            row["dignity"] = dignity.of(name, lon, day)
            cond = solar_condition(name, lon, pos["Sun"][0])
            if cond:
                row["solar_condition"] = cond
        table[name] = row
    points = {k: v for k, v in pos.items() if k != "TrueNode"}
    points.update(Asc=(asc, None), MC=(mc, None), Fortune=(fortune, None))
    result = {
        "utc": utc.strftime("%Y-%m-%d %H:%M"),
        "house_system": used,
        "angles": {"Asc": fmt(asc), "MC": fmt(mc)},
        "house_cusps": [{"house": i + 1, "position": fmt(c), "ruler": dignity.RULERS[int(norm(c) // 30) % 12]}
                        for i, c in enumerate(cusps)],
        "day_chart": day,
        "bodies": table,
        "aspects": aspect_list(points),
    }
    if used != system:
        result["note"] = "polar_latitude_whole_sign_used"
    if extras:
        void, nxt, leave = void_of_course(d)
        moon = {"void_of_course": void, "leaves_sign": clock.local_iso(leave, place["tz"])}
        if nxt:
            moon["next_aspect"] = {"planet": nxt[1], "aspect": nxt[2], "exact": clock.local_iso(nxt[0], place["tz"])}
        moon["via_combusta"] = 195.0 <= pos["Moon"][0] <= 225.0
        result["moon"] = moon
        result["planetary_hour"] = planetary_hour(d, place)
    return result, {k: v[0] for k, v in points.items()}


def default_system(kind):
    return "regiomontanus" if kind == "question" else "placidus"


def question_checks(result, lons):
    """Traditional cautions for a question chart. They are cautions, not a verdict."""
    out, deg = [], lons["Asc"] % 30
    if deg < 3:
        out.append("early_ascendant")
    if deg >= 27:
        out.append("late_ascendant")
    if result["moon"]["void_of_course"]:
        out.append("moon_void_of_course")
    if result["moon"]["via_combusta"]:
        out.append("moon_via_combusta")
    return out


def compute(m, system=None):
    """Chart for a moment. Imprecise times only report what holds for the whole interval."""
    system = system or default_system(m["kind"])
    first, second = m["utc"]
    base = {"kind": m["kind"], "place": m["place"], "time_precision": m["precision"], "warnings": m["warnings"]}
    if m["precision"] == "exact":
        result, lons = build(first, m["place"], system)
        if m["kind"] == "question":
            result["question_cautions"] = question_checks(result, lons)
        return dict(base, **result), lons
    days = [clock.days(first), clock.days(second)]
    count = max(2, int((days[1] - days[0]) * 24) + 1)
    samples = [positions(days[0] + (days[1] - days[0]) * i / count) for i in range(count + 1)]
    table = {}
    for name in samples[0]:
        lon0, lon1 = samples[0][name][0], samples[-1][name][0]
        signs = [s for i, s in enumerate(sign(x[name][0]) for x in samples) if i == 0 or s != sign(samples[i - 1][name][0])]
        row = {"from": fmt(lon0), "to": fmt(lon1), "sign": signs[0] if len(signs) == 1 else None}
        if len(signs) > 1:
            row["possible_signs"] = signs
        if name in PLANETS + ("Chiron",) and name not in ("Sun", "Moon"):
            retro = {x[name][1] < 0 for x in samples}
            row["retrograde"] = retro.pop() if len(retro) == 1 else None
        if name in CLASSICAL and row["sign"]:
            row["dignity_by_sign"] = dignity.by_sign(name, row["sign"])
        table[name] = row
    sets = []
    for x in samples:
        sets.append({(a["a"], a["b"], a["aspect"]): a for a in
                     aspect_list({k: v for k, v in x.items() if k != "TrueNode"})})
    stable = []
    for k in sets[0]:
        if all(k in s for s in sets):
            phases = {s[k]["phase"] for s in sets}
            stable.append({"a": k[0], "b": k[1], "aspect": k[2], "orb_max": max(s[k]["orb"] for s in sets),
                           "phase": phases.pop() if len(phases) == 1 else "exact_during_interval"})
    result = {"utc_from": first.strftime("%Y-%m-%d %H:%M"), "utc_to": second.strftime("%Y-%m-%d %H:%M"),
              "bodies": table, "stable_aspects": sorted(stable, key=lambda a: a["orb_max"]),
              "omitted": ["Fortune", "moon_void_of_course", "planetary_hour"]}
    if m["precision"] == "unknown":
        result["omitted"] += ["houses", "Asc", "MC"]
    else:
        p, minutes = m["place"], int((days[1] - days[0]) * 1440)
        steps = max(1, math.ceil(minutes / 10))
        grid = []
        for i in range(steps + 1):
            d = days[0] + (days[1] - days[0]) * i / steps
            used, cusps, asc, mc = houses.cusps(system, sky.ramc(d, p["lon"]), p["lat"], sky.obliquity(d))
            grid.append((d, used, cusps, asc, mc))
        result["house_system"] = grid[0][1]
        result["angle_signs"] = {n: list(dict.fromkeys(sign(g[i]) for g in grid)) for n, i in (("Asc", 3), ("MC", 4))}
        result["stable_house_rulers"] = {
            i + 1: dignity.RULERS[int(grid[0][2][i] // 30) % 12] for i in range(12)
            if len({int(g[2][i] // 30) % 12 for g in grid}) == 1}
        for name in table:
            hs = {houses.house_of(sky.lon(name, g[0]), g[2]) for g in grid}
            table[name]["house"] = hs.pop() if len(hs) == 1 else None
    mid = (days[0] + days[1]) / 2
    lons = {k: v[0] for k, v in positions(mid).items() if k not in ("TrueNode", "Moon")}
    return dict(base, **result), lons

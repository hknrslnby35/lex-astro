"""Condition sheet of the chart factors that stand for one legal matter.

`matter` names the houses that stand for the user and the other side, extra topic
houses and natural significators. Everything reported here touches one of those.
"""
from . import clock, dignity, houses, sky
from .chart import ASPECTS, aspect_list, fmt, solar_condition
from .errors import InputError
from .sky import CLASSICAL, MINOR, PLANETS, diff, norm

FIELDS = {"user", "other", "houses", "planets"}
MEAN_SPEED = {"Sun": .9856, "Moon": 13.176, "Mercury": 1.383, "Venus": 1.2, "Mars": .524, "Jupiter": .0831,
              "Saturn": .0335, "Uranus": .0117, "Neptune": .006, "Pluto": .004}
SEARCH_DAYS = 400
_NAME = dict(ASPECTS)
_ANGLES = (0, 60, 90, 120, 180, 240, 270, 300)
MINOR_ASPECTS = ((45, "semisquare"), (135, "sesquiquadrate"), (150, "quincunx"))


def parse(spec):
    if not isinstance(spec, dict) or set(spec) - FIELDS:
        raise InputError("bad_matter", f"matter accepts only {', '.join(sorted(FIELDS))}.")
    user = spec.get("user", 1)
    other = spec.get("other", (user + 5) % 12 + 1 if isinstance(user, int) else 7)
    extra, planets = spec.get("houses", []), spec.get("planets", [])
    if not isinstance(extra, list) or not isinstance(planets, list):
        raise InputError("bad_matter", "houses and planets must be lists.")
    for h in [user] + ([] if other is None else [other]) + extra:
        if isinstance(h, bool) or not isinstance(h, int) or not 1 <= h <= 12:
            raise InputError("bad_matter", "Houses are whole numbers from 1 to 12.")
    if set(planets) - set(PLANETS):
        raise InputError("bad_matter", f"planets must be among {', '.join(PLANETS)}.")
    return user, other, extra, planets


def lots(lons, cusps, day):
    """Lots from the Ascendant: distance a -> b, reversed by night unless fixed."""
    def lot(a, b, fixed=False):
        return norm(lons["Asc"] + ((b - a) if day or fixed else (a - b)))

    def ruler(house):
        return lons[dignity.RULERS[int(cusps[house - 1] // 30) % 12]]
    fortune, spirit = lot(lons["Sun"], lons["Moon"]), lot(lons["Moon"], lons["Sun"])
    return {"Fortune": fortune, "Spirit": spirit,
            "Eros": lot(spirit, lons["Venus"]), "Necessity": lot(lons["Mercury"], fortune),
            "Courage": lot(lons["Mars"], fortune), "Victory": lot(spirit, lons["Jupiter"]),
            "Nemesis": lot(lons["Saturn"], fortune), "Contention": lot(lons["Mars"], lons["Jupiter"]),
            "Substance": lot(ruler(2), cusps[1], True), "Travel": lot(ruler(9), cusps[8], True),
            "HiddenEnemies": lot(ruler(12), cusps[11], True)}


def _pace(planet, d):
    ratio = abs(sky.speed(planet, d)) / MEAN_SPEED[planet]
    return "stationary" if ratio < .15 else "slow" if ratio < .85 else "fast" if ratio > 1.15 else "average"


def _next_exact(a, b, d):
    """Next exact aspect of two moving planets before either changes sign, else the reason it fails."""
    step = 0.1 if "Moon" in (a, b) else 1.0
    signs = (sky.lon(a, d) // 30, sky.lon(b, d) // 30)
    x, last = d, [diff(sky.lon(a, d), sky.lon(b, d) + g) for g in _ANGLES]
    while x < d + SEARCH_DAYS:
        nxt = x + step
        now = [diff(sky.lon(a, nxt), sky.lon(b, nxt) + g) for g in _ANGLES]
        hits = []
        for g, p, q in zip(_ANGLES, last, now):
            if (p < 0) != (q < 0) and abs(p - q) < 90:
                t = sky.root(lambda y: diff(sky.lon(a, y), sky.lon(b, y) + g), x, nxt, 1e-3)
                hits.append((t, _NAME[min(g, 360 - g)]))
        if hits:
            t, name = min(hits)
            if (sky.lon(a, t) // 30, sky.lon(b, t) // 30) == signs:
                return t, name
        if (sky.lon(a, nxt) // 30, sky.lon(b, nxt) // 30) != signs:
            return None
        x, last = nxt, now
    return None


def _link(a, b, d, tz):
    """How two significators come together: directly, through a third planet, or not at all."""
    if a == b:
        return {"a": a, "b": b, "link": "same_ruler"}
    row = {"a": a, "b": b}
    direct = _next_exact(a, b, d)
    for host, guest in ((a, b), (b, a)):
        if _receives(host, guest, d):
            row.setdefault("reception", []).append({"host": host, "guest": guest, "by": _receives(host, guest, d)})
    pos = {p: (sky.lon(p, d), sky.speed(p, d)) for p in CLASSICAL}
    near = {frozenset((x["a"], x["b"])): x for x in aspect_list(pos)}
    now = near.get(frozenset((a, b)))
    if now:
        row["in_orb"] = {k: now[k] for k in ("aspect", "orb", "phase")}
    if direct:
        row.update(link="direct", aspect=direct[1], exact=clock.local_iso(direct[0], tz))
        between = []
        for c in CLASSICAL:
            for x in (a, b):
                if c not in (a, b):
                    n = _next_exact(c, x, d)
                    if n and n[0] < direct[0]:
                        between.append({"planet": c, "meets": x, "aspect": n[1], "exact": clock.local_iso(n[0], tz)})
        if between:
            row["first_meetings"] = sorted(between, key=lambda r: r["exact"])[:3]
        return row
    if now and now["phase"] == "applying":
        row["note"] = "applies_but_changes_sign_or_direction_before_exact"
    for c in CLASSICAL:
        if c in (a, b):
            continue
        for x, y in ((a, b), (b, a)):
            left = near.get(frozenset((c, x)))
            meets = _next_exact(c, y, d)
            if left and left["phase"] == "separating" and meets and abs(pos[c][1]) > max(abs(pos[a][1]), abs(pos[b][1])):
                return dict(row, link="translation", through=c, leaves=x, meets=y, aspect=meets[1], exact=clock.local_iso(meets[0], tz))
    for c in CLASSICAL:
        if c not in (a, b) and abs(pos[c][1]) < min(abs(pos[a][1]), abs(pos[b][1])):
            m, n = _next_exact(a, c, d), _next_exact(b, c, d)
            if m and n:
                return dict(row, link="collection", through=c, exact=clock.local_iso(max(m[0], n[0]), tz))
    return dict(row, link="none")


def _receives(host, guest, d):
    """Host rules the sign the guest stands in, by domicile or exaltation."""
    s = int(sky.lon(guest, d) // 30) % 12
    if dignity.RULERS[s] == host:
        return "domicile"
    return "exaltation" if dignity.EXALTED.get(s) == host else None


def _touches(lon, points, orb, angles=ASPECTS):
    rows = [{"point": k, "aspect": n, "orb": round(abs(abs(diff(lon, v)) - g), 2)}
            for k, v in points.items() for g, n in angles if abs(abs(diff(lon, v)) - g) <= orb]
    return sorted(rows, key=lambda r: r["orb"])


def build(spec, m, result, lons, system):
    """`lons` holds the midpoint of the interval when the time is not exact; the Moon is then absent."""
    user, other, extra, planets = parse(spec)
    exact = m["precision"] == "exact"
    d = clock.days(m["utc"][0] + (m["utc"][1] - m["utc"][0]) / 2)
    place = m["place"]
    out, roles, cusps = {}, {}, None

    def role(planet, name):
        roles.setdefault(planet, [])
        if name not in roles[planet]:
            roles[planet].append(name)

    named = [("user", user), ("other_side", other), ("authority", 10), ("closing", 4)] + [("topic", h) for h in extra]
    if exact:
        _, cusps, asc, mc = houses.cusps(system, sky.ramc(d, place["lon"]), place["lat"], sky.obliquity(d))
        rulers = {i + 1: dignity.RULERS[int(c // 30) % 12] for i, c in enumerate(cusps)}
    else:
        rulers = result.get("stable_house_rulers", {})
        rulers = {int(k): v for k, v in rulers.items()}
    sheet = []
    for name, h in named:
        if h is None or h not in rulers:
            continue
        row = {"role": name, "house": h, "ruler": rulers[h]}
        if exact:
            row["cusp"] = fmt(cusps[h - 1])
            row["occupants"] = [b for b in PLANETS + ("Chiron", "NorthNode", "SouthNode", "Lilith") + MINOR
                                if (b in lons or b in MINOR)
                                and houses.house_of(lons[b] if b in lons else sky.lon(b, d), cusps) == h]
        role(rulers[h], f"{name}:{h}")
        sheet.append(row)
    if sheet:
        out["houses"] = sheet
    if exact:
        role("Moon", "co_significator")
    for p in planets:
        if p in lons:
            role(p, "natural")
    focus = {p: lons[p] for p in roles if p in lons}
    points = dict(focus, **({"Asc": lons["Asc"], "MC": lons["MC"]} if exact else {}))
    known = {p: lons[p] for p in PLANETS if p in lons}

    small = {b: sky.lon(b, d) for b in MINOR}
    lot = lots(lons, cusps, result["day_chart"]) if exact else {}
    decl = {p: sky.declination(p, d) for p in known}
    tilt = sky.obliquity(d)
    detail = {}
    for p, lon in focus.items():
        row = {"roles": roles[p], "position": fmt(lon), "pace": _pace(p, d), "retrograde": sky.speed(p, d) < 0}
        if exact:
            row["house"] = houses.house_of(lon, cusps)
            if p in CLASSICAL:
                row["dignity"] = dignity.of(p, lon, result["day_chart"])
        row["received_by"] = [{"planet": q, "by": _receives(q, p, d)} for q in CLASSICAL if q != p and _receives(q, p, d)]
        row["solar_condition"] = solar_condition(p, lon, known["Sun"])
        others = {k: v for k, v in known.items() if k != p}
        row["aspects"] = [{"point": x["b"], "aspect": x["aspect"], "orb": x["orb"], "phase": x["phase"]} for x in aspect_list(
            {p: (lon, sky.speed(p, d))}, {k: (v, sky.speed(k, d)) for k, v in others.items()}, orb=6)]
        row["minor_aspects"] = _touches(lon, others, 1.5, MINOR_ASPECTS)
        row["antiscia"] = [{"point": k, "kind": kind, "orb": round(abs(diff(mirror, v)), 2)}
                           for kind, mirror in (("antiscion", norm(180 - lon)), ("contra_antiscion", norm(-lon)))
                           for k, v in others.items() if abs(diff(mirror, v)) <= 1]
        row["parallels"] = [{"point": k, "kind": "parallel" if decl[p] * decl[k] > 0 else "contraparallel",
                             "orb": round(abs(abs(decl[p]) - abs(decl[k])), 2)}
                            for k in others if abs(abs(decl[p]) - abs(decl[k])) <= .75]
        row["out_of_bounds"] = abs(decl[p]) > tilt
        row["fixed_stars"] = _stars(lon, d)
        row["minor_bodies"] = _touches(lon, small, 1.5)
        row["lots"] = _touches(lon, lot, 2)
        names = list(others)
        row["midpoints"] = [{"of": [a, b], "orb": round(gap, 2)} for i, a in enumerate(names) for b in names[i + 1:]
                            for gap in [abs((lon - known[a] - diff(known[b], known[a]) / 2 + 22.5) % 45 - 22.5)] if gap <= .5]
        detail[p] = {k: v for k, v in row.items() if v not in ([], None)}
    out["significators"] = detail
    if exact:
        out["angles"] = {n: {"fixed_stars": _stars(lons[n], d), "minor_bodies": _touches(lons[n], small, 1.5),
                             "lots": _touches(lons[n], lot, 2)} for n in ("Asc", "MC")}
        out["lots"] = {k: {"position": fmt(v), "house": houses.house_of(v, cusps), "ruler": dignity.RULERS[int(v // 30) % 12],
                           "touches": _touches(v, points, 2)} for k, v in lot.items()}
        out["minor_bodies"] = {k: {"position": fmt(v), "house": houses.house_of(v, cusps), "retrograde": sky.speed(k, d) < 0,
                                   "touches": _touches(v, points, 1.5)} for k, v in small.items()}
        links, key = [], [rulers[user], rulers[other] if other else None, rulers[10], rulers[4]]
        pairs = [(key[0], key[1]), (key[0], key[2]), (key[1], key[2]), (key[0], key[3]), ("Moon", key[2]), ("Moon", key[3])]
        for a, b in dict.fromkeys(pairs):
            if a and b and not (a == b == "Moon"):
                links.append(_link(a, b, d, place["tz"]))
        out["links"] = links
    else:
        out["minor_bodies"] = {k: {"position": fmt(v), "touches": _touches(v, points, 1.5)} for k, v in small.items()}
        out["note"] = "time_not_exact_positions_are_for_the_middle_of_the_interval"
    out["before_root"] = _before(d, points, place["tz"], cusps)
    return out


def _stars(lon, d):
    rows = [{"star": s, "orb": round(abs(diff(lon, sky.star_lon(s, d))), 2)} for s in sky.STARS]
    return sorted([r for r in rows if r["orb"] <= 1], key=lambda r: r["orb"])


def _before(d, points, tz, cusps):
    """Last new or full Moon and last solar and lunar eclipse before the root moment."""
    rows = []
    past = [x for x in sky.eclipses(d - 380, d) if x[0] <= d]
    for kind in ("solar", "lunar"):
        t = [x[0] for x in past if x[1] == kind][-1]
        rows.append((kind + "_eclipse", t))
    t, phase = [x for x in sky.lunations(d - 31, d)][-1]
    rows.append((phase, t))
    out = []
    for name, t in rows:
        lon = sky.lon("Sun" if name in ("solar_eclipse", "new_moon") else "Moon", t)
        row = {"event": name, "date": clock.local_iso(t, tz), "position": fmt(lon), "touches": _touches(lon, points, 2)}
        if cusps:
            row["house"] = houses.house_of(lon, cusps)
        out.append(row)
    return out

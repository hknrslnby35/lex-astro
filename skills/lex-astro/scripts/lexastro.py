#!/usr/bin/env python3
"""Lex-Astro chart calculator.

Reads one JSON request from standard input and prints one JSON answer.
Works offline, needs only Python 3.9+, writes no files and keeps no data.
Birth data goes through standard input so it does not appear in process lists.

Request fields
  root         required. {"kind": "event"|"question"|"birth", "date": "YYYY-MM-DD" or "now",
               "time": "HH:MM", ["HH:MM","HH:MM"] for a range, or null when unknown,
               "place": "Ankara" or "London, GB" or {"lat":..,"lon":..,"tz":".."}, "fold": 0|1}
  window       optional. {"from": "YYYY-MM-DD", "to": "YYYY-MM-DD", "focus": ["Sun", "Moon", "Asc"]}
               transits to the root chart; focus keeps only those root points
               and may also name lots, e.g. "Contention"
  matter       optional. {"user": 1, "other": 7, "houses": [8, 12], "planets": ["Venus"]}
               condition sheet of the significators: rulers, reception, links between the parties,
               lots, asteroids, fixed stars, antiscia, declination, midpoints, previous eclipses.
               user/other are the houses of the two sides; other may be null
  long_term    optional. "YYYY-MM-DD" forward and converse progressions (secondary, tertiary, minor),
               converse transits, solar arc, profections, solar and lunar return for that date
  moments      optional. up to 4 more dated steps, [{"label": "hearing", "date":.., "time":.., "place":..}],
               each as its own chart and compared with the root chart
  relocate     optional. ["Berlin", ...] the root moment seen from other cities
  birth        optional. a second moment, compared with the root chart
  house_system optional. placidus, regiomontanus, porphyry, equal, whole_sign
  brief        optional. true leaves out the root chart (already seen in an earlier answer)
  find_place   alone. "City" lists matches in the offline city list
"""
import json
import sys

sys.dont_write_bytecode = True

from lexastro import __version__, chart, clock, houses, places, sky, testimony, timing  # noqa: E402
from lexastro.errors import InputError  # noqa: E402

FIELDS = {"root", "window", "matter", "moments", "long_term", "relocate", "birth", "house_system", "brief", "find_place"}


def run(req):
    if not isinstance(req, dict):
        raise InputError("bad_request", "The request must be a JSON object.")
    unknown = set(req) - FIELDS
    if unknown:
        raise InputError("unknown_field", f"Unknown fields: {', '.join(sorted(unknown))}")
    if "find_place" in req:
        return {"places": places.find(req["find_place"])[:10]}
    if "root" not in req:
        raise InputError("missing_root", "A root moment is needed.")
    system = req.get("house_system")
    if system is not None and system not in houses.SYSTEMS:
        raise InputError("unknown_house_system", f"House system must be one of {', '.join(houses.SYSTEMS)}.")
    m = chart.moment(req["root"])
    used = system or chart.default_system(m["kind"])
    exact = m["precision"] == "exact"
    middle = m["utc"][0] + (m["utc"][1] - m["utc"][0]) / 2
    result, lons = chart.compute(m, system)
    out = {"engine": __version__, "zodiac": "tropical", "node_and_lilith": "mean", "root": result}
    if req.get("matter") is not None:
        out["matter"] = testimony.build(req["matter"], m, result, lons, used)
    if req.get("window"):
        cusps, targets = None, lons
        if exact:
            d = clock.days(m["utc"][0])
            cusps = houses.cusps(used, sky.ramc(d, m["place"]["lon"]), m["place"]["lat"], sky.obliquity(d))[1]
            if req["window"].get("focus"):  # lots become transit targets only when asked for by name
                targets = dict(testimony.lots(lons, cusps, result["day_chart"]), **lons)
        lo, hi = timing.window(req["window"], m["place"]["tz"])
        out["transits"] = timing.transits(targets, lo, hi, m["place"]["tz"], req["window"].get("focus"), cusps)
    if req.get("long_term"):
        out["long_term"] = timing.long_term(middle, m["place"], clock.parse_date(req["long_term"]), lons, exact, used)
    if req.get("relocate"):
        cities = req["relocate"] if isinstance(req["relocate"], list) else [req["relocate"]]
        if exact:
            out["relocated"] = [timing.relocate(m["utc"][0], places.resolve(c), lons, used) for c in cities[:5]]
        else:
            out["relocated"] = {"skipped": "exact_time_needed"}
    if req.get("moments"):
        out["moments"] = [_step(x, lons) for x in _steps(req["moments"])]
    if req.get("birth"):
        b, blons = chart.compute(chart.moment(dict(req["birth"], kind="birth")), system)
        out["birth"] = b
        out["root_to_birth_aspects"] = chart.aspect_list({k: (v, None) for k, v in lons.items()},
                                                         {k: (v, None) for k, v in blons.items()}, orb=3.0)
    if req.get("brief") is True:
        out["root"] = {k: result[k] for k in ("kind", "place", "time_precision", "utc", "utc_from", "utc_to", "house_system") if k in result}
    return out


def _steps(rows):
    if not isinstance(rows, list) or len(rows) > 4 or not all(isinstance(x, dict) for x in rows):
        raise InputError("bad_moments", "moments is a list of at most 4 dated steps.")
    return rows


def _step(spec, root_lons):
    label = spec.get("label")
    m = chart.moment({k: v for k, v in spec.items() if k != "label"})
    result, lons = chart.compute(m)
    for key in ("aspects", "stable_aspects"):
        if key in result:
            result[key] = [a for a in result[key] if a.get("orb", a.get("orb_max")) <= 3]
    near = chart.aspect_list({k: (v, None) for k, v in lons.items()}, {k: (v, None) for k, v in root_lons.items()}, orb=1.5)
    for key in ("house_cusps", "planetary_hour"):
        result.pop(key, None)
    return dict(label=label if isinstance(label, str) else None, **result,
                aspects_to_root=[{"step_point": a["a"], "aspect": a["aspect"], "root_point": a["b"], "orb": a["orb"]} for a in near])


def _layout(x, depth=0):
    """Valid JSON with one record per line: readable, and small enough for tools that cut long output."""
    line = json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    if not isinstance(x, (dict, list)) or len(line) <= 240 and depth:
        return line
    pad = "\n" + " " * (depth + 1)
    if isinstance(x, dict):
        return "{" + ",".join(pad + json.dumps(k, ensure_ascii=False) + ":" + _layout(v, depth + 1) for k, v in x.items()) + "}"
    return "[" + ",".join(pad + _layout(v, depth + 1) for v in x) + "]"


def main():
    if len(sys.argv) > 1:
        print(__doc__)
        return 0
    code = 0
    try:
        answer = run(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
    except InputError as e:
        answer, code = {"error": dict(code=e.code, message=e.message, **e.extra)}, 2
    except ValueError:
        answer, code = {"error": {"code": "bad_json", "message": "The request is not valid JSON."}}, 2
    sys.stdout.buffer.write((_layout(answer) + "\n").encode("utf-8"))
    return code


if __name__ == "__main__":
    sys.exit(main())

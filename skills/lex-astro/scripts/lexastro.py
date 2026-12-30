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
  long_term    optional. "YYYY-MM-DD" progressions, solar arc, profection, solar return
  relocate     optional. ["Berlin", ...] the root moment seen from other cities
  birth        optional. a second moment, compared with the root chart
  house_system optional. placidus, regiomontanus, porphyry, equal, whole_sign
  find_place   alone. "City" lists matches in the offline city list
"""
import json
import sys

sys.dont_write_bytecode = True

from lexastro import __version__, chart, clock, houses, places, timing  # noqa: E402
from lexastro.errors import InputError  # noqa: E402

FIELDS = {"root", "window", "long_term", "relocate", "birth", "house_system", "find_place"}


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
    if req.get("window"):
        lo, hi = timing.window(req["window"], m["place"]["tz"])
        out["transits"] = timing.transits(lons, lo, hi, m["place"]["tz"], req["window"].get("focus"))
    if req.get("long_term"):
        out["long_term"] = timing.long_term(middle, m["place"], clock.parse_date(req["long_term"]), lons, exact, used)
    if req.get("relocate"):
        cities = req["relocate"] if isinstance(req["relocate"], list) else [req["relocate"]]
        if exact:
            out["relocated"] = [timing.relocate(m["utc"][0], places.resolve(c), lons, used) for c in cities[:5]]
        else:
            out["relocated"] = {"skipped": "exact_time_needed"}
    if req.get("birth"):
        b, blons = chart.compute(chart.moment(dict(req["birth"], kind="birth")), system)
        out["birth"] = b
        out["root_to_birth_aspects"] = chart.aspect_list({k: (v, None) for k, v in lons.items()},
                                                         {k: (v, None) for k, v in blons.items()}, orb=3.0)
    return out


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
    sys.stdout.buffer.write((json.dumps(answer, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    return code


if __name__ == "__main__":
    sys.exit(main())

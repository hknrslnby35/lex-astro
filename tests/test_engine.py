"""Run with: python -m unittest discover tests"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skills", "lex-astro", "scripts")
sys.path.insert(0, SCRIPTS)
sys.dont_write_bytecode = True

from lexastro import chart, clock, dignity, houses, places, sky, testimony  # noqa: E402
from lexastro.errors import InputError  # noqa: E402


def ask(request, raw=None):
    p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "lexastro.py")],
                       input=raw if raw is not None else json.dumps(request).encode(), capture_output=True, timeout=60)
    return p.returncode, json.loads(p.stdout.decode("utf-8")), p.stderr.decode()


ANKARA = {"date": "2026-06-03", "time": "10:40", "place": "Ankara"}


class Astronomy(unittest.TestCase):
    def test_positions_match_jpl(self):
        with open(os.path.join(HERE, "jpl_reference.json"), encoding="utf-8") as f:
            ref = json.load(f)
        for body, lons in ref["longitude"].items():
            for jd, expected in zip(ref["jd_tt"], lons):
                d = sky.A.Time.FromTerrestrialTime(jd - 2451545.0).ut
                self.assertLess(abs(sky.diff(sky.lon(body, d), expected)) * 3600, 25, (body, jd))

    def test_eclipse_and_station_dates(self):
        a, b = (clock.days(dt.datetime(2026, m, 1, tzinfo=clock.UTC)) for m in (8, 9))
        found = [(clock.from_days(t).date().isoformat(), k, kind) for t, k, kind in sky.eclipses(a, b)]
        self.assertEqual(found, [("2026-08-12", "solar", "total"), ("2026-08-28", "lunar", "partial")])

    def test_houses(self):
        for lat in (-60, -33.9, 0, 39.9, 59.9):
            for ramc in range(0, 360, 15):
                for system in houses.SYSTEMS:
                    used, c, asc, mc = houses.cusps(system, ramc + .5, lat, 23.44)
                    self.assertEqual(used, system)
                    self.assertAlmostEqual(sum(sky.norm(c[(i + 1) % 12] - c[i]) for i in range(12)), 360.0, 6)
                    if system in ("placidus", "regiomontanus", "porphyry"):
                        self.assertAlmostEqual(sky.diff(c[0], asc), 0, 6)
                        self.assertAlmostEqual(sky.diff(c[9], mc), 0, 6)
        self.assertEqual(houses.cusps("placidus", 100, 69.6, 23.44)[0], "whole_sign")


class Tables(unittest.TestCase):
    def test_bounds_cover_the_zodiac(self):
        total = dict.fromkeys(("Saturn", "Jupiter", "Mars", "Venus", "Mercury"), 0)
        for row in dignity.BOUNDS:
            last = 0
            for planet, end in row:
                total[planet] += end - last
                last = end
            self.assertEqual(last, 30)
        self.assertEqual(total, {"Saturn": 57, "Jupiter": 79, "Mars": 66, "Venus": 82, "Mercury": 76})

    def test_dignities(self):
        self.assertEqual(dignity.of("Saturn", 200, True), ["exaltation", "triplicity"])
        self.assertIn("domicile", dignity.of("Mars", 5, True))
        self.assertIn("detriment", dignity.of("Venus", 5, True))
        self.assertIn("fall", dignity.of("Saturn", 5, True))
        self.assertEqual((dignity.FACES[0], dignity.FACES[35]), ("Mars", "Mars"))

    def test_applying(self):
        a = chart.aspect_list({"Moon": (10.0, 13.0), "Saturn": (12.0, 0.1)})[0]
        self.assertEqual((a["aspect"], a["phase"]), ("conjunction", "applying"))
        a = chart.aspect_list({"Moon": (104.0, 13.0), "Saturn": (12.0, 0.1)})[0]
        self.assertEqual((a["aspect"], a["phase"]), ("square", "separating"))
        a = chart.aspect_list({"Moon": (280.0, 13.0), "Saturn": (12.0, 0.1)})[0]
        self.assertEqual((a["aspect"], a["phase"]), ("square", "applying"))


class TimeAndPlace(unittest.TestCase):
    def utc(self, y, mo, d, h, mi, tz, **k):
        return clock.to_utc(dt.date(y, mo, d), dt.time(h, mi), tz, **k)[0].strftime("%Y-%m-%d %H:%M")

    def test_turkey_history(self):
        self.assertEqual(self.utc(2016, 1, 15, 12, 0, "Europe/Istanbul"), "2016-01-15 10:00")
        self.assertEqual(self.utc(2017, 1, 15, 12, 0, "Europe/Istanbul"), "2017-01-15 09:00")

    def test_clock_changes_are_not_guessed(self):
        with self.assertRaises(InputError) as e:
            self.utc(2026, 3, 29, 2, 30, "Europe/Berlin")
        self.assertEqual(e.exception.code, "nonexistent_time")
        with self.assertRaises(InputError) as e:
            self.utc(2026, 10, 25, 2, 30, "Europe/Berlin")
        self.assertEqual(e.exception.code, "ambiguous_time")
        self.assertEqual(self.utc(2026, 10, 25, 2, 30, "Europe/Berlin", fold=1), "2026-10-25 01:30")

    def test_places(self):
        for name in ("Ankara", "\u0130stanbul", "istanbul", "ISTANBUL", "Londra", "M\u00fcnih", "Viyana", "Br\u00fcksel", "New York"):
            self.assertTrue(places.resolve(name)["tz"], name)
        self.assertEqual(places.resolve("Londra")["country"], "GB")
        with self.assertRaises(InputError):
            places.resolve("Nosuchcity")
        for bad in ("../../etc/passwd", "/etc/passwd", "Europe/../../x"):
            with self.assertRaises(InputError):
                places.resolve({"lat": 1, "lon": 1, "tz": bad})


class Requests(unittest.TestCase):
    def test_exact_chart_with_all_parts(self):
        code, r, err = ask({"root": dict(ANKARA, date="2024-06-03"), "relocate": ["Berlin"], "long_term": "2026-10-01",
                            "window": {"from": "2026-09-01", "to": "2026-11-30"}, "birth": {"date": "1990-05-05", "place": "Izmir"}})
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(len(r["root"]["house_cusps"]), 12)
        self.assertIn("Chiron", r["root"]["bodies"])
        self.assertEqual(r["relocated"][0]["place"]["name"], "Berlin")
        self.assertEqual(r["long_term"]["annual_profection"]["completed_years"], 2)
        self.assertTrue(r["transits"]["aspects_to_root"])
        self.assertNotIn("house_cusps", r["birth"])

    def test_solar_return_brings_the_sun_back(self):
        _, r, _ = ask({"root": dict(ANKARA, date="2020-06-03"), "long_term": "2026-10-01"})
        ret = r["long_term"]["solar_return"]
        self.assertTrue(ret["local"].startswith("2026-06-0"))
        self.assertEqual(ret["bodies"]["Sun"]["position"], r["root"]["bodies"]["Sun"]["position"])

    def test_unknown_time_never_shows_houses(self):
        _, r, _ = ask({"root": dict(ANKARA, time=None), "window": {"from": "2026-09-01", "to": "2026-09-30"},
                       "relocate": ["Berlin"], "long_term": "2027-12-01"})
        text = json.dumps(r)
        for word in ('"house"', '"Asc"', "house_cusps", "annual_profection", "solar_return"):
            self.assertNotIn(word, text.replace(json.dumps(r["root"]["omitted"]), ""))
        self.assertNotIn("Moon", {x["root_point"] for x in r["transits"]["aspects_to_root"]})

    def test_time_range_reports_only_what_is_stable(self):
        _, wide, _ = ask({"root": dict(ANKARA, time=["09:00", "18:00"])})
        _, narrow, _ = ask({"root": dict(ANKARA, time=["10:35", "10:45"])})
        self.assertGreater(len(wide["root"]["angle_signs"]["Asc"]), 1)
        self.assertIsNone(wide["root"]["bodies"]["Sun"]["house"])
        self.assertEqual(narrow["root"]["bodies"]["Sun"]["house"], 10)

    def test_focus_and_sign_dignity(self):
        w = {"from": "2026-09-01", "to": "2026-11-30", "focus": ["Sun", "Asc"]}
        _, r, _ = ask({"root": ANKARA, "window": w})
        self.assertEqual({x["root_point"] for x in r["transits"]["aspects_to_root"]}, {"Sun", "Asc"})
        _, r, _ = ask({"root": ANKARA, "window": dict(w, focus=["Contention"])})
        self.assertEqual({x["root_point"] for x in r["transits"]["aspects_to_root"]}, {"Contention"})
        status, r, _ = ask({"root": dict(ANKARA, time=None), "window": w})
        self.assertEqual((status, r["error"]["code"]), (2, "bad_focus"))
        _, r, _ = ask({"root": dict(ANKARA, date="2026-03-12", time=None)})
        self.assertEqual(r["root"]["bodies"]["Mercury"]["dignity_by_sign"], ["detriment", "fall"])
        self.assertTrue(all("phase" in a for a in r["root"]["stable_aspects"]))

    def test_errors_are_json(self):
        cases = {"bad_json": b"{", "missing_root": b"{}", "unknown_field": b'{"name":"x"}'}
        for code, raw in cases.items():
            status, r, err = ask(None, raw)
            self.assertEqual((status, r["error"]["code"], err), (2, code, ""))
        for change, code in (({"date": "2026-02-30"}, "bad_date"), ({"time": "25:00"}, "bad_time"), ({"place": None}, "missing_place"),
                             ({"date": "1800-01-01"}, "date_out_of_range"), ({"kind": "x"}, "bad_kind")):
            status, r, err = ask({"root": dict(ANKARA, **change)})
            self.assertEqual((status, r.get("error", {}).get("code"), err), (2, code, ""))

    def test_question_now_and_polar(self):
        _, r, _ = ask({"root": {"kind": "question", "date": "now", "place": "Ankara"}})
        self.assertEqual(r["root"]["house_system"], "regiomontanus")
        self.assertIn("question_cautions", r["root"])
        _, r, _ = ask({"root": {"date": "2026-06-21", "time": "12:00", "place": {"lat": 69.65, "lon": 18.96, "tz": "Europe/Oslo"}}})
        self.assertEqual(r["root"]["note"], "polar_latitude_whole_sign_used")
        self.assertIsNone(r["root"]["planetary_hour"])


class Matter(unittest.TestCase):
    SPEC = {"houses": [8, 12], "planets": ["Mercury"]}

    def test_lots_follow_sect(self):
        lons = {"Asc": 100., "Sun": 10., "Moon": 50., "Mercury": 20., "Venus": 40., "Mars": 200., "Jupiter": 230., "Saturn": 300.}
        cusps = [100. + 30 * i for i in range(12)]
        day, night = testimony.lots(lons, cusps, True), testimony.lots(lons, cusps, False)
        self.assertEqual((day["Fortune"], day["Spirit"]), (140, 60))
        self.assertEqual((night["Fortune"], night["Spirit"]), (60, 140))
        self.assertEqual((day["Contention"], night["Contention"]), (130, 70))      # Mars to Jupiter by day
        self.assertEqual((day["Nemesis"], night["Nemesis"]), (300, 340))           # Saturn to Fortune by day
        self.assertEqual((day["Necessity"], day["Victory"]), (220, 270))
        self.assertEqual(day["Substance"], night["Substance"])                      # not reversed

    def test_significators_and_links(self):
        code, r, err = ask({"root": ANKARA, "matter": self.SPEC})
        self.assertEqual((code, err), (0, ""))
        m, root = r["matter"], r["root"]
        rulers = {c["house"]: c["ruler"] for c in root["house_cusps"]}
        self.assertEqual({h["house"]: h["ruler"] for h in m["houses"]}, {h: rulers[h] for h in (1, 7, 10, 4, 8, 12)})
        self.assertEqual(m["lots"]["Fortune"]["position"], root["bodies"]["Fortune"]["position"])
        link = next(x for x in m["links"] if x["link"] == "direct")
        t = clock.days(clock.to_utc(dt.date.fromisoformat(link["exact"][:10]), dt.time.fromisoformat(link["exact"][11:]), "Europe/Istanbul")[0])
        angle = {n: a for a, n in chart.ASPECTS}[link["aspect"]]
        self.assertLess(abs(abs(sky.diff(sky.lon(link["a"], t), sky.lon(link["b"], t))) - angle), .05)
        sun_saturn = next(x for x in m["links"] if {x["a"], x["b"]} == {"Sun", "Saturn"})
        self.assertEqual((sun_saturn["link"], sun_saturn["in_orb"]["phase"]), ("none", "separating"))

    def test_other_side_turns_with_the_user(self):
        _, r, _ = ask({"root": ANKARA, "matter": {"user": 7}})
        self.assertEqual([h["house"] for h in r["matter"]["houses"]], [7, 1, 10, 4])
        _, r, _ = ask({"root": ANKARA, "matter": {"other": None}})
        self.assertEqual([h["role"] for h in r["matter"]["houses"]], ["user", "authority", "closing"])

    def test_unknown_time_keeps_only_planets(self):
        _, r, _ = ask({"root": dict(ANKARA, time=None), "matter": dict(self.SPEC, planets=["Mercury", "Moon"])})
        m = r["matter"]
        self.assertEqual(set(m["significators"]), {"Mercury"})
        for word in ('"house"', '"Asc"', '"lots"', "links"):
            self.assertNotIn(word, json.dumps(m))
        _, r, _ = ask({"root": dict(ANKARA, time=["10:35", "10:45"]), "matter": {}})
        self.assertEqual(r["matter"]["houses"][0]["ruler"], "Sun")

    def test_bad_input(self):
        for bad in ({"user": 13}, {"houses": "8"}, {"planets": ["Vulcan"]}, {"name": "x"}, {"user": "1"}, {"houses": ["8"]}, []):
            status, r, err = ask({"root": ANKARA, "matter": bad})
            self.assertEqual((status, r["error"]["code"], err), (2, "bad_matter", ""), bad)
        status, r, _ = ask({"root": ANKARA, "moments": ANKARA})
        self.assertEqual((status, r["error"]["code"]), (2, "bad_moments"))


class Timing(unittest.TestCase):
    def test_lunations_match_eclipses(self):
        a, b = (clock.days(dt.datetime(2026, m, 1, tzinfo=clock.UTC)) for m in (8, 9))
        moons = sky.lunations(a, b)
        self.assertEqual([n for _, n in moons], ["new_moon", "full_moon"])
        for (t, _), (e, _, _) in zip(moons, sky.eclipses(a, b)):
            self.assertLess(abs(t - e), .05)

    def test_young_chart_gets_forward_and_converse_timing(self):
        _, r, _ = ask({"root": ANKARA, "long_term": "2026-10-15"})
        lt = r["long_term"]
        for key in ("tertiary_progression", "tertiary_converse", "minor_progression", "converse_transits", "monthly_profection", "lunar_return"):
            self.assertIn(key, lt)
        self.assertNotIn("secondary_progression", lt)
        self.assertEqual((lt["monthly_profection"]["completed_months"], lt["monthly_profection"]["house"]), (4, 5))
        self.assertEqual(lt["lunar_return"]["bodies"]["Moon"]["position"], r["root"]["bodies"]["Moon"]["position"])
        _, r, _ = ask({"root": dict(ANKARA, date="2020-06-03"), "long_term": "2026-10-01"})
        for key in ("secondary_progression", "secondary_converse", "solar_arc", "converse_solar_arc"):
            self.assertIn(key, r["long_term"])
        self.assertAlmostEqual(r["long_term"]["solar_arc"]["arc"], -r["long_term"]["converse_solar_arc"]["arc"], 1)

    def test_active_spans_contain_exact_hits(self):
        _, r, _ = ask({"root": ANKARA, "window": {"from": "2026-07-01", "to": "2027-06-30", "focus": ["Sun", "Asc"]}})
        t = r["transits"]
        spans = [(s["transit"], s["aspect"], s["root_point"], s["date"], s["until"]) for s in t["active_spans"]]
        slow = [h for h in t["aspects_to_root"] if h.get("exact", True) and h["transit"] in ("Saturn", "Uranus", "Neptune", "Pluto")]
        self.assertTrue(slow)
        for h in slow:
            self.assertTrue(any(s[:3] == (h["transit"], h["aspect"], h["root_point"]) and s[3] <= h["date"] <= s[4] for s in spans), h)

    def test_moments(self):
        _, r, _ = ask({"root": ANKARA, "moments": [{"label": "hearing", "date": "2026-10-15", "time": "11:00", "place": "Ankara"},
                                                   {"date": "2026-11-15", "time": None, "place": "Ankara"}]})
        self.assertEqual(r["moments"][0]["label"], "hearing")
        self.assertIn("angles", r["moments"][0])
        self.assertNotIn("angles", r["moments"][1])


class Output(unittest.TestCase):
    def test_full_timing_request_stays_readable(self):
        """Agent tools often cut output near 30,000 characters."""
        focus = ["Saturn", "Moon", "Mars", "Venus", "Sun", "Mercury", "Jupiter", "Asc", "MC", "Contention"]
        root = {"date": "2025-11-18", "time": "11:20", "place": "Istanbul"}
        requests = ({"root": root, "matter": {"houses": [2, 8, 3], "planets": ["Venus", "Mercury", "Jupiter"]}},
                    {"root": root, "brief": True, "window": {"from": "2026-11-30", "to": "2027-06-30", "focus": focus}, "long_term": "2027-01-14",
                     "moments": [dict(root, label="hearing", date="2027-01-14", time="14:00")]})
        for req in requests:
            p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "lexastro.py")], input=json.dumps(req).encode(), capture_output=True, timeout=60)
            self.assertLess(len(p.stdout.decode()), 30000)
            self.assertNotIn("error", json.loads(p.stdout))


class Safety(unittest.TestCase):
    def test_source_has_no_network_process_or_write_calls(self):
        banned = re.compile(r"\b(socket|urllib|http|requests|subprocess|ctypes|pickle|marshal|base64|eval|exec|os\.(system|remove|environ|popen))\b\s*[\(\.]|"
                            r"^\s*(import|from)\s+(socket|urllib|http|requests|subprocess|ctypes|pickle)|open\([^)]*[\"'][wax]b?\+?[\"']", re.M)
        for folder, _, files in os.walk(SCRIPTS):
            for name in files:
                if name.endswith(".py"):
                    with open(os.path.join(folder, name), encoding="utf-8") as f:
                        self.assertIsNone(banned.search(f.read()), name)

    def test_running_leaves_no_files(self):
        def snapshot():
            return {os.path.join(a, f) for a, _, c in os.walk(SCRIPTS) for f in c if "__pycache__" not in a}
        before = snapshot()
        ask({"root": ANKARA})
        self.assertEqual(before, snapshot())


if __name__ == "__main__":
    unittest.main()

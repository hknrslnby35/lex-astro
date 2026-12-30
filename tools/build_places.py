"""Developer tool: build data/places.tsv from the geonamescache package.

Data: GeoNames (https://www.geonames.org), CC BY 4.0.
Usage: python tools/build_places.py <output.tsv>
"""
import sys
import unicodedata

import geonamescache


def key(s):
    s = s.replace("ı", "i").replace("İ", "I").replace("ß", "ss").replace("ø", "o").replace("Ø", "O").replace("ł", "l").replace("Ł", "L")
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if c.isalnum() and not unicodedata.combining(c)).lower()


g = geonamescache.GeonamesCache(min_city_population=15000)
capitals = {(c["iso"], key(c["capital"])) for c in g.get_countries().values()}
rows = []
for c in g.get_cities().values():
    cap = (c["countrycode"], key(c["name"])) in capitals
    if not (c["countrycode"] == "TR" or c["population"] >= 100000 or cap):
        continue
    alts = set()
    if c["population"] >= 300000 or cap or c["countrycode"] == "TR":
        for a in c["alternatenames"]:
            k = key(a)
            if len(k) > 3 and k.isascii() and k != key(c["name"]):
                alts.add(k)
    rows.append((c["name"], c["countrycode"], c["admin1code"], f'{c["latitude"]:.3f}', f'{c["longitude"]:.3f}',
                 c["timezone"], str(c["population"]), "|".join(sorted(alts))))
rows.sort(key=lambda r: (r[1], r[0], r[2], r[3]))
with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
    f.write("# GeoNames (geonames.org), CC BY 4.0. name, country, admin1, lat, lon, tz, population, aliases\n")
    for r in rows:
        f.write("\t".join(r) + "\n")

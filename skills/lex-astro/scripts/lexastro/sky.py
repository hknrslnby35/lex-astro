"""Geocentric apparent positions, true ecliptic and equinox of date."""
import json
import math
import os
import sys

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_HERE, "vendor"))
import astronomy as A  # noqa: E402  (bundled, MIT)

CLASSICAL = ("Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn")
OUTER = ("Uranus", "Neptune", "Pluto")
PLANETS = CLASSICAL + OUTER
AU_PER_DAY_LIGHT = 173.1446326846693
_CHIRON = os.path.join(_HERE, "data", "chiron.json")


def norm(x):
    return x % 360.0


def diff(a, b):
    """Signed shortest arc a - b, in (-180, 180]."""
    d = (a - b) % 360.0
    return d - 360.0 if d > 180.0 else d


def _time(d):
    return A.Time(d)


def obliquity(d):
    return _time(d)._etilt().tobl


def _lonlat(vec, t):
    v = A.RotateVector(A.Rotation_EQJ_ECT(t), vec)
    return norm(math.degrees(math.atan2(v.y, v.x))), math.degrees(math.atan2(v.z, math.hypot(v.x, v.y)))


def _elements(d):
    """Mean lunar node and perigee (Meeus, Astronomical Algorithms, ch. 47)."""
    T = _time(d).tt / 36525.0
    node = 125.0445479 - 1934.1362891 * T + 0.0020754 * T**2 + T**3 / 467441 - T**4 / 60616000
    peri = 83.3532465 + 4069.0137287 * T - 0.0103200 * T**2 - T**3 / 80053 + T**4 / 18999000
    return node, peri


def _nutation(d):
    return _time(d)._etilt().dpsi / 3600.0


def _lilith(d):
    """Mean lunar apogee (Black Moon Lilith), projected from the lunar orbit onto the ecliptic."""
    node, peri = _elements(d)
    w = math.radians(peri + 180.0 - node)
    i = math.radians(5.145396)
    return norm(node + math.degrees(math.atan2(math.sin(w) * math.cos(i), math.cos(w))) + _nutation(d))


def _true_node(d):
    t = _time(d)
    s = A.GeoMoonState(t)
    R = A.Rotation_EQJ_ECT(t)
    p = A.RotateVector(R, A.Vector(s.x, s.y, s.z, t))
    v = A.RotateVector(R, A.Vector(s.vx, s.vy, s.vz, t))
    hx, hy = p.y * v.z - p.z * v.y, p.z * v.x - p.x * v.z
    return norm(math.degrees(math.atan2(hx, -hy)))


_chiron = None


def has_chiron():
    return os.path.exists(_CHIRON)


def _chiron_helio(tt):
    """Cubic Hermite interpolation of heliocentric J2000 equatorial state vectors."""
    global _chiron
    if _chiron is None:
        with open(_CHIRON, encoding="utf-8") as f:
            _chiron = json.load(f)
    h = _chiron["step_days"]
    x = (tt - _chiron["start_tt"]) / h
    i = min(max(int(math.floor(x)), 0), len(_chiron["states"]) - 2)
    u = x - i
    a, b = _chiron["states"][i], _chiron["states"][i + 1]
    c0, c1, c2, c3 = 2*u**3 - 3*u*u + 1, u**3 - 2*u*u + u, -2*u**3 + 3*u*u, u**3 - u*u
    return [c0*a[k] + c1*h*a[k+3] + c2*b[k] + c3*h*b[k+3] for k in range(3)]


def _chiron_lonlat(d):
    t = _time(d)
    e = A.HelioVector(A.Body.Earth, t)
    lt = 0.0
    for _ in range(3):
        c = _chiron_helio(t.tt - lt)
        g = [c[0] - e.x, c[1] - e.y, c[2] - e.z]
        lt = math.sqrt(sum(k * k for k in g)) / AU_PER_DAY_LIGHT
    # Annual aberration, first order in v/c.
    s = A.HelioState(A.Body.Earth, t)
    r = math.sqrt(sum(k * k for k in g))
    g = [k + r * v / AU_PER_DAY_LIGHT for k, v in zip(g, (s.vx, s.vy, s.vz))]
    return _lonlat(A.Vector(g[0], g[1], g[2], t), t)


def lonlat(body, d):
    if body in PLANETS:
        t = _time(d)
        return _lonlat(A.GeoVector(getattr(A.Body, body), t, True), t)
    if body == "NorthNode":
        return norm(_elements(d)[0] + _nutation(d)), 0.0
    if body == "SouthNode":
        return norm(_elements(d)[0] + _nutation(d) + 180.0), 0.0
    if body == "TrueNode":
        return _true_node(d), 0.0
    if body == "Lilith":
        return _lilith(d), None
    if body == "Chiron":
        return _chiron_lonlat(d)
    raise KeyError(body)


def lon(body, d):
    return lonlat(body, d)[0]


def speed(body, d, h=0.05):
    """Degrees per day."""
    return diff(lon(body, d + h), lon(body, d - h)) / (2 * h)


def ramc(d, longitude):
    return norm(A.SiderealTime(_time(d)) * 15.0 + longitude)


def sun_altitude(d, lat, lon_):
    t = _time(d)
    o = A.Observer(lat, lon_, 0.0)
    q = A.Equator(A.Body.Sun, t, o, True, True)
    return A.Horizon(t, o, q.ra, q.dec, A.Refraction.Airless).altitude


def rise_or_set(d, lat, lon_, rising, back=False):
    """Next (or previous) sunrise/sunset within a day, or None in polar conditions."""
    direction = A.Direction.Rise if rising else A.Direction.Set
    r = A.SearchRiseSet(A.Body.Sun, A.Observer(lat, lon_, 0.0), direction, _time(d), -1.5 if back else 1.5)
    return r.ut if r else None


def root(f, a, b, tol=1e-5):
    """Bisection on a sign change."""
    fa = f(a)
    while b - a > tol:
        m = (a + b) / 2
        fm = f(m)
        if (fa < 0) == (fm < 0):
            a, fa = m, fm
        else:
            b = m
    return (a + b) / 2


def eclipses(start, end):
    out = []
    e = A.SearchGlobalSolarEclipse(_time(start))
    while e.peak.ut <= end:
        out.append((e.peak.ut, "solar", e.kind.name.lower()))
        e = A.NextGlobalSolarEclipse(e.peak)
    e = A.SearchLunarEclipse(_time(start))
    while e.peak.ut <= end:
        out.append((e.peak.ut, "lunar", e.kind.name.lower()))
        e = A.NextLunarEclipse(e.peak)
    return sorted(out)

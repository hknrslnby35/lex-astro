"""House cusps from local sidereal time (RAMC), latitude and obliquity."""
import math

from .errors import InputError
from .sky import norm

SYSTEMS = ("placidus", "regiomontanus", "porphyry", "equal", "whole_sign")
_s, _c, _t = (lambda x: math.sin(math.radians(x))), (lambda x: math.cos(math.radians(x))), (lambda x: math.tan(math.radians(x)))


def _cusp(ra, pole, eps):
    """Ecliptic longitude cut by a house circle with the given pole height."""
    return norm(math.degrees(math.atan2(_s(ra), _c(ra) * _c(eps) - _t(pole) * _s(eps))))


def angles(ramc, lat, eps):
    mc = norm(math.degrees(math.atan2(_s(ramc), _c(ramc) * _c(eps))))
    asc = _cusp(ramc + 90.0, lat, eps)
    if norm(asc - mc) > 180.0:  # inside the polar circles the rising point can flip
        asc = norm(asc + 180.0)
    return asc, mc


def is_polar(lat, eps):
    return abs(lat) >= 90.0 - eps


def _placidus(ramc, lat, eps, offset, frac, below):
    lon = _cusp(ramc + offset, 0.0, eps)
    for _ in range(200):
        dec = math.asin(_s(eps) * _s(lon))
        ad = math.degrees(math.asin(max(-1.0, min(1.0, _t(lat) * math.tan(dec)))))
        ra = ramc + 180.0 - frac * (90.0 - ad) if below else ramc + frac * (90.0 + ad)
        new = norm(math.degrees(math.atan2(_s(ra), _c(ra) * _c(eps))))
        if abs((new - lon + 180.0) % 360.0 - 180.0) < 1e-9:
            return new
        lon = new
    return lon


def cusps(system, ramc, lat, eps):
    """Return (system actually used, 12 cusps, asc, mc)."""
    if system not in SYSTEMS:
        raise InputError("unknown_house_system", f"House system must be one of {', '.join(SYSTEMS)}.")
    asc, mc = angles(ramc, lat, eps)
    if is_polar(lat, eps) and system in ("placidus", "regiomontanus", "porphyry"):
        system = "whole_sign"
    if system == "whole_sign":
        first = math.floor(asc / 30.0) * 30.0
        return system, [norm(first + 30.0 * i) for i in range(12)], asc, mc
    if system == "equal":
        return system, [norm(asc + 30.0 * i) for i in range(12)], asc, mc
    if system == "porphyry":
        east, south = norm(asc - mc) / 3.0, norm(mc + 180.0 - asc) / 3.0
        c11, c12, c2, c3 = mc + east, mc + 2 * east, asc + south, asc + 2 * south
    elif system == "regiomontanus":
        c11, c12, c2, c3 = (_cusp(ramc + h, math.degrees(math.atan(_t(lat) * _s(h))), eps) for h in (30, 60, 120, 150))
    else:
        c11 = _placidus(ramc, lat, eps, 30, 1 / 3, False)
        c12 = _placidus(ramc, lat, eps, 60, 2 / 3, False)
        c2 = _placidus(ramc, lat, eps, 120, 2 / 3, True)
        c3 = _placidus(ramc, lat, eps, 150, 1 / 3, True)
    half = [asc, c2, c3, mc + 180.0, c11 + 180.0, c12 + 180.0]
    return system, [norm(x) for x in half + [x + 180.0 for x in half]], asc, mc


def house_of(lon, cusp_list):
    for i in range(12):
        if norm(lon - cusp_list[i]) < norm(cusp_list[(i + 1) % 12] - cusp_list[i]):
            return i + 1
    return 12

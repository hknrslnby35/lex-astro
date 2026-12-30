"""Traditional essential dignities (Dorothean triplicities, Egyptian bounds, Chaldean faces)."""
SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
RULERS = ("Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter")
EXALTED = {0: "Sun", 1: "Moon", 3: "Jupiter", 5: "Mercury", 6: "Saturn", 9: "Mars", 11: "Venus"}
# fire, earth, air, water: (day, night, participating)
TRIPLICITY = (("Sun", "Jupiter", "Saturn"), ("Venus", "Moon", "Mars"), ("Saturn", "Mercury", "Jupiter"), ("Venus", "Mars", "Moon"))
_J, _V, _M, _A, _S = "Jupiter", "Venus", "Mercury", "Mars", "Saturn"
BOUNDS = (
    ((_J, 6), (_V, 12), (_M, 20), (_A, 25), (_S, 30)), ((_V, 8), (_M, 14), (_J, 22), (_S, 27), (_A, 30)),
    ((_M, 6), (_J, 12), (_V, 17), (_A, 24), (_S, 30)), ((_A, 7), (_V, 13), (_M, 19), (_J, 26), (_S, 30)),
    ((_J, 6), (_V, 11), (_S, 18), (_M, 24), (_A, 30)), ((_M, 7), (_V, 17), (_J, 21), (_A, 28), (_S, 30)),
    ((_S, 6), (_M, 14), (_J, 21), (_V, 28), (_A, 30)), ((_A, 7), (_V, 11), (_M, 19), (_J, 24), (_S, 30)),
    ((_J, 12), (_V, 17), (_M, 21), (_S, 26), (_A, 30)), ((_M, 7), (_J, 14), (_V, 22), (_S, 26), (_A, 30)),
    ((_M, 7), (_V, 13), (_J, 20), (_A, 25), (_S, 30)), ((_V, 12), (_J, 16), (_M, 19), (_A, 28), (_S, 30)),
)
CHALDEAN = ("Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon")
FACES = tuple(CHALDEAN[(2 + i) % 7] for i in range(36))  # Mars rules the first face of Aries


def by_sign(planet, sign):
    """Sign-level dignities only, for days when the exact degree is unknown."""
    s = SIGNS.index(sign)
    return ([n for n, ok in (("domicile", RULERS[s] == planet), ("exaltation", EXALTED.get(s) == planet),
                             ("detriment", RULERS[(s + 6) % 12] == planet), ("fall", EXALTED.get((s + 6) % 12) == planet)) if ok])


def of(planet, lon, day):
    """List of dignities and debilities. `day` may be None when the time is unknown."""
    s, deg = int(lon // 30) % 12, lon % 30
    good, bad = [], []
    if RULERS[s] == planet:
        good.append("domicile")
    if EXALTED.get(s) == planet:
        good.append("exaltation")
    if day is not None and TRIPLICITY[s % 4][0 if day else 1] == planet:
        good.append("triplicity")
    if next(p for p, end in BOUNDS[s] if deg < end) == planet:
        good.append("bound")
    if FACES[int(lon // 10) % 36] == planet:
        good.append("face")
    if RULERS[(s + 6) % 12] == planet:
        bad.append("detriment")
    if EXALTED.get((s + 6) % 12) == planet:
        bad.append("fall")
    if not good and day is not None:
        bad.append("peregrine")
    return good + bad

"""Reference values for plans/decision-regions.md. Standard library only. Prints the check cases as JSON.

Worked out in another way than the tool does it:
  the Q function    math.erfc here. The tool adds a series or runs a continued fraction. Here it is also compared with an integral.
  the decision      the largest Gaussian density here. The tool takes the shortest distance.
  the regions       every crossing of two border lines that lies on the right side of all of them. The tool cuts a square down.
  the draws         powers of the generator's multiplier and complex numbers. The tool steps the generator, with cos and sin.
  the limits        the true chance of an error, an integral over all directions, must lie between Q(d/2s) and the sum.
"""
import cmath
import json
import math
import random

M, A, SEED = 2147483647, 16807, 81
R2 = math.sqrt(2)
LINE = 1 / math.sqrt(5)
SETS = {"antipodal": [[-1, 0], [1, 0]],
        "onoff": [[0, 0], [R2, 0]],
        "line": [[-3 * LINE, 0], [-LINE, 0], [LINE, 0], [3 * LINE, 0]],
        "square": [[-1 / R2, -1 / R2], [1 / R2, -1 / R2], [1 / R2, 1 / R2], [-1 / R2, 1 / R2]]}


def q(x):
    return math.erfc(x / R2) / 2


def q_integral(x, n=400):
    """Q(x) for x >= 0 as an integral over an angle from 0 to a quarter turn (midpoint rule)."""
    h = math.pi / 2 / n
    return sum(math.exp(-x * x / (2 * math.sin((k + 0.5) * h) ** 2)) for k in range(n)) * h / math.pi


def dist(a, b):
    return abs(complex(*a) - complex(*b))


def nearest(pts, i):
    d = min(dist(pts[i], p) for k, p in enumerate(pts) if k != i)
    return {"index": next(k for k, p in enumerate(pts) if k != i and dist(pts[i], p) < d + 1e-9), "d": d, "half": d / 2}


def decide(pts, r, s=0.8):
    """The point under which the received value has the largest density."""
    like = [math.exp(-(r[0] - p[0]) ** 2 / (2 * s * s)) * math.exp(-(r[1] - p[1]) ** 2 / (2 * s * s)) for p in pts]
    return like.index(max(like))


def noise(n):
    out = []
    for k in range(n):
        u = (pow(A, 2 * k + 1, M) * SEED % M) / M
        v = (pow(A, 2 * k + 2, M) * SEED % M) / M
        z = math.sqrt(-2 * math.log(u)) * cmath.exp(2j * math.pi * v)
        out.append([z.real, z.imag])
    return out


DRAWS = noise(400)


def wrong(pts, i, s, n=400):
    """How many samples are nearer to another point: the noise reaches past half the way to it."""
    count = 0
    for z in DRAWS[:n]:
        for k, p in enumerate(pts):
            if k != i:
                d = dist(pts[i], p)
                along = (z[0] * (p[0] - pts[i][0]) + z[1] * (p[1] - pts[i][1])) / d
                if s * along > d / 2:
                    count += 1
                    break
    return count


def ceiling(pts, i, s):
    return sum(q(dist(pts[i], p) / (2 * s)) for k, p in enumerate(pts) if k != i)


def true_error(pts, i, s, n=4000):
    """The chance to leave the region: for each direction, the noise must be longer than the way to the border."""
    total = 0
    for k in range(n):
        t = 2 * math.pi * (k + 0.5) / n
        reach = math.inf
        for j, p in enumerate(pts):
            if j != i:
                dx, dy = p[0] - pts[i][0], p[1] - pts[i][1]
                toward = dx * math.cos(t) + dy * math.sin(t)
                if toward > 0:
                    reach = min(reach, (dx * dx + dy * dy) / 2 / toward)
        if reach < math.inf:
            total += math.exp(-reach * reach / (2 * s * s))
    return total / n


def region(pts, i, half):
    lines = [(1, 0, half), (-1, 0, half), (0, 1, half), (0, -1, half)]
    for j, p in enumerate(pts):
        if j != i:
            a, b = p[0] - pts[i][0], p[1] - pts[i][1]
            lines.append((a, b, (p[0] ** 2 + p[1] ** 2 - pts[i][0] ** 2 - pts[i][1] ** 2) / 2))
    corners = []
    for m, (a, b, c) in enumerate(lines):
        for e, f, g in lines[:m]:
            det = a * f - b * e
            if abs(det) < 1e-12:
                continue
            v = [(c * f - b * g) / det + 0.0, (a * g - c * e) / det + 0.0]
            if all(x * v[0] + y * v[1] <= z + 1e-9 for x, y, z in lines) and all(dist(v, w) > 1e-7 for w in corners):
                corners.append(v)
    cx, cy = (sum(v[k] for v in corners) / len(corners) for k in (0, 1))
    corners.sort(key=lambda v: math.atan2(v[1] - cy, v[0] - cx))
    low = min(range(len(corners)), key=lambda k: (round(corners[k][1], 9), round(corners[k][0], 9)))
    return corners[low:] + corners[:low]


def energy(pts):
    return sum(abs(complex(*p)) ** 2 for p in pts) / len(pts)


def shifted(pts, dx, dy):
    return [[p[0] + dx, p[1] + dy] for p in pts]


def turned(pts, deg):
    c = sum(complex(*p) for p in pts) / len(pts)
    w = [c + (complex(*p) - c) * cmath.rect(1, math.radians(deg)) for p in pts]
    return [[z.real, z.imag] for z in w]


def fits(pts, half):
    close = min(dist(a, b) for k, a in enumerate(pts) for b in pts[:k])
    return max(abs(v) for p in pts for v in p) < half + 1e-9 and close > 0.1 - 1e-9


def inside(poly, r):
    return all((b[0] - a[0]) * (r[1] - a[1]) - (b[1] - a[1]) * (r[0] - a[0]) >= 0 for a, b in zip(poly, poly[1:] + poly[:1]))


def tests():
    rnd = random.Random(7)
    for _ in range(300):
        x = rnd.uniform(0.2, 6)          # the midpoint rule is too coarse for an angle near 0 when x is smaller
        assert abs(q(x) - q_integral(x)) < 1e-9
        pts = [[rnd.uniform(-2.8, 2.8), rnd.uniform(-2.8, 2.8)] for _ in range(rnd.choice((2, 4)))]
        i, s = rnd.randrange(len(pts)), rnd.uniform(0.2, 1.5)
        near = nearest(pts, i)
        # the most likely point is the nearest one, and the regions say the same
        r = [rnd.uniform(-3, 3), rnd.uniform(-3, 3)]
        by_distance = min(range(len(pts)), key=lambda k: dist(pts[k], r))
        assert decide(pts, r) == by_distance
        assert [inside(region(pts, k, 3), r) for k in range(len(pts))].index(True) == by_distance
        # a turn and a shift keep every distance. The turn keeps the energy too
        t = turned(pts, 15)
        assert abs(nearest(t, i)["d"] - near["d"]) < 1e-9 and abs(energy(t) - energy(pts)) < 1e-9
        assert abs(ceiling(shifted(pts, 0.5, 0.5), i, s) - ceiling(pts, i, s)) < 1e-9
        assert wrong(shifted(pts, 0.5, 0.5), i, s) == wrong(pts, i, s)
    for _ in range(60):
        pts = [[rnd.uniform(-2, 2), rnd.uniform(-2, 2)] for _ in range(rnd.choice((2, 4)))]
        i, s = rnd.randrange(len(pts)), rnd.uniform(0.3, 1.5)
        low, high, true = q(nearest(pts, i)["d"] / 2 / s), ceiling(pts, i, s), true_error(pts, i, s)
        assert low - 1e-4 < true < high + 1e-4
        if len(pts) == 2:
            assert abs(true - low) < 1e-4
    for name in SETS:
        assert abs(energy(SETS[name]) - 1) < 1e-12
    # in the course's letters, with s² = N0/2: Q(root(2E/N0)) for ±1 and Q(root(E/N0)) for on-off, at the mean energy E = 1 V²
    for s in (0.3, 0.5, 1.1):
        assert abs(nearest(SETS["antipodal"], 0)["d"] / 2 / s - math.sqrt(2 / (2 * s * s))) < 1e-12
        assert abs(nearest(SETS["onoff"], 0)["d"] / 2 / s - math.sqrt(1 / (2 * s * s))) < 1e-12
    # the square, the other way: both noise parts must stay on their side
    p = q(1 / R2 / 1.5)
    assert abs(true_error(SETS["square"], 0, 1.5) - (1 - (1 - p) ** 2)) < 1e-4


def cases():
    out = []

    def add(fn, args, expect, units, tag, note, tol=1e-9, pick=None):
        c = {"fn": fn, "args": args, "expect": expect, "tol": tol, "units": units, "tag": tag, "note": note}
        if pick:
            c["pick"] = pick
        out.append(c)

    sq, an, oo, ln = SETS["square"], SETS["antipodal"], SETS["onoff"], SETS["line"]
    for name, words in (("antipodal", "two points at -1 V and 1 V"), ("onoff", "0 V and 1.414 V"),
                        ("line", "four on a line, equally spaced"), ("square", "four corners of a square")):
        add("set", [name], SETS[name], "V", "typical", words + ", mean energy 1 V²")
        add("energy", [SETS[name]], energy(SETS[name]), "V²", "typical", words + ": the mean energy is 1 V²")
    add("energy", [shifted(an, 0.5, 0.5)], energy(shifted(an, 0.5, 0.5)), "V²", "other", "the two points at ±1 V, shifted by 0.5 V right and 0.5 V up: 0.5 V² more")
    add("energy", [[[0, 0], [2, 0]]], 2, "V²", "other", "on-off with the distance 2 V of ±1 V takes 2 V², twice the energy")
    add("radius", [shifted(an, 0.5, 0.5)], math.sqrt(energy(shifted(an, 0.5, 0.5))), "V", "other", "the root of the mean energy 1.5 V²")
    for x in (1, 2, 3, 4, 5):
        add("q", [x], q(x), "", "typical", f"the chance that Gaussian noise goes more than {x} σ one way", tol=1e-9 if x < 3 else 1e-14)
    add("q", [2.999], q(2.999), "", "other", "just below the place where the tool changes its method", tol=1e-13)
    add("q", [0], q(0), "", "limit-zero", "no distance at all: half of the noise goes the wrong way")
    add("q", [-1], q(-1), "", "sign", "a line 1 σ on the near side is crossed by all but Q(1)")
    add("q", [40], 0, "", "limit-infinity", "40 σ away: no error that anyone will ever see", tol=1e-300)
    add("steps", [2, 0.5], 2, "", "typical", "d = 2 V and σ = 0.5 V: the noise must cover 1 V, which is 2 σ")
    add("steps", [2, 1.5], 2 / 3, "", "other", "d = 2 V and σ = 1.5 V: two thirds of a σ")
    add("steps", [2, 0.05], 20, "", "limit-infinity", "d = 2 V and σ = 0.05 V: 20 σ to the line")
    add("nearest", [an, 0], nearest(an, 0), "V", "typical", "±1 V: the other point is 2 V away")
    add("nearest", [oo, 0], nearest(oo, 0), "V", "typical", "on-off with 1 V²: only 1.414 V away")
    add("nearest", [ln, 1], nearest(ln, 1), "V", "typical", "second of four on a line: neighbors 0.894 V away on both sides, the first one is named")
    add("nearest", [sq, 0], nearest(sq, 0), "V", "typical", "corner of the square: 1.414 V along each side, the first one is named")
    add("nearest", [turned(sq, 15), 0], nearest(sq, 0), "V", "other", "the same square turned by 15°: the same neighbor at the same distance")
    add("decide", [an, [-0.1, 2]], 0, "", "typical", "received at −0.1 V, 2 V: on the left of the line, so the first point")
    add("decide", [an, [0.1, 2]], 1, "", "sign", "received at 0.1 V, 2 V: just across the line, so the second point, although it is far away")
    add("decide", [sq, [0.3, 0.2]], 2, "", "typical", "received in the upper right quarter: the third point")
    add("region", [an, 0, 3], region(an, 0, 3), "V", "typical", "±1 V: the left half of a square of 6 V")
    add("region", [sq, 0, 3], region(sq, 0, 3), "V", "typical", "the square: the lower left quarter")
    odd = [[-1, -0.5], [1.2, 0.1], [0.3, 1.4], [-0.6, 0.7]]
    for i in range(4):
        add("region", [odd, i, 3], region(odd, i, 3), "V", "other", f"four uneven points: the corners of region {i + 1}, against the clock from the lowest")
    add("shifted", [an, 0.5, 0.5], shifted(an, 0.5, 0.5), "V", "typical", "both points 0.5 V right and 0.5 V up")
    add("turned", [an, 90], turned(an, 90), "V", "sign", "a quarter turn against the clock: −1 V on the I axis goes to −1 V on the other axis")
    add("turned", [oo, 15], turned(oo, 15), "V", "typical", "on-off turned by 15° about the middle of its points")
    add("energy", [turned(oo, 15)], energy(oo), "V²", "other", "the turn keeps the mean energy")
    add("noise", [3], noise(3), "σ", "other", "the first three draws of the unit Gaussian, always the same")
    add("samples", [an, 0, 0.5, 2], [[-1 + 0.5 * z[0], 0.5 * z[1], decide(an, [-1 + 0.5 * z[0], 0.5 * z[1]])] for z in noise(2)], "V", "other",
        "two received samples at σ = 0.5 V, each with the number of the point that is decided", pick="list")
    for pts, i, s, words in ((an, 0, 0.5, "±1 V at σ = 0.5 V"), (oo, 0, 0.5, "on-off with 1 V² at σ = 0.5 V"),
                             (sq, 0, 0.5, "the square at σ = 0.5 V"), (ln, 1, 0.5, "second of four on a line at σ = 0.5 V")):
        add("samples", [pts, i, s, 400], wrong(pts, i, s), "samples", "typical", words + ": how many of 400 go wrong", pick="wrong")
    add("samples", [shifted(an, 1.5, 1.5), 0, 0.5, 400], wrong(an, 0, 0.5), "samples", "other", "±1 V shifted by 1.5 V both ways: the same number", pick="wrong")
    add("samples", [an, 0, 0.05, 400], wrong(an, 0, 0.05), "samples", "limit-zero", "±1 V at σ = 0.05 V: nothing goes wrong", pick="wrong")
    add("ceiling", [an, 0, 0.5], ceiling(an, 0, 0.5), "", "typical", "with two points the sum has one term, Q(2), and is exact")
    add("ceiling", [sq, 0, 0.5], ceiling(sq, 0, 0.5), "", "typical", "the square at σ = 0.5 V: two sides and the diagonal")
    add("ceiling", [ln, 1, 0.5], ceiling(ln, 1, 0.5), "", "typical", "second of four on a line at σ = 0.5 V")
    add("ceiling", [sq, 0, 1.5], ceiling(sq, 0, 1.5), "", "breaks",
        f"the square at σ = 1.5 V: the sum says {ceiling(sq, 0, 1.5):.2f}, and the true chance is {true_error(sq, 0, 1.5):.2f}")
    tight = [[0, 0], [0.1, 0], [0.1, 0.1], [0, 0.1]]
    add("ceiling", [tight, 0, 1.5], ceiling(tight, 0, 1.5), "", "breaks",
        f"four points 0.1 V apart at σ = 1.5 V: the sum passes 1 and says nothing. The true chance is {true_error(tight, 0, 1.5):.2f}")
    add("bell", [0, 0.5], 1, "", "typical", "the top of the bell curve, taken as 1")
    add("bell", [0.5, 0.5], math.exp(-0.5), "", "typical", "one σ from the middle: 0.607 of the top")
    for k in (3, 4):
        now = shifted(an, 0.5 * k, 0.5 * k)
        add("fits", [now, 2.8], fits(now, 2.8), "", "other", f"±1 V shifted {k} times by 0.5 V: the second point is at {1 + 0.5 * k:g} V, and the edge is at 2.8 V")
    add("fits", [[[0, 0], [0.05, 0]], 2.8], fits([[0, 0], [0.05, 0]], 2.8), "", "other", "two points 0.05 V apart are too close")
    return out


if __name__ == "__main__":
    tests()
    print("[\n" + ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in cases()) + "\n]")

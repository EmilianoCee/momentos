"""Reference script for plans/svd.md. Standard library only.

A 2 by 2 matrix A = [[a, b], [c, d]] of plain numbers acts on x in the plane. Angles are in degrees, counterclockwise.

The tool finds the singular values from a closed form in the angles of two sums of entries. This script does not use it.
It goes through the eigenvalues of A^T A, with the entries as exact fractions:
  s1^2 is the larger root of  z^2 - (sum of squared entries) z + det^2 = 0,  s2 = |det| / s1,
  v1 is the eigenvector of A^T A for s1^2, and u1 = A v1 / s1.
Then it asserts, for hundreds of matrices, that a search round the circle finds no longer or shorter stretch, that
U S V^T gives A back, that |Ax|^2 + |Ap|^2 does not depend on x, and that solving A x' = y' for y' round the edge of the
error circle lands on the edge of the error region.
Prints the plan's check cases as one JSON list.
"""
import json
import math
import random
from fractions import Fraction as F


def exact(A):
    return [[F(str(v)) for v in row] for row in A]


def unit(deg):
    r = math.radians(deg)
    return [math.cos(r), math.sin(r)]


def apply(A, x):
    return [float(row[0]) * x[0] + float(row[1]) * x[1] for row in A]


def dot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def size(p):
    return math.sqrt(dot(p, p))


def det(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]


def degrees(p):
    return math.degrees(math.atan2(p[1], p[0]))


def svd(A):
    E = exact(A)
    (a, b), (c, d) = E
    total, D = a * a + b * b + c * c + d * d, det(E)
    p, q, r = a * a + c * c, a * b + c * d, b * b + d * d            # A^T A = [[p, q], [q, r]]
    gap2 = total * total - 4 * D * D                                 # (s1^2 - s2^2)^2, exact
    s1 = math.sqrt((float(total) + math.sqrt(gap2)) / 2)
    s2 = float(abs(D)) / s1 if s1 else 0.0
    unique = gap2 > 0
    if not unique:
        v = 0.0
    elif q != 0:
        v = degrees([float(q), s1 * s1 - float(p)])                  # (A^T A - s1^2) v1 = 0, first row
    else:
        v = 0.0 if p > r else 90.0
    while v <= -90:
        v += 180
    while v > 90:
        v -= 180
    v1, v2 = unit(v), unit(v + 90)
    u = degrees(apply(E, v1)) if s1 else 0.0
    flip = D < 0
    u1, u2 = unit(u), unit(u - 90 if flip else u + 90)
    return {"s1": s1, "s2": s2, "v": v, "u": u, "flip": flip, "unique": unique, "v1": v1, "v2": v2, "u1": u1, "u2": u2}


def stretch(A, deg):
    x, p = unit(deg), unit(deg + 90)
    Ax, Ap = apply(A, x), apply(A, p)
    m, n = size(Ax), size(Ap)
    angle = None if min(m, n) < 1e-9 else math.degrees(math.acos(max(-1, min(1, dot(Ax, Ap) / m / n))))
    return {"x": x, "p": p, "Ax": Ax, "Ap": Ap, "lenAx": m, "lenAp": n, "angle": angle, "sum": m * m + n * n}


def norms(A):
    s = svd(A)
    return {"spectral": s["s1"], "frobenius": math.sqrt(sum(float(v) ** 2 for row in exact(A) for v in row)),
            "condition": s["s1"] / s["s2"] if s["s2"] else None}


def step(A, q, k):
    s = svd(A)
    if k >= 1:
        q = [dot(s["v1"], q), dot(s["v2"], q)]
    if k >= 2:
        q = [s["s1"] * q[0], s["s2"] * q[1]]
    if k >= 3:
        q = [q[0] * s["u1"][i] + q[1] * s["u2"][i] for i in (0, 1)]
    return q


def error_back(A, deg, share):
    s = svd(A)
    radius = share * size(apply(A, unit(deg)))
    return {"radius": radius, "short": radius / s["s1"] if s["s1"] else None, "long": radius / s["s2"] if s["s2"] else None}


def error_region(A, deg, share, n):
    s, e, x = svd(A), error_back(A, deg, share), unit(deg)
    if e["short"] is None:
        return None
    if e["long"] is None:
        pairs = [(e["short"], 10), (e["short"], -10), (-e["short"], -10), (-e["short"], 10)]
    else:
        pairs = [(e["short"] * unit(360 * i / n)[0], e["long"] * unit(360 * i / n)[1]) for i in range(n)]
    return [[x[i] + g * s["v1"][i] + h * s["v2"][i] for i in (0, 1)] for g, h in pairs]


def snap(A, deg, within):
    s = svd(A)
    if s["unique"]:
        for k in range(4):
            off = (deg - s["v"] - 90 * k + 180) % 360 - 180
            if abs(off) <= within:
                return (s["v"] + 90 * k) % 360
    return deg % 360


def nearest_longest(A, deg):
    s = svd(A)
    if not s["unique"]:
        return deg
    return min((s["v"] + 180 * k for k in range(-4, 5)), key=lambda t: abs(t - deg))


# ---- assertions on many matrices
def close(p, q, tol=1e-9):
    return all(abs(m - n) <= tol for m, n in zip(p, q))


PRESETS = {"tilted": [[1.6, 2.2], [-0.2, 1.6]], "thinner": [[1.4, 2.3], [0.2, 1.4]], "flat": [[1.2, 2.4], [0.6, 1.2]],
           "only a turn": [[0.8, -0.6], [0.6, 0.8]], "shear": [[1, 1], [0, 1]], "symmetric": [[2, 1], [1, 2]],
           "mirror": [[1, 2], [2, 1]]}
rng = random.Random(3)
many = list(PRESETS.values()) + [[[rng.randint(-25, 25) / 10 for _ in range(2)] for _ in range(2)] for _ in range(300)]
for A in many:
    s = svd(A)
    if s["s1"] == 0:
        continue
    lengths = [size(apply(A, unit(t / 2))) for t in range(360)]
    assert max(lengths) <= s["s1"] + 1e-9 and min(lengths) >= s["s2"] - 1e-9          # nothing longer, nothing shorter
    assert max(lengths) >= s["s1"] * (1 - 1e-4)
    assert close(apply(A, s["v1"]), [s["s1"] * m for m in s["u1"]])                   # A v1 = s1 u1
    assert close(apply(A, s["v2"]), [s["s2"] * m for m in s["u2"]])                   # A v2 = s2 u2
    frob2 = sum(float(v) ** 2 for row in A for v in row)
    for t in range(0, 360, 15):
        r = stretch(A, t)
        assert abs(r["sum"] - frob2) < 1e-9 and abs(frob2 - s["s1"] ** 2 - s["s2"] ** 2) < 1e-9
        assert close(step(A, r["x"], 3), r["Ax"])                                     # the three steps give Ax
    if s["s2"] > 1e-3:
        (a, b), (c, d) = A
        D = a * d - b * c
        for t in (0, 40, 130, s["v"]):
            y, e = apply(A, unit(t)), error_back(A, t, 0.1)
            worst = 0
            for i in range(720):
                n = unit(i / 2)
                yy = [y[0] + e["radius"] * n[0], y[1] + e["radius"] * n[1]]
                back = [(d * yy[0] - b * yy[1]) / D - unit(t)[0], (a * yy[1] - c * yy[0]) / D - unit(t)[1]]
                g, h = dot(back, s["v1"]) / e["short"], dot(back, s["v2"]) / e["long"]
                assert abs(g * g + h * h - 1) < 1e-6                                  # on the edge of the region
                worst = max(worst, size(back))
            assert worst <= e["long"] + 1e-9 and worst >= e["long"] * (1 - 1e-4)
        assert abs(error_back(A, s["v"], 0.1)["long"] - 0.1 * s["s1"] / s["s2"]) < 1e-9 * max(1, s["s1"] / s["s2"])
# the ellipse reaches as far across as row 1 is long, and as far up as row 2 is long. Entries go up to 2.5, so it stays
# inside the output figure, which shows 260 / 54 = 4.8 across and 210 / 54 = 3.9 up
assert math.hypot(2.5, 2.5) < 210 / 54

# ---- the check cases
cases = []


def case(fn, args, value, units, tag, note, tol=1e-9):
    cases.append({"fn": fn, "args": args, "expect": value, "tol": tol, "units": units, "tag": tag, "note": note})


T, PLAIN = PRESETS["tilted"], "lengths without a unit, angles in degrees"
case("unit", [20], unit(20), "no unit", "typical", "the starting x, 20° up from the first axis, on the unit circle")
case("apply", [T, [1, 2]], apply(T, [1, 2]), "no unit", "typical", "the starting matrix sends (1, 2) to (6, 3), three times as long: (1, 2) is along v₁ and (2, 1) is along u₁")
case("apply", [T, [-2, 1]], apply(T, [-2, 1]), "no unit", "typical", "and (−2, 1) to (−1, 2), just as long as before: that is the direction of v₂, with a stretch of 1")
case("svd", [T], svd(T), PLAIN, "typical", "the starting matrix: stretches 3 and 1, v₁ at 63.4° and u₁ at 26.6°")
case("svd", [PRESETS["shear"]], svd(PRESETS["shear"]), PLAIN, "other", "a shear: both eigenvalues are 1, but the stretches are 1.618 and 0.618")
case("svd", [PRESETS["mirror"]], svd(PRESETS["mirror"]), PLAIN, "sign", "symmetric with eigenvalues 3 and −1: the stretches are 3 and 1, and u₂ points against v₂, so there is a flip")
case("svd", [PRESETS["only a turn"]], svd(PRESETS["only a turn"]), PLAIN, "breaks", "a turn by 36.9°: both stretches are 1, so v₁ is not unique. This takes v₁ along the first axis and says unique is false")
case("svd", [PRESETS["flat"]], svd(PRESETS["flat"]), PLAIN, "breaks", "columns along one line: the second stretch is exactly 0, and A cannot be undone")
case("svd", [[[0, 0], [0, 0]]], svd([[0, 0], [0, 0]]), PLAIN, "limit-zero", "the zero matrix: no stretch in any direction")
case("svd", [[[1, 0], [0, 2]]], svd([[1, 0], [0, 2]]), PLAIN, "other", "the longer stretch is along the second axis: v₁ is at 90°, and u₁ too")
case("stretch", [T, 20], stretch(T, 20), PLAIN, "typical", "x at 20°: Ax and Ap are 2.28 and 2.19 long and only 36.9° apart. Their squares add up to 10")
case("stretch", [T, svd(T)["v"]], stretch(T, svd(T)["v"]), PLAIN, "typical", "x along v₁: 3 and 1 long, and at right angles. The squares still add up to 10", 1e-6)
case("stretch", [PRESETS["mirror"], 20], stretch(PRESETS["mirror"], 20), PLAIN, "sign", "a matrix that flips: the angle is counted without a sign, so it is 44.4° and not −44.4°")
case("stretch", [PRESETS["flat"], svd(PRESETS["flat"])["v"]], stretch(PRESETS["flat"], svd(PRESETS["flat"])["v"]), PLAIN, "breaks", "x along v₁ of the flat matrix: Ap is zero, so there is no angle")
case("norms", [T], norms(T), "no unit", "typical", "the starting matrix: longest stretch 3, Frobenius norm √10, condition number 3")
case("norms", [PRESETS["flat"]], norms(PRESETS["flat"]), "no unit", "breaks", "one stretch is zero: both norms are 3, and the condition number is not finite")
case("norms", [[[1000, 0], [0, 0.001]]], norms([[1000, 0], [0, 0.001]]), "no unit", "limit-infinity", "stretches 1000 and 0.001: the condition number is a million", 1e-3)
for k, note in ((1, "after the first turn: the same length, now seen from v₁ and v₂"), (2, "after the stretch: 3 times the first number, 1 times the second"),
                (3, "after the second turn: this is Ax")):
    case("step", [T, unit(20), k], step(T, unit(20), k), "no unit", "typical", "the starting x " + note)
case("errorBack", [T, 20, 0.1], error_back(T, 20, 0.1), "no unit", "typical", "y known to 10% at x = 20°: the error circle has radius 0.228, and x can be off by up to 0.228, which is 23% of its length")
case("errorBack", [T, svd(T)["v"], 0.1], error_back(T, svd(T)["v"], 0.1), "no unit", "typical", "at x = v₁ the same 10% can become 30%: the condition number, 3, times as much")
case("errorBack", [PRESETS["flat"], 20, 0.1], error_back(PRESETS["flat"], 20, 0.1), "no unit", "breaks", "the flat matrix: there is no limit along v₂")
case("errorRegion", [T, 20, 0.1, 4], error_region(T, 20, 0.1, 4), "no unit", "typical", "four points of the region round x: 0.076 either way along v₁ and 0.228 either way along v₂")
case("errorRegion", [PRESETS["flat"], 20, 0.1, 4], error_region(PRESETS["flat"], 20, 0.1, 4), "no unit", "breaks", "the flat matrix: a strip along v₂, cut off 10 away from x on both sides")
case("errorRegion", [[[0, 0], [0, 0]], 20, 0.1, 4], None, "no unit", "limit-zero", "the zero matrix: any x gives the same y, so there is no region to draw")
case("snap", [T, 62.4, 1.5], snap(T, 62.4, 1.5), "degrees", "typical", "1° short of v₁ snaps to v₁")
case("snap", [T, 334.5, 1.5], snap(T, 334.5, 1.5), "degrees", "sign", "1.1° past −v₂, which is at 333.4°, snaps to it")
case("snap", [T, -40, 1.5], snap(T, -40, 1.5), "degrees", "other", "far from all four: only brought into the range 0° to 360°")
case("nearestLongest", [T, 20], nearest_longest(T, 20), "degrees", "typical", "from 20° the nearest end of the long direction is v₁")
case("nearestLongest", [T, 350], nearest_longest(T, 350), "degrees", "sign", "from 350° it is v₁ again, one turn on, at 423.4°, so the move goes the short way")

if __name__ == "__main__":
    print(json.dumps(cases, ensure_ascii=False))

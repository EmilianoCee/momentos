"""Reference script for plans/least-squares.md. Standard library only.

Three readings y (V) at three times t (s), and a line x1 + x2 t (x1 in V, x2 in V/s). The columns of A are
a1 = (1, 1, 1) and a2 = t, so Ax is a point in the plane they span and e = y - Ax is the leftover.

This script does not solve the normal equations to get its answers. It uses the plane's normal n = a1 x a2:
  the leftover of the best line is the part of y along n, e* = n (n.y)/(n.n), and the best Ax is y - e*.
When the three times are equal, n = 0 and the plane is only the line through (1, 1, 1): the best Ax is the mean.
It works in exact fractions, then asserts that the normal equations and a search over other lines agree.
Prints the plan's check cases as one JSON list.
"""
import json
import math
import random
from fractions import Fraction as F


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def exact(v):
    return [F(str(p)) for p in v]


def norm(v):
    return math.sqrt(sum(float(p) ** 2 for p in v))


def fitted(t, x):
    return [x[0] + x[1] * s for s in t]


def leftover(t, y, x):
    return [p - q for p, q in zip(y, fitted(t, x))]


def column_dots(t, e):
    return [sum(e), dot(t, e)]


def normal(t):
    return [t[2] - t[1], t[0] - t[2], t[1] - t[0]]


def best_fit(t, y, slope):
    n = normal(t)
    nn = dot(n, n)
    if nn == 0:
        mean = sum(y) / 3
        fit, x, unique = [mean] * 3, [mean - slope * t[0], slope], False
    else:
        k = dot(n, y) / nn
        fit = [p - k * q for p, q in zip(y, n)]
        i, j = t.index(min(t)), t.index(max(t))
        x2 = (fit[j] - fit[i]) / (t[j] - t[i])
        x, unique = [fit[i] - x2 * t[i], x2], True
        # the same answer from A^T A x = A^T y, by Cramer's rule
        s1, s2 = sum(t), dot(t, t)
        det = 3 * s2 - s1 * s1
        assert x == [(s2 * sum(y) - s1 * dot(t, y)) / det, (3 * dot(t, y) - s1 * sum(y)) / det]
    e = [p - q for p, q in zip(y, fit)]
    assert fitted(t, x) == fit and column_dots(t, e) == [0, 0]
    return {"x": x, "unique": unique, "fit": fit, "leftover": e}


def split(t, y, x):
    b = best_fit(t, y, x[1])
    height = norm(b["leftover"])
    along = norm([p - q for p, q in zip(fitted(t, x), b["fit"])])
    e = norm(leftover(t, y, x))
    assert abs(e * e - height ** 2 - along ** 2) < 1e-9 * max(1, e * e)      # Pythagoras
    return {"e": e, "height": height, "along": along,
            "angle": None if e < 1e-9 else math.degrees(math.atan2(height, along))}


def reach(t, size):
    """where the plane of a1 and a2 cuts the box from 0 to size on every axis"""
    lo, hi = min(t), max(t)
    if hi == lo:
        return [[0, 0, 0], [size] * 3]
    q = [size * (s - lo) / (hi - lo) for s in t]
    assert dot(normal(t), q) == 0 and min(q) == 0 and max(q) == size
    return [[0, 0, 0], q, [size] * 3, [size - s for s in q]]


def view(p, yaw, pitch, centre):
    """orthographic: turn about the reading-2 axis by yaw, then tip by pitch. Rotation matrices, written out."""
    a, b = math.radians(yaw), math.radians(pitch)
    d = [float(u) - float(v) for u, v in zip(p, centre)]
    right = [math.cos(a), 0, -math.sin(a)]
    front = [math.sin(a), 0, math.cos(a)]
    up = [-math.sin(b) * front[0], math.cos(b), -math.sin(b) * front[2]]
    assert abs(dot(right, up)) < 1e-12 and abs(dot(up, up) - 1) < 1e-12
    return {"right": dot(right, d), "up": dot(up, d)}


def plain(v):
    if isinstance(v, F):
        return int(v) if v.denominator == 1 else float(v)
    if isinstance(v, dict):
        return {k: plain(u) for k, u in v.items()}
    if isinstance(v, list):
        return [plain(u) for u in v]
    return v


# no other line does better, for many readings, on each of the three sets of times
rng = random.Random(1)
for times in ([1, 2, 3], [0, 1, 4], [2, 2, 2]):
    for _ in range(200):
        ys = [F(rng.randint(0, 40), 10) for _ in range(3)]
        b = best_fit(exact(times), ys, F(0))
        for _ in range(20):
            other = [b["x"][0] + F(rng.randint(-100, 100), 50), b["x"][1] + F(rng.randint(-100, 100), 50)]
            r = leftover(exact(times), ys, other)
            assert dot(r, r) >= dot(b["leftover"], b["leftover"])

T, Y, X = [1, 2, 3], [0.5, 4, 1.5], [1.5, 0.75]
cases = []


def case(fn, args, value, units, tag, note, tol=1e-9):
    cases.append({"fn": fn, "args": args, "expect": plain(value), "tol": tol, "units": units, "tag": tag, "note": note})


def fit_case(t, y, slope, tag, note, tol=1e-9):
    case("bestFit", [t, y, slope], best_fit(exact(t), exact(y), F(str(slope))), "V, V/s", tag, note, tol)


def split_case(t, y, x, tag, note):
    case("split", [t, y, x], split(exact(t), exact(y), exact(x)), "V, degrees", tag, note)


case("fitted", [T, X], fitted(exact(T), exact(X)), "V", "typical",
     "the starting line, 1.5 V + 0.75 V/s · t, at 1, 2 and 3 s")
case("leftover", [T, Y, X], leftover(exact(T), exact(Y), exact(X)), "V", "sign",
     "readings 0.5, 4 and 1.5 V against the starting line: a reading above the line leaves a positive miss, one below it a negative miss")
case("norm", [[-1.75, 1, -2.25]], norm([-1.75, 1, -2.25]), "V", "typical",
     "the length of the starting leftover: √9.125 V = 3.02 V")
case("columnDots", [T, [-1.75, 1, -2.25]], column_dots(exact(T), exact([-1.75, 1, -2.25])), "V, V·s", "sign",
     "the starting leftover against the two columns: −3 V says lower the line, −6.5 V·s says turn it down")
fit_case(T, Y, 0.75, "typical",
         "readings 0.5, 4 and 1.5 V at 1, 2 and 3 s: the best line is 1 V + 0.5 V/s · t, with misses −1, 2 and −1 V. It goes through none of the readings")
case("columnDots", [T, [-1, 2, -1]], column_dots(exact(T), exact([-1, 2, -1])), "V, V·s", "typical",
     "the best line's leftover: zero against both columns, so it stands at right angles to the plane")
case("columnDots", [T, [-1.5, 2, -0.5]], column_dots(exact(T), exact([-1.5, 2, -0.5])), "V, V·s", "other",
     "a flat line at the mean, 2 V: the misses add up to zero, but 1 V·s against the times says it still has to turn up")
split_case(T, Y, X, "typical",
           "the starting line: |e| = 3.02 V is the long side of a right triangle with sides 2.45 V (up from the plane) and 1.77 V (along it), and meets the plane at 54.2°")
split_case(T, Y, [1, 0.5], "typical", "the best line: nothing along the plane, |e| = √6 V = 2.45 V, at 90° to it")
fit_case(T, [1, 2, 3], 0, "limit-zero", "readings that already lie on a line: y is in the plane and nothing is left over")
split_case(T, [1, 2, 3], [0, 1], "limit-zero", "the line through all three readings: e has no length, so it has no angle")
fit_case([0, 1, 4], Y, 0.75, "typical",
         "the same readings at 0, 1 and 4 s: the plane has tilted, and the best line is flat at 2 V")
fit_case([0, 1, 1000000], Y, 0, "limit-infinity",
         "the third reading taken a million seconds later: the line is pinned to it (its miss is about −2×10⁻⁶ V) and the first two share a miss of 1.75 V each", 1e-6)
fit_case([2, 2, 2], Y, 0.75, "breaks",
         "all three readings at 2 s: the columns point the same way and AᵀA cannot be inverted. The best Ax is still (2, 2, 2) V, but any slope reaches it; this keeps 0.75 V/s")
fit_case([2, 2, 2], Y, 0, "breaks", "the same readings with the slope kept at 0 V/s: a different x, the same Ax and the same leftover")
fit_case(T, [1, 2, 0], 0, "other",
         "readings 1, 2, 3 V with the last one wrongly noted as 0 V: the slope turns from +1 to −0.5 V/s. One bad reading moves the whole line")
case("reach", [T, 4], reach(exact(T), F(4)), "V", "typical", "where the plane for 1, 2 and 3 s cuts the box from 0 to 4 V: four corners, in order round the edge")
case("reach", [[2, 2, 2], 4], reach(exact([2, 2, 2]), F(4)), "V", "breaks", "all times equal: the plane has shrunk to the box's diagonal, a line")
case("view", [[2, 4, 2], -30, 22, [2, 2, 2]], view([2, 4, 2], -30, 22, [2, 2, 2]), "V", "sign", "2 V up the reading-2 axis from the centre is drawn straight up, foreshortened to 1.85 V")
case("view", [[4, 2, 2], -30, 22, [2, 2, 2]], view([4, 2, 2], -30, 22, [2, 2, 2]), "V", "sign", "2 V along the reading-1 axis is drawn to the right and slightly up: that axis points away from the viewer")

print(json.dumps(cases, ensure_ascii=False))

"""Reference script for plans/gradient-descent.md. Standard library only.

The bowl is f = (l1 s^2 + l2 t^2) / 2, where s and t are the errors along its steep and its flat axis. All plain numbers.

The tool multiplies each error by its own factor, axis by axis. This script does not. It builds the full matrix Q of the
bowl in the plane, where the axes are tilted by the 7-24-25 angle so that every number is an exact fraction, takes the step
x - eta Q x again and again, and only then reads off the errors along the axes. The largest safe step, the best step and
the numbers of steps are found by searching and counting, and then compared with the formulas in the plan.
Prints the plan's check cases as one JSON list.
"""
import json
import math
import random
from fractions import Fraction as F

FLAT, STEEP = (F(24, 25), F(7, 25)), (F(-7, 25), F(24, 25))     # the two axes, unit arrows in the plane


def exact(v):
    return v if isinstance(v, F) else F(str(v))


def to_plane(e):
    s, t = map(exact, e)
    return [t * FLAT[i] + s * STEEP[i] for i in (0, 1)]


def to_axes(p):
    p = [exact(v) for v in p]
    return [sum(p[i] * STEEP[i] for i in (0, 1)), sum(p[i] * FLAT[i] for i in (0, 1))]


def matrix(l1, l2):
    l1, l2 = exact(l1), exact(l2)
    return [[l1 * STEEP[i] * STEEP[j] + l2 * FLAT[i] * FLAT[j] for j in (0, 1)] for i in (0, 1)]


def times(Q, x):
    return [Q[i][0] * x[0] + Q[i][1] * x[1] for i in (0, 1)]


def bowl(l1, l2, e):
    x = to_plane(e)
    g = times(matrix(l1, l2), x)
    return (x[0] * g[0] + x[1] * g[1]) / 2


def path(l1, l2, eta, e, n):
    Q, x, eta = matrix(l1, l2), to_plane(e), exact(eta)
    out = [to_axes(x)]
    for _ in range(n):
        g = times(Q, x)
        x = [x[i] - eta * g[i] for i in (0, 1)]
        out.append(to_axes(x))
    return out


def factors(l1, l2, eta):
    """What one step does to an error of 1 along each axis alone."""
    return [path(l1, l2, eta, (1, 0), 1)[1][0], path(l1, l2, eta, (0, 1), 1)[1][1]]


def worst(l1, l2, eta):
    r = factors(l1, l2, eta)
    return max(abs(r[0]), abs(r[1])) if exact(l2) else abs(r[0])


def choices(l1, l2):
    l1, l2 = exact(l1), exact(l2)
    if l2 == 0:
        return {"limit": 2 / l1, "best": 1 / l1, "bestFactor": F(0), "ratio": None}
    return {"limit": 2 / l1, "best": 2 / (l1 + l2), "bestFactor": (l1 - l2) / (l1 + l2), "ratio": l1 / l2}


def steps_to(rho, part):
    """Count: how many times must 1 be multiplied by rho until at most `part` is left?"""
    rho, part, left, n = exact(rho), exact(part), F(1), 0
    if rho >= 1:
        return None
    if rho.denominator > 10 ** 6:
        rho, part, left = float(rho), float(part), 1.0
    while left > part:
        left, n = left * rho, n + 1
        if n == 60 and isinstance(left, F):                        # long counts go on in floating point
            rho, part, left = float(rho), float(part), float(left)
    return n


def contour(l1, l2, h):
    def reach(axis):
        if bowl(l1, l2, (1, 0) if axis == 0 else (0, 1)) == 0:
            return None
        lo, hi = 0.0, 1e6
        curve = float(2 * bowl(l1, l2, (1, 0) if axis == 0 else (0, 1)))
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if curve * mid * mid / 2 < h else (lo, mid)
        return (lo + hi) / 2
    return [reach(0), reach(1)]


def distance(l2, e):
    s, t = map(float, e)
    return abs(s) if exact(l2) == 0 else math.sqrt(s * s + t * t)


def kind(r):
    r = exact(r)
    one = path(1, 1, 1 - r, (1, 0), 2)                              # a bowl whose steep factor is r: watch two steps
    a, b, c = (p[0] for p in one)
    if b == a:
        return "stays"
    if b == 0:
        return "lands"
    if b > 0:
        return "creeps"
    return "jumps" if abs(b) < 1 else "sticks" if abs(b) == 1 else "grows"


# ---- assertions
rng = random.Random(5)
grid = [(F(rng.randint(10, 40), 10), F(rng.randint(0, 20), 20), F(rng.randint(0, 220), 100)) for _ in range(150)]
for l1, l2, eta in grid + [(F(2), F(1, 5), F(4, 5)), (F(1), F(1), F(1)), (F(2), F(0), F(4, 5))]:
    e = (F(rng.randint(-14, 14), 10), F(rng.randint(-24, 24), 10))
    r, walk = factors(l1, l2, eta), path(l1, l2, eta, e, 12)
    assert r == [1 - eta * l1, 1 - eta * l2]                                              # the factors are 1 - eta l
    for n, p in enumerate(walk):
        assert p == [e[0] * r[0] ** n, e[1] * r[1] ** n]                                  # the axes never mix, exactly
    assert to_axes(to_plane(e)) == list(e)
    assert bowl(l1, l2, e) == (l1 * e[0] ** 2 + l2 * e[1] ** 2) / 2
    c = choices(l1, l2)
    tiny = F(1, 10 ** 6)
    assert worst(l1, l2, c["limit"]) == 1                                                 # exactly at the limit: stuck
    assert worst(l1, l2, c["limit"] - tiny) < 1 < worst(l1, l2, c["limit"] + tiny)        # one side shrinks, the other grows
    assert worst(l1, l2, c["best"]) == c["bestFactor"]
    assert all(worst(l1, l2, F(k, 50) * c["limit"]) >= c["bestFactor"] for k in range(51))    # no step does better
    # the first step leaves at right angles to the contour line, and points at x* only on a round bowl or from an axis
    x, g = to_plane(e), times(matrix(l1, l2), to_plane(e))
    towards = x[0] * g[1] - x[1] * g[0] == 0
    assert towards == (l1 == l2 or e[0] == 0 or e[1] == 0 or (l1 * e[0] == 0 and l2 * e[1] == 0))
    if any(e):
        a, b = (float(v) if v is not None else None for v in contour(l1, l2, float(bowl(l1, l2, e)))) if bowl(l1, l2, e) else (0, 0)
        if a and b:
            th = math.atan2(float(e[1]) / b, float(e[0]) / a)                             # the ellipse through the start
            tangent = (-a * math.sin(th), b * math.cos(th))
            assert abs(tangent[0] * float(l1 * e[0]) + tangent[1] * float(l2 * e[1])) < 1e-6
# "about 2.3 times the ratio" for the number of steps at the best step
for ratio in (5, 10, 20, 40, 80):
    n = steps_to(choices(F(ratio), 1)["bestFactor"], F(1, 100))
    assert abs(n - math.log(100) / 2 * ratio) < 1.2, (ratio, n)
# past the limit, a start exactly on the flat axis arrives, but the rounding of ordinary numbers ends that luck
Q, x = [[float(v) for v in row] for row in matrix(2, F(1, 5))], [float(v) for v in to_plane((0, 2))]
sizes = []
for _ in range(400):
    x = [x[i] - 1.2 * (Q[i][0] * x[0] + Q[i][1] * x[1]) for i in (0, 1)]
    sizes.append(math.hypot(*x))
assert min(sizes) < 1e-6 and sizes[-1] > 1e6
assert float(path(2, F(1, 5), F(6, 5), (0, 2), 60)[-1][0]) == 0
# least squares: |Ax - y|^2 with singular values 2 and 0.5 has the curvatures 2 s^2, so the limit is 1 / s1^2
s1, s2 = F(2), F(1, 2)
assert choices(2 * s1 ** 2, 2 * s2 ** 2)["limit"] == 1 / s1 ** 2 and choices(2 * s1 ** 2, 2 * s2 ** 2)["ratio"] == (s1 / s2) ** 2


def plain(v):
    if isinstance(v, F):
        return float(v)
    if isinstance(v, dict):
        return {k: plain(w) for k, w in v.items()}
    return [plain(w) for w in v] if isinstance(v, list) else v


cases = []


def case(fn, args, value, units, tag, note, tol=1e-9):
    cases.append({"fn": fn, "args": args, "expect": plain(value), "tol": tol, "units": units, "tag": tag, "note": note})


N = "no unit"
case("factors", [2, 0.2, 0.8], factors(2, .2, .8), N, "typical", "the starting bowl and step: the steep error is multiplied by −0.60 each step, the flat one by 0.84")
case("factors", [2, 0.2, 0.1], factors(2, .2, .1), N, "sign", "a small step: both factors are above 0, so the path crosses neither axis")
case("factors", [2, 0.2, 0], factors(2, .2, 0), N, "limit-zero", "a step of zero: both factors are 1 and nothing moves")
case("path", [2, 0.2, 0.8, [1, 2], 3], path(2, .2, .8, (1, 2), 3), N, "typical", "the start (1, 2), first the steep error and then the flat one, and three steps: the steep error changes sign every time")
case("path", [2, 0.2, 0.5, [1, 2], 2], path(2, .2, .5, (1, 2), 2), N, "other", "a step of 1/λ₁: one step puts the path on the flat axis, and it stays there")
case("path", [2, 0.2, 1, [1, 2], 2], path(2, .2, 1, (1, 2), 2), N, "breaks", "exactly at the limit 2/λ₁: the steep error jumps between 1 and −1 for ever")
case("path", [2, 0.2, 1.2, [0, 2], 3], path(2, .2, 1.2, (0, 2), 3), N, "breaks", "past the limit, but with no steep error at the start: the path still goes in along the flat axis")
case("path", [2, 0, 0.8, [1, 2], 3], path(2, 0, .8, (1, 2), 3), N, "limit-zero", "a valley with a level floor: the flat number stays 2, and the path ends at the lowest point nearest to the start")
case("path", [4, 0.05, 2.2, [1, 2], 0], path(4, .05, 2.2, (1, 2), 0), N, "other", "no steps: only the start")
case("bowl", [2, 0.2, [1, 2]], bowl(2, .2, (1, 2)), N, "typical", "the height of the starting point: half of 2 × 1² + 0.2 × 2²")
case("contour", [2, 0.2, 1.4], contour(2, .2, 1.4), N, "typical", "the contour line through the starting point reaches 1.18 along the steep axis and 3.74 along the flat one", 1e-6)
case("contour", [2, 0, 1.4], contour(2, 0, 1.4), N, "limit-zero", "a level floor: the contour line is a pair of straight lines, with no end along the flat axis", 1e-6)
case("choices", [2, 0.2], choices(2, .2), N, "typical", "the starting bowl: the limit is 1, the best step is 0.909, and there each error keeps 9/11 of its size per step")
case("choices", [1, 1], choices(1, 1), N, "other", "a round bowl: the best step of 1 lands on the lowest point in one go")
case("choices", [2, 0], choices(2, 0), N, "breaks", "a level floor: only the steep axis counts, so the best step is 1/λ₁ and not 2/(λ₁ + λ₂)")
case("choices", [4, 0.05], choices(4, .05), N, "limit-infinity", "the longest valley on the page, 80 to 1: the best step is just short of the limit and still keeps 97.5% of the error")
case("worst", [2, 0.2, 0.8], worst(2, .2, .8), N, "typical", "the flat axis is the slower one")
case("worst", [2, 0.2, 0.99], worst(2, .2, .99), N, "other", "just under the limit the steep axis is the slower one: 0.98")
case("worst", [2, 0, 0.8], worst(2, 0, .8), N, "limit-zero", "a level floor: the flat axis does not count, so the steep one sets the pace")
case("stepsTo", [0.84, 0.01], steps_to(.84, .01), "steps", "typical", "0.84 per step: 1% is left after 27 steps")
case("stepsTo", [0.1, 0.01], steps_to(.1, .01), "steps", "other", "0.1 per step: exactly 1% after 2 steps, which counts")
case("stepsTo", [0, 0.01], steps_to(0, .01), "steps", "limit-zero", "a factor of 0: one step")
case("stepsTo", [0.9995, 0.01], steps_to(.9995, .01), "steps", "limit-infinity", "the flattest floor and the smallest step on the page: 9209 steps")
case("stepsTo", [1, 0.01], steps_to(1, .01), "steps", "breaks", "a factor of 1: never")
case("kind", [0.84], kind(.84), "a word", "typical", "between 0 and 1: closer, on the same side")
case("kind", [-0.6], kind(-.6), "a word", "sign", "between −1 and 0: across to the other side, and closer")
case("kind", [0], kind(0), "a word", "limit-zero", "0: there in one step")
case("kind", [1], kind(1), "a word", "other", "1: nothing changes")
case("kind", [-1], kind(-1), "a word", "other", "−1: across to the same distance")
case("kind", [-1.08], kind(-1.08), "a word", "other", "below −1: across, and further out")
case("toPlane", [[1, 2]], to_plane((1, 2)), N, "typical", "the start in the plane of the figure: steep 1 and flat 2 is the point (1.64, 1.52)")
case("toAxes", [[1.64, 1.52]], to_axes((1.64, 1.52)), N, "typical", "and back again")
case("distance", [0.2, [1, 2]], distance(.2, (1, 2)), N, "typical", "the start is √5 from the lowest point")
case("distance", [0, [1, 2]], distance(0, (1, 2)), N, "limit-zero", "a level floor: the nearest lowest point is only 1 away")

if __name__ == "__main__":
    print(json.dumps(cases, ensure_ascii=False))

"""Reference script for plans/quadratic-form.md. Standard library only.

A = [[a, b], [b, c]] is a symmetric matrix of plain numbers, x is a unit vector at the angle deg.

The tool gets the eigenvalues from the root formula and their axes from an arctangent. This script uses neither. It walks x
round the circle and looks for the direction where Ax has no part sideways to x. That part changes its sign within every
quarter turn, so halving the quarter again and again traps the direction. The eigenvalue is then the height there. The shape
is read from exact fractions, from the signs of a + c and ac - b^2, with no eigenvalue at all.
Prints the plan's check cases as one JSON list.
"""
import json
import math
import random
from fractions import Fraction as Q

EPS = 1e-9          # the tool takes an eigenvalue closer to zero than this for zero


def unit(deg):
    return math.cos(math.radians(deg)), math.sin(math.radians(deg))


def times(a, b, c, x):
    return a * x[0] + b * x[1], b * x[0] + c * x[1]


def surface(a, b, c, x1, x2):
    """The double sum over the entries, term by term."""
    A, x = ((a, b), (b, c)), (x1, x2)
    return math.fsum(x[i] * A[i][j] * x[j] for i in range(2) for j in range(2))


def height(a, b, c, deg):
    return surface(a, b, c, *unit(deg))


def sideways(a, b, c, deg):
    x = unit(deg)
    ax = times(a, b, c, x)
    return x[0] * ax[1] - x[1] * ax[0]


def eigen(a, b, c):
    if b == 0:                                  # the axes are x1 and x2 themselves. When a = c any two would do: x1 first
        return (a, c, 0.0, 90.0) if a >= c else (c, a, 90.0, 0.0)
    lo, hi = 0.0, 90.0
    s = sideways(a, b, c, lo)
    for _ in range(80):
        mid = (lo + hi) / 2
        if (sideways(a, b, c, mid) > 0) == (s > 0):
            lo = mid
        else:
            hi = mid
    d, e = lo, lo + 90
    hd, he = height(a, b, c, d), height(a, b, c, e)
    pair = (hd, he, d, e) if hd >= he else (he, hd, e, d)
    return tuple(0.0 if i < 2 and abs(v) < EPS else v for i, v in enumerate(pair))


def turn(a, b, c, deg):
    x = unit(deg)
    ax = times(a, b, c, x)
    size = math.hypot(*ax)
    if size < EPS:
        return None
    return math.degrees(math.acos(max(-1.0, min(1.0, (x[0] * ax[0] + x[1] * ax[1]) / size))))


def shape(a, b, c):
    """Signs only: ac - b^2 is the product of the eigenvalues, a + c is their sum."""
    a, b, c = Q(a), Q(b), Q(c)
    det, tr = a * c - b * b, a + c
    if tr and abs(det / tr) < Q(EPS):           # one eigenvalue is about det / tr: the tool takes it for zero
        det = Q(0)
    if det < 0:
        return "saddle"
    if det > 0:
        return "bowl" if tr > 0 else "dome"
    return "trough" if tr > 0 else "ridge" if tr < 0 else "flat"


LOWEST = {"bowl": "one", "trough": "line", "saddle": "none", "ridge": "none", "dome": "none", "flat": "all"}


def zero_lines(a, b, c):
    """Directions from 0 to 180 degrees with height zero: walk half a turn and trap each change of sign."""
    s = shape(a, b, c)
    l1, l2, d1, d2 = eigen(a, b, c)
    if s in ("trough", "ridge"):
        return [d2 % 180 if s == "trough" else d1 % 180]
    if s != "saddle":
        return []
    out = []
    for lo, hi in ((d1, d1 + 90), (d1 - 90, d1)):         # one between each pair of neighboring axes
        s0 = height(a, b, c, lo) > 0
        for _ in range(80):
            mid = (lo + hi) / 2
            if (height(a, b, c, mid) > 0) == s0:
                lo = mid
            else:
                hi = mid
        out.append(lo % 180)
    return sorted(out)


def levels(a, b, c, reach):
    """A height h is reached when going out along one of the axes gets there within the reach: h = l r^2."""
    ends = eigen(a, b, c)[:2]
    return [h for h in range(-200, 201) if h and any(m * h > 0 and h / m <= reach ** 2 for m in ends)]


def level_curve(a, b, c, h, reach, n):
    """Points of height h: go out along an axis (or across it) until the height is h."""
    l1, l2, d1, _ = eigen(a, b, c)
    e1 = unit(d1)
    e2 = (-e1[1], e1[0])

    def at(u, v):
        return [u * e1[0] + v * e2[0], u * e1[1] + v * e2[1]]
    if l1 * h > 0 and l2 * h > 0:
        r1, r2 = math.sqrt(h / l1), math.sqrt(h / l2)
        return [[at(r1 * math.cos(2 * math.pi * k / n), r2 * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]]
    if l1 * h <= 0 and l2 * h <= 0:
        return []
    first = l1 * h > 0
    main, other = (l1, l2) if first else (l2, l1)
    out = []
    for side in (1, -1):
        w = [-reach + 2 * reach * k / n for k in range(n + 1)]
        m = [side * math.sqrt((h - other * t * t) / main) for t in w]
        out.append([at(p, t) if first else at(t, p) for p, t in zip(m, w)])
    return out


def stops(a, b, c):
    l1, l2, d1, _ = eigen(a, b, c)
    return [] if l1 == l2 else [(d1 + 90 * k) % 360 for k in range(4)]


def on_axis(a, b, c, deg):
    """On an eigenvector Ax has no sideways part. Which one it is, the height tells."""
    if abs(sideways(a, b, c, deg)) > 1e-7:
        return ""
    l1, l2, _, _ = eigen(a, b, c)
    return "all" if l1 == l2 else "first" if abs(height(a, b, c, deg) - l1) < abs(height(a, b, c, deg) - l2) else "second"


def snap(a, b, c, deg):
    for s in stops(a, b, c):
        if abs((deg - s + 180) % 360 - 180) <= 1.5:
            return s
    return math.floor(deg + 0.5) % 360


def step(a, b, c, deg, way):
    """Walk on in thousandths of a degree until a multiple of 5 or an axis has been passed."""
    marks = [5.0 * k for k in range(72)] + stops(a, b, c)
    ahead = [((m - deg) * way) % 360 for m in marks]
    near = min(d for d in ahead if 1e-6 < d < 360 - 1e-6)
    return marks[ahead.index(near)]


def verify():
    rng = random.Random(7)
    seen = {}
    for i in range(400):
        a, b, c = (Q(rng.randint(-60, 60), 20) for _ in range(3))
        if i % 8 == 0:                                                      # make troughs and ridges on purpose
            p, q, s = rng.randint(-7, 7), rng.randint(-7, 7), rng.choice((-1, 1))
            a, b, c = Q(s * p * p, 20), Q(s * p * q, 20), Q(s * q * q, 20)
        word = shape(a, b, c)
        seen[word] = seen.get(word, 0) + 1
        a, b, c = float(a), float(b), float(c)
        l1, l2, d1, d2 = eigen(a, b, c)
        assert abs(l1 + l2 - (a + c)) < 1e-9 and abs(l1 * l2 - (a * c - b * b)) < 1e-9
        assert abs(abs(d1 - d2) - 90) < 1e-9
        # the word from the entries is the word from the signs of the eigenvalues
        signs = {(1, 1): "bowl", (1, 0): "trough", (1, -1): "saddle", (0, -1): "ridge", (-1, -1): "dome", (0, 0): "flat"}
        assert signs[((l1 > 0) - (l1 < 0), (l2 > 0) - (l2 < 0))] == word
        for deg in range(0, 360, 3):
            h = height(a, b, c, deg)
            assert l2 - 1e-9 <= h <= l1 + 1e-9
            # the average of the two eigenvalues, and a cosine that goes round twice
            assert abs(h - ((l1 + l2) / 2 + (l1 - l2) / 2 * math.cos(math.radians(2 * (deg - d1))))) < 1e-9
            # the slope of the height is twice the sideways part of Ax
            t = 1e-4
            slope = (height(a, b, c, deg + t) - height(a, b, c, deg - t)) / math.radians(2 * t)
            assert abs(slope - 2 * sideways(a, b, c, deg)) < 1e-6
            assert math.hypot(*times(a, b, c, unit(deg))) <= 6 + 1e-9       # a third of Ax stays within 2 in the figure
        for z in zero_lines(a, b, c):
            assert abs(height(a, b, c, z)) < 1e-9
        # no level is missing and none is too many: compare with the heights on a fine net over the disk
        net = [surface(a, b, c, r / 8 * x, r / 8 * y) for r in range(0, 17) for x, y in map(unit, (d1 + 5 * k for k in range(36)))]
        for h in range(-26, 27):
            assert h == 0 or (h in levels(a, b, c, 2)) == (min(net) - 1e-9 <= h <= max(net) + 1e-9) or abs(h - 4 * l1) < 1e-8 or abs(h - 4 * l2) < 1e-8
        for h in (-3, 1, 2):
            for branch in level_curve(a, b, c, h, 3.2, 12):
                for p in branch:
                    assert abs(surface(a, b, c, *p) - h) < 1e-6 * (1 + abs(p[0]) ** 2 + abs(p[1]) ** 2)
        if b and a > 0 and c > 0:                                           # raising b spreads the eigenvalues, a + c stays
            wide = eigen(a, b * 1.1, c)
            assert wide[0] > l1 and wide[1] < l2 + 1e-12
            assert (word == "bowl") == (abs(b) < math.sqrt(a * c) - 1e-12)
    assert set(seen) >= {"bowl", "trough", "saddle", "ridge", "dome"}, seen
    # the trough (x1 + x2)^2 with a straight slope added: across the flat line it only moves, along it there is no floor
    for t in (0, 1, 10, 1000):
        assert surface(1, 1, 1, 0.5 + t, 0.5 - t) - 2 * 1 == -1 and surface(1, 1, 1, -t, t) - 2 * t == -2 * t


def tidy(v):
    return [tidy(w) for w in v] if isinstance(v, list) else v


def cases():
    out = []

    def add(fn, args, expect, tag, note, tol=1e-9, units=""):
        out.append({"fn": fn, "args": args, "expect": tidy(expect), "tol": tol, "units": units, "tag": tag, "note": note})

    def eig(args, tag, note):
        l1, l2, d1, d2 = eigen(*args)
        add("eigen", args, {"l1": l1, "l2": l2, "deg1": d1 % 180, "deg2": d2 % 180}, tag, note)
        out[-1]["units"] = "l1 and l2 plain numbers, deg1 and deg2 in degrees"
    eig([2, 0.8, 1], "typical", "the long bowl: 2.44 along 29 degrees and 0.56 along 119 degrees")
    eig([1, 2, 1], "typical", "every entry above zero, and still one eigenvalue is -1")
    eig([1, 1, 1], "typical", "the trough: 2 and exactly 0")
    eig([2, -0.8, 1], "sign", "b below zero: the same eigenvalues, and the axes are the mirror image")
    eig([-3, 3, 3], "typical", "the axis of the larger eigenvalue is past 45 degrees")
    eig([1, 0, 2], "limit-zero", "b = 0: the eigenvalues are the diagonal, and the axes are x1 and x2")
    eig([1, 0, 1], "limit-zero", "a = c and b = 0: every direction is an eigenvector, and the tool draws x1 and x2")
    eig([1, 1000000, 1], "limit-infinity", "b far above a and c: the eigenvalues go to +b and -b, at 45 and 135 degrees")
    for args, note in (([2, 0.8, 1], "ac = 2 is above b^2 = 0.64"), ([1, 1, 1], "ac = b^2"), ([1, 2, 1], "ac = 1 is below b^2 = 4"),
                       ([-1, 1, -1], "one eigenvalue zero, the other below it"), ([-2, 0.5, -1], "both eigenvalues below zero"),
                       ([0, 0, 0], "the zero matrix")):
        add("shape", args, shape(*args), "sign", note)
        add("lowest", args, LOWEST[shape(*args)], "typical", "how many lowest points the " + shape(*args) + " has")
    add("shape", [3, 0.05, 0.05], shape(Q(3), Q(1, 20), Q(1, 20)), "typical", "one small eigenvalue, 0.049: still a bowl")
    near = [1, 1, 1.000000001]
    assert Q(near[0]) * Q(near[2]) - Q(near[1]) ** 2 > 0
    add("shape", near, shape(*near), "breaks",
        "the smaller eigenvalue is 5e-10, so this is a bowl. The tool takes anything under 1e-9 for zero and says trough. The sliders cannot come nearer to zero than 0.0004 without reaching it")
    add("times", [2, 0.8, 1, 0], list(times(2, 0.8, 1, unit(0))), "typical", "x along x1: Ax is the first column")
    add("height", [2, 0.8, 1, 0], height(2, 0.8, 1, 0), "typical", "x along x1: the height is a")
    add("height", [2, 0.8, 1, 90], height(2, 0.8, 1, 90), "typical", "x along x2: the height is c")
    add("height", [1, 2, 1, 135], height(1, 2, 1, 135), "sign", "the saddle at 135 degrees: below zero")
    add("height", [1, 2, 1, 315], height(1, 2, 1, 315), "sign", "the opposite x has the same height")
    add("surface", [1, 2, 1, 1.5, -0.5], surface(1, 2, 1, 1.5, -0.5), "typical", "a point off the unit circle")
    add("turn", [2, 0.8, 1, 0], turn(2, 0.8, 1, 0), "typical", "x along x1: Ax is turned by 21.8 degrees", units="degrees")
    add("turn", [1, 2, 1, 45], 0.0, "typical", "x on the first axis: Ax points the same way", 1e-6, "degrees")
    assert turn(1, 2, 1, 45) < 1e-5
    add("turn", [1, 2, 1, 135], 180.0, "sign", "x on the axis with -1: Ax points the opposite way", 1e-6, "degrees")
    assert turn(1, 2, 1, 135) > 180 - 1e-5
    add("turn", [1, 1, 1, 135], turn(1, 1, 1, 135), "limit-zero", "x along the flat line of the trough: Ax is zero and has no direction")
    add("trace", [2, 0.8, 1], math.fsum(eigen(2, 0.8, 1)[:2]), "typical", "a + c is the sum of the eigenvalues")
    add("det", [2, 0.8, 1], math.prod(eigen(2, 0.8, 1)[:2]), "typical", "ac - b^2 is the product of the eigenvalues")
    add("products", [2, 0.8, 1], {"ac": float(Q(2) * 1), "bb": float(Q(4, 5) ** 2)}, "typical", "the two parts of the determinant")
    for args, note in (([1, 2, 1, 225], "the saddle at 225 degrees: on the first axis, on its far side"), ([1, 2, 1, 315], "on the second axis"),
                       ([1, 2, 1, 50], "5 degrees beside an axis is not on it"), ([1, 0, 1, 50], "round bowl: every direction is an axis")):
        add("onAxis", args, on_axis(*args), "typical", note)
    add("zeroLines", [1, 2, 1], zero_lines(1, 2, 1), "typical", "the saddle is level along two directions", units="degrees")
    add("zeroLines", [1, 1, 1], zero_lines(1, 1, 1), "typical", "the trough is level along one", 1e-6, "degrees")
    add("zeroLines", [2, 0.8, 1], zero_lines(2, 0.8, 1), "typical", "a bowl is level along none")
    add("levels", [1, 2, 1, 1.5], levels(1, 2, 1, 1.5), "typical", "the whole heights that a saddle with 3 and -1 reaches within 1.5 of the origin")
    add("levels", [2, 0.8, 1, 1.5], levels(2, 0.8, 1, 1.5), "typical", "the long bowl: from the first whole height above the origin")
    add("levelCurve", [2, 0, 0.5, 2, 3, 4], level_curve(2, 0, 0.5, 2, 3, 4), "typical", "height 2 on a bowl: an ellipse that reaches 1 along x1 and 2 along x2")
    add("levelCurve", [1, 1, 1, 2, 3, 2], level_curve(1, 1, 1, 2, 3, 2), "typical", "height 2 on the trough: two straight lines 1 from the origin")
    add("levelCurve", [1, 2, 1, -1, 3, 2], level_curve(1, 2, 1, -1, 3, 2), "sign", "height -1 on the saddle: two branches along the second axis")
    add("levelCurve", [1, 0, 1, -1, 3, 2], level_curve(1, 0, 1, -1, 3, 2), "typical", "a bowl never comes below zero")
    add("span", [2, 0.8, 1], max(3, *map(abs, eigen(2, 0.8, 1)[:2])), "typical", "the figures show heights up to 3")
    add("span", [3, 3, 3], max(3, *map(abs, eigen(3, 3, 3)[:2])), "limit-infinity", "all sliders at their end: the largest height is 6")
    add("angle", [-1, -1], math.degrees(math.atan(1)) + 180, "sign", "down and to the left is 225 degrees, not -135", units="degrees")
    add("snap", [2, 0.8, 1, 30.2], snap(2, 0.8, 1, 30.2), "typical", "a drag within 1.5 degrees of an axis lands on it", units="degrees")
    add("snap", [2, 0.8, 1, 40.4], snap(2, 0.8, 1, 40.4), "typical", "elsewhere a drag lands on a whole degree", units="degrees")
    add("snap", [1, 0, 1, 359.7], snap(1, 0, 1, 359.7), "typical", "round bowl: no axis is special, and 360 degrees is 0", units="degrees")
    add("step", [2, 0.8, 1, 25, 1], step(2, 0.8, 1, 25, 1), "typical", "a key press stops at an axis on its way", units="degrees")
    add("step", [2, 0.8, 1, 20, -1], step(2, 0.8, 1, 20, -1), "typical", "otherwise it goes to the next multiple of 5 degrees", units="degrees")
    add("step", [2, 0.8, 1, 0, -1], step(2, 0.8, 1, 0, -1), "sign", "down from 0 degrees comes 355 degrees", units="degrees")
    return out


if __name__ == "__main__":
    verify()
    print("[\n" + ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in cases()) + "\n]")

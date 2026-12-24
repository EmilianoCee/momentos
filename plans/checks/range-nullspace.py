"""Reference script for plans/range-nullspace.md. Standard library only.

A = [a1 a2] has two columns of plain numbers, x is an input and b a target.

The tool works with the determinant, with a unit vector along the longer column, with Cramer's rule, and with closed formulas
for the shortest solution and for the smaller singular value. This script uses none of them. It eliminates row by row on exact
fractions: the pivots count the rank, a column without a pivot gives the null space, and a row 0 = c says that nothing solves
Ax = b. The closest reachable point is trapped by halving, and the farthest move of a solution is found by turning b all the way
round. Prints the plan's check cases as one JSON list.
"""
import json
import math
import random
from fractions import Fraction as Q

BOX = 4             # a1, a2 and b stay within this distance of the axes
NEAR = Q(1, 10)     # a drag of b this close to the range lands on it


def exact(v):
    return [Q(str(c)) for c in v]


def reduce(a1, a2, b=(0, 0)):
    """The rows [a1, a2 | b] in reduced echelon form, the columns that have a pivot, and the product of the pivots, its sign
    turned for every swap of rows."""
    a1, a2, b = exact(a1), exact(a2), exact(b)
    rows, pivots, r, product = [[a1[i], a2[i], b[i]] for i in (0, 1)], [], 0, Q(1)
    for c in (0, 1):
        k = next((i for i in range(r, 2) if rows[i][c] != 0), None)
        if k is None:
            continue
        rows[r], rows[k] = rows[k], rows[r]
        product *= rows[r][c] * (1 if k == r else -1)
        rows[r] = [v / rows[r][c] for v in rows[r]]
        for i in (0, 1):
            if i != r:
                rows[i] = [v - rows[i][c] * w for v, w in zip(rows[i], rows[r])]
        pivots.append(c)
        r += 1
    return rows, pivots, product


def eliminate(a1, a2, b=(0, 0)):
    return reduce(a1, a2, b)[:2]


def rank(a1, a2):
    return len(eliminate(a1, a2)[1])


def det(a1, a2):
    """The product of the pivots, and zero when a column has none."""
    rows, pivots, product = reduce(a1, a2)
    return float(product) if len(pivots) == 2 else 0.0


def null_vector(a1, a2):
    """Set the unknown without a pivot to 1 and read off the other one."""
    rows, pivots = eliminate(a1, a2)
    if len(pivots) != 1:
        return None
    return [-rows[0][1], Q(1)] if pivots == [0] else [Q(1), Q(0)]


def null_line(a1, a2):
    n = null_vector(a1, a2)
    return None if n is None else [float(v) for v in n]


def range_line(a1, a2):
    """The column with the pivot."""
    pivots = eliminate(a1, a2)[1]
    return [float(v) for v in exact((a1, a2)[pivots[0]])] if len(pivots) == 1 else None


def mix(a1, a2, x):
    a1, a2, x = exact(a1), exact(a2), exact(x)
    return [float(x[0] * a1[i] + x[1] * a2[i]) for i in (0, 1)]


def closest(a1, a2, b):
    """Slide along the range until the leftover has no part along it. That part changes its sign once, so halving traps it."""
    pivots = eliminate(a1, a2)[1]
    if len(pivots) == 2:
        return [float(v) for v in b]
    if not pivots:
        return [0.0, 0.0]
    v = [float(c) for c in (a1, a2)[pivots[0]]]
    lo, hi = -1e4, 1e4
    for _ in range(200):
        mid = (lo + hi) / 2
        if (b[0] - mid * v[0]) * v[0] + (b[1] - mid * v[1]) * v[1] > 0:
            lo = mid
        else:
            hi = mid
    return [lo * v[0], lo * v[1]]


def gap(a1, a2, b):
    p = closest(a1, a2, b)
    return math.hypot(b[0] - p[0], b[1] - p[1])


def count(a1, a2, b):
    rows, pivots = eliminate(a1, a2, b)
    if any(row[2] != 0 for row in rows[len(pivots):]):
        return "none"
    return {2: "one", 1: "line", 0: "plane"}[len(pivots)]


def solve(a1, a2, b):
    """Back substitution with the free unknown at 0. Then slide along the null space to the point nearest to the origin."""
    if count(a1, a2, b) == "none":
        return None
    rows, pivots = eliminate(a1, a2, b)
    x = [Q(0), Q(0)]
    for r, c in enumerate(pivots):
        x[c] = rows[r][2]
    n = null_vector(a1, a2)
    if n is not None:
        s = -(x[0] * n[0] + x[1] * n[1]) / (n[0] ** 2 + n[1] ** 2)
        x = [x[0] + s * n[0], x[1] + s * n[1]]
    return [float(v) for v in x]


def swing(a1, a2):
    """Turn a step of length 1 in b all the way round, and keep the longest move of the solution."""
    if rank(a1, a2) < 2:
        return None
    one, two = solve(a1, a2, (1, 0)), solve(a1, a2, (0, 1))

    def move(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return math.hypot(c * one[0] + s * two[0], c * one[1] + s * two[1])
    top = max(range(180), key=move)
    lo, hi = top - 1.0, top + 1.0
    for _ in range(100):
        p, q = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if move(p) < move(q):
            lo = p
        else:
            hi = q
    return move(lo)


def tenths(v):
    return math.floor(v * 10 + 0.5) / 10


def limit(a1):
    """The largest multiple of a1, in tenths, that stays in the box."""
    big = max(abs(c) for c in exact(a1))
    if big == 0:
        return None
    k = 0
    while Q(k + 1, 10) * big <= BOX:
        k += 1
    return k / 10


def multiple(a1, a2):
    """Turn a2 onto the line of a1, to the side it leans to: the multiple of a1, in tenths, with the length nearest to that of a2.
    Never 0 for an a2 that is not zero, so that a short one does not vanish."""
    top = limit(a1)
    if top is None:
        return None
    long1, long2 = math.hypot(*a1), math.hypot(*a2)
    k = min(range(1 if any(a2) else 0, round(top * 10) + 1), key=lambda j: abs(j / 10 * long1 - long2))
    lean = a1[0] * a2[0] + a1[1] * a2[1]
    return -k / 10 if lean < 0 and k else k / 10


def times(a1, t):
    return [float(c * Q(str(t))) for c in exact(a1)]


def aim(a1, p):
    """The multiple of a1, in tenths, that is nearest to p of all that fit in the box."""
    top = limit(a1)
    if top is None:
        return None
    far = lambda k: math.hypot(p[0] - k / 10 * a1[0], p[1] - k / 10 * a1[1])
    return min(range(-round(top * 10), round(top * 10) + 1), key=far) / 10


def slide(a1, t, dx, dy):
    """One tenth more or one less: the one that goes farther to the side of the key. Neither when both go equally far."""
    top = limit(a1)
    if top is None:
        return t
    go = {way: way * (dx * a1[0] + dy * a1[1]) for way in (1, -1)}
    if go[1] == go[-1]:
        return t
    return max(-top, min(top, round(t + max(go, key=go.get) / 10, 1)))


def step(v, way, edge):
    """The next tenth above or below v, and never past the edge."""
    marks = [k / 10 for k in range(-round(edge * 10), round(edge * 10) + 1) if (k / 10 - v) * way > 1e-7]
    return (min if way > 0 else max)(marks) if marks else math.copysign(edge, way)


def land(a1, a2, p):
    """Where a drag of b to p ends: on the range when it is a line and near, otherwise on tenths."""
    p = [max(-BOX, min(BOX, v)) for v in p]
    if rank(a1, a2) == 1 and gap(a1, a2, p) <= NEAR:
        q = closest(a1, a2, p)
        out = max(abs(q[0]), abs(q[1])) / BOX
        return [v / out for v in q] if out > 1 else q
    return [tenths(v) for v in p]


def press(a1, a2, b, dx, dy):
    """Where a key takes b: walk on until the next tenth, or until the side of the range changes."""
    k = 0 if dx else 1
    way = dx or dy
    goal = step(b[k], way, BOX)
    line = range_line(a1, a2)

    def side(v):
        q = list(b)
        q[k] = v
        return line[0] * q[1] - line[1] * q[0]
    if line and side(b[k] + way * 1e-7) * side(goal) < 0:
        lo, hi = b[k] + way * 1e-7, goal
        for _ in range(100):
            mid = (lo + hi) / 2
            if side(mid) * side(goal) < 0:
                lo = mid
            else:
                hi = mid
        goal = lo
    out = [float(v) for v in b]
    out[k] = float(goal)
    return out


def chord(p, d, half):
    """The ends of the line through p along d in the square: every crossing with a side that is a point of the square."""
    hits = []
    for k in (0, 1):
        if d[k]:
            for side in (-half, half):
                s = (side - p[k]) / d[k]
                q = p[1 - k] + s * d[1 - k]
                if abs(q) <= half + 1e-12:
                    hits.append(s)
    if len(hits) < 2 or max(hits) - min(hits) < 1e-12:
        return None
    return [[p[0] + s * d[0], p[1] + s * d[1]] for s in (min(hits), max(hits))]


def reachable(s, n, edge):
    """The solution that x is put on: s when it lies in the square, else the nearest point of its line, along n, that does."""
    if max(map(abs, s)) <= edge + 1e-9:
        return [float(c) for c in s]
    ends = n and chord(s, n, edge)
    return min(ends, key=lambda q: math.hypot(q[0] - s[0], q[1] - s[1])) if ends else None


def verify():
    rng = random.Random(3)
    pick = lambda n: [rng.randint(-n, n) / 10, rng.randint(-n, n) / 10]
    seen = set()
    for i in range(1500):
        a1, a2, b, x = pick(40), pick(40), pick(40), pick(30)
        if i % 3 == 0 and any(a1):                                   # a2 on the line of a1 on purpose
            a2 = times(a1, rng.randint(-round(limit(a1) * 10), round(limit(a1) * 10)) / 10)
        if i % 50 == 0:
            a1 = [0.0, 0.0]
        if i % 100 == 0:
            a2 = [0.0, 0.0]
        if i % 200 == 0:
            b = [0.0, 0.0]
        r = rank(a1, a2)
        exact_det = Q(str(a1[0])) * Q(str(a2[1])) - Q(str(a1[1])) * Q(str(a2[0]))
        assert (r == 2) == (exact_det != 0)
        n, line = null_line(a1, a2), range_line(a1, a2)
        if r == 1:
            if i % 2:                                                                  # b on the range: a multiple of a column
                column = a1 if any(a1) else a2
                b = times(column, rng.randint(0, round(limit(column) * 10)) / 10)
            assert max(abs(n[0] * a1[k] + n[1] * a2[k]) for k in (0, 1)) < 1e-12       # the null space goes to zero
            far = [x[0] + 0.7 * n[0], x[1] + 0.7 * n[1]]                               # and x may move along it for nothing
            assert max(abs(p - q) for p, q in zip(mix(a1, a2, far), mix(a1, a2, x))) < 1e-9
            out = mix(a1, a2, x)
            assert abs(out[0] * line[1] - out[1] * line[0]) < 1e-9                     # every output is on the range
            fresh = pick(40)                                                           # a2 in hundredths, and a1 moved in tenths
            d = abs(Q(str(fresh[0])) * Q(str(a2[1])) - Q(str(fresh[1])) * Q(str(a2[0])))
            assert d == 0 or d >= Q(1, 1000)                                           # the least determinant that is not zero
        else:
            assert n is None and line is None
        word = count(a1, a2, b)
        seen.add((r, word))
        s = solve(a1, a2, b)
        if s is not None:
            assert max(abs(p - q) for p, q in zip(mix(a1, a2, s), b)) < 1e-9
            if r == 1:
                assert abs(s[0] * n[0] + s[1] * n[1]) < 1e-9 * (1 + math.hypot(*s))    # the shortest stands across the null space
        g = gap(a1, a2, b)
        p = closest(a1, a2, b)
        assert (g < 1e-9) == (word != "none")
        for _ in range(4):                                                             # nothing reachable is closer
            q = mix(a1, a2, pick(60))
            assert math.hypot(q[0] - b[0], q[1] - b[1]) >= g - 1e-9 or r == 2
        if r == 2 and i % 10 == 0:
            w = swing(a1, a2)
            grow = max(abs(solve(a1, a2, u)[k]) for u in ((1, 0), (0, 1)) for k in (0, 1))
            assert grow - 1e-9 <= w <= 2 * grow + 1e-9
            step = pick(1)
            moved = solve(a1, a2, [round(b[0] + step[0], 1), round(b[1] + step[1], 1)])
            assert math.hypot(moved[0] - s[0], moved[1] - s[1]) <= w * math.hypot(*step) + 1e-9
        if word == "line":                                                             # it solves too, x can reach it, and no other one is nearer
            to, ends = reachable(s, n, 3), chord(s, n, 3)
            assert (to is None) == (ends is None and max(map(abs, s)) > 3 + 1e-9)
            if to:
                back = mix(a1, a2, to)
                assert math.hypot(back[0] - b[0], back[1] - b[1]) < 1e-9 and max(map(abs, to)) <= 3 + 1e-9
                for j in range(21) if ends else ():
                    q = [ends[0][k] + (ends[1][k] - ends[0][k]) * j / 20 for k in (0, 1)]
                    assert math.hypot(q[0] - s[0], q[1] - s[1]) >= math.hypot(to[0] - s[0], to[1] - s[1]) - 1e-9
        if any(a1):
            for d in ((1, 0), (0, 1)):                                                 # there and back again with the keys
                t = rng.randint(-round(limit(a1) * 10) + 1, round(limit(a1) * 10) - 1) / 10 if limit(a1) > 0.1 else 0.0
                assert slide(a1, slide(a1, t, *d), -d[0], -d[1]) == t
            t = multiple(a1, a2)
            assert rank(a1, times(a1, t)) == 1 and max(map(abs, times(a1, t))) <= BOX
    assert seen == {(2, "one"), (1, "none"), (1, "line"), (0, "none"), (0, "plane")}, seen


def cases():
    out = []

    def add(fn, args, expect, tag, note, tol=1e-9):
        out.append({"fn": fn, "args": args, "expect": expect, "tol": tol, "units": "", "tag": tag, "note": note})
    shear, flat, close, zero = ([1, 0], [1, 1]), ([2, 1], [1, 0.5]), ([2, 1], [1.9, 1]), ([0, 0], [0, 0])
    odd = ([1.3, 0.7], [0.91, 0.49])

    add("det", [*shear], det(*shear), "typical", "the shear keeps areas: 1")
    add("det", [[0, 1], [1, 0]], det([0, 1], [1, 0]), "sign", "the columns of the identity swapped: below zero")
    add("det", [*flat], det(*flat), "limit-zero", "a2 is half of a1: exactly 0")
    add("det", [*close], det(*close), "typical", "two columns in nearly the same direction: 0.1")
    add("rank", [[1, 0], [0, 1]], rank([1, 0], [0, 1]), "typical", "the identity keeps both dimensions")
    add("rank", [*flat], rank(*flat), "typical", "a2 is half of a1: one dimension is left")
    add("rank", [*odd], rank(*odd), "typical", "a2 is 0.7 times a1, with products that a computer does not hold exactly: still 1")
    add("rank", [[0, 0], [1, 2]], rank([0, 0], [1, 2]), "limit-zero", "a1 is zero: whatever a2 is, the rank is 1 at most")
    add("rank", [*zero], rank(*zero), "limit-zero", "the zero matrix keeps nothing")
    add("rank", [*close], rank(*close), "typical", "nearly the same direction is still two directions")
    hair = ([2, 1], [1, 0.5000000001])
    assert rank(*hair) == 2
    add("rank", [*hair], rank(*hair) - 1, "breaks",
        "the determinant is 0.0000000002, so the true rank is 2. The tool takes a determinant under 0.000000001 for zero and says 1. On the page no determinant other than zero comes below 0.001")
    add("mix", [*shear, [1, 1.5]], mix(*shear, [1, 1.5]), "typical", "1 of a1 and 1.5 of a2")
    add("mix", [*flat, [-0.5, 1]], mix(*flat, [-0.5, 1]), "limit-zero", "half a step back along a1 cancels a step along a2: 0")
    add("nullLine", [*flat], null_line(*flat), "typical", "a2 = 0.5 a1: half a step back along a1 undoes a step along a2")
    add("nullLine", [[1, 0.5], [2, 1]], null_line([1, 0.5], [2, 1]), "typical", "a2 = 2 a1: two steps back along a1 undo a step along a2")
    add("nullLine", [[1, 1], [-1, -1]], null_line([1, 1], [-1, -1]), "sign", "a2 = -a1: equal parts of both cancel")
    add("nullLine", [[1, 2], [0, 0]], null_line([1, 2], [0, 0]), "limit-zero", "a2 is zero: x2 has no effect, so the x2 axis goes to 0")
    add("nullLine", [[0, 0], [1, 2]], null_line([0, 0], [1, 2]), "limit-zero", "a1 is zero: the x1 axis goes to 0")
    add("nullLine", [*shear], null_line(*shear), "typical", "rank 2: only the origin goes to 0, so there is no line")
    add("rangeLine", [*flat], range_line(*flat), "typical", "every output lies along a1")
    add("rangeLine", [[0, 0], [-1, 1]], range_line([0, 0], [-1, 1]), "sign", "a1 is zero: every output lies along a2")
    add("rangeLine", [*shear], range_line(*shear), "typical", "rank 2: the range is the plane, not a line")
    add("closest", [*flat, [1, 3]], closest(*flat, [1, 3]), "typical", "the point of the range nearest to b = (1, 3)")
    add("gap", [*flat, [1, 3]], gap(*flat, [1, 3]), "typical", "b = (1, 3) is this far from the range")
    add("gap", [*flat, [-2, -1]], 0.0, "typical", "b = (-2, -1) is on the range")
    assert gap(*flat, [-2, -1]) < 1e-9
    add("gap", [*zero, [3, 4]], gap(*zero, [3, 4]), "limit-zero", "the zero matrix reaches only the origin, 5 away from (3, 4)")
    for m, b, note in ((shear, [-2, -1], "columns in two directions: one x for every b"), (flat, [-2, -1], "b on the range: a whole line of x"),
                       (flat, [1, 3], "b off the range: no x at all"), (zero, [0, 0], "the zero matrix and b = 0: every x"), (zero, [1, 0], "the zero matrix and any other b: no x")):
        add("count", [*m, b], count(*m, b), "typical", note)
        add("solve", [*m, b], solve(*m, b), "typical", {"one": "the solution", "line": "the shortest of the solutions", "none": "nothing to return", "plane": "the shortest is the origin"}[count(*m, b)])
    add("solve", [*close, [2, 1]], solve(*close, [2, 1]), "typical", "b = a1, so x = (1, 0)")
    add("solve", [*close, [2, 1.1]], solve(*close, [2, 1.1]), "typical", "b moved up by 0.1 with columns that nearly line up: x jumps to (-0.9, 2)")
    add("swing", [[1, 0], [0, 1]], 1.0, "typical", "the identity: the solution moves exactly as far as b")
    assert abs(swing([1, 0], [0, 1]) - 1) < 1e-12
    add("swing", [*shear], swing(*shear), "typical", "the shear: at most 1.62 times as far")
    add("swing", [*close], swing(*close), "typical", "nearly the same direction: up to 31 times as far")
    add("swing", [[2, 1], [1.999999, 1]], swing([2, 1], [1.999999, 1]), "limit-infinity", "a2 closer and closer to a1: the solution moves millions of times as far", 1e-6)
    add("swing", [*flat], swing(*flat), "limit-infinity", "a2 on the line of a1: there is no single solution to follow")
    add("limit", [[1.3, 0.7]], limit([1.3, 0.7]), "typical", "3 times 1.3 is 3.9 and 3.1 times 1.3 is above 4")
    add("limit", [[0, 0]], limit([0, 0]), "limit-zero", "a zero column has no line")
    add("multiple", [[2, 1], [-1, 2]], multiple([2, 1], [-1, 2]), "typical", "two columns of the same length at right angles: a2 is turned onto a1 itself")
    add("multiple", [[2, 1], [-2, 0]], multiple([2, 1], [-2, 0]), "sign", "a2 leans away from a1: it is turned onto the far side")
    add("multiple", [[2, 1], [4, 4]], multiple([2, 1], [4, 4]), "typical", "a2 is longer than the box allows: the largest multiple that fits")
    add("multiple", [[4, 4], [0.1, 0]], multiple([4, 4], [0.1, 0]), "typical", "a2 is very short: it takes the smallest multiple, and does not vanish")
    add("times", [[1.3, 0.7], 0.7], times([1.3, 0.7], 0.7), "typical", "0.7 times a1, without a stray last digit")
    add("aim", [[1, 0.5], [2.1, 0.7]], aim([1, 0.5], [2.1, 0.7]), "typical", "the point of the line of a1 nearest to (2.1, 0.7) is 1.96 times a1, and the nearest tenth is 2")
    add("aim", [[1, 0.5], [-9, -9]], aim([1, 0.5], [-9, -9]), "limit-infinity", "far outside, the last multiple that fits: -4")
    add("aim", [[0, 0], [1, 1]], aim([0, 0], [1, 1]), "limit-zero", "a zero column has no line to aim at")
    add("slide", [[-1, 0.5], 2, 1, 0], slide([-1, 0.5], 2, 1, 0), "sign", "a1 points to the left, so the right arrow key makes the multiple smaller")
    add("slide", [[1, 0], 2, 0, 1], slide([1, 0], 2, 0, 1), "typical", "a key at right angles to the line does nothing")
    add("slide", [[1, 0], 4, 1, 0], slide([1, 0], 4, 1, 0), "typical", "at the last multiple that fits it stays")
    add("step", [0.3, 1, 3], step(0.3, 1, 3), "typical", "from a tenth to the next one")
    add("step", [-0.8571, -1, 3], step(-0.8571, -1, 3), "sign", "from between two tenths down to the lower one")
    add("step", [3, 1, 3], step(3, 1, 3), "limit-infinity", "at the edge it stays")
    add("land", [*flat, [1.03, 0.55]], land(*flat, [1.03, 0.55]), "typical", "a drag within 0.1 of the range lands on it")
    add("land", [*flat, [1.03, 0.75]], land(*flat, [1.03, 0.75]), "typical", "farther away it lands on tenths")
    add("land", [*flat, [4.2, 2.05]], land(*flat, [4.2, 2.05]), "typical", "outside the box it is brought back to the edge")
    add("land", [*shear, [-0.26, 9]], land(*shear, [-0.26, 9]), "typical", "rank 2: every place can be reached, so there is nothing to land on")
    add("press", [*flat, [1, 0.6], 1, 0], press(*flat, [1, 0.6], 1, 0), "typical", "a key takes b to the next tenth")
    add("press", [*flat, [1.1, 0.6], 0, -1], press(*flat, [1.1, 0.6], 0, -1), "typical", "the range lies on the way: b stops on it")
    add("press", [*flat, [1.1, 0.55], 0, -1], press(*flat, [1.1, 0.55], 0, -1), "typical", "from the range it goes on to the next tenth")
    add("press", [*flat, [4, 1], 1, 0], press(*flat, [4, 1], 1, 0), "typical", "at the edge it stays")
    add("chord", [[1, 1.5], [-0.5, 1], 3], chord([1, 1.5], [-0.5, 1], 3), "typical", "the line through x = (1, 1.5) along the null space, cut off at 3")
    add("chord", [[0, 5], [1, 0], 3], chord([0, 5], [1, 0], 3), "typical", "a line that passes the square by")
    add("reachable", [[-0.4, -0.8], [-2, 1], 3], reachable([-0.4, -0.8], [-2, 1], 3), "typical", "x can reach the shortest solution")
    add("reachable", [[3.2, 1.6], [-0.5, 1], 3], reachable([3.2, 1.6], [-0.5, 1], 3), "typical", "the shortest is out of reach, and (3, 2) is the nearest one that is not")
    add("reachable", [[3.2, 0], None, 3], reachable([3.2, 0], None, 3), "typical", "the only solution is out of reach")
    add("reachable", [[3.5, 3.5], [1, -1], 3], reachable([3.5, 3.5], [1, -1], 3), "typical", "a whole line of solutions, and x can reach none")
    return out


if __name__ == "__main__":
    verify()
    print("[\n" + ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in cases()) + "\n]")

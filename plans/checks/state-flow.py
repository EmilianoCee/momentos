"""Reference script for plans/state-flow.md. Standard library only.

A plant with a position x1 in m and a velocity x2 in m/s: x1' = x2, x2' = -a0 x1 - a1 x2 + u, with u = -k0 x1 - k1 x2 in m/s^2.
With or without feedback the motion is that of a matrix [[0, 1], [-c0, -c1]], and c0, c1 stand for it below.

The tool writes everything down in closed form from the eigenvalues. This script does not. It carries the state forward in small
steps with the power series of the matrix exponential and watches what happens. The eigenvalues come from an iteration on both
roots at once, the lines of the eigenvectors from turning a ray until the flow points along it, and the gains from Ackermann's
formula. Prints the plan's check cases as one JSON list.
"""
import json
import math
import random


# ---- 2 by 2 matrices as lists of rows
def times(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(2)) for j in range(len(b[0]))] for i in range(2)]


def plus(a, b, s=1.0):
    return [[a[i][j] + s * b[i][j] for j in range(2)] for i in range(2)]


def matrix(c0, c1):
    return [[0.0, 1.0], [-c0, -c1]]


def carry(a, h):
    """exp(a h) from its power series, for a small h."""
    total, term = [[1.0, 0.0], [0.0, 1.0]], [[1.0, 0.0], [0.0, 1.0]]
    for n in range(1, 24):
        term = [[v * h / n for v in row] for row in times(term, a)]
        total = plus(total, term)
    return total


def move(m, x):
    return [m[0][0] * x[0] + m[0][1] * x[1], m[1][0] * x[0] + m[1][1] * x[1]]


def state(c0, c1, x0, t):
    n = max(1, math.ceil(abs(t) / 0.02))
    m, x = carry(matrix(c0, c1), t / n), list(x0)
    for _ in range(n):
        x = move(m, x)
    return x


# ---- eigenvalues and their lines
def eig(c0, c1):
    """Both roots of s^2 + c1 s + c0, improved together (Durand and Kerner). A pair with the positive imaginary part first,
    two real ones with the larger first."""
    p, q = complex(0.4, 0.9) * (1 + abs(c1)), complex(-0.7, 0.3) * (1 + abs(c0))
    for _ in range(400):
        if p == q:
            break
        p, q = p - (p * p + c1 * p + c0) / (p - q), q - (q * q + c1 * q + c0) / (q - p)
    if abs(p - q) < 1e-5:                   # a double root: the iteration finds it to 8 digits only. It is the bottom of the parabola
        p = q = complex(-c1 / 2)
    out = sorted(((z.real, 0.0 if abs(z.imag) < 1e-7 else z.imag) for z in (p, q)), key=lambda z: (-z[1], -z[0]))
    return [list(z) for z in out]


def lines(c0, c1):
    """The slopes of the lines through the origin on which the flow points along the line: turn a ray from straight down to
    straight up and see where the flow stops pushing it to one side."""
    def side(s):                            # velocity across the ray (1, s)
        v = move(matrix(c0, c1), [1.0, s])
        return v[1] - s * v[0]
    found, n = [], 4000
    grid = [-20 + 40 * (i + 0.37) / n for i in range(n)]
    for a, b in zip(grid, grid[1:]):
        if side(a) * side(b) < 0:
            for _ in range(80):
                m = (a + b) / 2
                a, b = (m, b) if side(a) * side(m) > 0 else (a, m)
            found.append((a + b) / 2)
    if not found:                           # a line that is only touched
        top = max(grid, key=side)
        a, b = top - 0.01, top + 0.01
        for _ in range(200):
            u, v = a + (b - a) / 3, b - (b - a) / 3
            a, b = (u, b) if side(u) < side(v) else (a, v)
        if abs(side((a + b) / 2)) < 1e-9:
            found.append((a + b) / 2)
    return sorted(found, reverse=True)


def name(c0, c1):
    p, q = eig(c0, c1)
    if p[1] > 1e-6:
        return "center" if abs(p[0]) < 1e-6 else "stable focus" if p[0] < 0 else "unstable focus"
    signs = sorted(0 if abs(z[0]) < 1e-6 else 1 if z[0] > 0 else -1 for z in (p, q))
    return {(-1, -1): "stable node", (1, 1): "unstable node", (-1, 1): "saddle", (-1, 0): "rest line", (0, 1): "unstable line", (0, 0): "drift"}[tuple(signs)]


# ---- feedback
def gains(a0, a1, p, q):
    """Ackermann: K = [0 1] [B AB]^-1 f(A), with f the polynomial that has the wanted roots."""
    p, q, a = complex(*p), complex(*q), matrix(a0, a1)
    f0, f1 = (p * q).real, -(p + q).real
    f = plus(plus(times(a, a), a, f1), [[1.0, 0.0], [0.0, 1.0]], f0)
    b = [[0.0], [1.0]]
    ab = times(a, b)
    w = [[b[0][0], ab[0][0]], [b[1][0], ab[1][0]]]
    det = w[0][0] * w[1][1] - w[0][1] * w[1][0]
    last = [-w[1][0] / det, w[0][0] / det]  # the last row of the inverse
    return [last[0] * f[0][j] + last[1] * f[1][j] for j in range(2)]


def push(k, x):
    return -k[0] * x[0] - k[1] * x[1]


def peak(c0, c1, k, x0, end):
    """The largest |u| from 0 s to the end, and when it comes. When it comes more than once, the first time."""
    n = 3000
    h = end / n
    a, seen = matrix(c0, c1), [list(x0)]
    m = carry(a, h)
    for _ in range(n):
        seen.append(move(m, seen[-1]))
    size = [abs(push(k, x)) for x in seen]

    def sharpen(i):
        lo, hi = -h if i else 0.0, h if i < n else 0.0
        for _ in range(80):
            u, v = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            big = [abs(push(k, move(carry(a, d), seen[i]))) for d in (u, v)]
            lo, hi = (u, hi) if big[0] < big[1] else (lo, v)
        d = (lo + hi) / 2
        return max([[abs(push(k, move(carry(a, d), seen[i]))), i * h + d], [size[i], i * h]], key=lambda c: c[0])
    tops = [sharpen(i) for i in range(n + 1) if size[i] >= 0.999 * max(size) and size[i] >= max(size[max(0, i - 1):i + 2])] if max(size) else [[0.0, 0.0]]
    return next(c for c in tops if c[0] >= max(t[0] for t in tops) * (1 - 1e-9))


def settle(c0, c1, x0):
    """The time from which |x1| stays below 2% of its start. None when that never happens, or when x1 starts at 0. The state is
    followed until it is a thousand times smaller than these 2%, or has grown a million times, or has come to rest."""
    if abs(x0[0]) < 1e-9 or (c1 == 0 and c0 >= 0):      # without friction a spring keeps its energy, and a cart its speed
        return None
    h, limit, size = 0.005, 0.02 * abs(x0[0]), math.hypot(*x0)
    a = matrix(c0, c1)
    m, x, i, out = carry(a, h), list(x0), 0, None
    while 1e-3 * limit < math.hypot(*x) < 1e6 * size and math.hypot(*move(a, x)) > 1e-10 * size:
        if abs(x[0]) > limit:
            out = (i, list(x))
        x = move(m, x)
        i += 1
        if i > 400000:
            raise ValueError((c0, c1, x0))
    if math.hypot(*x) >= 1e6 * size or abs(x[0]) > limit:
        return None
    lo, hi = 0.0, h
    for _ in range(60):
        d = (lo + hi) / 2
        lo, hi = (d, hi) if abs(move(carry(matrix(c0, c1), d), out[1])[0]) > limit else (lo, d)
    return out[0] * h + (lo + hi) / 2


# ---- the handles: what they are allowed to be is listed, and the nearest one is taken
TENTHS = [i / 10 for i in range(-60, 61)]


def place(poles, i, z):
    """Mark i is brought to z. Tenths only, the real part from -6 to 3, the imaginary part from -5 to 5. Together the two marks have
    to be the roots of a polynomial with real coefficients: mirror images, or both on the axis."""
    re = min((v for v in TENTHS if v <= 3), key=lambda v: abs(v - z[0]))
    im = min((v for v in TENTHS if abs(v) <= 5), key=lambda v: abs(v - z[1]))
    here, there = [re, im], poles[1 - i]
    if im != 0:
        there = [re, -im]
    elif there[1] != 0:
        there = [re, 0]                     # a pair meets where it reaches the axis
    return [here, there] if i == 0 else [there, here]


def land(slopes, p):
    """The start for a pointer at p: on a line that is less than 7 px away in figure 1, or else on the grid."""
    def px(q):
        return (95 * q[0], 47.5 * q[1])
    def off(s):                             # twice the area of a triangle over its base
        (ax, ay), (bx, by) = px([1, s]), px(p)
        return abs(ax * by - ay * bx) / math.hypot(ax, ay)
    near = [s for s in slopes if off(s) < 7]
    if near:
        s = min(near, key=off)
        spots = [[i / 20, s * i / 20] for i in range(-40, 41)] if abs(s) <= 2 else [[i / 10 / s, i / 10] for i in range(-40, 41)]
    else:
        spots = [[i / 20, j / 10] for i in range(-40, 41) for j in range(-40, 41)]
    return list(min(spots, key=lambda q: math.dist(px(q), px(p))))


def press(slopes, p, d):
    """The start after an arrow key: the next tenth in that direction, or a line that comes before it."""
    k, way = (0, d[0]) if d[0] else (1, d[1])
    edge = 2 if k == 0 else 4
    stops = [i / 10 for i in range(-10 * edge, 10 * edge + 1)]
    stops += [p[1] / s for s in slopes if s] if k == 0 else [p[0] * s for s in slopes]
    ahead = [v for v in stops if (v - p[k]) * way > 1e-9 and abs(v) <= edge]
    to = min(ahead, key=lambda v: abs(v - p[k])) if ahead else p[k]
    return [to, p[1]] if k == 0 else [p[0], to]


# ---- checks of the script itself
def verify():
    rng = random.Random(4)
    for _ in range(150):
        a0, a1 = rng.randint(-40, 90) / 10, rng.randint(-20, 60) / 10
        r, w = rng.randint(-60, 30) / 10, rng.randint(0, 50) / 10
        p, q = ([r, w], [r, -w]) if w else ([r, 0.0], [rng.randint(-60, 30) / 10, 0.0])
        k = gains(a0, a1, p, q)
        # the gains put the eigenvalues where they were asked for
        got = eig(a0 + k[0], a1 + k[1])
        want = sorted([p, q], key=lambda z: (-z[1], -z[0]))
        assert all(abs(g[i] - s[i]) < 1e-5 for g, s in zip(got, want) for i in (0, 1)), (p, q, got)
        # the state obeys its equation, and two steps are the same as one
        c0, c1, x0 = a0 + k[0], a1 + k[1], [rng.uniform(-2, 2), rng.uniform(-4, 4)]
        t, e = rng.uniform(0, 2), 1e-4
        x, y, z = state(c0, c1, x0, t), state(c0, c1, x0, t + e), state(c0, c1, x0, t - e)
        v = move(matrix(c0, c1), x)
        assert all(abs((y[i] - z[i]) / (2 * e) - v[i]) < 1e-4 * (1 + abs(v[i])) for i in (0, 1))
        # a start on a line stays on it, and there it only grows or shrinks
        for s in lines(c0, c1):
            y = state(c0, c1, [1.0, s], 0.7)
            assert abs(y[1] - s * y[0]) < 1e-3 * (1 + abs(y[1])) and abs(y[0] - math.exp(0.7 * s)) < 1e-3 * math.exp(0.7 * s), (c0, c1, s, y)
    # a pair of marks always gives real gains, and the marks stay where they were put
    for _ in range(100):
        poles = [[-1, 2], [-1, -2]]
        for _ in range(4):
            poles = place(poles, rng.randint(0, 1), [rng.uniform(-7, 4), rng.choice([0, rng.uniform(-6, 6)])])
            assert abs((complex(*poles[0]) * complex(*poles[1])).imag) < 1e-12 and abs((complex(*poles[0]) + complex(*poles[1])).imag) < 1e-12
    assert abs(settle(6, 5, [1, -3]) - math.log(50) / 3) < 1e-6
    assert abs(settle(-2, 1, [1, -2]) - math.log(50) / 2) < 1e-6 and settle(-2, 1, [1, -1.9]) is None


# ---- the plan's check cases
def cases():
    out = []

    def tidy(v):        # without the last digits, which are only round-off
        return [tidy(x) for x in v] if isinstance(v, list) else round(v, 10) + 0.0 if isinstance(v, float) else v

    def add(fn, args, tag, note, units="1/s", tol=1e-7):
        out.append({"fn": fn, "args": args, "expect": tidy(globals()[fn](*args)), "tol": tol, "units": units, "tag": tag, "note": note})

    pair, fast = [[-1, 2], [-1, -2]], [[-4, 2], [-4, -2]]
    add("eig", [-2, 1], "typical", "the plant at the start: one eigenvalue on each side")
    add("eig", [5, 2], "typical", "with the feedback of the start: a pair")
    add("eig", [9, 0], "typical", "a spring without friction: on the imaginary axis")
    add("eig", [0, 3], "limit-zero", "no spring: one eigenvalue at 0")
    add("eig", [0, 0], "limit-zero", "neither spring nor friction: both at 0")
    add("eig", [4, 4], "breaks", "a double eigenvalue", tol=1e-6)
    add("eig", [-4, -2], "sign", "the largest one that the sliders reach", tol=1e-7)
    add("eig", [0.1, 6], "limit-infinity", "much friction: one eigenvalue goes far out, the other comes close to 0")
    add("lines", [-2, 1], "typical", "the slope of an eigenvector's line is its eigenvalue, in m/s for each m")
    add("lines", [4, 5], "typical", "two lines on the stable side")
    add("lines", [4, 4], "breaks", "a double eigenvalue has only one line", tol=1e-4)
    add("lines", [5, 2], "limit-zero", "a pair has no line at all")
    add("name", [5, 2], "typical", "a pair on the left", "")
    add("name", [5, -2], "sign", "a pair on the right", "")
    add("name", [9, 0], "breaks", "a pair on the axis itself", "")
    add("name", [4, 5], "typical", "two real ones on the left", "")
    add("name", [4, 4], "breaks", "two equal ones on the left", "")
    add("name", [2, -3], "sign", "two real ones on the right", "")
    add("name", [-2, 1], "typical", "one on each side", "")
    add("name", [0, 3], "breaks", "one at 0, the other on the left", "")
    add("name", [0, -1], "breaks", "one at 0, the other on the right", "")
    add("name", [0, 0], "limit-zero", "both at 0", "")
    add("gains", [-2, 1] + pair, "typical", "the gains of the start", "1/s^2, 1/s")
    add("gains", [-2, 1] + fast, "typical", "the same pair three steps farther left", "1/s^2, 1/s")
    add("gains", [-2, 1, [-1, 0], [-4, 0]], "typical", "two real ones", "1/s^2, 1/s")
    add("gains", [-2, 1, [1, 0], [-2, 0]], "limit-zero", "asking for the eigenvalues that are there already takes no feedback", "1/s^2, 1/s")
    add("gains", [9, 6, [-1, 2], [-1, -2]], "sign", "a stiff plant that is asked to be softer: negative gains", "1/s^2, 1/s")
    add("gains", [-4, -2, [-6, 5], [-6, -5]], "limit-infinity", "the farthest that can be asked for", "1/s^2, 1/s")
    add("push", [[7, 1], [1.5, 0]], "typical", "the first moment at the start", "m/s^2")
    add("push", [[7, 1], [0, 0]], "limit-zero", "at the origin there is nothing to correct", "m/s^2")
    add("state", [5, 2, [1.5, 0], 0], "limit-zero", "at 0 s: the start", "m, m/s")
    add("state", [5, 2, [1.5, 0], 1], "typical", "after 1 s with the feedback of the start", "m, m/s")
    add("state", [5, 2, [0, 4], 0.5535743589], "typical", "from x1 = 0 with 4 m/s: the farthest point out, where it turns back", "m, m/s")
    add("state", [-2, 1, [1.5, 0], 2], "typical", "without feedback it runs away", "m, m/s", 1e-6)
    add("state", [-2, 1, [1, -2], 1.5], "breaks", "a start on the line of -2 comes in, although the plant is unstable", "m, m/s")
    add("state", [4, 5, [1, -4], 1], "typical", "a start on the line of -4: nearly over after 1 s", "m, m/s")
    add("state", [4, 5, [1, -1], 1], "typical", "a start on the line of -1", "m, m/s")
    add("state", [4, 4, [1, 0], 1], "breaks", "a double eigenvalue: (1 + 2t) e^(-2t)", "m, m/s")
    add("state", [9, 0, [1, 0], 2.0943951024], "typical", "a spring without friction is back after one turn", "m, m/s", 1e-6)
    add("state", [0, 0, [1, 0.5], 6], "breaks", "neither spring nor friction: it drifts", "m, m/s")
    add("state", [0, 2, [1, 1], 30], "limit-infinity", "friction alone: it stops, but not at the origin", "m, m/s")
    add("peak", [5, 2, [7, 1], [1.5, 0], 6], "typical", "at the start the hardest push is the first one", "m/s^2, s")
    add("peak", [20, 8, [22, 7], [1.5, 0], 6], "typical", "with the pair at -4 +- 2j it is three times as hard", "m/s^2, s")
    add("peak", [5, 2, [7, 1], [0, 4], 6], "typical", "from x1 = 0 it comes later", "m/s^2, s", 1e-6)
    add("peak", [-2, 1, [0, 0], [1.5, 0], 6], "limit-zero", "no feedback, no push", "m/s^2, s")
    add("settle", [5, 2, [1.5, 0]], "typical", "the start", "s", 1e-6)
    add("settle", [20, 8, [1.5, 0]], "typical", "the pair at -4 +- 2j", "s", 1e-6)
    add("settle", [4, 5, [1, -1]], "typical", "on the line of -1", "s", 1e-6)
    add("settle", [4, 5, [1, -4]], "typical", "on the line of -4", "s", 1e-6)
    add("settle", [4, 4, [1, 0]], "breaks", "a double eigenvalue at -2", "s", 1e-6)
    add("settle", [-2, 1, [1.5, 0]], "breaks", "an unstable plant never settles", "s")
    add("settle", [-2, 1, [1, -2]], "breaks", "from this one line it does", "s", 1e-6)
    add("settle", [9, 0, [1, 0]], "breaks", "a center goes around for ever", "s")
    add("settle", [5, 2, [0, 4]], "limit-zero", "x1 starts at 0, so 2% of it says nothing", "s")
    add("settle", [0.1, 6, [1, 0]], "limit-infinity", "an eigenvalue close to 0 takes minutes", "s", 1e-5)
    add("settle", [0, 2, [1, 0.5]], "breaks", "with an eigenvalue at 0 it stops, but not near 0", "s")
    add("settle", [0, 2, [1, -2]], "breaks", "on the line of -2 it stops at 0", "s", 1e-6)
    add("settle", [0, 1.9, [1.7, -3.2]], "breaks", "close to that line it stops within 2%, 0.016 m from 0", "s", 1e-6)
    add("place", [pair, 0, [-3.98, 2.04]], "typical", "one mark is dragged, the other one is its mirror image")
    add("place", [pair, 1, [-3, 0]], "typical", "a pair meets where it reaches the axis")
    add("place", [[[-3, 0], [-3, 0]], 0, [-1, 0]], "typical", "on the axis each mark moves alone")
    add("place", [[[-1, 0], [-4, 0]], 1, [-4, 0.5]], "breaks", "off the axis the other one jumps to the mirror image")
    add("place", [pair, 0, [-9, 7]], "limit-infinity", "the marks stop at the edge of their range")
    add("land", [[], [1.52, -0.04]], "limit-zero", "without lines: the nearest place on the grid", "m, m/s")
    add("land", [[1, -2], [1.02, -1.97]], "typical", "close to the line of -2", "m, m/s")
    add("land", [[-1.5], [1.03, -1.6]], "typical", "close to the line of -1.5", "m, m/s")
    add("land", [[1, -2], [1, -1.6]], "typical", "too far from a line", "m, m/s")
    add("land", [[-6], [2.4, -9]], "limit-infinity", "far outside, near no line", "m, m/s")
    add("press", [[], [1.5, 0], [0, -1]], "typical", "one key press is one tenth", "m, m/s")
    add("press", [[-1.25], [1.5, -1.8], [0, -1]], "breaks", "a line comes before the next tenth", "m, m/s")
    add("press", [[-1.25], [1.5, -1.875], [0, -1]], "typical", "from the line on to the next tenth", "m, m/s")
    add("press", [[-1.25], [2, 4], [1, 0]], "limit-infinity", "the edge", "m, m/s")
    return out


if __name__ == "__main__":
    verify()
    print("[\n" + ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in cases()) + "\n]")

"""Reference script for plans/ridge-lasso.md. Standard library only.

Two columns a1 and a2 of length 1 with a1 . a2 = rho, and data y. The misfit is |Ax - y|^2 / 2.
  ridge: misfit + lam |x|^2 / 2        LASSO: misfit + lam (|x1| + |x2|)

The tool has closed forms in the least-squares answer xh. This script does not use them. It builds a real 3 by 2 matrix A and
a y with a leftover that no x can reach, solves ridge from its equations, and finds LASSO by stepping downhill on the misfit
and then minimizing the price term, again and again, until nothing moves. The price at which a coefficient reaches zero is
found by bisection. Then it asserts, for hundreds of settings, that no nearby point is cheaper, that capping the size gives
the same answers as charging for it, and that every coefficient lies on the shrinking curves of figure 4.
Prints the plan's check cases as one JSON list.
"""
import json
import math
import random

LEFT = 0.7                                                           # the part of y that no x can reach


def data(xh, rho):
    A = [[1.0, rho], [0.0, math.sqrt(1 - rho * rho)], [0.0, 0.0]]
    y = [A[i][0] * xh[0] + A[i][1] * xh[1] for i in range(3)]
    y[2] += LEFT
    return A, y


def rest(A, y, x):
    return [y[i] - A[i][0] * x[0] - A[i][1] * x[1] for i in range(3)]


def dot(p, q):
    return sum(a * b for a, b in zip(p, q))


def column(A, j):
    return [row[j] for row in A]


def misfit(xh, rho, x):
    r = rest(*data(xh, rho), x)
    return dot(r, r) / 2


def excess(xh, rho, x):
    return misfit(xh, rho, x) - LEFT * LEFT / 2


def pulls(xh, rho, x):
    A, y = data(xh, rho)
    r = rest(A, y, x)
    return [dot(column(A, 0), r), dot(column(A, 1), r)]


def inputs(xh, rho, x):
    """What the data asks of each coefficient when the other one is held: least squares in one unknown."""
    A, y = data(xh, rho)
    out = []
    for j in (0, 1):
        other = [0.0, 0.0]
        other[1 - j] = x[1 - j]
        a = column(A, j)
        out.append(dot(a, rest(A, y, other)) / dot(a, a))
    return out


def ridge(xh, rho, lam):
    A, y = data(xh, rho)
    a, b = column(A, 0), column(A, 1)
    p, q, s = dot(a, a) + lam, dot(a, b), dot(b, b) + lam
    f, g = dot(a, y), dot(b, y)
    d = p * s - q * q
    return [(f * s - q * g) / d, (p * g - q * f) / d]


def soft(z, lam):
    """The u with the smallest (u - z)^2 / 2 + lam |u|: the best u above 0, the best below 0, or 0."""
    options = [0.0] + [u for u, sign in ((z - lam, 1), (z + lam, -1)) if u * sign > 0]
    return min(options, key=lambda u: (u - z) ** 2 / 2 + lam * abs(u))


def shrink(z, lam):
    """The u with the smallest (u - z)^2 / 2 + lam u^2 / 2, which is ridge with one column."""
    return ridge([z, 0], 0, lam)[0]


def lasso(xh, rho, lam):
    A, y = data(xh, rho)
    step, x = 1 / (1 + abs(rho)), [0.0, 0.0]
    for _ in range(20000):
        r = rest(A, y, x)
        new = [soft(x[j] + step * dot(column(A, j), r), step * lam) for j in (0, 1)]
        if new == x:
            break
        x = new
    return x


def sizes(x):
    return [math.sqrt(x[0] ** 2 + x[1] ** 2), abs(x[0]) + abs(x[1])]


def shares(rho, lam):
    """What ridge keeps of a least-squares answer along (1, 1), and of one along (1, -1)."""
    return [ridge([1, 1], rho, lam)[0], ridge([1, -1], rho, lam)[0]]


def ring(rho, h):
    """How far one goes from xh along (1, 1) and (1, -1) before the misfit has grown by h."""
    out = []
    for v in ((1, 1), (1, -1)):
        lo, hi = 0.0, 1e3
        for _ in range(200):
            m = (lo + hi) / 2
            e = excess([0, 0], rho, [m * v[0] / math.sqrt(2), m * v[1] / math.sqrt(2)])
            lo, hi = (m, hi) if e < h else (lo, m)
        out.append((lo + hi) / 2)
    return out


def zeros(xh, rho):
    """The price from which LASSO has a zero, which coefficient it is (0: both at once), and the price from which both are zero."""
    def price(done):
        lo, hi = 0.0, 20.0
        if done(lasso(xh, rho, 0.0)):
            return 0.0
        for _ in range(45):
            m = (lo + hi) / 2
            lo, hi = (lo, m) if done(lasso(xh, rho, m)) else (m, hi)
        return (lo + hi) / 2
    first, both = price(lambda x: 0 in x), price(lambda x: x == [0, 0])
    if both - first < 1e-6:                                             # the bisection is good to about 1e-7
        return {"first": both, "which": 0, "both": both}
    x = lasso(xh, rho, (first + both) / 2)
    return {"first": first, "which": 1 if x[0] == 0 else 2, "both": both}


# ---- assertions
def close(p, q, tol=1e-9):
    return all(abs(a - b) <= tol for a, b in zip(p, q))


rng = random.Random(8)
settings = [([rng.randint(-30, 30) / 10 for _ in range(2)], rng.randint(-9, 9) / 10, rng.randint(0, 80) / 20) for _ in range(250)]
for xh, rho, lam in settings:
    r, l = ridge(xh, rho, lam), lasso(xh, rho, lam)
    cost_r = lambda x: excess(xh, rho, x) + lam * dot(x, x) / 2
    cost_l = lambda x: excess(xh, rho, x) + lam * sizes(x)[1]
    for far in (1, 0.1, 1e-3):
        for k in range(24):
            d = [far * math.cos(k * math.pi / 12), far * math.sin(k * math.pi / 12)]
            assert cost_r([r[0] + d[0], r[1] + d[1]]) >= cost_r(r) - 1e-12 and cost_l([l[0] + d[0], l[1] + d[1]]) >= cost_l(l) - 1e-12
    if lam == 0:
        assert close(r, xh, 1e-8) and close(l, xh, 1e-6)
        continue
    # a price is a budget: nothing inside the disc, or inside the diamond, has a smaller misfit
    disc, diamond = sizes(r)[0], sizes(l)[1]
    for k in range(180):
        c, s = math.cos(k * math.pi / 90), math.sin(k * math.pi / 90)
        t = abs(c) + abs(s)
        for part in (1, 0.8, 0.4):
            assert excess(xh, rho, [part * disc * c, part * disc * s]) >= excess(xh, rho, r) - 1e-9
            assert excess(xh, rho, [part * diamond * c / t, part * diamond * s / t]) >= excess(xh, rho, l) - 1e-9
    # both answers lie on the two curves of figure 4, and the gap to the diagonal is the pull
    zr, zl = inputs(xh, rho, r), inputs(xh, rho, l)
    assert close(r, [shrink(z, lam) for z in zr]) and close(l, [soft(z, lam) for z in zl], 1e-8)
    assert close([z - x for z, x in zip(zr, r)], [lam * x for x in r]) and close(pulls(xh, rho, r), [lam * x for x in r])
    assert all(abs(p) <= lam + 1e-8 for p in pulls(xh, rho, l))
    assert all(x == 0 or abs(p - math.copysign(lam, x)) < 1e-8 for p, x in zip(pulls(xh, rho, l), l))
    assert all(abs(x) <= 3 + 1e-9 for x in r + l)                                        # the curves of figure 3 fit in it
    # once a coefficient is zero it stays zero
    for j in (0, 1):
        assert l[j] != 0 or lasso(xh, rho, lam + 0.3)[j] == 0
# the axes of figure 4 are long enough in the corners of the ranges, and ridge has no second zero
for a in (-3, -1.5, -0.3, 0, 0.3, 1.5, 3):
    for b in (-3, -1.5, -0.3, 0, 0.3, 1.5, 3):
        for rho in (-0.9, -0.4, 0, 0.4, 0.9):
            for lam in (0.05, 0.4, 1, 4):
                for x in (ridge([a, b], rho, lam), lasso([a, b], rho, lam)):
                    assert all(abs(z) < 5 for z in inputs([a, b], rho, x)) and all(abs(u) <= 3 + 1e-9 for u in x)
# with no overlap LASSO slides each number by lam and ridge divides it by 1 + lam
for a, b, lam in ((2.5, 0.8, 1), (-1.2, 0.3, 0.5), (0.4, -2.2, 2)):
    assert close(lasso([a, b], 0, lam), [soft(a, lam), soft(b, lam)]) and close(ridge([a, b], 0, lam), [a / (1 + lam), b / (1 + lam)])
grid = [[i / 10, k / 10] for i in range(-30, 31) for k in range(-30, 31)]
assert sum(0 in [soft(p[0], 1), soft(p[1], 1)] for p in grid) / len(grid) > 0.5            # "more than half the places"
# near copies: ridge evens them out, even by raising one, and LASSO keeps one
near = [2.4, 0.6]
assert ridge(near, 0.9, 0.3)[1] > 1 and abs(ridge(near, 0.9, 1)[0] - ridge(near, 0.9, 1)[1]) < 0.17
assert lasso(near, 0.9, 1.2)[1] == 0 and lasso(near, 0.9, 1.2)[0] > 1.5
# the numbers quoted in the page text, from the starting picture x-hat = (2.5, 0.8)
at = [2.5, 0.8]
two = lambda x: [round(u, 2) for u in x]
assert two(ridge(at, 0.9, 1)) == [1.16, 1.0] and two(lasso(at, 0.9, 1)) == [1.97, 0.27]
assert two(ridge(at, 0.9, 0.3)) == [1.64, 1.21] and two(lasso(at, 0, 0.5)) == [2.0, 0.3] and two(ridge(at, 0, 4)) == [0.5, 0.16]
assert two(lasso(at, 0.9, 2)) == [1.22, 0.0] and two(pulls(at, 0.9, lasso(at, 0.9, 2))) == [2.0, 1.95]
assert abs(zeros(at, 0.9)["first"] - 1.52) < 1e-6 and abs(zeros(at, 0.9)["both"] - 3.22) < 1e-6
assert ridge(at, -0.9, 0.1)[1] > 0 > ridge(at, -0.9, 0.15)[1] and ridge(at, -0.9, 4)[1] < -0.2       # ridge passes zero and goes on
# without the 1/2 in front of the misfit the slide is lam / 2
for z, lam in ((2.0, 1.0), (0.4, 1.0)):
    best = min((k / 1000 for k in range(-3000, 3001)), key=lambda u: (u - z) ** 2 + lam * abs(u))
    assert abs(best - soft(z, lam / 2)) < 1e-3
# ridge evens out the weights: 1.9 and 0.1 become 2.9 and 1.1
assert close(shares(0.9, 1), [1.9 / 2.9, 0.1 / 1.1])


cases = []


def case(fn, args, value, units, tag, note, tol=1e-9):
    cases.append({"fn": fn, "args": args, "expect": value, "tol": tol, "units": units, "tag": tag, "note": note})


N, X = "no unit", [2.5, 0.8]
case("soft", [2.5, 1], soft(2.5, 1), N, "typical", "slid towards zero by the price, 1")
case("soft", [-3, 2], soft(-3, 2), N, "sign", "a negative number slides up, towards zero")
case("soft", [0.8, 1], soft(.8, 1), N, "breaks", "smaller than the price: it stops at zero and does not come out as −0.2")
case("soft", [0.8, 0], soft(.8, 0), N, "limit-zero", "no price: nothing happens")
case("shrink", [2.5, 1], shrink(2.5, 1), N, "typical", "ridge with a price of 1 halves the number")
case("shrink", [-3, 0], shrink(-3, 0), N, "sign", "no price: nothing happens, and the sign stays")
case("ridge", [X, 0, 1], ridge(X, 0, 1), N, "typical", "the starting picture: no overlap, so both numbers are halved")
case("ridge", [near, 0.9, 1], ridge(near, .9, 1), N, "other", "two near copies: ridge makes 2.4 and 0.6 almost equal, 1.06 and 0.90")
case("ridge", [X, -0.9, 1], ridge(X, -.9, 1), N, "sign", "negative overlap: x₂ has passed zero and is now below it")
case("ridge", [X, 0.5, 0], ridge(X, .5, 0), N, "limit-zero", "no price: the least-squares answer")
case("ridge", [X, 0, 1000000], ridge(X, 0, 1000000), N, "limit-infinity", "a huge price: tiny, but still not zero", 1e-12)
case("lasso", [X, 0, 1], lasso(X, 0, 1), N, "typical", "the starting picture: 2.5 slides to 1.5, and 0.8 is less than the price, so it is exactly 0")
case("lasso", [near, 0.9, 1], lasso(near, .9, 1), N, "breaks", "with overlap the answer is not x̂ slid by λ: 1.87 and 0.07, not 1.4 and 0")
case("lasso", [near, 0.9, 1.2], lasso(near, .9, 1.2), N, "other", "a little more, and one of the near copies is dropped")
case("lasso", [[-3, 3], 0.3, 0.4], lasso([-3, 3], .3, .4), N, "sign", "one coefficient below zero and one above: both move towards zero")
case("lasso", [[0.4, -3], -0.9, 2], lasso([.4, -3], -.9, 2), N, "other", "here x₁ is the one at zero")
case("lasso", [[2.7, 2], 0.6, 3.9], lasso([2.7, 2], .6, 3.9), N, "other", "exactly the price at which the last one reaches zero: both are exactly 0, with no rounding left over", 0)
case("lasso", [X, 0.5, 0], [2.5, 0.8], N, "limit-zero", "no price: the least-squares answer")
case("lasso", [X, 0, 1000000], lasso(X, 0, 1000000), N, "limit-infinity", "a huge price: exactly zero, both of them")
case("excess", [X, 0, [1.25, 0.4]], excess(X, 0, [1.25, .4]), N, "typical", "the misfit that ridge accepts at the start, above the least possible: 0.86")
case("excess", [X, 0.5, X], 0.0, N, "limit-zero", "at the least-squares answer there is none")
case("pulls", [X, 0, [1.5, 0]], pulls(X, 0, [1.5, 0]), N, "typical", "at LASSO's answer the data pulls with the full price, 1, on x₁, and with only 0.8 on x₂, which is held at zero")
case("pulls", [near, 0.9, [1.8, 0]], pulls(near, .9, [1.8, 0]), N, "other", "with overlap: the pulls on x₁ and x₂ when only x₁ is used")
case("inputs", [X, 0, [1.25, 0.4]], inputs(X, 0, [1.25, .4]), N, "typical", "with no overlap the data asks each coefficient for its least-squares number")
case("inputs", [near, 0.9, [1.8, 0]], inputs(near, .9, [1.8, 0]), N, "other", "with overlap, x₁ is asked to cover for the missing x₂: 2.94 and not 2.4")
case("sizes", [[1.5, -2]], sizes([1.5, -2]), N, "sign", "the length is 2.5, and the sizes add up to 3.5 whatever the signs")
case("shares", [0, 1], shares(0, 1), N, "typical", "no overlap: ridge keeps half in every direction")
case("shares", [0.9, 1], shares(.9, 1), N, "other", "large overlap: it keeps 66% along (1, 1) and 9% along (1, −1), which the data hardly sees")
case("ring", [0.5, 0.75], ring(.5, .75), N, "typical", "the ring where the misfit has grown by 0.75: 1 along (1, 1) and 1.73 along (1, −1)", 1e-6)
case("ring", [0, 0.5], ring(0, .5), N, "other", "no overlap: the rings are circles", 1e-6)
case("zeros", [X, 0], zeros(X, 0), N, "typical", "x₂ reaches zero at a price of 0.8, and x₁ at 2.5", 1e-6)
case("zeros", [near, 0.9], zeros(near, .9), N, "other", "near copies: x₂ goes at 1.14, and x₁ at 2.94", 1e-6)
case("zeros", [[0.4, -3], -0.9], zeros([.4, -3], -.9), N, "sign", "opposite signs and a negative overlap: x₁ goes first, at 0.76", 1e-6)
case("zeros", [[-2, 2], 0.3], zeros([-2, 2], .3), N, "breaks", "equal sizes: both reach zero at the same price, so neither is first", 1e-6)
case("zeros", [[0, 0], 0.3], zeros([0, 0], .3), N, "limit-zero", "least squares is already at zero", 1e-6)

if __name__ == "__main__":
    print(json.dumps(cases, ensure_ascii=False))

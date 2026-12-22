"""Reference script for plans/linear-program.md. Standard library only, exact fractions throughout.

A workshop makes x1 amplifiers and x2 supplies a day. Machine i has b[i] hours a day, and a unit uses USE[i] hours of it.
Best profit: the largest c . x with USE x <= b and x >= 0.

The tool lists the corners of the region and compares them. This script never does. It takes the other side: it lists the
corners of the set of prices w >= 0 at which the hours in each product are worth at least what the product earns. The best
profit is the cheapest value of all hours, b . w, over those corners. The shadow price of one more hour is then the smallest
price among the cheapest corners, and that of one hour less the largest. The plan of the day comes from walking along x1 with
the largest x2 that the machines allow. The script asserts, for hundreds of settings, that both sides agree exactly.
Prints the plan's check cases as one JSON list.
"""
import json
import random
from fractions import Fraction as Q
from itertools import combinations

USE = [[1, 2], [1, 1], [2, 1]]                                       # hours per amplifier, per supply: winding, soldering, testing
TOP = 14


def q(v):
    return Q(str(v))


def hours(x):
    return [q(u[0]) * x[0] + q(u[1]) * x[1] for u in USE]


def left(b, x):
    return [q(h) - u for h, u in zip(b, hours(x))]


def touching(b, x):
    return [i for i, v in enumerate(left(b, x)) if v == 0]


def profit(c, x):
    return q(c[0]) * x[0] + q(c[1]) * x[1]


def value(b, w):
    return sum(q(h) * q(p) for h, p in zip(b, w))


def grip(i, h):
    """The point of wall i in a fixed direction from the origin, found by halving."""
    d, lo, hi = [[1, 6], [1, 1], [6, 1]][i], Q(0), Q(1000)
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if hours([m * d[0], m * d[1]])[i] < q(h) else (lo, m)
    return [float(lo * d[0]), float(lo * d[1])]


def worth(w):
    return [sum(q(USE[i][k]) * w[i] for i in range(3)) for k in (0, 1)]


# ---- the side of the prices
def solve3(rows, rhs):
    det = lambda m: (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                     + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    d = det(rows)
    if d == 0:
        return None
    return [Q(det([[rhs[r] if k == j else rows[r][k] for k in range(3)] for r in range(3)])) / d for j in range(3)]


def price_corners(c):
    rows = [[USE[i][k] for i in range(3)] for k in (0, 1)] + [[int(i == j) for j in range(3)] for i in range(3)]
    rhs = [q(c[0]), q(c[1]), Q(0), Q(0), Q(0)]
    out = []
    for pick in combinations(range(5), 3):
        w = solve3([rows[p] for p in pick], [rhs[p] for p in pick])
        if w and min(w) >= 0 and all(e >= q(p) for e, p in zip(worth(w), c)) and w not in out:
            out.append(w)
    return out


def cheapest(c, b):
    value = lambda w: sum(q(h) * p for h, p in zip(b, w))
    least = min(map(value, price_corners(c)))
    return least, [w for w in price_corners(c) if value(w) == least]


def curve(c, b, i, top):
    """The lower edge of the lines "value of all hours", one line per corner of the prices, against the hours of machine i."""
    lines = [(w[i], sum(q(b[j]) * w[j] for j in range(3) if j != i)) for w in price_corners(c)]
    at = lambda h: min(s * h + r for s, r in lines)
    stops = {Q(0), q(top)} | {(r2 - r1) / (s1 - s2) for (s1, r1), (s2, r2) in combinations(lines, 2) if s1 != s2}
    p = [[h, at(h)] for h in sorted(stops) if 0 <= h <= q(top)]
    slope = lambda u, v: (v[1] - u[1]) / (v[0] - u[0])
    return [v for k, v in enumerate(p) if k in (0, len(p) - 1) or slope(p[k - 1], v) != slope(v, p[k + 1])]


def prices(c, b, top):
    ws = cheapest(c, b)[1]
    out = []
    for i in range(3):
        later = [h for h, _ in curve(c, b, i, top)[1:-1] if h > q(b[i])]
        out.append({"more": min(w[i] for w in ws), "less": max(w[i] for w in ws), "until": later[0] if later else None})
    return out


def split(c, b):
    """Of the cheapest prices, the ones that overpay the products the least, and among those the highest price for soldering."""
    return min(cheapest(c, b)[1], key=lambda w: (sum(worth(w)), -w[1]))


# ---- the side of the products
def most(b, x1):
    return min([(q(h) - u[0] * x1) / u[1] for h, u in zip(b, USE)])


def corners(b):
    """The origin, then the upper edge from right to left: the bends of the largest x2 as x1 goes from its end back to 0."""
    end = min(q(h) / u[0] for h, u in zip(b, USE))
    stops = {Q(0), end}
    for (h, u), (g, v) in combinations(list(zip(b, USE)), 2):
        k = Q(u[0], u[1]) - Q(v[0], v[1])
        stops.add((q(h) / u[1] - q(g) / v[1]) / k)
    stops = sorted(s for s in stops if 0 <= s <= end)
    p = [[s, most(b, s)] for s in stops]
    slope = lambda s, t: (t[1] - s[1]) / (t[0] - s[0])
    edge = [v for k, v in enumerate(p) if k in (0, len(p) - 1) or slope(p[k - 1], v) != slope(v, p[k + 1])]
    if edge[-1][1] > 0:
        edge.append([edge[-1][0], Q(0)])
    out = [[Q(0), Q(0)]] + [v for v in reversed(edge)]
    return [v for k, v in enumerate(out) if v not in out[:k]]


def best(c, b):
    all_ = corners(b)
    top = max(profit(c, x) for x in all_)
    return {"profit": top, "points": [x for x in all_ if profit(c, x) == top]}


def middle(points):
    return [sum(p[k] for p in points) / Q(len(points)) for k in (0, 1)]


def wedge(c, b):
    """The two profit arrows at which the best corner starts to share its place, found from the corners next to it."""
    points = best(c, b)["points"]
    if len(points) > 1:
        return None
    x, all_ = points[0], corners(b)
    k = all_.index(x)
    after, before = all_[(k + 1) % len(all_)], all_[k - 1]
    # straight up and straight right when the neighbour is reached by giving up a product that is at 0
    return [side(x, after) if x[0] != 0 else [0, 1], side(before, x) if x[1] != 0 else [1, 0]]


def side(p, s):
    d = [s[0] - p[0], s[1] - p[1]]
    return next(u for u in USE if u[0] * d[0] + u[1] * d[1] == 0)


def ends(a, h):
    return [q(h) / q(a[0]), q(h) / q(a[1])]


# ---- assertions
rng = random.Random(5)
settings = [([rng.randint(5, 50), rng.randint(5, 50)], [Q(rng.randint(20, 120), 10) for _ in range(3)]) for _ in range(260)]
settings += [([rng.choice([20, 40]), rng.choice([20, 40])], [Q(rng.randint(2, 12)) for _ in range(3)]) for _ in range(140)]
for _ in range(60):                                                  # three walls through one corner, inside and on an axis
    x = [Q(rng.randint(0, 12), 4), Q(rng.randint(1, 12), 4)][::rng.choice([1, -1])]
    if min(hours(x)) >= 2:
        settings.append(([rng.randint(5, 50), rng.randint(5, 50)], hours(x)))
kinds = {"tie": 0, "three walls": 0, "one product": 0}
for c, b in settings:
    top, ws = cheapest(c, b)
    found = best(c, b)
    assert found["profit"] == top                                                       # the hours are worth the best profit
    end = min(h / u[0] for h, u in zip(b, USE))
    assert all(profit(c, [end * k / 40, most(b, end * k / 40)]) <= top for k in range(41))
    x = [sum(p[k] for p in found["points"]) / len(found["points"]) for k in (0, 1)]
    w = split(c, b)
    assert sum(h * p for h, p in zip(b, w)) == top
    for i, room in enumerate(left(b, x)):
        assert room >= 0 and (room == 0 or w[i] == 0)                                   # room left, or a price: never both
    for k in (0, 1):
        assert worth(w)[k] >= c[k] and (x[k] == 0 or worth(w)[k] == c[k])               # what is made earns what its hours are worth
    p = prices(c, b, TOP)
    for i in range(3):
        small = Q(1, 10 ** 6)
        moved = lambda d: best(c, [h + d * (j == i) for j, h in enumerate(b)])["profit"]
        assert (moved(small) - top) / small == p[i]["more"] and (top - moved(-small)) / small == p[i]["less"]
        assert 0 <= p[i]["more"] <= p[i]["less"]
        for h, v in curve(c, b, i, TOP):
            assert best(c, [h if j == i else g for j, g in enumerate(b)])["profit"] == v
            assert v <= top + p[i]["more"] * (h - b[i]) and v <= top + p[i]["less"] * (h - b[i])      # never above the price line
        assert max(v for _, v in curve(c, b, i, TOP)) <= 434                             # fits in figure 3
    assert all(max(v) <= 6 for v in corners(b))                                          # fits in figure 1
    sides = wedge(c, b)
    kinds["tie"] += sides is None
    kinds["three walls"] += len(touching(b, x)) > 2
    kinds["one product"] += 0 in x
    if sides:
        hi, lo = sides
        for mix in (Q(1, 100), Q(1, 2), Q(99, 100)):                                     # inside the wedge the corner stays best
            inside = [mix * h + (1 - mix) * l for h, l in zip(hi, lo)]
            assert max(inside[0] * v[0] + inside[1] * v[1] for v in corners(b)) == inside[0] * x[0] + inside[1] * x[1]
        for s, t in ((hi, lo), (lo, hi)):                                                # just outside it another corner is better
            out = [Q(101, 100) * a - Q(1, 100) * d for a, d in zip(s, t)]
            if min(out) > 0:
                assert max(out[0] * v[0] + out[1] * v[1] for v in corners(b)) > out[0] * x[0] + out[1] * x[1]
assert min(kinds.values()) > 10, kinds

# the numbers quoted in the page text
C, B = [30, 40], [10, 6, 11]
assert best(C, B) == {"profit": 220, "points": [[2, 4]]} and left(B, [2, 4]) == [0, 0, 3]
assert [p["more"] for p in prices(C, B, TOP)] == [10, 20, 0] and prices(C, B, TOP)[1]["until"] == 7
assert best(C, [10, 7, 11])["profit"] == 240 == best(C, [10, 8, 11])["profit"] and best(C, [10, 6, 12])["profit"] == 220
assert [(p["more"], p["less"]) for p in prices(C, [10, 7, 11], TOP)][1] == (0, 20)
assert best([40, 40], B) == {"profit": 240, "points": [[5, 1], [2, 4]]} and best([10, 45], B) == {"profit": 225, "points": [[0, 5]]}
assert worth(split([10, 45], B)) == [Q(45, 2), 45] and profit(C, [0, 5]) == 200
assert all(best([a, 40], B)["points"] == [[2, 4]] for a in range(21, 40)) and len(best([20, 40], B)["points"]) == 2
assert prices(C, [10, 6, 7.5], TOP)[2]["more"] > 0 and corners(B) == [[0, 0], [Q(11, 2), 0], [5, 1], [2, 4], [0, 5]]


def plain(v):
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, list):
        return [plain(x) for x in v]
    if isinstance(v, Q):
        return int(v) if v.denominator == 1 else float(v)
    return v


cases = []


def case(fn, args, value, units, tag, note):
    cases.append({"fn": fn, "args": args, "expect": plain(value), "tol": 1e-7 if fn in ("curve", "prices") else 1e-9, "units": units, "tag": tag, "note": note})


H, D, P = "h", "$ a day", "$ per h"
T3, TWO = [10, 7, 11], [10, 45]
case("ends", [[1, 2], 10], ends([1, 2], 10), "units a day", "typical", "winding, 10 h: enough for 10 amplifiers or for 5 supplies")
case("hours", [[2, 4]], hours([2, 4]), H, "typical", "2 amplifiers and 4 supplies take 10 h of winding, 6 h of soldering and 8 h of testing")
case("left", [B, [2, 4]], left(B, [2, 4]), H, "typical", "at the best plan winding and soldering are used up, and testing has 3 h left over")
case("touching", [B, [2, 4]], touching(B, [2, 4]), "machine numbers", "typical", "winding (0) and soldering (1) are used up")
case("touching", [T3, [4, 3]], touching(T3, [4, 3]), "machine numbers", "other", "three walls through one corner: all three machines are used up")
case("grip", [0, 10], grip(0, 10), "units a day", "typical", "where the handle of winding stands on its wall at 10 h")
case("grip", [1, 6], grip(1, 6), "units a day", "typical", "the handle of soldering at 6 h: 3 amplifiers and 3 supplies")
case("grip", [2, 11], grip(2, 11), "units a day", "other", "the handle of testing at 11 h")
case("value", [B, [10, 20, 0]], value(B, [10, 20, 0]), D, "typical", "all the hours at their prices: $220, the best profit")
case("profit", [C, [2, 4]], profit(C, [2, 4]), D, "typical", "2 amplifiers at $30 and 4 supplies at $40")
case("corners", [B], corners(B), "units a day", "typical", "the starting region: the origin, then round it with x₂ − x₁ growing")
case("corners", [[12, 12, 12]], corners([12, 12, 12]), "units a day", "other", "so much soldering that it is no wall of the region at all")
case("corners", [T3], corners(T3), "units a day", "other", "soldering passes exactly through the corner of the other two, which is listed once")
case("corners", [[0, 6, 11]], corners([0, 6, 11]), "units a day", "limit-zero", "no winding: nothing can be made, and the region is one point")
case("best", [C, B], best(C, B), D, "typical", "the starting plan: 2 amplifiers and 4 supplies, $220 a day")
case("best", [[40, 40], B], best([40, 40], B), D, "other", "the profit line is parallel to the soldering wall: both ends of that edge are best")
case("best", [TWO, B], best(TWO, B), D, "other", "amplifiers earn too little: only supplies are made")
case("best", [C, [10, 8, 11]], best(C, [10, 8, 11]), D, "breaks", "2 h more soldering at $20 per h would be $260, but the price holds only up to 7 h: it is $240")
case("best", [C, [10, 6, 1000]], best(C, [10, 6, 1000]), D, "limit-infinity", "any amount of testing: the plan does not change")
case("middle", [[[5, 1], [2, 4]]], middle([[5, 1], [2, 4]]), "units a day", "typical", "a tie: the plan in the middle of the best edge")
case("middle", [[[2, 4]]], middle([[2, 4]]), "units a day", "other", "one best corner is its own middle")
case("curve", [C, B, 1, TOP], curve(C, B, 1, TOP), "h and $ a day", "typical", "best profit against the hours of soldering: $40 per h, then $20 per h from 5 h, then flat from 7 h")
case("curve", [C, B, 0, TOP], curve(C, B, 0, TOP), "h and $ a day", "other", "the same for winding: it bends at 5.5, 7 and 12 h")
case("prices", [C, B, TOP], prices(C, B, TOP), P, "typical", "winding $10, soldering $20, testing nothing, and the hours up to which each price holds")
case("prices", [C, T3, TOP], prices(C, T3, TOP), P, "breaks", "three walls in one corner: one more hour of soldering is worth $0, one hour less costs $20")
case("prices", [TWO, B, TOP], prices(TWO, B, TOP), P, "other", "only supplies are made, and only winding has a price")
case("prices", [C, [10, 6, 1000], TOP], prices(C, [10, 6, 1000], TOP), P, "limit-infinity", "testing without end: its price is 0")
case("split", [C, B], split(C, B), P, "typical", "10 (1, 2) and 20 (1, 1) add up to the profit arrow (30, 40)")
case("split", [C, T3], split(C, T3), P, "other", "three walls in one corner: the two rays next to the arrow are used")
case("split", [TWO, B], split(TWO, B), P, "other", "above every ray: winding alone, priced so that a supply just pays for its hours")
case("split", [[45, 10], B], split([45, 10], B), P, "other", "below every ray: testing alone, priced so that an amplifier just pays for its hours")
case("worth", [[10, 20, 0]], worth([10, 20, 0]), "$ per unit", "typical", "what the hours in an amplifier and in a supply are worth: exactly what they earn")
case("worth", [split(TWO, B)], worth(split(TWO, B)), "$ per unit", "sign", "the hours in an amplifier are worth $22.50, more than the $10 it earns, so none is made")
cases[-1]["args"] = [plain(split(TWO, B))]
case("wedge", [C, B], wedge(C, B), "h per unit", "typical", "the corner stays best while the arrow is between the rays of winding and soldering")
case("wedge", [TWO, B], wedge(TWO, B), "h per unit", "other", "only supplies: from straight up to the ray of winding")
case("wedge", [C, T3], wedge(C, T3), "h per unit", "other", "three walls in one corner: from winding to testing")
case("wedge", [[40, 40], B], wedge([40, 40], B), "", "other", "a tie: there is no single best corner")

if __name__ == "__main__":
    print(json.dumps(cases, ensure_ascii=False))

"""Reference script for plans/lagrangian-duality.md. Standard library only, exact fractions throughout.

A drone flies at one steady speed x (m/s) and takes power(x) (W). It must make at least b m/s. In place of that wall a price
(W per m/s) can be charged for every m/s below b and paid for every m/s above it.

The tool uses closed formulas for the lowest point of a tilted parabola. This script uses none of them. It tries speeds, every
quarter of a m/s, and whole prices, and keeps the best. For a whole price the lowest point of each parabola lies on that grid,
so the result is exact. The highest floor is then found a second time from the other side, with no price at all: as the least
average power when the drone may split its time between two speeds that average b. A floor can never lie above such an average,
so when the two agree both are right for all prices and all speeds, not only for those that were tried.
Prints the plan's check cases as one JSON list.
"""
import json
from fractions import Fraction as Q
from functools import lru_cache


@lru_cache(None)
def power(ways, x):
    x = Q(x)
    if ways == "one":
        return 500 + (x - 10) ** 2
    return min(100 + 2 * (x - 10) ** 2, 900 + 2 * (x - 30) ** 2)      # rotors, wings: whichever takes less


def grid(price=0):
    return [Q(n, 4) for n in range(4 * (60 + abs(price)))]


def priced(ways, b, price, x):
    return power(ways, x) + price * (b - Q(x))


@lru_cache(None)
def lowest(ways, price):
    """The least of power(x) - price x over the grid, and the speeds that reach it. The wall adds price b to it, whatever x is."""
    at = {x: power(ways, x) - price * x for x in grid(price)}
    low = min(at.values())
    return low, [x for x in at if at[x] == low]


def speeds(ways, price):
    return lowest(ways, price)[1]


def floor(ways, b, price):
    return lowest(ways, price)[0] + price * b


def answer(ways, b):
    return min((power(ways, x), x) for x in grid() if x >= b)[::-1]


def highest(ways, b):
    found = max((floor(ways, b, p), -p) for p in range(0, 90))        # of equal floors the one with the smallest price
    return -found[1], found[0]


def mixed(ways, b):
    """The least average power of two whole speeds that average b, or of one whole speed of at least b."""
    alone = min((power(ways, x), None) for x in range(b, 61))
    pairs = [((power(ways, u) * (v - b) + power(ways, v) * (b - u)) / Q(v - u), (u, v)) for u in range(b) for v in range(b + 1, 61)]
    least = min(pairs)
    return least if least[0] < alone[0] else alone


def under(ways, b, price, x):
    return floor(ways, b, price) + price * (Q(x) - b)


# ---- the claims of the plan, tried in every setting the tool can reach
LIMITS, PRICES = range(2, 41), range(0, 71)
for x in grid():
    if x <= 50:
        assert power("two", x) <= power("one", x), "two ways never take more than one"
for ways in ("one", "two"):
    picks = {p: speeds(ways, p) for p in range(0, 90)}
    assert [p for p in picks if len(picks[p]) > 1] == ([] if ways == "one" else [40]) and picks[0] == [10]
    if ways == "two":
        assert picks[40] == [20, 40] and all(x <= 20 or x >= 40 for p in picks for x in picks[p]), "no price picks a speed between 20 and 40"
    for b in LIMITS:
        at, least = answer(ways, b)
        assert at == max(b, 10) and least == power(ways, at), "the slowest speed allowed is the cheapest, unless 10 m/s is allowed"
        g = {p: floor(ways, b, p) for p in range(0, 90)}
        best, top = highest(ways, b)
        assert best in PRICES and best == max(0, 2 * (b - 10) if ways == "one" else min(40, 4 * (b - 10)))
        assert mixed(ways, b)[0] == top, "the other side agrees: mixing two speeds reaches exactly the highest floor"
        assert (least > top) == (ways == "two" and 20 < b < 40), "a gap only for two ways and a wall between 20 and 40"
        assert mixed(ways, b)[1] == ((20, 40) if least > top else None)
        assert (power(ways, b) == least) == (b >= 10), "the pin is the answer for walls of 10 m/s or more, and only for them"
        assert (at in picks[best]) == (least == top), "with no gap the best price makes the best allowed speed the lowest point of the tilted curve"
        assert [p for p in PRICES if b in picks[p]] == ([best] if least == top and b >= 10 else []), "only then does the lowest point lie on the pin"
        for p in PRICES:
            assert g[p] <= top <= least, "every floor is at most the answer"
            assert (g[p] < g[p + 1]) if p < best else (g[p + 1] < g[p]), "below the best price more lifts the floor, above it less does"
            assert p == 0 or g[p + 1] - g[p] <= g[p] - g[p - 1], "the floors bend down only"
            assert b - max(picks[p + 1]) <= g[p + 1] - g[p] <= b - min(picks[p]), "the slope of the floors is the shortfall"
            assert priced(ways, b, p, b) == power(ways, b), "at the wall the price changes nothing"
            assert floor(ways, b, p) == under(ways, b, p, b)
            assert all(priced(ways, b, 0, x) == power(ways, x) and priced(ways, b, p + 1, x) - priced(ways, b, p, x) == b - x for x in (0, 20, 45)), "a thin line starts at the power alone, and its slope is the speed that is missing"
            assert all(floor(ways, b, p) - (priced(ways, b, p, x) - power(ways, x)) == under(ways, b, p, x) for x in (0, 20, 45)), "the level line of the floor less the bill is the line of the third figure"
            assert all(floor(ways, b, p) - power(ways, x) == p * (b - x) for x in picks[p]), "from the touching point to the wall the line changes by the bill"
            assert all(floor(ways, b, p) <= priced(ways, b, p, x) for x in range(0, 51, 5)), "the floor curve runs below every thin line"
            assert priced(ways, b, p, at) <= least, "a price never makes the best allowed speed more expensive"
            assert p == best or all((x < b) == (p < best) and x != b for x in picks[p]), "too slow below the best price, faster than it must be above it"
        for p in (0, 7, 20, 40, 63) if b in (2, 25, 30) else ():
            assert floor(ways, b, p) == min(priced(ways, b, p, x) for x in grid(p)), "the floor is the lowest priced power"
            touch = [x for x in grid() if under(ways, b, p, x) == power(ways, x)]
            assert touch == picks[p] and all(under(ways, b, p, x) <= power(ways, x) for x in grid()), "the line touches from below where the drone flies"
        if least == top and b != 10:
            near = [min(power(ways, x) for x in grid() if x >= b + d) for d in (Q(1, 4), -Q(1, 4))]
            assert (near[0] - near[1]) * 2 == best, "with no gap the best price is the slope of the answer against the wall"
        assert top == (power(ways, max(b, 10)) if least == top else 40 * b - 500), "the highest floor runs along the power curve, and along the string"
assert max((answer("two", b)[1] - highest("two", b)[1], b) for b in LIMITS) == (200, 30)
assert all(answer("two", b)[1] == highest("two", b)[1] for b in (0, 1, *range(41, 51))), "no gap for walls outside the controls either: only between 20 and 40 m/s"
assert highest("two", 25) == (40, 500) and answer("two", 25)[1] - 500 == 50, "the wall at 25 m/s: the best price leaves a gap of 50 W"
assert all((100 + 2 * (x - 10) ** 2 < 900 + 2 * (x - 30) ** 2) == (x < 30) for x in grid()) and 100 + 2 * 20 ** 2 == 900, "the drone changes from rotors to wings at 30 m/s"
assert priced("one", 30, 40, 30) == min(priced("one", 30, 40, x) for x in grid(40)) and priced("one", 30, 40, 29) == priced("one", 30, 40, 31), "at 40 W per m/s the tilted bowl is level and lowest at the pin"
assert floor("one", 2, -10) > answer("one", 2)[1], "a price below zero gives no floor"
assert priced("one", 2, -10, 10) == 580 > power("one", 10), "because it charges the best allowed speed for the speed to spare"
assert all(floor("one", b, 2 * (b - 10)) > max(floor("one", b, 2 * (b - 10) - 1), floor("one", b, 2 * (b - 10) + 1), answer("one", b)[1]) for b in range(2, 10)), "a wall below 10 m/s: the slope is zero at a price below zero, and the value there is no floor"
assert all(floor("one", 5, p) == 500 - 5 * p - Q(p * p, 4) for p in range(-20, 71)) and 2 * (5 - 10) == -10, "by hand with the wall at 5 m/s: the slope is -5 - price/2, zero only at -10"
bowls = [(100 + 20 * p - Q(p * p, 8), 900 - Q(p * p, 8)) for p in range(0, 90)]
assert all(floor("two", 30, p) == min(bowls[p]) for p in range(0, 90)) and highest("two", 30) == (40, 700), "by hand with a gap: each bowl gives a floor of its own, and the lower one counts"
assert all(bowls[p][0] < bowls[p][1] and bowls[p][0] < bowls[p + 1][0] for p in range(0, 40)), "up to 40 W per m/s that is the first, which climbs"
assert all(bowls[p][1] < bowls[p][0] and bowls[p][1] < bowls[p - 1][1] for p in range(41, 90)), "from there on it is the second, which falls"
assert [priced("two", 25, 60, x) for x in (24, 25, 26, 45)] == [552, 550, 552, 150] and speeds("two", 60) == [45], "level at the pin, and still not the lowest point"
assert answer("two", 25)[1] == 550 and floor("two", 25, 60) == 150
assert all(priced("one", 30, p, x) - priced("one", 30, p, 10 + Q(p, 2)) == power("one", x - Q(p, 2)) - 500 for p in (0, 7, 20, 40) for x in grid()), "a tilted parabola is the same parabola, moved"
assert all(min((5 * x + p * (30 - x), x) for x in grid()) == (30 * p, 0) for p in range(0, 6)), "a straight power of 5 W per m/s: up to that price nothing beats standing still, and the floor is 30 times the price"
assert all((5 * (x + 1) + p * (29 - x)) - (5 * x + p * (30 - x)) == 5 - p < 0 for p in (6, 7, 70) for x in grid()), "above it every further m/s earns more than it takes, without end"
assert all(floor("one", 30, p) == 500 + 20 * p - Q(p * p, 4) and speeds("one", p) == [10 + Q(p, 2)] for p in range(0, 90)), "the calculation by hand on the page"
assert all((ways == "one" or 2 * v == int(2 * v)) and 2 * floor(ways, 7, p) == int(2 * floor(ways, 7, p))
           for ways in ("one", "two") for p in range(0, 71, 2) for v in speeds(ways, p)), "for even prices every number is a multiple of 0.5"

# ---- the check cases
cases = []


def plain(v):
    if isinstance(v, dict):
        return {k: plain(w) for k, w in v.items()}
    if isinstance(v, (list, tuple)):
        return [plain(w) for w in v]
    return (int(v) if v.denominator == 1 else float(v)) if isinstance(v, Q) else v


def case(fn, args, value, units, tag, note):
    cases.append({"fn": fn, "args": args, "expect": plain(value), "tol": 1e-9, "units": units, "tag": tag, "note": note})


def named(keys, values):
    return dict(zip(keys, values))


V, W, L = "m/s", "W", "W per m/s"
case("power", ["one", 30], power("one", 30), W, "typical", "one way to fly, 30 m/s")
case("power", ["one", 0], power("one", 0), W, "other", "one way to fly, hovering on the spot")
case("power", ["two", 20], power("two", 20), W, "typical", "two ways to fly, 20 m/s: on the rotors")
case("power", ["two", 40], power("two", 40), W, "typical", "two ways to fly, 40 m/s: on the wings")
case("power", ["two", 28], power("two", 28), W, "other", "two ways to fly, 28 m/s: still on the rotors")
case("power", ["two", 30], power("two", 30), W, "other", "two ways to fly, 30 m/s: both ways take the same")
case("priced", ["one", 30, 20, 20], priced("one", 30, 20, 20), W, "typical", "20 m/s where 30 are asked for, at 20 W per m/s: 600 W of power and 200 W for the 10 m/s that are missing")
case("priced", ["one", 30, 20, 30], priced("one", 30, 20, 30), W, "other", "at the wall itself the price changes nothing: 900 W")
case("priced", ["one", 30, 20, 40], priced("one", 30, 20, 40), W, "sign", "10 m/s to spare earn 200 W: 1400 W of power become 1200 W")
case("priced", ["two", 30, 40, 40], priced("two", 30, 40, 40), W, "other", "two ways, 10 m/s to spare at 40 W per m/s: 1100 W of power become 700 W")
case("short", [30, 20], 30 - 20, V, "typical", "10 m/s too slow")
case("short", [30, 35], 30 - 35, V, "sign", "5 m/s to spare come out below zero")
case("speeds", ["one", 20], speeds("one", 20), V, "typical", "one way, 20 W per m/s: the drone picks 20 m/s")
case("speeds", ["one", 0], speeds("one", 0), V, "limit-zero", "no price: the cheapest speed of all, 10 m/s")
case("speeds", ["two", 39], speeds("two", 39), V, "other", "two ways, just below the price of the jump: on the rotors")
case("speeds", ["two", 40], speeds("two", 40), V, "typical", "two ways, 40 W per m/s: 20 m/s and 40 m/s are equally cheap")
case("speeds", ["two", 41], speeds("two", 41), V, "other", "two ways, just above the price of the jump: on the wings")
case("floor", ["one", 30, 20], floor("one", 30, 20), W, "typical", "the lowest priced power at 20 W per m/s, 100 W below the answer")
case("floor", ["one", 30, 40], floor("one", 30, 40), W, "typical", "at 40 W per m/s the floor meets the answer")
case("floor", ["one", 30, 0], floor("one", 30, 0), W, "limit-zero", "no price: the floor is the least power of all, 500 W")
case("floor", ["one", 30, 1000], floor("one", 30, 1000), W, "limit-infinity", "a far too high price: a floor far below zero, true and useless")
case("floor", ["two", 30, 40], floor("two", 30, 40), W, "typical", "two ways, at the price of the jump")
case("floor", ["two", 2, 58], floor("two", 2, 58), W, "other", "two ways, at least 2 m/s, 58 W per m/s: the drone picks 44.5 m/s, on the wings")
case("floor", ["one", 2, -10], floor("one", 2, -10), W, "sign", "a price below zero: 555 W lies above the answer of 500 W, so it is no floor")
case("answer", ["one", 30], named(("speed", "power"), answer("one", 30)), "m/s and W", "typical", "at least 30 m/s: the slowest speed allowed is the cheapest")
case("answer", ["one", 5], named(("speed", "power"), answer("one", 5)), "m/s and W", "other", "at least 5 m/s: the wall is not touched")
case("answer", ["two", 30], named(("speed", "power"), answer("two", 30)), "m/s and W", "other", "two ways, at least 30 m/s: the same 900 W")
case("answer", ["two", 5], named(("speed", "power"), answer("two", 5)), "m/s and W", "other", "two ways, at least 5 m/s: the wall is not touched")
case("answer", ["two", 25], named(("speed", "power"), answer("two", 25)), "m/s and W", "other", "two ways, at least 25 m/s: the slowest speed allowed is the cheapest")
case("answer", ["two", 35], named(("speed", "power"), answer("two", 35)), "m/s and W", "other", "two ways, at least 35 m/s: on the wings")
case("tie", ["one"], None, "", "other", "one way: every price picks one speed")
case("tie", ["two"], {"price": Q(40), "speeds": speeds("two", 40)}, "W per m/s and m/s", "typical", "two ways: the price at which the drone jumps, and the speeds on both sides")
case("highest", ["one", 30], named(("price", "floor"), highest("one", 30)), "W per m/s and W", "typical", "one way: the highest floor is the answer, 900 W")
case("highest", ["one", 5], named(("price", "floor"), highest("one", 5)), "W per m/s and W", "limit-zero", "a wall that is not touched has the best price 0")
case("highest", ["two", 30], named(("price", "floor"), highest("two", 30)), "W per m/s and W", "breaks", "two ways: the highest floor is 700 W and the answer is 900 W. No price does the work of the wall")
case("highest", ["two", 15], named(("price", "floor"), highest("two", 15)), "W per m/s and W", "other", "two ways, a wall below 20 m/s: no gap")
case("highest", ["two", 40], named(("price", "floor"), highest("two", 40)), "W per m/s and W", "other", "two ways, a wall at 40 m/s: the gap has just closed")
case("highest", ["two", 5], named(("price", "floor"), highest("two", 5)), "W per m/s and W", "other", "two ways, a wall that is not touched: the best price is 0")
case("highest", ["two", 25], named(("price", "floor"), highest("two", 25)), "W per m/s and W", "other", "two ways, a wall at 25 m/s: the highest floor is 500 W and the answer is 550 W")
case("highest", ["two", 35], named(("price", "floor"), highest("two", 35)), "W per m/s and W", "other", "two ways, a wall at 35 m/s: the highest floor is 900 W and the answer is 950 W")
for b in (30, 25):
    least, (u, v) = mixed("two", b)
    case("mix", ["two", b], {"slow": u, "fast": v, "share": Q(b - u, v - u), "power": least}, "m/s, share of the time, W", "typical" if b == 30 else "other",
         "half of the time at each speed: 30 m/s and 700 W on average" if b == 30 else "a quarter of the time at 40 m/s: 25 m/s and 500 W on average")
case("mix", ["one", 30], None, "", "other", "one way: no mix beats one steady speed")
case("mix", ["two", 20], None, "", "other", "two ways, a wall at 20 m/s: the drone flies there steadily")
case("under", ["one", 30, 20, 20], under("one", 30, 20, 20), W, "typical", "the line of slope 20 touches the power curve at 20 m/s, 600 W")
case("under", ["one", 30, 20, 30], under("one", 30, 20, 30), W, "typical", "its height at the wall is the floor, 800 W")
case("under", ["two", 30, 40, 20], under("two", 30, 40, 20), W, "other", "two ways, the line of slope 40 touches the power curve at 20 m/s, 300 W")

if __name__ == "__main__":
    print(json.dumps(cases, ensure_ascii=False))

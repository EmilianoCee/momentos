"""Drills on convexity and optimization. The format, and the rules a drill must keep, are in docs/drills.md."""

import math
from fractions import Fraction
from itertools import product as every

from drill import Question, drill, lowest, mat, num, root, terms, vec

TRIPLES = [((1, 2, 2), 3), ((2, 3, 6), 7), ((1, 4, 8), 9), ((4, 4, 7), 9), ((2, 6, 9), 11)]
PLANES = [((3, 4), 5), ((4, 3), 5), ((5, 12), 13), ((12, 5), 13), ((6, 8), 10)]
X = ("x₁", "x₂", "x₃")


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def direction(r, choices):
    a, size = r.choice(choices)
    return tuple(x * r.choice((1, -1)) for x in r.sample(a, len(a))), size


# ------------------------------------------------------------------------------------- level sets

@drill("level-sets")
def contour_crossing(r):
    a, b = r.sample([1, 2, 3, 4, 5, 8, 9], 2)
    c = r.choice([12, 18, 20, 24, 30, 36, 45, 50])
    return Question(
        f"f(x₁, x₂) = {terms((a, b), ('x₁²', 'x₂²'))}. How far from the origin does the contour f = {c} cross the x₁ axis?",
        math.sqrt(c / a), root(lambda x: a * x * x - c, 0, 50),
        f"On the x₁ axis x₂ = 0, so {terms((a,), ('x₁²',))} = {c} and x₁ = √({c}/{a}). The contour is an ellipse, short along the axis where f climbs fast.", "",
        [(math.sqrt(c / b), "That is where it crosses the x₂ axis."),
         (c / a, "Did not take the root: f grows with the square of the distance."),
         (math.sqrt(a * c), "Multiplied by the coefficient. A steeper climb brings the contour closer."),
         (math.sqrt(c / (a + b)), "Used both coefficients. On the x₁ axis x₂ is zero.")])


@drill("level-sets")
def slope_from_spacing(r):
    step, gap = r.choice([2, 5, 10, 20]), r.choice([0.2, 0.25, 0.4, 0.8, 1.6, 2.5])
    return Question(
        f"A temperature map has a contour every {step} °C. Near your town neighbouring contours are {num(gap)} km apart. How large is the gradient of the temperature there, in °C per km?",
        step / gap, root(lambda g: g * gap - step, 0, 1000),
        f"Going straight across the contours, the temperature changes by {step} °C in {num(gap)} km. The gradient has that size and points across the contours. Close contours mean steep.", "°C/km",
        [(gap / step, "Turned the ratio over: that is kilometres per degree."),
         (1 / gap, f"Counted contours. Each contour is worth {step} °C."),
         (step * gap, "Multiplied. The change in temperature has to be divided by the distance.")])


# --------------------------------------------------------------------------- optimization problems

@drill("optimization-problem")
def lowest_in_range(r):
    a, p, q = r.choice([1, 2, 3]), r.randint(-6, 6), r.randint(-9, 9)
    inside = r.random() < 0.25
    lo = p - r.randint(1, 5) if inside else p + r.randint(1, 4)
    hi = p + r.randint(1, 5) if inside else lo + r.randint(2, 5)
    if not inside and r.random() < 0.5:
        lo, hi = 2 * p - hi, 2 * p - lo
    f = lambda x: a * (x - p) ** 2 + q  # noqa: E731
    best = p if inside else min((lo, hi), key=f)
    far = max((lo, hi), key=f)
    grid = min(f(lo + (hi - lo) * i / 2000) for i in range(2001))
    shift = "x²" if p == 0 else f"(x {'−' if p > 0 else '+'} {abs(p)})²"
    tail = "" if q == 0 else f" {'−' if q < 0 else '+'} {abs(q)}"
    return Question(
        f"Minimize f(x) = {'' if a == 1 else a}{shift}{tail} over {num(lo)} ≤ x ≤ {num(hi)}. What is the lowest value?", f(best), min(grid, f(lo), f(hi)),
        (f"The bottom of the bowl, x = {num(p)}, is allowed, so the lowest value is the one there: {num(q)}." if inside else
         f"The bottom of the bowl, x = {num(p)}, is not allowed. f climbs away from it, so the best allowed point is the nearer end, x = {num(best)}, where f = {num(f(best))}."), "",
        [(q, "That is the bottom of the whole bowl, and that point is not in the allowed range."),
         (best, "That is where the lowest value is reached. The question asks for the value."),
         (f(far), "That is the value at the far end of the range, the highest one.")])


@drill("optimization-problem")
def lowest_on_box(r):
    while True:
        c = [nonzero(r, -6, 6) for _ in range(3)]
        lo = [r.randint(-4, 2) for _ in range(3)]
        hi = [x + r.randint(1, 5) for x in lo]
        if min(c) < 0 < max(c):
            break
    pick = [l if k > 0 else h for k, l, h in zip(c, lo, hi)]
    box = ", ".join(f"{num(l)} ≤ {x} ≤ {num(h)}" for l, h, x in zip(lo, hi, X))
    return Question(
        f"What is the lowest value of {terms(c, X)} when {box}?", dot(c, pick), min(dot(c, p) for p in every(*zip(lo, hi))),
        f"Each variable can be chosen alone. A positive coefficient wants its variable low and a negative one wants it high: x = {vec(pick)}.", "",
        [(dot(c, [l + h - p for l, h, p in zip(lo, hi, pick)]), "That is the highest value: every variable went to the wrong end."),
         (dot(c, lo), "Put every variable at its lower end. With a negative coefficient a larger variable makes the sum smaller."),
         (dot(c, [min((l, h), key=abs) for l, h in zip(lo, hi)]), "Took the values closest to zero. The lowest value can be far below zero.")])


def nonzero(r, lo, hi):
    return r.choice([x for x in range(lo, hi + 1) if x])


# ------------------------------------------------------------------------------- min max and max min

def table(r):
    while True:
        T = [[r.randint(-9, 9) for _ in range(3)] for _ in range(3)]
        first = min(max(row) for row in T)
        second = max(min(col) for col in zip(*T))
        if first > second and len({x for row in T for x in row}) == 9:
            return T, first, second


@drill("minimax-inequality")
def commit_first(r):
    T, minmax, maxmin = table(r)
    by_hand = min(x for i, row in enumerate(T) for x in row if all(x >= y for y in row))
    return Question(
        f"You pick a row and want the number to be small. Then an opponent, who sees your row, picks a column and wants it large. The table is {mat(T)}. What number do you end with if both play well?",
        minmax, by_hand,
        f"For each row the opponent takes its largest entry: {', '.join(num(max(row)) for row in T)}. You pick the row where that is smallest: min max = {num(minmax)}.", "",
        [(maxmin, "That is max min, where the opponent commits first. Moving second would be worth it to you."),
         (min(x for row in T for x in row), "Took the smallest entry of the table. The opponent chooses the column, and will not choose that one."),
         (max(min(row) for row in T), "Mixed up who wants what: that is the best row for someone who wants a large number."),
         (min(max(col) for col in zip(*T)), "Went by columns. You choose the row.")])


@drill("minimax-inequality")
def price_of_moving_first(r):
    T, minmax, maxmin = table(r)
    # the second route: the lowest level that some row stays under, and the highest that some column stays over
    levels = range(-9, 10)
    under = next(v for v in levels if any(all(x <= v for x in row) for row in T))
    over = next(v for v in reversed(levels) if any(all(x >= v for x in col) for col in zip(*T)))
    return Question(
        f"The row player wants a small number and the column player a large one, in the table {mat(T)}. How much larger is min max (row commits first) than max min (column commits first)?",
        minmax - maxmin, under - over,
        f"min max: the largest entry of each row is {', '.join(num(max(row)) for row in T)}, and the smallest of these is {num(minmax)}. "
        f"max min: the smallest entry of each column is {', '.join(num(min(c)) for c in zip(*T))}, and the largest of these is {num(maxmin)}. The gap is never negative.", "",
        [(minmax, "That is min max. Subtract max min from it."),
         (maxmin, "That is max min. Subtract it from min max."),
         (0, "The two are equal only when some entry is both the largest in its row and the smallest in its column. Here there is none.")])


# --------------------------------------------------------------------------------- walls and planes

@drill("hyperplane-halfspace")
def distance_to_wall(r):
    a, size = direction(r, TRIPLES)
    while True:
        p, b = tuple(r.randint(-5, 5) for _ in range(3)), r.randint(-12, 12)
        if dot(a, p) != b and b:
            break
    over = dot(a, p) - b
    # the second route: walk from p at right angles to the wall until it is reached
    t = root(lambda s: dot(a, [x - s * k / size for x, k in zip(p, a)]) - b, -200, 200)
    return Question(
        f"How far is the point p = {vec(p)} from the plane {terms(a, X)} = {num(b)}?", abs(over) / size, abs(t),
        f"aᵀp − b = {num(over)}, with a = {vec(a)}. Its sign says which side p is on. Dividing its size by |a| = {size} turns it into a distance.", "",
        [(abs(over), "Did not divide by |a|. aᵀp − b doubles when the equation is doubled, and the plane does not move."),
         (abs(over) / size ** 2, "Divided by |a|² instead of |a|."),
         (abs(dot(a, p)) / size, "Left b out: that is the distance to the parallel plane through the origin."),
         (abs(b) / size, "That is the distance from the origin to the plane.")])


@drill("hyperplane-halfspace")
def gap_between_walls(r):
    a, size = direction(r, PLANES)
    k = r.choice([2, 3, -1, -2])
    while True:
        b1, b2 = r.randint(-15, 15), r.randint(-20, 20) * abs(k)
        if b2 != k * b1 and b1 and b2:
            break
    start = [b1 * x / size ** 2 for x in a]
    t = root(lambda s: (dot([k * x for x in a], [p + s * x / size for p, x in zip(start, a)]) - b2) * (1 if k > 0 else -1), -200, 200)
    return Question(
        f"How far apart are the parallel lines {terms(a, X)} = {num(b1)} and {terms([k * x for x in a], X)} = {num(b2)}?",
        abs(b1 - b2 / k) / size, abs(t),
        f"Divide the second equation by {num(k)} so that both have a = {vec(a)}: the right sides are {num(b1)} and {num(b2 / k)}. Their difference over |a| = {size} is the distance.", "",
        [(abs(b1 - b2) / size, "Compared the right sides before giving both lines the same a."),
         (abs(b1 - b2 / k), "Did not divide by |a|."),
         (abs(b1 + b2 / k) / size, f"Lost the sign when the second equation was divided by {num(k)}." if k < 0
          else "Added the two right sides. The distance comes from their difference.")])


# ------------------------------------------------------------------------------------------ convexity

@drill("convex-function")
def last_convex(r):
    p, q = r.randint(1, 6), r.randint(1, 6)
    s = r.choice([1, 2, 3])
    a, b = s * p * p, s * q * q
    bottom = lambda k: (a + b) - math.hypot(a - b, k)  # noqa: E731  the smaller eigenvalue of the Hessian
    return Question(
        f"What is the largest k for which f(x₁, x₂) = {terms((a,), ('x₁²',))} + k·x₁x₂ + {terms((b,), ('x₂²',))} is convex?", 2 * math.sqrt(a * b), root(bottom, 0, 1000),
        f"The Hessian is [{2 * a} k; k {2 * b}]. It has no negative eigenvalue as long as its determinant, {4 * a * b} − k², is not negative, so k ≤ √{4 * a * b}.", "",
        [(math.sqrt(a * b), "Wrote k and not k/2 in both places off the diagonal of the matrix of f. The term k·x₁x₂ is shared between them."),
         (4 * a * b, "Did not take the root: the condition is k² ≤ 4ab."),
         (a * b, "Compared k with the product of the coefficients: the condition is k² ≤ 4ab.")])


@drill("convex-function")
def chord_above(r):
    a, b, c = r.choice([1, 2, 3, 4]), r.randint(-6, 6), r.randint(-9, 9)
    p = r.randint(-6, 4)
    q = p + r.choice([2, 3, 4, 5, 6])
    t = r.choice([Fraction(1, 2), Fraction(1, 4), Fraction(3, 4), Fraction(1, 3)])
    f = lambda x: a * x * x + b * x + c  # noqa: E731
    x = t * p + (1 - t) * q
    chord = t * f(p) + (1 - t) * f(q)
    return Question(
        f"f(x) = {terms((a, b, c), ('x²', 'x', ''))}. Draw the straight line between its points at x = {num(p)} and x = {num(q)}. How far above the graph is the line at x = {num(x) if x.denominator == 1 else num(x.numerator) + '/' + str(x.denominator)}?",
        a * t * (1 - t) * (q - p) ** 2, chord - f(x),
        f"The line is at {num(chord)} and the graph at {num(f(x))}. The gap is never negative for a convex function. The straight part of f, {terms((b, c), ('x', ''))}, adds nothing to it.", "",
        [(chord, "That is the height of the line. Subtract the graph's height."),
         (f(x), "That is the height of the graph. Subtract it from the line's."),
         ((f(p) + f(q)) / 2 - f(x), "Averaged the two ends equally, but the point is not in the middle.")])


# ---------------------------------------------------------------------------- linear and quadratic programs

def corner_problem(r):
    """Two sloping walls that cross at a whole-number corner, which is the best point for the objective c."""
    while True:
        x, y = r.randint(1, 8), r.randint(1, 8)
        a, b = (r.randint(1, 4), r.randint(2, 6)), (r.randint(2, 6), r.randint(1, 4))
        c = (r.randint(1, 9), r.randint(1, 9))
        # wall a is the flatter one, wall b the steeper, and the slope of the objective lies between them
        if a[0] * b[1] < b[0] * a[1] and a[0] * c[1] < c[0] * a[1] and c[0] * b[1] < b[0] * c[1]:
            return a, dot(a, (x, y)), b, dot(b, (x, y)), c, (x, y)


@drill("linear-program")
def best_corner(r):
    a, ra, b, rb, c, at = corner_problem(r)
    # the second route: the dual problem, ra·u + rb·v as small as possible, at its own corners
    det = a[0] * b[1] - b[0] * a[1]
    u, v = Fraction(c[0] * b[1] - b[0] * c[1], det), Fraction(a[0] * c[1] - c[0] * a[1], det)
    floor = [ra * u + rb * v] if u >= 0 and v >= 0 else []
    floor += [ra * w for w in [max(Fraction(c[0], a[0]), Fraction(c[1], a[1]))]] + [rb * w for w in [max(Fraction(c[0], b[0]), Fraction(c[1], b[1]))]]
    left, right = Fraction(ra, a[1]), Fraction(rb, b[0])
    return Question(
        f"Maximize {terms(c, X)} subject to {terms(a, X)} ≤ {ra}, {terms(b, X)} ≤ {rb}, x₁ ≥ 0 and x₂ ≥ 0. What is the largest value?",
        dot(c, at), min(floor),
        f"Slide the line {terms(c, X)} = constant outward. Its slope lies between those of the two walls, so the last point it touches is where they cross, x = {vec(at)}.", "",
        [(c[1] * left, "A corner, but not the best one: that is x₁ = 0. Moving along the wall from there still raises the objective."),
         (c[0] * right, "A corner, but not the best one: that is x₂ = 0. Moving along the wall from there still raises the objective."),
         (c[1] * Fraction(rb, b[1]), "That point is on the x₂ axis but outside the other wall."),
         (c[0] * Fraction(ra, a[0]), "That point is on the x₁ axis but outside the other wall.")])


@drill("linear-program")
def corner_jumps(r):
    a, ra, b, rb, c, at = corner_problem(r)
    end = Fraction(rb, b[0])
    k = Fraction(c[1] * b[0], b[1])
    return Question(
        f"The best point of: maximize k·x₁ + {terms((c[1],), ('x₂',))} subject to {terms(a, X)} ≤ {ra}, {terms(b, X)} ≤ {rb}, x ≥ 0 is the corner {vec(at)} when k = {c[0]}. As k grows, at which k does the best point jump to the x₁ axis?",
        k, Fraction(c[1] * at[1]) / (end - at[0]),
        f"It jumps when the objective's level line is parallel to the wall between the two corners, {terms(b, X)} = {rb}: k/{c[1]} = {b[0]}/{b[1]}. At that k the whole edge is best.", "",
        [(Fraction(c[1] * a[0], a[1]), "Used the other wall. That is where the best point jumps to the x₂ axis, as k falls."),
         (Fraction(c[1] * b[1], b[0]), "Turned the ratio over: the coefficients of the objective must be in the same ratio as those of the wall."),
         (Fraction(b[0], b[1]), "That is the ratio k over the coefficient of x₂, not k.")])


@drill("quadratic-program")
def touch_the_wall(r):
    a, size = direction(r, PLANES)
    while True:
        p, b = (r.randint(-6, 6), r.randint(-6, 6)), r.randint(-20, 20)
        over = dot(a, p) - b
        if over > 0 and over != size and all(p):
            break
    along, foot = (-a[1] / size, a[0] / size), [b * x / size ** 2 for x in a]
    f = lambda s: sum((q + s * d - c) ** 2 for q, d, c in zip(foot, along, p))  # noqa: E731
    square = " + ".join(f"({x} {'−' if c > 0 else '+'} {abs(c)})²" for x, c in zip(X, p))
    return Question(
        f"Minimize {square} subject to {terms(a, X)} ≤ {num(b)}. What is the smallest value?", over ** 2 / size ** 2, f(lowest(f, -60, 60)),
        f"The bottom of the bowl, {vec(p)}, breaks the limit by {num(over)}. The level circles grow until one touches the wall, at distance {num(over)}/{size}. The objective is the square of that distance.", "",
        [(over / size, "That is the distance to the wall. The objective is its square."),
         (0, "That is the bottom of the bowl, and the limit does not allow it."),
         (over ** 2, "Did not divide by |a|² when turning the broken limit into a distance."),
         (over ** 2 / size, "Divided by |a| once. The distance is divided by |a|, and then all of it is squared.")])


@drill("quadratic-program")
def split_the_load(r):
    a, b = r.sample([1, 2, 3, 4, 5, 6], 2)
    s = r.choice([6, 9, 10, 12, 15, 20])
    return Question(
        f"Two resistors of {a} Ω and {b} Ω share a total current of {s} A. The heat is {terms((a, b), ('x₁²', 'x₂²'))}, in watts, with x₁ + x₂ = {s}. Which x₁ makes it smallest, in amperes?",
        s * b / (a + b), lowest(lambda x: a * x * x + b * (s - x) ** 2, -50, 50),
        f"At the best split, moving a little current across changes nothing, so the slopes match: 2·{a}·x₁ = 2·{b}·x₂. With x₁ + x₂ = {s} that gives x₁ = {s}·{b}/{a + b}. The smaller resistor takes more.", "A",
        [(s * a / (a + b), "That is x₂. The larger resistor takes the smaller current."),
         (s / 2, "Split it equally. That is best only when both resistors are the same."),
         (a * b * s * s / (a + b), "That is the smallest heat. The question asks for the current x₁.")])


# ------------------------------------------------------------------------------------------- duality

@drill("dual-problem")
def height_of_floor(r):
    a, c = r.choice([1, 2, 3, 4]), r.randint(2, 6)
    lam = r.choice([v for v in range(1, 4 * a * c) if v != 2 * a * c])
    g = lam * c - lam * lam / (4 * a)
    priced = lambda x: a * x * x + lam * (c - x)  # noqa: E731
    return Question(
        f"Minimize {terms((a,), ('x²',))} subject to x ≥ {c}. With the price λ = {lam} the Lagrangian is {terms((a,), ('x²',))} + {lam}({c} − x). How high is the floor g({lam}) that it gives?",
        g, priced(lowest(priced, -100, 100)),
        f"Minimize over every x, allowed or not: the slope is zero at x = λ/{2 * a} = {num(lam / (2 * a))}, and the Lagrangian there is {num(g)}. It is below the true answer, {a * c * c}.", "",
        [(a * c * c, "That is the answer of the problem itself. This price gives a floor below it."),
         (lam * c - lam * lam / (2 * a), "Lost a factor: at x = λ/(2a), ax² − λx = −λ²/(4a)."),
         (lam * c + lam * lam / (4 * a), "Lost a sign: at x = λ/(2a), ax² − λx is negative."),
         (lam / (2 * a), "That is the x where the Lagrangian is lowest. The floor is its value there.")])


@drill("dual-problem")
def best_price(r):
    a, c, d = r.choice([1, 2, 3, 4, 5]), r.randint(2, 7), r.randint(-9, 9)
    value = lambda limit: a * limit * limit + d  # noqa: E731  the best cost when the limit is x ≥ limit
    return Question(
        f"Minimize {terms((a, d), ('x²', ''))} subject to x ≥ {c}. The Lagrangian adds λ({c} − x). Which price λ gives the highest floor?",
        2 * a * c, (value(c + 0.001) - value(c - 0.001)) / 0.002,
        f"The floor is g(λ) = λ·{c} − λ²/{4 * a}{'' if d == 0 else f' {chr(8722) if d < 0 else chr(43)} {abs(d)}'}, highest at λ = 2·{a}·{c} = {2 * a * c}. That price is also how fast the best cost rises, per unit, when the limit is moved up a little.", "",
        [(value(c), "That is the height of the highest floor. The question asks for the price that gives it."),
         (a * c, "Lost a factor of 2: the slope of ax² is 2ax."),
         (c, "That is the best x, not the price."),
         (4 * a * c, "Lost a factor of 2: the slope of λ²/(4a) is λ/(2a).")])

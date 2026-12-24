"""Drills on vectors and matrices. The format, and the rules a drill must keep, are in docs/drills.md."""

import math
from fractions import Fraction

from drill import Question, around, drill, mat, num, root, terms, vec

PAIRS = [(3, 4), (4, 3), (5, 12), (12, 5), (8, 15), (15, 8), (6, 8)]


def nonzero(r, lo, hi):
    return r.choice([x for x in range(lo, hi + 1) if x])


def signed(r, pair):
    return tuple(x * r.choice((1, -1)) for x in pair)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def times(A, x):
    return [dot(row, x) for row in A]


def product(A, B):
    return [[dot(row, col) for col in zip(*B)] for row in A]


def shoelace(points):
    """Signed area of a polygon from its corners."""
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1])) / 2


def image_area(A):
    """Signed area of the image of the unit square."""
    return shoelace([tuple(times(A, p)) for p in ((0, 0), (1, 0), (1, 1), (0, 1))])


def stretch(A):
    """How much A stretches the unit vector at angle θ."""
    return lambda t: math.hypot(*times(A, (math.cos(t), math.sin(t))))


def eigen2(a, b, d):
    """(smaller, larger) eigenvalue of [a b; b d]."""
    middle, half = (a + d) / 2, math.hypot((a - d) / 2, b)
    return middle - half, middle + half


def turn(n, i, j, t):
    """A rotation by t in the plane of axes i and j."""
    R = [[float(p == q) for q in range(n)] for p in range(n)]
    R[i][i] = R[j][j] = math.cos(t)
    R[i][j], R[j][i] = -math.sin(t), math.sin(t)
    return R


def with_singular_values(r, s):
    """A 3 by 3 matrix with the given singular values, turned at random on both sides."""
    D = [[s[i] if i == j else 0.0 for j in range(3)] for i in range(3)]
    U = product(turn(3, 0, 1, r.uniform(0.2, 1.3)), turn(3, 1, 2, r.uniform(0.2, 1.3)))
    V = product(turn(3, 0, 2, r.uniform(0.2, 1.3)), turn(3, 0, 1, r.uniform(0.2, 1.3)))
    return product(product(U, D), V)


def tidy_matrix(r):
    """A 2 by 2 matrix that is not symmetric, whose squared singular values are whole numbers and differ."""
    while True:
        A = [[r.randint(-6, 6) for _ in range(2)] for _ in range(2)]
        t, d = sum(x * x for row in A for x in row), A[0][0] * A[1][1] - A[0][1] * A[1][0]
        s = math.isqrt(max(0, t * t - 4 * d * d))
        if d and s and s * s == t * t - 4 * d * d and A[0][1] != A[1][0] and all(any(row) for row in A) and (t + s) % 2 == 0:
            return A, (t + s) // 2, (t - s) // 2


# ------------------------------------------------------------------------------------- dot product

@drill("dot-product")
def dot_angle(r):
    while True:
        a, b = (nonzero(r, -5, 5), nonzero(r, -5, 5), r.randint(-4, 4)), (nonzero(r, -5, 5), r.randint(-5, 5), nonzero(r, -4, 4))
        c = dot(a, b) / math.hypot(*a) / math.hypot(*b)
        if 0.05 < abs(c) < 0.95:
            break
    gap = math.dist(a, b)
    law = (math.hypot(*a) ** 2 + math.hypot(*b) ** 2 - gap ** 2) / (2 * math.hypot(*a) * math.hypot(*b))
    return Question(
        f"What is the angle between a = {vec(a)} and b = {vec(b)}, in degrees?",
        math.degrees(math.acos(c)), math.degrees(math.acos(law)),
        f"aᵀb = {num(dot(a, b))}, |a| = {num(math.hypot(*a))} and |b| = {num(math.hypot(*b))}. cos θ = aᵀb/(|a||b|) = {num(c)}. "
        "A negative dot product means more than 90 degrees.", "degrees",
        [(math.acos(c), "That is the angle in radians. The question asks for degrees."),
         (math.degrees(math.acos(-c)), "The dot product has the wrong sign. This is the angle between a and the opposite of b."),
         (math.degrees(math.asin(c)), "Took the inverse sine. aᵀb = |a||b| cos θ, so it is the inverse cosine."),
         (c, "That is cos θ, not θ.")])


@drill("dot-product")
def dot_component(r):
    b = signed(r, r.choice(PAIRS))
    a = (nonzero(r, -9, 9), nonzero(r, -9, 9))
    while dot(a, b) == 0:
        a = (nonzero(r, -9, 9), nonzero(r, -9, 9))
    size = math.hypot(*b)
    along = math.hypot(*a) * math.cos(math.atan2(a[1], a[0]) - math.atan2(b[1], b[0]))
    return Question(
        f"A force F = {vec(a)} N pushes on a cart that can only move along the direction d = {vec(b)}. What is the component of F along d, in newtons, with its sign?",
        dot(a, b) / size, along,
        f"The component is Fᵀd/|d| = {num(dot(a, b))}/{num(size)}. Only the direction of d matters, so its length is divided out.", "N",
        [(dot(a, b), "Did not divide by the length of d. Fᵀd grows when d is made longer, and the component must not."),
         (dot(a, b) / size ** 2, "Divided by |d|² instead of |d|. That is the multiple of d in the projection, not its length."),
         (dot(a, b) / math.hypot(*a), "Divided by the length of F. The direction to measure along is d.")])


# ---------------------------------------------------------------------------------- linear systems

@drill("linear-systems")
def solve_two(r):
    while True:
        A = [[nonzero(r, -6, 6), nonzero(r, -6, 6)], [nonzero(r, -6, 6), nonzero(r, -6, 6)]]
        x = (nonzero(r, -7, 7), nonzero(r, -7, 7))
        if A[0][0] * A[1][1] != A[0][1] * A[1][0] and abs(x[0]) != abs(x[1]):
            break
    b = times(A, x)
    k = r.randrange(2)
    # the second route: eliminate the other variable
    f = Fraction(A[1][1 - k], A[0][1 - k])
    check = (b[1] - f * b[0]) / (A[1][k] - f * A[0][k])
    names = ("x₁", "x₂")
    # the same in whole numbers, for the explanation: q times row 2 less p times row 1, with q > 0
    shared = math.copysign(math.gcd(A[1][1 - k], A[0][1 - k]), A[0][1 - k])
    p, q = round(A[1][1 - k] / shared), round(A[0][1 - k] / shared)
    many = lambda n: "the" if n == 1 else f"{num(n)} times the"  # noqa: E731
    step = f"Take {many(p)} first equation from {many(q)} second" if p > 0 else f"Add {many(-p)} first equation to {many(q)} second"
    return Question(
        f"Solve {terms(A[0], names)} = {num(b[0])} and {terms(A[1], names)} = {num(b[1])}. What is {names[k]}?", x[k], check,
        f"{step}: {names[1 - k]} drops out, which leaves "
        f"{terms((q * A[1][k] - p * A[0][k],), (names[k],))} = {num(q * b[1] - p * b[0])}, so {names[k]} = {num(x[k])}. In the picture, {num(x[0])} of the column "
        f"{vec((A[0][0], A[1][0]))} and {num(x[1])} of the column {vec((A[0][1], A[1][1]))} add up to {vec(b)}.", "",
        [(x[1 - k], f"That is {names[1 - k]}. The question asks for {names[k]}.")])


@drill("linear-systems")
def solvable_when(r):
    a, t = (nonzero(r, -6, 6), nonzero(r, -6, 6)), r.choice([-4, -3, -2, 2, 3, 4, 0.5, -0.5])
    p = nonzero(r, -9, 9)
    A = [list(a), [t * a[0], t * a[1]]]
    # the second route: b must line up with the first column, so their cross product, linear in k, is zero
    cross = lambda k: A[0][0] * k - A[1][0] * p  # noqa: E731
    return Question(
        f"A = {mat(A)} and b = ({num(p)}, k). For which k does Ax = b have a solution?", t * p, -cross(0) / (cross(1) - cross(0)),
        f"Both columns of A lie on one line, the multiples of (1, {num(t)}). So b must lie on it too: k = {num(t)} · {num(p)}.", "",
        [(p / t, "Took the ratio of the rows the wrong way round. Row 2 is the multiple of row 1."),
         (p, "Set the two entries of b equal. The second row is a multiple of the first, so b needs the same multiple."),
         (0, "k = 0 would only work if b were zero in both places.")])


# ------------------------------------------------------------------------------------- determinant

@drill("determinant")
def area_scale(r):
    while True:
        A = [[r.randint(-6, 6), r.randint(-6, 6)], [r.randint(-6, 6), r.randint(-6, 6)]]
        a, b, c, d = A[0] + A[1]
        det = a * d - b * c
        if abs(det) > 1 and b * c and a * d:
            break
    S = r.choice([2, 3, 5, 7, 11])
    return Question(
        f"Every point of a flat shape of area {S} cm² is moved by A = {mat(A)}. What is the area of the new shape, in cm²?",
        abs(det) * S, abs(image_area(A)) * S,
        f"det A = {num(a * d)} − ({num(b * c)}) = {num(det)}. Every area is scaled by its size, {num(abs(det))}. "
        "A negative sign only says that the shape was flipped over.", "cm²",
        [(det * S, "Kept the sign of the determinant. It says that the shape is flipped, and an area is never negative."),
         (abs(a * d + b * c) * S, "Added the two products. The determinant is ad − bc."),
         (det * det * S, "Squared the determinant. It already is the factor for area, not for length."),
         (abs(det), "That is the factor. It still has to be multiplied by the area at the start.")])


@drill("determinant")
def flattens_when(r):
    a, b, c = nonzero(r, -6, 6), nonzero(r, -8, 8), nonzero(r, -8, 8)
    area = lambda k: image_area([[a, b], [c, k]])  # noqa: E731
    return Question(
        f"For which k does the matrix {mat([[a, b], [c, 0]])[:-2]}k] flatten the whole plane onto a line?", b * c / a, -area(0) / (area(1) - area(0)),
        f"Flat means no area: det = {terms((a,), ('k',))} − ({num(b)})({num(c)}) = 0, so k = {num(b * c)}/{num(a)}. Then one column is a multiple of the other.", "",
        [(-b * c / a, "Lost a sign: ak − bc = 0 gives k = bc/a."),
         (a * c / b, f"Paired k with {num(b)}, the entry above it. In the determinant k is multiplied by {num(a)}, the entry across from it."),
         (a * b / c, f"Paired k with {num(c)}, the entry beside it. In the determinant k is multiplied by {num(a)}, the entry across from it.")])


# ----------------------------------------------------------------------------- range and null space

def rank_of(A):
    """Rank by elimination in exact fractions."""
    rows, rank = [[Fraction(x) for x in row] for row in A], 0
    for col in range(len(A[0])):
        hit = next((i for i in range(rank, len(rows)) if rows[i][col]), None)
        if hit is None:
            continue
        rows[rank], rows[hit] = rows[hit], rows[rank]
        for i in range(rank + 1, len(rows)):
            f = rows[i][col] / rows[rank][col]
            rows[i] = [x - f * y for x, y in zip(rows[i], rows[rank])]
        rank += 1
    return rank


@drill("range-nullspace")
def nullity(r):
    m, n = r.choice([(3, 4), (3, 5), (4, 5), (2, 5), (4, 4)])
    k = r.randint(1, min(m, n) - 1)
    while True:
        base = [[r.randint(-3, 3) for _ in range(n)] for _ in range(k)]
        mix = [[r.randint(-2, 2) for _ in range(k)] for _ in range(m)]
        A = product(mix, base)
        if rank_of(A) == k and all(any(row) for row in A) and max(abs(x) for row in A for x in row) <= 9:
            break
    # the second route: the rank of AᵀA is the rank of A
    gram = product([list(c) for c in zip(*A)], A)
    return Question(
        f"What is the dimension of the null space of A = {mat(A)}?", n - k, n - rank_of(gram),
        f"Elimination leaves {k} row{'s' if k > 1 else ''} that {'are' if k > 1 else 'is'} not zero, so the rank is {k}. A takes in {n} numbers, "
        f"and {n} − {k} = {n - k} direction{'s are' if n - k > 1 else ' is'} sent to zero.", "",
        [(k, "That is the rank, the dimension of the range. The null space takes what is left of the inputs."),
         (m - k, "Subtracted the rank from the number of rows. The null space is made of inputs, so start from the number of columns."),
         (0, "There is a null space here: some columns are combinations of the others.")])


@drill("range-nullspace")
def null_vector(r):
    while True:
        p, a, b, c = nonzero(r, -5, 5), r.randint(-6, 6), nonzero(r, -5, 5), nonzero(r, -3, 3)
        x2 = -b * c
        x1 = -p * x2 - a * c
        if x1 and x1 != x2:
            break
    # the second route: the cross product of the rows is at right angles to both
    u, v = (1, p, a), (0, 1, b)
    w = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    return Question(
        f"The vector x = (x₁, x₂, {num(c)}) is in the null space of A = {mat([u, v])}. What is x₁?", x1, w[0] * c / w[2],
        f"Row 2 gives x₂ = {num(x2)}. Then row 1 gives x₁ = −({num(p)})({num(x2)}) − ({num(a)})({num(c)}) = {num(x1)}. The null space is at right angles to every row.", "",
        [(x2, "That is x₂. Put it into row 1 to get x₁."),
         (-a * c, "Left x₂ out of row 1."),
         (-p * b * c - a * c, "Used x₂ with the wrong sign: row 2 says x₂ + " + f"({num(b)})({num(c)}) = 0.")])


# ------------------------------------------------------------------------------------------- norms

NORMS = {"1-norm": lambda v: sum(abs(x) for x in v), "2-norm": lambda v: math.sqrt(sum(x * x for x in v)), "∞-norm": lambda v: max(abs(x) for x in v)}
SAYS = {"1-norm": "adds the sizes of the entries", "2-norm": "is the root of the sum of the squares", "∞-norm": "is the size of the largest entry"}


def norm_by_duality(name, v):
    """The norm as the largest dot product with a vector of length 1 in the partner norm."""
    n = len(v)
    if name == "2-norm":
        return dot(v, [x / math.hypot(*v) for x in v])
    if name == "1-norm":
        return max(dot(v, [1 if k >> i & 1 else -1 for i in range(n)]) for k in range(2 ** n))
    return max(dot(v, [s if i == j else 0 for j in range(n)]) for i in range(n) for s in (1, -1))


@drill("norm")
def norm_of(r):
    while True:
        v = [r.randint(-9, 9) for _ in range(4)]
        if sum(1 for x in v if x) >= 3 and min(v) < 0:
            break
    name = r.choice(list(NORMS))
    this = f"The {name} {SAYS[name]}."
    return Question(
        f"What is the {name} of x = {vec(v)}?", NORMS[name](v), norm_by_duality(name, v),
        f"The {name} {SAYS[name]}: {num(NORMS[name](v))}.", "",
        [(NORMS[o](v), f"That is the {o}, which {SAYS[o]}. {this}") for o in NORMS if o != name]
        + [(sum(x * x for x in v), "Did not take the root of the sum of the squares." if name == "2-norm" else f"That is the sum of the squares. {this}"),
           (abs(sum(v)), f"Added the entries with their signs. {this}"),
           (sum(v), f"Added the entries with their signs. {this}"),
           (max(v), "Took the largest entry. It is the largest size that counts, and a negative entry can have it." if name == "∞-norm"
            else f"That is the largest entry. {this}")])


@drill("norm")
def reach_the_ball(r):
    while True:
        d = (nonzero(r, -5, 5), nonzero(r, -5, 5), r.randint(-5, 5))
        if abs(d[0]) != abs(d[1]):
            break
    name, c = r.choice(list(NORMS)), r.choice([1, 2, 3, 6, 10])
    f = NORMS[name]
    return Question(
        f"Start at the origin and move to t·d, with d = {vec(d)} and t growing from 0. At which t do you leave the set of points whose {name} is at most {c}?",
        c / f(d), root(lambda t: f([t * x for x in d]) - c, 0, 20),
        f"Lengths scale: the {name} of t·d is t times that of d, which is {num(f(d))}. So t = {c}/{num(f(d))}.", "",
        [(c / NORMS[o](d), f"Used the {o}. The {name} {SAYS[name]}.") for o in NORMS if o != name]
        + [(c * f(d), "Multiplied by the length of d. A longer d leaves the set at a smaller t."), (f(d) / c, "Turned the ratio over: t times the length of d has to reach " + f"{c}.")])


# ------------------------------------------------------------------- matrix norms and singular values

@drill("matrix-norm")
def frobenius(r):
    rows, cols = r.choice([(2, 2), (2, 3), (3, 2)])
    while True:
        A = [[r.randint(-6, 6) for _ in range(cols)] for _ in range(rows)]
        if sum(1 for row in A for x in row if x) >= rows * cols - 1:
            break
    total = sum(x * x for row in A for x in row)
    gram = product([list(c) for c in zip(*A)], A)
    return Question(
        f"What is the Frobenius norm of A = {mat(A)}?", math.sqrt(total), math.sqrt(sum(gram[i][i] for i in range(cols))),
        f"Treat the entries as one long vector: the squares add to {total}, and the norm is √{total}. It is also the root of the sum of the squared singular values.", "",
        [(total, "Did not take the root of the sum of the squares."),
         (sum(abs(x) for row in A for x in row), "Added the sizes of the entries. The Frobenius norm adds their squares and takes the root."),
         (max(abs(x) for row in A for x in row), "Took the largest entry. The Frobenius norm uses all of them.")])


@drill("matrix-norm")
def spectral(r):
    A, big, small = tidy_matrix(r)
    a, b, c, d = A[0] + A[1]
    spread = (a + d) ** 2 - 4 * (a * d - b * c)
    top = max(abs(a + d + math.sqrt(spread)), abs(a + d - math.sqrt(spread))) / 2 if spread >= 0 else None
    return Question(
        f"What is the spectral norm of A = {mat(A)}, the most it can stretch a vector of length 1?", math.sqrt(big), around(stretch(A))[1],
        f"AᵀA has eigenvalues {big} and {small}. The largest stretch is the root of the larger: √{big}.", "",
        [(big, "Forgot the square root. The eigenvalues of AᵀA are the squares of the stretches."),
         (math.sqrt(big + small), "That is the Frobenius norm, which counts both stretches. The spectral norm is only the largest."),
         (math.sqrt(small), "That is the smallest stretch."),
         (top, "Took the largest eigenvalue of A, by size. For a symmetric matrix that would do. In general use AᵀA."),
         (max(abs(x) for x in (a, b, c, d)), "Took the largest entry. Some direction between the axes is stretched more.")])


@drill("svd")
def smallest_singular_value(r):
    A, big, small = tidy_matrix(r)
    a, b, c, d = A[0] + A[1]
    spread = (a + d) ** 2 - 4 * (a * d - b * c)
    low = min(abs(a + d + math.sqrt(spread)), abs(a + d - math.sqrt(spread))) / 2 if spread >= 0 else None
    return Question(
        f"A = {mat(A)} turns the unit circle into an ellipse. How long is its shorter half-axis?", math.sqrt(small), around(stretch(A))[0],
        f"The half-axes are the singular values, the roots of the eigenvalues of AᵀA, which are {big} and {small}. The shorter is √{small}. "
        f"Check: √{big} · √{small} = |det A| = {num(abs(a * d - b * c))}.", "",
        [(small, "Forgot the square root. The eigenvalues of AᵀA are the squares of the singular values."),
         (math.sqrt(big), "That is the longer half-axis."),
         (low, "Took an eigenvalue of A. The half-axes are the singular values, from AᵀA.")])


@drill("svd")
def inverse_stretch(r):
    s = sorted(r.sample([1.5, 2, 2.5, 3, 4, 5, 6, 8, 9, 12, 0.5, 0.8], 3), reverse=True)
    A = with_singular_values(r, s)
    # the second route: build the inverse from cofactors and find its largest stretch by power iteration
    cof = [[A[(i + 1) % 3][(j + 1) % 3] * A[(i + 2) % 3][(j + 2) % 3] - A[(i + 1) % 3][(j + 2) % 3] * A[(i + 2) % 3][(j + 1) % 3]
            for j in range(3)] for i in range(3)]
    det = dot(A[0], cof[0])
    inv = [[cof[j][i] / det for j in range(3)] for i in range(3)]
    gram, x = product([list(c) for c in zip(*inv)], inv), [1.0, 0.7, 0.4]
    for _ in range(3000):
        x = times(gram, x)
        size = math.hypot(*x)
        x = [v / size for v in x]
    return Question(
        f"A 3 × 3 matrix A has singular values {', '.join(num(v) for v in s)}. What is the largest singular value of A⁻¹?",
        1 / s[2], math.hypot(*times(inv, x)),
        f"A⁻¹ undoes each stretch, so its singular values are 1/{num(s[0])}, 1/{num(s[1])} and 1/{num(s[2])}. The direction that A shrinks most, or stretches least, is stretched most on the way back.", "",
        [(1 / s[0], "Took one over the largest. That is the smallest singular value of A⁻¹."),
         (s[0], "That is the largest singular value of A itself."),
         (s[2], "That is the smallest singular value of A. The inverse stretches by one over it.")])


# --------------------------------------------------------------------- positive semidefinite, and PCA

@drill("positive-semidefinite")
def just_psd(r):
    a, b = r.randint(1, 8), nonzero(r, -8, 8)
    while abs(b) == a:
        b = nonzero(r, -8, 8)
    return Question(
        f"What is the smallest k for which the matrix {mat([[a, b], [b, 0]])[:-2]}k] is positive semidefinite?",
        b * b / a, root(lambda k: eigen2(a, b, k)[0], 0, 200),
        f"The surface xᵀAx must not dip below zero. That needs {a} > 0 and det = {terms((a,), ('k',))} − {b * b} ≥ 0, so k ≥ {b * b}/{a}. At that k one eigenvalue is zero: the bowl becomes a trough.", "",
        [(0, "A diagonal that is not negative is needed, but it is not enough: the determinant must not be negative either."),
         (abs(b), "Compared k with the entry beside it. The condition is on products: ak ≥ b²."),
         (a * b * b, "Multiplied by the first entry instead of dividing: ak ≥ b²."),
         (abs(b) / a, "Forgot to square the entry off the diagonal: ak ≥ b².")])


@drill("positive-semidefinite")
def lowest_on_circle(r):
    p, q, _ = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 6, 10), (6, 8, 10)])
    # a − d = p and 2b = q give eigenvalues (a + d ± hypotenuse)/2
    d = r.randint(-3, 6)
    a, b = d + p, q / 2 * r.choice((1, -1))
    lo, hi = eigen2(a, b, d)
    value = lambda t: a * math.cos(t) ** 2 + 2 * b * math.cos(t) * math.sin(t) + d * math.sin(t) ** 2  # noqa: E731
    return Question(
        f"A = {mat([[a, b], [b, d]])}. What is the smallest value of xᵀAx over all x of length 1?", lo, around(value)[0],
        f"It is the smaller eigenvalue: {terms((1, -(a + d), a * d - b * b), ('λ²', 'λ', ''))} = 0 gives {num(lo)} and {num(hi)}. "
        + ("It is negative, so A is not positive semidefinite." if lo < -1e-9 else "It is not negative, so A is positive semidefinite."), "",
        [(hi, "That is the larger eigenvalue, the highest value on the circle."),
         (min(a, d), "Took the smallest diagonal entry. That is the value along an axis, and a direction between the axes goes lower."),
         (a * d - b * b, "That is the determinant, the product of the two eigenvalues.")])


@drill("pca")
def variance_share(r):
    p, q, h = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 6, 10), (6, 8, 10)])
    d = r.randint(math.ceil((h - p) / 2) + 1, math.ceil((h - p) / 2) + 8)
    a, b = d + p, q / 2 * r.choice((1, -1))
    lo, hi = eigen2(a, b, d)
    value = lambda t: a * math.cos(t) ** 2 + 2 * b * math.cos(t) * math.sin(t) + d * math.sin(t) ** 2  # noqa: E731
    low, high = around(value)
    return Question(
        f"Centered data has the covariance matrix C = {mat([[a, b], [b, d]])}. What percentage of the total variance lies along the first principal direction?",
        100 * hi / (a + d), 100 * high / (low + high),
        f"The variance along the principal directions is the eigenvalues of C, {num(hi)} and {num(lo)}. The total is the trace, {num(a + d)}. The share is {num(hi)}/{num(a + d)}.", "%",
        [(100 * a / (a + d), "Used the largest diagonal entry. That is the variance along an axis, and the first principal direction is tilted to catch more."),
         (100 * lo / (a + d), "That is the share of the second direction."),
         (hi / (a + d), "That is the share as a fraction. The question asks for a percentage."),
         (hi, "That is the variance along the direction. Divide it by the total.")])


@drill("pca")
def variance_along(r):
    p, q = signed(r, r.choice([(3, 4), (4, 3)]))
    while True:
        pts = [(r.randint(-4, 9), r.randint(-4, 9)) for _ in range(4)]
        along = [(p * x + q * y) / 5 for x, y in pts]
        mean = sum(along) / 4
        spread = sum((v - mean) ** 2 for v in along) / 4
        if abs(mean) > 0.5 and spread > 0.5:
            break
    pairs = sum((u - v) ** 2 for u in along for v in along) / (2 * 16)        # the variance from differences alone, with no mean
    return Question(
        f"Four data points: {', '.join(vec(x) for x in pts)}. What is their variance along the direction ({num(p / 5)}, {num(q / 5)})? Center them first, and divide by 4.",
        spread, pairs,
        f"Along the direction the points sit at {', '.join(num(v) for v in along)}, with mean {num(mean)}. The mean squared distance from it is {num(spread)}.", "",
        [(sum(v * v for v in along) / 4, "Did not center the data: the distances have to be measured from the mean, not from the origin."),
         (spread * 4 / 3, "Divided by 3. The question says to divide by 4."),
         (spread * 4, "Did not divide by the number of points."),
         (math.sqrt(spread), "That is the standard deviation. The variance is its square."),
         (spread * 25, "Used a direction that does not have length 1.")])

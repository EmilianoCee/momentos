"""Drills on signals and transforms. The format, and the rules a drill must keep, are in docs/drills.md."""

import math

from drill import Question, area_under, drill, num, root


def exp_text(a, var="t"):
    """e^(−3t), the way the page draws it."""
    return f"e^({num(-a) if a != 1 else '−'}{var})" if a > 0 else f"e^({num(-a) if a != -1 else ''}{var})"


# ------------------------------------------------------------------------------------------- aliasing

@drill("aliasing")
def heard_as(r):
    fs = r.choice([8, 10, 12, 20, 24, 30, 48])
    while True:
        f = r.randint(fs // 2 + 1, 3 * fs)
        low = abs(f - round(f / fs) * fs)
        if 0 < low < fs / 2:
            break
    same = lambda g: all(abs(math.cos(2 * math.pi * f * n / fs) - math.cos(2 * math.pi * g * n / fs)) < 1e-9 for n in range(4 * fs))  # noqa: E731
    return Question(
        f"cos(2π·{f}·t), with t in milliseconds, is a tone of {f} kHz. It is sampled at {fs} kHz. Which frequency between 0 and {num(fs / 2)} kHz has exactly the same samples?",
        low, next(g for g in range(0, fs // 2 + 1) if same(g)),
        f"Sampling makes copies at every multiple of {fs} kHz, of both {f} and −{f}. The nearest multiple is {round(f / fs) * fs}, and the distance to it is {low} kHz.", "kHz",
        [(f % fs, f"Took off whole multiples of {fs}, but the result is still above half the sampling rate. Fold it back: the copy of −{f} lands lower."),
         (f - fs / 2, "Measured from half the sampling rate. The copies sit at multiples of the full rate."),
         (f, "That is the tone itself. It is above half the sampling rate, so it cannot be told from a lower one."),
         (fs - low, "That has the same samples, but it is above half the sampling rate.")])


@drill("aliasing")
def first_impostor(r):
    fs = r.choice([10, 16, 20, 24, 40, 44, 50])
    f = r.randint(1, (fs - 1) // 2)
    same = lambda g: all(abs(math.cos(2 * math.pi * f * n / fs) - math.cos(2 * math.pi * g * n / fs)) < 1e-9 for n in range(4 * fs))  # noqa: E731
    return Question(
        f"A signal is sampled at {fs} kHz, and the samples look like a cosine of {f} kHz. What is the lowest frequency above {num(fs / 2)} kHz that would give the same samples?",
        fs - f, next(g for g in range(fs // 2 + 1, 3 * fs) if same(g)),
        f"The impostors are k·{fs} ± {f} kHz. The lowest is {fs} − {f} = {fs - f} kHz, the copy of −{f}.", "kHz",
        [(fs + f, f"That one gives the same samples too, but it is not the lowest. A cosine also has the frequency −{f}, and its copy lands lower."),
         (fs / 2 + f, "Measured from half the sampling rate. The copies sit at multiples of the full rate."),
         (2 * f, "Doubled the frequency. That is the rate the cosine needs, not a frequency that looks like it.")])


# --------------------------------------------------------------------------------- Fourier transform

@drill("fourier-transform")
def pulse_first_zero(r):
    half = r.choice([0.5, 1, 1.5, 2, 2.5, 3, 4, 5])
    height = r.choice([1, 2, 3, 5])
    X = lambda w: area_under(lambda t: height * math.cos(w * t), -half, half, 400)  # noqa: E731
    return Question(
        f"x(t) = {height} for −{num(half)} s < t < {num(half)} s, and 0 outside. At which ω > 0 does X(jω) reach zero for the first time, in rad/s?",
        math.pi / half, root(X, 0.2 / half, 1.8 * math.pi / half),
        f"X(jω) adds up the pulse against a turning phasor. It cancels first when the phasor makes one full turn across the width of {num(2 * half)} s: ω·{num(2 * half)} = 2π.", "rad/s",
        [(math.pi / (2 * half), f"Used {num(2 * half)} s as half the width, or half a turn as a full one. Half a turn does not cancel."),
         (2 * math.pi / half, "That is the second zero. The width of the pulse is twice " + f"{num(half)} s."),
         (1 / (2 * half), "That is the frequency in hertz. Multiply by 2π for rad/s."),
         (2 * half * height, "That is X(j0), the area under the pulse.")])


@drill("fourier-transform")
def decay_magnitude(r):
    a, w, h = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (6, 8, 10), (8, 6, 10)])
    A = r.choice([1, 2, 3, 4, 6, 10])
    end = 30 / a
    re = area_under(lambda t: A * math.exp(-a * t) * math.cos(w * t), 0, end, 2000)
    im = area_under(lambda t: -A * math.exp(-a * t) * math.sin(w * t), 0, end, 2000)
    return Question(
        f"x(t) = {'' if A == 1 else num(A)}{exp_text(a)}u(t), with t in seconds. What is |X(jω)| at ω = {w} rad/s?", A / h, math.hypot(re, im),
        f"X(jω) = {A}/({a} + jω). At ω = {w} the bottom is {a} + j{w}, an arrow of length √({a}² + {w}²) = {h}. So the magnitude is {A}/{h}.", "",
        [(A / (a + w), "Added the real and the imaginary part. They are at right angles, so the length is the root of the sum of the squares."),
         (A / h ** 2, "Did not take the root of a² + ω²."),
         (A / a, "That is X(j0). At this ω the phasor turns while the signal decays, and part of it cancels."),
         (A / w, "Left the decay rate out of the bottom.")])


# --------------------------------------------------------------------------------- Laplace transform

def two_decays(r):
    a, b = r.sample([1, 2, 3, 4, 5, 6], 2)
    return r.choice([1, 2, 3, 4, 5]), a, r.choice([1, 2, 3, 4, 5]), b


@drill("laplace-transform")
def value_at_s(r):
    A, a, B, b = two_decays(r)
    s = r.choice([1, 2, 3, 4])
    x = lambda t: (A * math.exp(-a * t) + B * math.exp(-b * t)) * math.exp(-s * t)  # noqa: E731
    wrong = lambda p, q: None if p == 0 or q == 0 else A / p + B / q  # noqa: E731
    return Question(
        f"x(t) = {'' if A == 1 else A}{exp_text(a)}u(t) + {'' if B == 1 else B}{exp_text(b)}u(t). What is X(s) at s = {s}?", A / (s + a) + B / (s + b), area_under(x, 0, 20, 4000),
        f"Each decay {exp_text(1).replace('−', '−a')}u(t) gives 1/(s + a), with its pole at −a. So X({s}) = {A}/{s + a} + {B}/{s + b}.", "",
        [(wrong(s - a, s - b), "Used 1/(s − a). A decay has its pole in the left half: e^(−at)u(t) gives 1/(s + a)."),
         ((A + B) / ((s + a) * (s + b)), "Put both terms over one bottom without multiplying the tops across."),
         (A / a + B / b, "Set s to zero.")])


@drill("laplace-transform")
def where_the_zero_is(r):
    A, a, B, b = two_decays(r)
    top = lambda s: A * (s + b) + B * (s + a)  # noqa: E731
    return Question(
        f"x(t) = {'' if A == 1 else A}{exp_text(a)}u(t) + {'' if B == 1 else B}{exp_text(b)}u(t). X(s) has one zero. At which s?",
        -(A * b + B * a) / (A + B), root(lambda s: A / (s + a) + B / (s + b), -max(a, b) + 1e-9, -min(a, b) - 1e-9),
        f"Over one bottom the top is {A}(s + {b}) + {B}(s + {a}) = {A + B}s + {A * b + B * a}. It is zero at s = −{A * b + B * a}/{A + B}, between the two poles.", "",
        [(-(A * a + B * b) / (A + B), "Multiplied each top by its own bottom. When the fractions are joined, each top gets the other one's."),
         (-top(0), "Did not divide by the coefficient of s."),
         (-(a + b) / 2, "Took the middle of the two poles. The zero sits there only when both terms have the same size.")])


# ------------------------------------------------------------------------------ region of convergence

@drill("region-of-convergence")
def stable_backward_term(r):
    A, a, B, b = r.randint(1, 6), r.randint(1, 5), r.randint(1, 6), r.randint(1, 3)
    t = r.choice([0.2, 0.25, 0.4, 0.5, 1])
    # the second route: at s = 0, inside the strip, the area under K·e^(bt) for t < 0 has to be the term's value B/(0 − b)
    K = (B / (0 - b)) / area_under(lambda v: math.exp(b * v), -30 / b, 0, 1200)
    return Question(
        f"H(s) = {A}/(s + {a}) + {B}/(s − {b}) belongs to a stable system. What is h(t) at t = −{num(t)} s?", -B * math.exp(-b * t), K * math.exp(-b * t),
        f"Stable means that the region holds the jω axis: −{a} < Re(s) < {b}. The pole at {b} is to its right, so that term runs backward: −{B}{exp_text(-b)}u(−t). The other term is zero before t = 0.", "",
        [(B * math.exp(-b * t), "Dropped the minus sign of the backward term. A pole to the right of the region gives −e^(pt)u(−t)."),
         (0, "That is the causal system, with the region to the right of both poles. It is not stable, because of the pole at " + f"{b}."),
         (-B * math.exp(b * t), "The backward term must die out as t goes to −∞. Put the negative t into e^(pt)."),
         (A * math.exp(a * t) - B * math.exp(-b * t), "Kept the forward term. Its pole is to the left of the region, so it is zero before t = 0."),
         (-A * math.exp(a * t), "Turned the wrong term backward. The pole to the right of the region is the one that runs backward.")])


@drill("region-of-convergence")
def stable_ring(r):
    inside = r.sample([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9], 2)
    outside = r.sample([1.2, 1.25, 1.5, 1.6, 2, 2.5, 3, 4], r.choice([1, 2]))
    big, small = max(inside), min(inside)
    poles = [-big, small] + [p * r.choice((1, -1)) for p in outside]
    r.shuffle(poles)
    width = min(outside) - big
    # the second route: walk out and in from the unit circle until a pole is met
    out = next(k for k in range(1, 40000) if any(abs(abs(p) - 1 - k / 1e4) < 1e-9 for p in poles)) / 1e4
    back = next(k for k in range(1, 10000) if any(abs(abs(p) - 1 + k / 1e4) < 1e-9 for p in poles)) / 1e4
    return Question(
        f"H(z) has poles at {', '.join(num(p) for p in poles)}, and the system is stable. Its region of convergence is a ring. How wide is the ring, from inner to outer radius?",
        width, out + back,
        f"The ring holds the unit circle and stops at the nearest pole on each side. Only the distance from the origin matters: {num(big)} < |z| < {num(min(outside))}.", "",
        [(min(outside) - small, "Used the poles' signed values. The pole at " + f"{num(-big)} is {num(big)} from the origin, and the ring stops there."),
         (min(outside), "That is the outer radius. Subtract the inner one."),
         (big, "That is the inner radius. Subtract it from the outer one."),
         (big - small, "That is the ring between the two inner poles. It does not hold the unit circle, so it is not the stable one."),
         (max(outside) - big, "Went past the nearest pole outside the unit circle. No pole can lie in the region.")])


# ------------------------------------------------------------------------------------------ causality

@drill("causality")
def delay_to_causal(r):
    while True:
        a, b = r.randint(12, 60) / 10, r.randint(2, 40) / 10
        if a - b >= 0.5:
            break
    # the second route: convolve two boxes with these starts on a fine grid, and find where the result begins
    step, n, m = 0.1, 14, 9
    h1 = {round(-a / step) + i: 1.0 for i in range(n)}
    h2 = {round(b / step) + i: 1.0 for i in range(m)}
    out = {}
    for i, x in h1.items():
        for k, y in h2.items():
            out[i + k] = out.get(i + k, 0) + x * y
    return Question(
        f"Two LTI systems are in cascade. h₁(t) is zero before t = −{num(a)} ms, and h₂(t) is zero before t = {num(b)} ms. What is the smallest delay, in ms, that must be added to make the whole causal?",
        a - b, -min(out) * step,
        f"Convolution adds the starting times: h₁ * h₂ starts at −{num(a)} + {num(b)} = {num(b - a)} ms. It has to be moved to start at 0.", "ms",
        [(a, "Fixed the first system alone. The second one already delays by " + f"{num(b)} ms."),
         (a + b, "Added the two times. One system looks ahead and the other waits, so they work against each other."),
         (b, "That is the delay the second system already gives.")])


@drill("causality")
def first_look_ahead(r):
    a = r.choice([2, 3, 4])
    b = r.randint(4, 30)
    d = r.randint(1, 4)
    first = b // (a - 1) + 1
    return Question(
        f"y[n] = x[{a}n − {b}] + x[n − {d}]. What is the first n ≥ 0 at which the output needs an input from the future?",
        first, next(n for n in range(0, 200) if any(k > n for k in (a * n - b, n - d))),
        f"The second term always looks back. The first needs x at {a}n − {b}, which is later than n when {a - 1}n > {b}. The first such n is {first}.", "",
        [(first - 1, "At that n the first term uses the input now, or an earlier one, and a causal system may do that."),
         (b // a + 1, f"That is where {a}n − {b} becomes positive. Compare it with n and not with 0."),
         (math.ceil(b / a), f"That is where {a}n − {b} reaches 0. Compare it with n and not with 0.")])

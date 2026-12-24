"""Reference script for plans/complex-envelope.md. Standard library only.

A carrier of 10 kHz carries a message of 1 kHz for 2 ms, in one of five ways. Times are in ms, frequencies in kHz, voltages in V,
the offset of the receiver in Hz.

The tool writes down I and Q for each way of sending and builds the signal from them. This script goes the other way round. It
starts from the real signal alone, as it stands in a textbook, and gets I and Q as a receiver does: it multiplies the signal by
the receiver's own cosine and sine and filters away everything fast. The frequency comes from the slope of the filtered result,
not from a formula. Prints the plan's check cases as one JSON list.
"""
import cmath
import functools
import json
import math
import random

PI = math.pi
CARRIER = 10                            # kHz
KINDS = ("am", "dsb", "pm", "iq", "four")
PHASES = (45, 135, -45, -135)           # degrees, each for 0.5 ms
SAMPLES = 800                           # over 2 ms


def symbol(t):
    return min(3, max(0, math.floor(t / 0.5 + 1e-9)))


def passband(kind, t, depth):
    """The real signal, written down without any I or Q."""
    slow, fast = math.cos(2 * PI * t), 2 * PI * CARRIER * t
    if kind == "am":
        return (1 + depth * slow) * math.cos(fast)
    if kind == "dsb":
        return depth * slow * math.cos(fast)
    if kind == "pm":
        return math.cos(fast + depth * slow)
    if kind == "iq":
        return depth * slow * math.cos(fast) - depth * math.sin(3 * PI * t) * math.sin(fast)
    return math.cos(fast + math.radians(PHASES[symbol(t)]))


@functools.lru_cache(maxsize=None)
def filtered(kind, depth, offset=0):
    """Multiply by 2 cos and by -2 sin at the receiver's frequency, and keep only the tones below 10 kHz. The signal repeats every
    2 ms, so it has only tones at whole multiples of 0.5 kHz, and the filter can be a perfect one."""
    mixed = []
    for n in range(SAMPLES):
        t = 2 * n / SAMPLES
        turn = 2 * PI * (CARRIER + offset / 1000) * t
        x = passband(kind, t, depth)
        mixed.append(complex(2 * x * math.cos(turn), -2 * x * math.sin(turn)))
    root = [cmath.exp(-2j * PI * n / SAMPLES) for n in range(SAMPLES)]
    return {k: sum(v * root[k * n % SAMPLES] for n, v in enumerate(mixed)) / SAMPLES for k in range(-19, 20)}


def slow_part(kind, t, depth):
    """The complex envelope and its slope, from the signal alone."""
    if kind == "four":
        # constant within a symbol, so the mean over one period of the carrier inside it is exact
        start, n = symbol(t) * 0.5 + 0.2, 40
        mean = sum(2 * passband(kind, start + 0.1 * i / n, depth) * cmath.exp(-2j * PI * CARRIER * (start + 0.1 * i / n)) for i in range(n)) / n
        return mean, 0
    parts = filtered(kind, depth)
    z = sum(c * cmath.exp(2j * PI * 0.5 * k * t) for k, c in parts.items())
    slope = sum(2j * PI * 0.5 * k * c * cmath.exp(2j * PI * 0.5 * k * t) for k, c in parts.items())
    return z, slope


def pair(z):
    return [z.real, z.imag]


def sent(kind, t, depth):
    return pair(slow_part(kind, t, depth)[0])


def received(kind, t, depth, offset):
    """A receiver that runs `offset` Hz too fast turns ahead of the carrier, so it sees everything fall behind."""
    return pair(slow_part(kind, t, depth)[0] * cmath.exp(-2j * PI * offset / 1000 * t))


def spinning(kind, t, depth):
    return pair(slow_part(kind, t, depth)[0] * cmath.exp(2j * PI * CARRIER * t))


def length(z):
    return abs(complex(*z))


def angle(z):
    z = complex(*z)
    if abs(z) < 1e-6:
        return None
    a = math.degrees(cmath.phase(z))
    return a + 360 if a < -180 + 1e-6 else a


def frequency(kind, t, depth):
    """How fast the angle of the whole signal turns right now: the carrier plus the slope of the angle of the slow part."""
    z, slope = slow_part(kind, t, depth)
    return None if abs(z) < 1e-6 else CARRIER + (slope / z).imag / (2 * PI)


def turned(offset, t):
    """The angle in degrees by which the picture has turned."""
    return math.degrees(-2 * PI * offset / 1000 * t)


def left(offset, t):
    """The share of a message on I that is still in I: the real part of a unit arrow that has turned."""
    return cmath.exp(-2j * PI * offset / 1000 * t).real


def leak(offset, t):
    """The share of what was sent on Q that comes over to I: the real part of a unit arrow on Q that has turned."""
    return (1j * cmath.exp(-2j * PI * offset / 1000 * t)).real


# ---- checks of the script itself
def verify():
    rng = random.Random(3)
    for _ in range(300):
        kind, t, depth = rng.choice(KINDS), rng.uniform(0, 2), rng.randint(0, 30) / 20
        # the shadow of the spinning arrow on the flat axis is the signal itself
        assert abs(spinning(kind, t, depth)[0] - passband(kind, t, depth)) < 1e-7, (kind, t, depth)
        # the signal never leaves its envelope
        assert abs(passband(kind, t, depth)) <= length(sent(kind, t, depth)) + 1e-7
        # phase modulation and the four phases never change the length, and AM never leaves its line
        if kind in ("pm", "four"):
            assert abs(length(sent(kind, t, depth)) - 1) < 1e-7
        if kind in ("am", "dsb"):
            assert abs(sent(kind, t, depth)[1]) < 1e-12
        # what the receiver reads on I is made of both messages
        offset = rng.randint(-500, 500)
        z = sent(kind, t, depth)
        assert abs(received(kind, t, depth, offset)[0] - left(offset, t) * z[0] - leak(offset, t) * z[1]) < 1e-7
    # a receiver whose own cosine and sine run at the wrong frequency gets the turned picture. 500 Hz is one turn in 2 ms, so
    # everything still repeats and the filter stays exact
    for kind in ("am", "dsb", "iq"):
        for offset in (500, -500):
            parts = filtered(kind, 0.8, offset)
            for t in (0.1, 0.77, 1.9):
                z = sum(c * cmath.exp(2j * PI * 0.5 * k * t) for k, c in parts.items())
                assert abs(z - complex(*received(kind, t, 0.8, offset))) < 1e-9, (kind, offset, t)
    # the frequency against the time between two rising zeros of the signal itself, for phase modulation
    def zero(t):
        a, b = t, t + 0.004
        while passband("pm", a, 1) * passband("pm", b, 1) > 0 or passband("pm", b, 1) < 0:
            a, b = b, b + 0.004
        for _ in range(60):
            c = (a + b) / 2
            a, b = (c, b) if passband("pm", c, 1) < 0 else (a, c)
        return a
    first = zero(0.72)
    second = zero(first + 0.02)
    mean = sum(frequency("pm", first + (second - first) * (i + 0.5) / 50, 1) for i in range(50)) / 50
    assert abs(mean * (second - first) - 1) < 1e-4
    # two messages on I and Q come back unmixed when the receiver is tuned right
    for t in (0.05, 0.4, 1.3):
        assert abs(sent("iq", t, 0.8)[0] - 0.8 * math.cos(2 * PI * t)) < 1e-9 and abs(sent("iq", t, 0.8)[1] - 0.8 * math.sin(3 * PI * t)) < 1e-9


# ---- the plan's check cases
def cases():
    out = []

    def tidy(v):        # without the last digits, which are only round-off
        return [tidy(x) for x in v] if isinstance(v, list) else round(v, 11) + 0.0 if isinstance(v, float) else v

    def add(fn, args, tag, note, units="V", tol=1e-7):
        out.append({"fn": fn, "args": args, "expect": tidy(globals()[fn](*args)), "tol": tol, "units": units, "tag": tag, "note": note})

    add("sent", ["am", 0, 0.7], "typical", "AM with a carrier at a peak of the message: 1.7 V, all of it on I")
    add("sent", ["am", 0.5, 0.7], "typical", "at a dip of the message: 0.3 V")
    add("sent", ["am", 0.5, 1.5], "sign", "too deep: the arrow has gone through the center to the other side")
    add("sent", ["am", 0.3, 0], "limit-zero", "depth 0: only the carrier, an arrow that stands still")
    add("sent", ["dsb", 0.5, 1], "sign", "AM without a carrier points the other way at a dip")
    add("sent", ["dsb", 0.4, 0], "limit-zero", "depth 0 without a carrier: nothing is sent")
    add("sent", ["pm", 0, 1], "typical", "phase modulation at a peak: turned by 1 rad, the length still 1 V")
    add("sent", ["pm", 0.5, 1.5], "sign", "at a dip it is turned the other way", tol=1e-6)
    add("sent", ["pm", 0.25, 1], "typical", "at a zero of the message it lies on the I axis")
    add("sent", ["iq", 0.1, 1], "typical", "two messages at once, one on each axis")
    add("sent", ["iq", 1.5, 1], "typical", "at 1.5 ms both are at -1 V and at 1 V")
    add("sent", ["four", 0.2, 1], "typical", "the first of the four phases: 45 degrees")
    add("sent", ["four", 0.5, 1], "typical", "exactly at 0.5 ms the second phase begins")
    add("sent", ["four", 2, 1], "typical", "the last instant still belongs to the last phase")
    add("passband", ["am", 0.05, 0.7], "typical", "half a period of the carrier after a top: the lower edge of the envelope")
    add("passband", ["am", 0.025, 0.7], "typical", "a quarter of a period after a top the signal is zero, whatever the message")
    add("passband", ["am", 0.5, 1.5], "sign", "too deep: at a top of the bare carrier the signal is at a bottom")
    add("passband", ["dsb", 0.3, 1], "typical", "at a top of the carrier it is the message itself")
    add("passband", ["pm", 0.1, 1], "typical", "phase modulation: the top of the wave has moved away from the top of the carrier")
    add("passband", ["iq", 0.325, 1], "typical", "a quarter of a period after a top only Q is left, with its sign turned")
    add("passband", ["four", 0.7, 1], "typical", "the second phase at a top of the bare carrier")
    add("spinning", ["am", 0.1, 0.7], "typical", "after one whole turn of the carrier the spinning arrow is back on the I axis")
    add("spinning", ["am", 0.025, 0.7], "typical", "after a quarter turn it points straight up, and its shadow is zero")
    add("spinning", ["pm", 0.13, 1], "typical", "its shadow on the flat axis is the signal")
    add("spinning", ["iq", 0.4625, 0.8], "typical", "the same for two messages")
    add("received", ["am", 0.7, 0.7, 0], "limit-zero", "no offset: what was sent")
    add("received", ["dsb", 0.5, 1, 500], "typical", "500 Hz too fast: after 0.5 ms the picture has made a quarter turn, and nothing is left on I")
    add("received", ["dsb", 1, 1, 500], "sign", "after 1 ms it has made half a turn: the message is back upside down")
    add("received", ["dsb", 1, 1, -500], "typical", "too slow by as much: after half a turn the other way it is the same")
    add("received", ["dsb", 0.4, 1, -200], "sign", "too slow: the picture turns to the left")
    add("received", ["iq", 0.3, 1, 200], "typical", "the two messages leak into each other")
    add("received", ["four", 1.2, 1, 100], "typical", "the third phase, turned by 43 degrees")
    add("received", ["pm", 1.3, 0.6, -500], "typical", "phase modulation with the largest offset")
    add("length", [[0.3, -0.4]], "typical", "the length of an arrow")
    add("length", [[0, 0]], "limit-zero", "no arrow")
    add("angle", [[1, 1]], "typical", "halfway between the axes", "degrees")
    add("angle", [[0, -0.5]], "sign", "straight down", "degrees")
    add("angle", [[-0.5, 0]], "sign", "to the left: 180 degrees and not -180", "degrees")
    add("angle", [[0, 0]], "breaks", "at the center the arrow has no direction", "degrees")
    add("frequency", ["am", 0.3, 0.7], "typical", "AM never changes the frequency", "kHz")
    add("frequency", ["am", 0.4, 1.5], "typical", "also not when the arrow points the other way", "kHz")
    add("frequency", ["pm", 0.75, 1], "typical", "the message rises fastest here: 1 kHz above the carrier", "kHz")
    add("frequency", ["pm", 0.25, 1], "sign", "it falls fastest here: 1 kHz below", "kHz")
    add("frequency", ["pm", 0.25, 1.5], "sign", "with a larger swing: 1.5 kHz below", "kHz", 1e-6)
    add("frequency", ["pm", 0, 1], "typical", "at a peak of the message the angle stands still for a moment", "kHz")
    add("frequency", ["pm", 0.6, 0], "limit-zero", "depth 0: the bare carrier", "kHz")
    add("frequency", ["iq", 0.25, 1], "typical", "two messages turn the arrow as well: 1.41 kHz above the carrier", "kHz")
    add("frequency", ["iq", 0.9, 0.4], "typical", "smaller messages turn it just as fast", "kHz")
    add("frequency", ["four", 0.8, 1], "typical", "between two jumps the four phases run at the frequency of the carrier", "kHz")
    add("frequency", ["dsb", 0.25, 1], "breaks", "the arrow is at the center, so there is nothing to turn", "kHz")
    add("turned", [50, 1], "typical", "50 Hz too fast: 18 degrees behind after 1 ms", "degrees")
    add("turned", [-500, 2], "typical", "500 Hz too slow: a full turn ahead after 2 ms", "degrees")
    add("turned", [0, 1.3], "limit-zero", "tuned right: the picture stands still", "degrees")
    add("turned", [50, 1e6], "limit-infinity", "however small the offset, it goes on turning: 50,000 turns after 1000 s", "degrees", 1e-3)
    add("left", [0, 1.7], "limit-zero", "tuned right: all of the message stays on I", "")
    add("left", [500, 0.25], "typical", "an eighth of a turn: 0.71 of it is left", "")
    add("left", [500, 0.5], "typical", "a quarter turn: nothing", "")
    add("left", [-500, 1], "sign", "half a turn: all of it, upside down", "")
    add("leak", [0, 1.7], "limit-zero", "tuned right: nothing comes over from Q", "")
    add("leak", [500, 0.5], "typical", "a quarter turn: I reads what was sent on Q", "")
    add("leak", [-200, 0.3], "sign", "too slow: it comes over upside down", "")
    return out


if __name__ == "__main__":
    verify()
    print("[\n" + ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in cases()) + "\n]")

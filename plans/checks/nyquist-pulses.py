"""Reference script for plans/nyquist-pulses.md. Standard library only.

Symbols of +1 V or -1 V go out every T = 1 ms, each on a raised-cosine pulse. Times are in ms and frequencies in kHz.
`beta` is the roll-off, `width` the pulse's own symbol time in units of T, `late` the distance of the reading instant from the
middle of the symbol.

The tool uses the textbook formulas: a cosine edge between two corners for the spectrum, and sinc times cos over 1 - x^2 for the
pulse. It makes the endless wave of the eye from its tones. This script uses none of these. Its spectrum is a brick wall blurred
by a small lobe, and its pulse is the product of the two transforms, checked against the numerical transform of that spectrum. It
adds the endless wave up pulse by pulse in time, and for the brick wall, whose pulses die too slowly for that, it uses the closed
sum of a geometric series.
Prints the plan's check cases as one JSON list.
"""
import json
import math
import random

PI = math.pi
START = [1, 1, -1, 1, -1, 1, 1, -1]     # the eight symbols that the page starts with
ROUND = 64                              # the message of the eye, sent again and again


def nodes(n):
    """Points and weights of Gauss-Legendre quadrature on -1 to 1, from Newton steps on the Legendre polynomial."""
    out = []
    for i in range(n):
        x = math.cos(PI * (i + 0.75) / (n + 0.5))
        for _ in range(100):
            a, b = 1.0, x
            for k in range(2, n + 1):
                a, b = b, ((2 * k - 1) * x * b - (k - 1) * a) / k
            slope = n * (x * b - a) / (x * x - 1)
            x, before = x - b / slope, x
            if abs(x - before) < 1e-16:
                break
        out.append((x, 2 / ((1 - x * x) * slope * slope)))
    return out


GAUSS = nodes(24)


def integral(fn, lo, hi, panels=1):
    if hi <= lo:
        return 0.0
    h = (hi - lo) / panels / 2
    return sum(w * h * fn(lo + (2 * p + 1 + x) * h) for p in range(panels) for x, w in GAUSS)


def sinc(x):
    return 1.0 if abs(x) < 1e-9 else math.sin(PI * x) / (PI * x)


# ---- one pulse
def band(beta, width):
    """The end of the spectrum in Hz: the brick wall ends at 1/(2 width) kHz, and the lobe that blurs it reaches beta times
    that much farther."""
    wall = 1000 / (2 * width)
    return wall + beta * wall


def spectrum(f, beta, width):
    """A brick wall of height `width`, blurred by a lobe with the shape of half a cosine wave and the area 1. What is left at f
    is the share of the lobe that lies inside the wall when its middle is at f."""
    wall, half = 1 / (2 * width), beta / (2 * width)
    f = abs(f)
    if half == 0:
        return width * (1.0 if f < wall - 1e-12 else 0.5 if f < wall + 1e-12 else 0.0)
    lo, hi = max(f - half, -wall), min(f + half, wall)
    return width * integral(lambda x: PI / (4 * half) * math.cos(PI * (x - f) / (2 * half)), lo, hi)


def pulse(t, beta, width):
    """Blurring in frequency is multiplying in time: the sinc of the brick wall times the transform of the lobe, which is the
    mean of two sincs."""
    x = beta * t / width
    return sinc(t / width) * PI / 4 * (sinc(x - 0.5) + sinc(x + 0.5))


def copies(f, beta, width):
    return sum(spectrum(f - k, beta, width) for k in range(-5, 6))


def edges(beta, width):
    """The lowest and the highest value of the sum of copies, searched over half a period and at every corner."""
    corners = [abs(s * c + k) for c in ((1 - beta) / (2 * width), (1 + beta) / (2 * width)) for s in (1, -1) for k in range(-2, 3)]
    places = [i / 200 for i in range(101)] + [c + d for c in corners for d in (-1e-7, 1e-7) if 0 <= c + d <= 0.5]
    values = [copies(f, beta, width) for f in places]
    return [min(values), max(values)]


def ripple(beta, width):
    lowest, highest = edges(beta, width)
    return 100 * (highest - lowest)     # the mean is 1 V/kHz, whatever the pulse: it is the pulse at its middle


# ---- a row of symbols
def wave(t, symbols, beta, width):
    return sum(a * pulse(t - k, beta, width) for k, a in enumerate(symbols))


def leftover(n, symbols, late, beta, width):
    """What the other symbols put into the reading of symbol n."""
    return sum(a * pulse(n + late - k, beta, width) for k, a in enumerate(symbols) if k != n)


# ---- the message of the eye: 64 symbols, sent again and again
def message():
    """The Lyndon words whose length divides 6, one after another. As a ring they hold every run of six symbols once."""
    word, out = [0] * 7, []

    def grow(t, period):
        if t > 6:
            if 6 % period == 0:
                out.extend(word[1:period + 1])
            return
        word[t] = word[t - period]
        grow(t + 1, period)
        for v in range(word[t - period] + 1, 2):
            word[t] = v
            grow(t + 1, t)
    grow(1, 1)
    return [1 if v else -1 for v in out]


MESSAGE = message()


def ring(t, beta, width):
    """One pulse and all its repeats, 64 ms apart."""
    if beta == 0:
        # the repeats leave only whole multiples of 1/64 kHz inside the brick wall: a geometric series
        x, last = PI * t / ROUND, 32 / width
        k = math.floor(last + 1e-9)
        if abs(math.sin(x)) < 1e-9:
            count = 2 * k if abs(last - k) < 1e-9 else 2 * k + 1
            return width / ROUND * count
        if abs(last - k) < 1e-9:        # a tone on the very edge counts half
            return width / ROUND * math.sin(2 * k * x) * math.cos(x) / math.sin(x)
        return width / ROUND * math.sin((2 * k + 1) * x) / math.sin(x)
    # the tail falls like 1/t^3, so this many repeats leave less than about 1e-11
    many = max(4, math.ceil(math.sqrt(width ** 3 / (8 * PI * beta ** 2 * ROUND ** 3 * 1e-11))))
    return sum(pulse(t - ROUND * m, beta, width) for m in range(-many, many + 1))


def loop(t, beta, width):
    return sum(a * ring(t - k, beta, width) for k, a in enumerate(MESSAGE))


def readings(late, beta, width):
    at = [ring(d + late, beta, width) for d in range(ROUND)]
    return [sum(a * at[(n - k) % ROUND] for k, a in enumerate(MESSAGE)) for n in range(ROUND)]


def worst(late, beta, width):
    own = pulse(late, beta, width)
    return max(abs(y - a * own) for y, a in zip(readings(late, beta, width), MESSAGE))


def opening(late, beta, width):
    y = readings(late, beta, width)
    return [min(v for v, a in zip(y, MESSAGE) if a > 0), max(v for v, a in zip(y, MESSAGE) if a < 0)]


# ---- checks of the script itself
def verify():
    rng = random.Random(5)
    # the pulse is the transform of the spectrum, taken numerically
    for _ in range(60):
        beta, width, t = rng.randint(0, 20) / 20, rng.randint(14, 30) / 20, rng.uniform(-9, 9)
        lo, hi = (1 - beta) / (2 * width), (1 + beta) / (2 * width)
        both = 2 * (integral(lambda f: width * math.cos(2 * PI * f * t), 0, lo, 8)
                    + integral(lambda f: spectrum(f, beta, width) * math.cos(2 * PI * f * t), lo, hi, 4))
        assert abs(both - pulse(t, beta, width)) < 1e-10, (beta, width, t, both, pulse(t, beta, width))
    # the sum of the copies is the transform of the readings of one pulse: flat exactly when all but one of them are zero
    for beta, width in ((0.25, 1.1), (0.5, 0.9), (1, 1.5), (1, 0.7), (0.5, 1)):
        for f in (0, 0.13, 0.37, 0.5):
            by_time = 1 + 2 * sum(pulse(n, beta, width) * math.cos(2 * PI * n * f) for n in range(1, 1500))
            assert abs(by_time - copies(f, beta, width)) < 1e-5, (beta, width, f, by_time, copies(f, beta, width))
    # at width 1 the sum is flat and the other instants are zeros, for every roll-off, and at no other width
    for i in range(21):
        assert ripple(i / 20, 1) < 1e-9 and all(abs(pulse(n, i / 20, 1)) < 1e-12 for n in range(1, 40))
        assert all(ripple(i / 20, w / 20) > 2 for w in range(14, 31) if w != 20)
        # the extremes lie at 0 and at half the symbol rate, where the page reads them
        for w in range(14, 31):
            ends, found = sorted((copies(0, i / 20, w / 20), copies(0.5, i / 20, w / 20))), edges(i / 20, w / 20)
            assert abs(ends[0] - found[0]) < 1e-9 and abs(ends[1] - found[1]) < 1e-9, (i, w, ends, found)
    # the message holds every run of six symbols once, and as many +1 as -1
    twice = MESSAGE + MESSAGE
    assert len({tuple(twice[i:i + 6]) for i in range(ROUND)}) == ROUND == len(MESSAGE) and sum(MESSAGE) == 0
    # the endless wave of a soft pulse is the same as a long stretch of it, pulse by pulse
    for beta, width in ((0.5, 1.2), (1, 0.8)):
        for t in (3.3, 40.75):
            long = sum(MESSAGE[k % ROUND] * pulse(t - k, beta, width) for k in range(-640, 705))
            assert abs(long - loop(t, beta, width)) < 1e-6
    # the geometric series against the tones one by one
    for width in (0.8, 1, 1.05, 1.5):
        for t in (0, 0.3, 17.4):
            tones = sum((0.5 if abs(k / ROUND - 0.5 / width) < 1e-12 else 1) * math.cos(2 * PI * k * t / ROUND) for k in range(1, 64) if k / ROUND <= 0.5 / width + 1e-12)
            assert abs(width / ROUND * (1 + 2 * tones) - ring(t, 0, width)) < 1e-12


# ---- the plan's check cases
def cases():
    out = []

    def tidy(v):        # without the last digits, which are only round-off
        return [tidy(x) for x in v] if isinstance(v, list) else round(v, 13) + 0.0 if isinstance(v, float) else v

    def add(fn, args, tag, note, units="V", tol=1e-9):
        out.append({"fn": fn, "args": args, "expect": tidy(globals()[fn](*args)), "tol": tol, "units": units, "tag": tag, "note": note})

    add("pulse", [0, 0.25, 1], "limit-zero", "at its own middle every pulse is 1 V")
    add("pulse", [1, 0.25, 1], "typical", "one symbol later it is zero: the next symbol is read there")
    add("pulse", [0.5, 0.25, 1], "typical", "halfway between two symbols it is still large")
    add("pulse", [-2.5, 0.25, 1], "sign", "it is the same before its middle as after it, so it starts before its own symbol")
    add("pulse", [1, 0.25, 1.1], "typical", "a pulse that is 10% too wide is not zero where the next symbol is read")
    add("pulse", [1, 0.25, 0.9], "sign", "one that is 10% too narrow leaves something of the other sign")
    add("pulse", [2, 0.25, 1], "breaks", "the usual formula is 0/0 here, at width/(2 beta). The pulse is not: it is zero, because this is also a reading instant")
    add("pulse", [0.75, 0.5, 0.75], "breaks", "the same 0/0 on a zero of the sinc")
    add("pulse", [0.5, 1, 1], "breaks", "0/0 again, between two zeros: the pulse is exactly one half")
    add("pulse", [2.5, 0, 1], "limit-zero", "roll-off 0: the pulse is a sinc, 2/(5 pi)")
    add("pulse", [100.5, 0, 1], "limit-infinity", "100 symbols away the sinc still has 3 mV")
    add("pulse", [100.5, 0.5, 1], "limit-infinity", "with roll-off 0.5 there is 0.2 microvolt left")
    add("pulse", [1.2, 1, 0.7], "typical", "a narrow and soft pulse has nearly died after one symbol")
    add("spectrum", [0, 0.25, 1], "typical", "the flat part has the height of the width", "V/kHz")
    add("spectrum", [0.5, 0.25, 1], "typical", "at half the symbol rate it has fallen to one half", "V/kHz")
    add("spectrum", [-0.45, 0.25, 1], "sign", "on the soft edge, the same on both sides", "V/kHz")
    add("spectrum", [0.7, 0.25, 1], "typical", "past the end of the band there is nothing", "V/kHz")
    add("spectrum", [0.5, 0, 1], "limit-zero", "roll-off 0, on the very edge of the brick wall: half its height", "V/kHz")
    add("spectrum", [0.4, 1, 1.5], "typical", "roll-off 1 has no flat part at all", "V/kHz")
    add("band", [0.25, 1], "typical", "the start: 625 Hz", "Hz")
    add("band", [0, 1], "limit-zero", "roll-off 0: the least band for 1000 symbols each second", "Hz")
    add("band", [1, 1], "typical", "roll-off 1 takes twice the least", "Hz")
    add("band", [0, 1.05], "typical", "a wider pulse without a soft edge falls below 500 Hz", "Hz")
    add("band", [1, 0.7], "typical", "the widest band on the page", "Hz")
    add("copies", [0.31, 0.25, 1], "typical", "at a match the sum is 1 V/kHz at every frequency", "V/kHz")
    add("copies", [0.5, 1, 1], "typical", "also with the softest edge", "V/kHz")
    add("copies", [0.5, 0, 1], "limit-zero", "two brick walls that just touch: half and half", "V/kHz")
    add("copies", [0.5, 0.25, 1.1], "typical", "a pulse that is too wide: the edges meet too low", "V/kHz")
    add("copies", [0.5, 0.25, 0.9], "typical", "one that is too narrow: they pile up", "V/kHz")
    add("copies", [0.5, 0, 1.05], "breaks", "less than 500 Hz of band: the copies do not meet and nothing is left between them", "V/kHz")
    add("copies", [0.25, 1, 0.7], "typical", "three copies overlap here", "V/kHz")
    add("copies", [-2.5, 0.25, 1.1], "sign", "the sum repeats every 1 kHz, to both sides", "V/kHz")
    add("edges", [0.25, 1], "typical", "flat: lowest and highest are both 1", "V/kHz", 1e-6)
    add("edges", [0.25, 1.1], "typical", "from 0.45 to 1.1", "V/kHz", 1e-6)
    add("edges", [0.25, 0.9], "typical", "from 0.9 to 1.43", "V/kHz", 1e-6)
    add("edges", [0, 1.5], "limit-zero", "the widest brick wall: from nothing to 1.5", "V/kHz", 1e-6)
    add("ripple", [0.5, 1], "typical", "no ripple at a match", "%", 1e-4)
    add("ripple", [0.25, 1.05], "typical", "5% too wide: the sum swings by 32% of its mean", "%", 1e-4)
    add("ripple", [1, 0.7], "typical", "far too narrow but very soft: only 3%", "%", 1e-4)
    add("wave", [3, START, 0.25, 1], "typical", "at the reading of symbol 3 the sum is that symbol")
    add("wave", [5.48, START, 0.25, 1], "typical", "between two readings it swings to 1.77 V")
    add("wave", [5.5, START, 0, 1], "limit-zero", "with roll-off 0 it goes higher still")
    add("wave", [4.5, [1] * 8, 1, 1], "typical", "eight equal symbols on the softest pulse: 1 V halfway between the readings as well")
    add("wave", [1000.5, START, 0, 1], "limit-infinity", "a thousand symbols later the brick-wall pulses still hum along")
    add("leftover", [4, START, 0, 0.25, 1], "typical", "a match read in the middle: nothing from the neighbors")
    add("leftover", [4, START, 0, 0.25, 1.1], "typical", "too wide: the neighbors reach in")
    add("leftover", [0, START, 0.1, 0, 1], "typical", "0.1 ms late with roll-off 0")
    add("leftover", [0, START, 0.1, 1, 1], "typical", "0.1 ms late with roll-off 1")
    add("leftover", [7, START, -0.1, 0.25, 1], "sign", "0.1 ms early")
    add("message", [], "other", "the 64 symbols of the eye: as a ring they hold every run of six once")
    add("loop", [7, 0.25, 1], "typical", "at a reading the endless wave is the symbol itself")
    add("loop", [7.5, 0.25, 1], "typical", "between two readings")
    add("loop", [71.5, 0.25, 1], "typical", "64 ms later it is the same again")
    add("loop", [34.5, 0, 1.35], "typical", "one of the highest places of all settings")
    add("worst", [0, 0.25, 1], "typical", "a match read in the middle: every reading is clean")
    add("worst", [0, 0.25, 1.05], "typical", "5% too wide")
    add("worst", [0, 0.25, 1.1], "typical", "10% too wide: up to 0.45 V from the neighbors")
    add("worst", [0, 0.25, 0.9], "typical", "10% too narrow: up to 0.4 V")
    add("worst", [0.1, 0, 1], "typical", "0.1 ms late with the brick wall: 0.39 V")
    add("worst", [0.1, 1, 1], "typical", "0.1 ms late with the softest edge: 0.08 V")
    add("worst", [-0.1, 0, 1], "sign", "early is as bad as late")
    add("opening", [0, 0.25, 1], "typical", "the eye is 2 V high")
    add("opening", [0.3, 1, 1], "typical", "0.3 ms late with roll-off 1: still 1.06 V open")
    add("opening", [0.3, 0, 1], "breaks", "0.3 ms late with roll-off 0: some +1 V reads lower than some -1 V, so no threshold works")
    add("opening", [0.5, 1, 1], "typical", "halfway to the next symbol the softest eye has just closed")
    add("opening", [0, 0, 1.5], "typical", "far too wide and no soft edge: closed even in the middle")
    return out


if __name__ == "__main__":
    verify()
    print("[\n" + ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in cases()) + "\n]")

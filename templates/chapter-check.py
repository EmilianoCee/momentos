# Checks every number in <course>/<ID>-<slug>.md. Run: python3 checks/<ID>.py
#
# The skeleton of a chapter's check script (see .claude/skills/write-chapter/SKILL.md). One block per worked
# example, faded example and problem, labelled with the chapter's own names (WE1, Faded, P3), asserting every
# number that block of the chapter prints. Compute first, then copy the number into the chapter: never the other
# way round. Exact fractions where the answer is exact; a stated tolerance where it is numerical; a simulation
# where the chapter claims a closed form. Standard library first; NumPy only when a simulation needs it.
#
# As shipped in templates/, this file runs and passes on its own example, so you can see the shape.

import cmath
import math
from fractions import Fraction as Fr

pi = math.pi
j = 1j  # the imaginary unit, as everywhere in this repo


def close(a, b, tol=1e-9):
    """True when a and b agree to tol (absolute), for real or complex numbers."""
    return abs(a - b) < tol


def db(x):
    return 20 * math.log10(abs(x))


# ---- WE1 (example): a geometric sum the chapter gives in closed form, checked term by term
r = Fr(1, 2)
for n in range(12):
    assert sum(r**k for k in range(n + 1)) == (1 - r**(n + 1)) / (1 - r)
assert sum(r**k for k in range(200)) - 2 < Fr(1, 10**50)              # the sum settles to 2

# ---- WE2 (example): a magnitude in dB, quoted to one decimal in the chapter
assert round(db(2 / pi), 1) == -3.9

# ---- Faded (example): a phasor the chapter writes as 2 e^(j pi/3)
z = 1 + j * math.sqrt(3)
assert close(abs(z), 2) and close(cmath.phase(z), pi / 3)

print("<ID>: all checks pass")

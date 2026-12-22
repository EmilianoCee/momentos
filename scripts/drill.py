#!/usr/bin/env python3
"""Drills: number questions that a script writes and marks, with no LLM anywhere.

    python3 scripts/drill.py list                       every drill, by topic
    python3 scripts/drill.py show norm --seed 7         one question of each form, with its answer and its wrong answers
    python3 scripts/drill.py missing "EE 120"           the heaviest topics of a course that have no drill
    python3 scripts/drill.py selftest                   compare the two routes to every answer, over many random questions

A drill is a function in drills/<area>.py that takes a random source and returns a Question. The question carries its
answer twice, worked out by two different routes, and the numbers that the usual wrong steps would give. So the marking
can say which step went wrong, and an error in a drill shows up in the self-test and not in front of a learner.
The format is in docs/drills.md. scripts/game.py deals drills and records the answers. Standard library only.
"""

import argparse
import ast
import importlib.util
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import momentos as m  # noqa: E402

FOLDER = m.ROOT / "drills"
AIM = 2                          # a drill asks for the procedure, so this is the most an answer can show
RELATIVE = 0.006                 # three significant figures are enough
WHOLE = 0.05                     # but a whole number must not be missed by more than this
SEEDS = 150                      # random questions per form in the self-test

FORMS = {}                       # form id -> {"id", "topic", "make"}


class Question:
    """One question. ask: one line. answer, check: the same number by two routes. steps: how to get it.
    wrong: [(number, the first step that gives it)], the likeliest first."""

    def __init__(self, ask, answer, check, steps, unit="", wrong=()):
        self.ask, self.unit, self.steps = ask, unit, steps
        self.answer, self.check = float(answer), float(check)
        self.wrong = []
        for value, why in wrong:
            if value is None or not math.isfinite(value) or close(value, self.answer):
                continue                                    # with these numbers the wrong step gives the right answer
            if not any(close(value, seen) for seen, _ in self.wrong):
                self.wrong.append((float(value), why))


def drill(topic):
    """Register a function as one form of question on a topic."""
    def register(make):
        if make.__name__ in FORMS:
            raise ValueError(f"two drills are called {make.__name__}")
        FORMS[make.__name__] = {"id": make.__name__, "topic": topic, "make": make}
        return make
    return register


def load():
    """Read drills/*.py once. Returns {topic: [form ids]}."""
    if not FORMS and FOLDER.is_dir():
        sys.modules.setdefault("drill", sys.modules[__name__])
        for path in sorted(FOLDER.glob("*.py")):
            spec = importlib.util.spec_from_file_location("drills_" + path.stem, path)
            spec.loader.exec_module(importlib.util.module_from_spec(spec))
    out = {}
    for form in FORMS.values():
        out.setdefault(form["topic"], []).append(form["id"])
    return out


def question(form, seed):
    load()
    return FORMS[form]["make"](random.Random(seed))


# ------------------------------------------------------------------------------------------- marking

def close(a, b):
    """Is a typed number a the same as b? Three figures, or the whole number."""
    if abs(b) < 1e-9:
        return abs(a) <= 0.005
    slack = RELATIVE * abs(b)
    return abs(a - b) <= (min(slack, WHOLE) if abs(b - round(b)) < 1e-9 else slack)


NAMES = {"pi": math.pi, "e": math.e}
CALLS = {"sqrt": math.sqrt, "exp": math.exp, "ln": math.log, "log": math.log, "sin": math.sin, "cos": math.cos}


def read_number(text):
    """A number, or arithmetic such as 3/4, 2pi/5, sqrt(2) or -3*exp(-1). Raises ValueError with what to do."""
    help_ = "Type a number, a fraction, or arithmetic such as 3*pi/4 or sqrt(2)."
    s = str(text).strip()
    if not s or len(s) > 60:
        raise ValueError(help_)
    for a, b in (("−", "-"), ("–", "-"), ("×", "*"), ("·", "*"), ("÷", "/"), ("^", "**"), ("π", "pi"), ("√", "sqrt")):
        s = s.replace(a, b)
    if re.search(r"\d,\d", s):
        raise ValueError("Use a point for decimals, and no commas.")
    s = re.sub(r"sqrt\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", s)
    s = re.sub(r"(?<![\w.])(\d+(?:\.\d+)?|\.\d+)\s*(?=(?:pi|sqrt|exp|ln|log|sin|cos|e)\b(?!\s*[+-]?\d)|\()", r"\1*", s)

    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)
        if isinstance(node, ast.Name) and node.id in NAMES:
            return NAMES[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            x = value(node.operand)
            return -x if isinstance(node.op, ast.USub) else x
        if isinstance(node, ast.BinOp):
            a, b = value(node.left), value(node.right)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                return a / b
            if isinstance(node.op, ast.Pow):
                return a ** b
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in CALLS \
                and len(node.args) == 1 and not node.keywords:
            return CALLS[node.func.id](value(node.args[0]))
        raise ValueError(help_)

    try:
        x = value(ast.parse(s, mode="eval").body)
    except ZeroDivisionError:
        raise ValueError("That divides by zero.") from None
    except (SyntaxError, ValueError, OverflowError, RecursionError, MemoryError):
        raise ValueError(help_) from None
    if isinstance(x, complex) or not math.isfinite(x):
        raise ValueError("That is not a finite real number.")
    return x


def mark(q, x):
    """(level shown, the wrong step if it is a known one). A right number shows the procedure and no more: L2.
    A known wrong step shows that the idea was recognised: L1. Any other number shows nothing usable: L0."""
    if close(x, q.answer):
        return AIM, None
    for value, why in q.wrong:
        if close(x, value):
            return 1, why
    if abs(q.answer) > 1e-9 and close(-x, q.answer):
        return 1, "The size is right and the sign is not."
    return 0, None


# ------------------------------------------------------------------- writing numbers, for the drill files

def num(x, figures=4):
    """A number the way a person writes it: a real minus sign, no trailing zeros."""
    x = float(x)
    text = str(int(round(x))) if abs(x - round(x)) < 1e-9 else f"{x:.{figures}g}"
    if "e" in text:
        text = f"{x:.6f}".rstrip("0")
    return "0" if text in ("-0", "") else text.replace("-", "−")


def vec(xs):
    return "(" + ", ".join(num(x) for x in xs) + ")"


def mat(rows):
    """A matrix as [1 2; 3 4]. The page draws it as a grid."""
    return "[" + "; ".join(" ".join(num(x) for x in row) for row in rows) + "]"


def terms(coefs, names):
    """3x₁ − x₂ from (3, −1) and the names."""
    out = ""
    for c, name in zip(coefs, names):
        if abs(c) < 1e-12:
            continue
        size = "" if abs(abs(c) - 1) < 1e-12 and name else num(abs(c))
        out += (" − " if c < 0 else " + ") + size + name if out else ("−" if c < 0 else "") + size + name
    return out or "0"


# ------------------------------------------------- plain numerical methods, for the second route to an answer

def root(f, lo, hi):
    """Where f changes sign between lo and hi, by bisection."""
    a = f(lo)
    for _ in range(200):
        mid = (lo + hi) / 2
        if (f(mid) > 0) == (a > 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def lowest(f, lo, hi):
    """The x of the minimum of a function with one valley between lo and hi, by golden section."""
    g = (math.sqrt(5) - 1) / 2
    for _ in range(120):
        a, b = hi - g * (hi - lo), lo + g * (hi - lo)
        if f(a) < f(b):
            hi = b
        else:
            lo = a
    return (lo + hi) / 2


def around(f, n=720):
    """(smallest, largest) of f(θ) over half a turn: a scan, then a refined search near each."""
    step = math.pi / n
    best = []
    for sign in (1, -1):
        k = min(range(n), key=lambda i: sign * f(i * step))
        best.append(f(lowest(lambda t: sign * f(t), (k - 1) * step, (k + 1) * step)))
    return best[0], best[1]


def area_under(f, lo, hi, n=4000):
    """The integral of f from lo to hi, by Simpson's rule."""
    h = (hi - lo) / n
    return h / 3 * sum((1 if i in (0, n) else 4 if i % 2 else 2) * f(lo + i * h) for i in range(n + 1))


# --------------------------------------------------------------------------------------- the self-test

def problems(seeds=SEEDS):
    """Everything wrong with the drills, as a list of sentences."""
    out, ids = [], {t["id"] for t in m.load_map([])["topics"]}
    for topic, forms in load().items():
        if topic not in ids:
            out.append(f"{forms[0]}: {topic!r} is not a topic on the map")
        if len(forms) < 2:
            out.append(f"{topic}: has one form. L2 needs two answers, so a topic needs two forms or more")
    for form in FORMS:
        asked, named = set(), 0
        for seed in range(seeds):
            try:
                q = question(form, seed)
            except Exception as err:  # noqa: BLE001 - any failure here is a broken drill
                out.append(f"{form}, seed {seed}: {type(err).__name__}: {err}")
                break
            bad = []
            if not math.isfinite(q.answer) or abs(q.answer - q.check) > 1e-4 * max(1, abs(q.answer)):
                bad.append(f"one route gives {q.answer!r} and the other {q.check!r}")
            if len(q.ask) > 400 or "\n" in q.ask or not q.steps:
                bad.append("ask must be one line of at most 400 characters, and steps must not be empty")
            if mark(q, q.answer) != (AIM, None) or mark(q, float(f"{q.answer:.3g}"))[0] != AIM and abs(q.answer) < 100:
                bad.append("the right answer, or its first three figures, is marked wrong")
            if any(mark(q, x) != (1, why) for x, why in q.wrong):
                bad.append("a known wrong answer is not recognised")
            if any(len(why) > 400 for _, why in q.wrong):
                bad.append("a wrong step is described in more than 400 characters")
            asked.add(q.ask)
            named += bool(q.wrong)
            if bad:
                out.append(f"{form}, seed {seed}: {bad[0]}. Asked: {q.ask}")
                break
        else:
            if len(asked) < min(20, seeds // 3):
                out.append(f"{form}: only {len(asked)} different questions in {seeds}")
            if named < seeds * 0.8:
                out.append(f"{form}: has no recognisable wrong answer in {seeds - named} of {seeds} questions")
    reads = {"3": 3, "-2.5": -2.5, "−2": -2, "3/4": 0.75, "3pi/4": 3 * math.pi / 4, "3*pi/4": 3 * math.pi / 4, "2 sqrt(5)": 2 * math.sqrt(5),
             "√2": math.sqrt(2), "-3*exp(-1)": -3 / math.e, "-3e^-1": -3 / math.e, "1e-3": 0.001, "2e3": 2000, "2^3": 8, "ln(2)": math.log(2),
             "3(2+1)": 9, "π/2": math.pi / 2, "sqrt(15)/2": math.sqrt(15) / 2, ".5": 0.5}
    for text, want in reads.items():
        try:
            got = read_number(text)
        except ValueError as err:
            got = str(err)
        if not isinstance(got, float) or abs(got - want) > 1e-12 * max(1, abs(want)):
            out.append(f"read_number({text!r}): got {got!r}, expected {want!r}")
    for text in ("", "abc", "1,5", "1/0", "9**9**9**9", "sqrt(-1)", "(-8)**0.5", "__import__('os')", "x", "1;2", "[1]", "pi.real", "1" * 61, "True", "nan"):
        try:
            out.append(f"read_number({text!r}): was read as {read_number(text)!r}, and must be refused")
        except ValueError:
            pass
    return out


def main():
    p = argparse.ArgumentParser(description="Drills. See docs/drills.md.")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    s = sub.add_parser("show"); s.add_argument("topic"); s.add_argument("--seed", type=int, default=1)
    s = sub.add_parser("missing"); s.add_argument("course")
    sub.add_parser("selftest")
    args = p.parse_args()
    topics = load()
    if args.command == "list":
        for topic, forms in sorted(topics.items()):
            print(f"{topic}: {', '.join(forms)}")
        print(f"{len(FORMS)} drills on {len(topics)} topics.")
    elif args.command == "show":
        if args.topic not in topics:
            sys.exit(f"There is no drill on {args.topic!r}. python3 scripts/drill.py list names them.")
        for form in topics[args.topic]:
            q = question(form, args.seed)
            print(f"{form}\n  {q.ask}\n  answer {num(q.answer, 6)} {q.unit}   (second route: {num(q.check, 6)})\n  {q.steps}")
            for value, why in q.wrong:
                print(f"    {num(value, 6)}: {why}")
    elif args.command == "missing":
        curriculum = next((c for c in m.load_curricula() if c.get("course") == args.course), None)
        if not curriculum:
            sys.exit(f"There is no curriculum for {args.course!r}.")
        ranked = sorted(((m.concept_weight(c, curriculum)[0], c["topic"]) for c in curriculum["concepts"]), reverse=True)
        for weight, topic in [x for x in ranked if x[1] not in topics][:15]:
            print(f"{weight:6.1f}  {topic}")
        print(f"{sum(t in topics for _, t in ranked)} of {len(ranked)} topics have a drill.")
    else:
        bad = problems()
        for line in bad:
            print("  FAIL  " + line)
        print(f"{len(FORMS)} drills on {len(topics)} topics: " + (f"{len(bad)} problem(s)." if bad else
              f"both routes agree on {len(FORMS) * SEEDS} random questions."))
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    import drill as shared                 # the drill files import this module by name, so use that one copy
    sys.exit(shared.main())

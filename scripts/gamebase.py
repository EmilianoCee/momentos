"""What the parts of the game share: its log, its dates, and the learner's courses.

learner/game.jsonl is append-only, one JSON object a line, oldest first. It says what the game dealt and what the page
saw happen on a sheet: a rung opened, an answer locked, a clock stopped. It never holds a graded result. What an answer
showed is in learner/evidence.jsonl, and everything on the scoreboard is worked out from the two files. A mark is what the
learner says of their own answer: nothing that pays, and nothing that moves a level, reads it (decision 0020). Every type of line is
described in docs/game.md. Used by scripts/quests.py, scripts/sheet.py and scripts/game.py. Standard library only.
"""

import datetime
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import learner as L  # noqa: E402
import momentos as m  # noqa: E402

LOG = "game.jsonl"
READY_LEVEL = 2                       # a concept opens when its foundations in the course hold this
KEYSTONE = 4                          # a topic that this many others build on directly is a keystone
RUNGS = ("cue", "hint", "solution")   # the ladder on a paper sheet, in the order it opens
FIGHT_SORTS = ("unit", "exam")
MARKS = {"right": 1.0, "slip": 0.75, "wrong": 0.25, "blank": 0.0}     # what the learner says of a part after the lock, and the share of its points that it stands for
SHEET_MODES = ("practice", "ranked", "exam")


class GameError(Exception):
    """Something the learner asked for that the rules do not allow. The message says why."""


# ------------------------------------------------------------------------------------------- dates

def days_between(a, b):
    return (L.day(b) - L.day(a)).days


def iso_week(date):
    y, w, _ = L.day(date).isocalendar()
    return f"{y}-W{w:02d}"


def week_end(date):
    """The Sunday that closes the week of this date."""
    return (L.day(date) + datetime.timedelta(days=7 - L.day(date).isoweekday())).isoformat()


def rounded(x):
    return int(math.floor(x + 0.5))


# --------------------------------------------------------------------------- the record, as the game reads it

def valid_events(rec):
    """The record's valid events, oldest first, with today's topic ids."""
    ids, out = set(rec.topics), []
    for e in rec.events:
        if not L.event_problems(e, ids, rec.renames):
            out.append(dict(e, topic=m.resolve_id(e["topic"], rec.renames)))
    return out


def area_of(rec, tid):
    """The part of the map a topic lives in: maths, physics, signals, systems, circuits or devices."""
    return rec.topics[tid]["folder"].split("/")[0]


def courses_of(rec):
    """The learner's courses that have a curriculum: the one being taken first, then next term's, one whose final is over,
    a later term's, and a finished one last. Among equals, the one whose final comes first."""
    order = {"now": 0, "next": 1, "later": 3, "done": 4}
    finals = [(e.get("course"), str(e.get("date", "9999"))) for e in rec.profile.get("exams", []) or [] if e.get("name") == "FINAL"]
    over = {c for c, day in finals if day < rec.today}
    mine = [(2 if status == "now" and c in over else order.get(status, 4), min((day for x, day in finals if x == c and day >= rec.today), default="9999"), c)
            for c, status in rec.profile.get("courses", {}).items() if c in rec.curricula]
    return [c for _, _, c in sorted(mine)]


def pick_course(rec, course):
    mine = courses_of(rec)
    if course and course not in mine:
        raise GameError(f"{course} is not one of your courses with a curriculum. Those are: {', '.join(mine) or 'none yet'}.")
    if not mine:
        raise GameError("None of the courses in learner/profile.md has a curriculum yet, so there is nothing to climb.")
    return course or mine[0]


def links_of(rec, needed=False):
    """The links of the map, as (from, to), with renames followed. Read once a record. needed: without those that only help."""
    if not hasattr(rec, "map_links"):
        rec.map_links = [(m.resolve_id(x["from"], rec.renames), m.resolve_id(x["to"], rec.renames), bool(x.get("helps"))) for x in m.load_map([])["links"]]
    return [(a, b) for a, b, helps in rec.map_links if not (needed and helps)]


def keystones(rec):
    """The topics that many others on the map cannot do without. It is a fact about the map, so it is the same in every course."""
    if not hasattr(rec, "map_keystones"):
        count = Counter(a for a, _ in links_of(rec, needed=True))
        rec.map_keystones = {t for t, n in count.items() if n >= KEYSTONE}
    return rec.map_keystones


def foundations(rec, course):
    """topic id -> the topics of the same course that it cannot do without, from the links on the map."""
    inside = {tid for tid, _, _, _ in rec.concepts(course)}
    out = {tid: [] for tid in inside}
    for a, b in links_of(rec, needed=True):
        if a in inside and b in inside and a not in out[b]:
            out[b].append(a)
    return out


def weak_foundations(rec, base, tid):
    return [p for p in base.get(tid, []) if rec.state(p)["level"] < READY_LEVEL]


def units_open(rec, course):
    """The topics of each unit in the course's order, up to and with the first unit that is less than half met."""
    out = []
    for unit in rec.curricula[course].get("units", []):
        mine = [m.resolve_id(c["topic"], rec.renames) for c in rec.curricula[course]["concepts"] if c.get("unit") == unit["id"]]
        out.append(set(mine))
        if sum(rec.state(t)["level"] > 0 for t in mine) < len(mine) / 2:
            break
    return out


# ------------------------------------------------------------------------------------------ the log

def line(x, most=120):
    return isinstance(x, str) and 0 < len(x.strip()) and len(x) <= most and "\n" not in x


def whole(x, least=0):
    return isinstance(x, int) and not isinstance(x, bool) and x >= least


def amount(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0


def question_problems(c, topics, renames, what="a challenge"):
    """What is wrong with one dealt question: its topic, kind and aim."""
    out = []
    if m.resolve_id(str(c.get("topic")), renames) not in topics:
        out.append(f"topic {c.get('topic')!r} is not on the map")
    if c.get("kind") not in L.AIMS or c.get("aim") not in L.AIMS[c["kind"]]:
        out.append(f"{what} of kind {c.get('kind')} cannot have aim {c.get('aim')}")
    return out


def check_checkin(e, topics, renames, names):
    rows, out = e.get("daily"), []
    if not isinstance(rows, list) or not all(isinstance(c, dict) for c in rows):
        return ["daily must be a list of challenges"]
    for c in rows:
        if c.get("type") is not None and c["type"] not in names["daily"]:
            out.append(f"{c['type']!r} is not in game/daily.json. A type that was dealt is retired there, never removed")
        if "topic" in c or c.get("type") is None:
            out += question_problems(c, topics, renames)
        elif not whole(c.get("goal"), 1):
            out.append("a challenge needs a topic, or a goal of 1 or more")
        if c.get("with") is not None and m.resolve_id(str(c["with"]), renames) not in topics:
            out.append(f"topic {c['with']!r} is not on the map")
    return out


def check_weekly(e, topics, renames, names):
    out = []
    if e.get("challenge") not in names["weekly"]:
        out.append(f"{e.get('challenge')!r} is not in game/weekly.json. A challenge that was dealt is retired there, never removed")
    if not whole(e.get("goal"), 1):
        out.append("goal must be a whole number, 1 or more")
    return out


def check_fight(e, topics, renames, names):
    if not line(e.get("boss")) or e.get("sort") not in FIGHT_SORTS:
        return [f"a fight needs a boss, and its sort: {' or '.join(FIGHT_SORTS)}"]
    if not isinstance(e.get("topics"), list) or not e["topics"]:
        return ["a fight needs its topics"]
    return [f"topic {t!r} is not on the map" for t in e["topics"] if m.resolve_id(str(t), renames) not in topics]


def check_drill(e, topics, renames, names):
    if not all(line(e.get(k)) for k in ("id", "topic", "form")) or not whole(e.get("seed")):
        return ["a drill needs an id, a topic, a form and a seed"]
    return [] if m.resolve_id(e["topic"], renames) in topics else [f"topic {e['topic']!r} is not on the map"]


def check_sheet(e, topics, renames, names):
    if not line(e.get("id")) or not line(e.get("course")) or e.get("mode") not in SHEET_MODES or not whole(e.get("minutes"), 1):
        return [f"a sheet needs an id, a course, minutes, and a mode: {' or '.join(SHEET_MODES)}"]
    if e.get("best") is not None and (e["mode"] != "ranked" or not amount(e["best"])):
        return ["best is the number at which a ranked tier begins, on a ranked sheet only"]
    rows, out = e.get("questions"), []
    if not isinstance(rows, list) or not rows:
        return ["a sheet needs its questions"]
    for q in rows:
        if not isinstance(q, dict) or not line(q.get("question")) or not isinstance(q.get("parts"), list) or not q["parts"]:
            return out + ["each question on a sheet needs its name and its parts"]
        for p in q["parts"]:
            if not isinstance(p, dict) or not isinstance(p.get("part"), str) or not amount(p.get("of")) or not p["of"] or not amount(p.get("minutes")):
                return out + [f"{q['question']}: each part needs its name, the points it is out of, and minutes"]
            out += [f"{q['question']}{p['part']}: {text}" for text in question_problems(p, topics, renames, "a part")]
    names_ = [q["question"] for q in rows]
    return out + (["a question is on the sheet twice"] if len(set(names_)) < len(names_) else [])


def on_a_sheet(e, *more):
    return [] if line(e.get("sheet")) and all(isinstance(e.get(k), str) for k in more) else [f"needs its sheet{''.join(', ' + k for k in more)}"]


def check_rung(e, topics, renames, names):
    return on_a_sheet(e, "question", "part") + ([] if e.get("rung") in RUNGS else [f"rung must be one of {', '.join(RUNGS)}"])


def check_lock(e, topics, renames, names):
    sure = e.get("confidence")
    return on_a_sheet(e, "question", "part") + ([] if sure is None or amount(sure) and sure <= 100 else ["confidence must be a number from 0 to 100, or null"])


def check_mark(e, topics, renames, names):
    return on_a_sheet(e, "question", "part") + ([] if e.get("mark") in list(MARKS) else [f"mark must be one of {', '.join(MARKS)}"])


def check_lap(e, topics, renames, names):
    return on_a_sheet(e, "question") + ([] if whole(e.get("seconds"), 1) else ["seconds must be a whole number, 1 or more"])


# type of line -> (its check, what must be unique in the file)
LINES = {
    "checkin": (check_checkin, lambda e: e["date"]),
    "weekly": (check_weekly, lambda e: (iso_week(e["date"]), e["challenge"])),
    "fight": (check_fight, lambda e: e["date"]),
    "drill": (check_drill, lambda e: e["id"]),
    "sheet": (check_sheet, lambda e: e["id"]),
    "rung": (check_rung, lambda e: (e["sheet"], e["question"], e["part"], e["rung"])),
    "lock": (check_lock, lambda e: (e["sheet"], e["question"], e["part"])),
    "lap": (check_lap, None),
    "mark": (check_mark, None),                                          # a later one takes the place of an earlier one
    "blank": (lambda e, *_: on_a_sheet(e, "question", "part"), lambda e: (e["sheet"], e["question"], e["part"])),
    "handin": (lambda e, *_: on_a_sheet(e), lambda e: e["sheet"]),
    "close": (lambda e, *_: on_a_sheet(e), lambda e: e["sheet"]),
}


def log_problems(entry, topics, renames, names):
    """What is wrong with one line of game.jsonl, as a list of sentences."""
    if not L.is_date(entry.get("date", "")):
        return ["date must be YYYY-MM-DD"]
    if entry.get("type") not in LINES:
        return [f"type must be one of {', '.join(LINES)}"]
    return LINES[entry["type"]][0](entry, topics, renames, names)


def read_log(folder, topics, renames, names, problems):
    """The valid lines of game.jsonl, oldest first, with today's topic ids. names: the rows of game/*.json, by table."""
    path, out, last, seen, sheets = Path(folder) / LOG, [], "", set(), {}
    if not path.is_file():
        return out
    now = lambda t: m.resolve_id(t, renames)  # noqa: E731
    for n, text in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not text.strip():
            continue
        try:
            e = json.loads(text)
        except json.JSONDecodeError as err:
            problems.append(f"{LOG} line {n}: not valid JSON ({err.msg}).")
            continue
        bad = log_problems(e, topics, renames, names) if isinstance(e, dict) else ["must be a JSON object"]
        if not bad:
            unique = LINES[e["type"]][1]
            once = (e["type"], unique(e)) if unique else None
            if once in seen and once:
                bad.append(f"there is already a {e['type']} like this one")
            if e["date"] < last:
                bad.append("is dated before the line above it. The file is append only, oldest first")
            if e.get("sheet") is not None:
                if e["sheet"] not in sheets:
                    bad.append(f"there is no sheet {e['sheet']!r} above it")
                elif "question" in e and (e["question"], e.get("part")) not in sheets[e["sheet"]]:
                    bad.append(f"{e['question']}{e.get('part') or ''} is not on that sheet")
            seen.add(once)
        if bad:
            problems += [f"{LOG} line {n}: {sentence}." for sentence in bad]
            continue
        last = e["date"]
        if e["type"] == "checkin":
            e["daily"] = [dict(c, **{k: now(c[k]) for k in ("topic", "with") if c.get(k)}) for c in e["daily"]]
        elif e["type"] == "fight":
            e["topics"] = [now(t) for t in e["topics"]]
        elif e["type"] == "drill":
            e["topic"] = now(e["topic"])
        elif e["type"] == "sheet":
            for q in e["questions"]:
                q["parts"] = [dict(p, topic=now(p["topic"])) for p in q["parts"]]
            sheets[e["id"]] = {(q["question"], p["part"]) for q in e["questions"] for p in q["parts"]} | {(q["question"], None) for q in e["questions"]}
        out.append(e)
    return out


def append_log(folder, entries, message=None):
    """Add lines to the log. With a message, the record's own git keeps a version."""
    with open(Path(folder) / LOG, "a", encoding="utf-8") as f:
        for entry in entries:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    if message:
        L.commit(Path(folder), message)

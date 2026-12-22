#!/usr/bin/env python3
"""The game: XP, rank, daily and weekly challenges and boss fights, computed from the learner's evidence.

    python3 scripts/game.py play                        open the game in a browser (this machine only)
    python3 scripts/game.py status                      the same state, as text
    python3 scripts/game.py checkin --minutes 30        deal today's challenges (also --course "EE 120")
    python3 scripts/game.py fight ee-120-u1             start a boss fight
    python3 scripts/game.py drill norm                  deal a drill, a question the script marks itself (see drill.py)
    python3 scripts/game.py answer "3/4" --confidence 70   answer the open drill
    python3 scripts/game.py questions                   what is still to be answered today, as JSON for a quiz session
    python3 scripts/game.py check                       validate learner/game.jsonl
    python3 scripts/game.py selftest                    run the built-in scenarios for the game rules

Two files, two jobs. learner/evidence.jsonl says what the learner showed: scripts/learner.py writes it, one graded
answer per line. learner/game.jsonl says what the game dealt: a check-in, a weekly challenge, a fight, a drill. It has
no field for a result. Everything on the scoreboard is worked out from the two, the same way every time, so no model
ever awards a point. The rules are in docs/game.md. Standard library only.
"""

import argparse
import datetime
import json
import math
import os
import random
import sys
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drill as D  # noqa: E402
import learner as L  # noqa: E402
import momentos as m  # noqa: E402

LOG = "game.jsonl"
PORT = 8127

# ---- the rules in numbers. docs/game.md explains each one. Changing one recomputes all XP.
ANSWER_XP = {1: 5, 2: 10, 3: 20, 4: 40, 5: 60}   # an answer that shows what the question asked for, by aim
ONE_SHORT, MISSED = 0.5, 0.1                      # the share paid one level short, and for anything less
HELP_SHARE = {"none": 1.0, "hint": 0.5, "worked": 0.1}
GRIND_SHARE = 0.25                                # a question that cannot move the record
SAME_DAY_FULL = 2                                 # full pay for this many answers on a topic and aim in one day
CONFIDENCE_XP = 10                                # times 1 - (confidence - outcome)^2
FIRST_XP, REVIEW_XP, MEND_XP = 10, 15, 15
LEVEL_XP = {2: 50, 3: 150, 4: 400, 5: 400}        # the first time a topic reaches the level
MASTERED_XP = 300
DAILY_XP, DAILY_ALL_XP, WEEKLY_XP = 15, 25, 100
BOSS_XP = {"unit": 40, "exam": 100}                # per problem, the first time a boss is beaten

MINUTES = {"recall": 2, "compute": 6, "predict": 6, "explain": 6, "sketch": 6, "limit": 8, "connect": 6,
           "transfer": 10, "derive": 12}
LEARN_MINUTES = 12                                # added when the topic is at L0: it is taught first
MAX_DAILY = 5
MAX_REST = 1                                      # missed days in a row that a streak survives
READY_LEVEL = 2                                   # a concept opens when its foundations in the course hold this
FIGHT_QUESTIONS, FIGHT_POINTS, FIGHT_PASS = 5, 4, 0.7
UNLOCK_DAMAGE = 0.5                               # a boss can be fought once its health is down to half


class GameError(Exception):
    """Something the learner asked for that the rules do not allow. The message says why."""


def days_between(a, b):
    return (L.day(b) - L.day(a)).days


def iso_week(date):
    y, w, _ = L.day(date).isocalendar()
    return f"{y}-W{w:02d}"


def rounded(x):
    return int(math.floor(x + 0.5))


# ------------------------------------------------------------------------------------- the two logs

def valid_events(rec):
    """The record's valid events, oldest first, with today's topic ids."""
    ids, out = set(rec.topics), []
    for e in rec.events:
        if not L.event_problems(e, ids, rec.renames):
            out.append(dict(e, topic=m.resolve_id(e["topic"], rec.renames)))
    return out


def log_problems(entry, ids, renames):
    """What is wrong with one line of game.jsonl, as a list of sentences."""
    out = []
    if not L.is_date(entry.get("date", "")):
        out.append("date must be YYYY-MM-DD")
    kind = entry.get("type")
    if kind == "checkin":
        rows = entry.get("daily")
        if not isinstance(rows, list) or not all(isinstance(c, dict) for c in rows):
            return out + ["daily must be a list of challenges"]
        for c in rows:
            if m.resolve_id(str(c.get("topic")), renames) not in ids:
                out.append(f"topic {c.get('topic')!r} is not on the map")
            if c.get("kind") not in L.AIMS or c.get("aim") not in L.AIMS[c["kind"]]:
                out.append(f"a {c.get('kind')} challenge cannot have aim {c.get('aim')}")
    elif kind == "weekly":
        if entry.get("challenge") not in WEEKLY:
            out.append(f"challenge must be one of {', '.join(WEEKLY)}")
        if not isinstance(entry.get("goal"), int) or entry["goal"] < 1:
            out.append("goal must be a whole number, 1 or more")
    elif kind == "fight":
        if not isinstance(entry.get("boss"), str) or entry.get("sort") not in BOSS_XP:
            out.append(f"a fight needs a boss, and its sort: {' or '.join(BOSS_XP)}")
        topics = entry.get("topics")
        if not isinstance(topics, list) or not topics:
            out.append("a fight needs its topics")
        else:
            out += [f"topic {t!r} is not on the map" for t in topics if m.resolve_id(str(t), renames) not in ids]
    elif kind == "drill":
        if not all(isinstance(entry.get(k), str) for k in ("id", "topic", "form")) or not isinstance(entry.get("seed"), int):
            out.append("a drill needs an id, a topic, a form and a seed")
        elif m.resolve_id(entry["topic"], renames) not in ids:
            out.append(f"topic {entry['topic']!r} is not on the map")
    else:
        out.append("type must be checkin, weekly, fight or drill")
    return out


def read_log(folder, ids, renames, problems):
    """The valid lines of game.jsonl, oldest first, with today's topic ids."""
    path, out, last, seen = Path(folder) / LOG, [], "", set()
    if not path.is_file():
        return out
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError as err:
            problems.append(f"{LOG} line {n}: not valid JSON ({err.msg}).")
            continue
        bad = log_problems(entry, ids, renames) if isinstance(entry, dict) else ["must be a JSON object"]
        if not bad:
            once = (entry["type"], iso_week(entry["date"]) if entry["type"] == "weekly" else entry["id"] if entry["type"] == "drill" else entry["date"])
            if once in seen:
                bad.append(f"there is already a {entry['type']} for {once[1]}")
            if entry["date"] < last:
                bad.append("is dated before the line above it. The file is append only, oldest first")
            seen.add(once)
        if bad:
            problems += [f"{LOG} line {n}: {text}." for text in bad]
            continue
        last = entry["date"]
        if entry["type"] == "checkin":
            entry["daily"] = [dict(c, topic=m.resolve_id(c["topic"], renames)) for c in entry["daily"]]
        elif entry["type"] == "fight":
            entry["topics"] = [m.resolve_id(t, renames) for t in entry["topics"]]
        elif entry["type"] == "drill":
            entry["topic"] = m.resolve_id(entry["topic"], renames)
        out.append(entry)
    return out


def append_log(folder, entries, message):
    with open(Path(folder) / LOG, "a", encoding="utf-8") as f:
        for entry in entries:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    L.commit(Path(folder), message)


# ------------------------------------------------------------------------- the rules: what pays, and why

def answer_xp(e, share):
    if e["shows"] >= e["aim"]:
        part = 1.0
    elif e["shows"] >= 1 and e["shows"] == e["aim"] - 1:
        part = ONE_SHORT
    else:
        part = MISSED
    return rounded(ANSWER_XP[e["aim"]] * part * HELP_SHARE[e.get("help", "none")] * share)


def confidence_xp(e, share):
    """A quadratic score: on average it pays most for saying what you believe."""
    outcome = 1.0 if e["shows"] >= e["aim"] else 0.5 if e["shows"] == e["aim"] - 1 else 0.0
    return rounded(CONFIDENCE_XP * (1 - (e["confidence"] / 100 - outcome) ** 2) * share)


def replay_answers(events):
    """Walk the evidence once. Returns (facts, pay): what each answer did to the record, and the XP it earned."""
    facts, pay, seen, paid, mastered = [], [], {}, {}, set()
    for number, e in enumerate(events):
        tid, date = e["topic"], e["date"]
        prior = seen.setdefault(tid, [])
        if e["kind"] == "self":
            prior.append(e)
            continue
        before, after = L.topic_state(prior, date), L.topic_state(prior + [e], date)
        held, unaided = before["level"], e.get("help", "none") == "none"
        fact = {"date": date, "topic": tid, "kind": e["kind"], "aim": e["aim"], "shows": e["shows"], "unaided": unaided,
                "confidence": unaided and e.get("confidence") is not None,
                "review": before["due"] and unaided and e["aim"] >= held and e["shows"] >= held,
                "regained": bool(before["regain"]) and after["level"] > held,
                "mended": bool(before["misstep"]) and not after["misstep"], "climbed": []}

        def add(xp, what):
            if xp > 0:
                pay.append({"date": date, "topic": tid, "xp": xp, "what": what, "answer": number})

        today = sum(1 for p in prior if p["date"] == date and p.get("aim") == e["aim"])
        settled = e["aim"] <= held and not before["due"] and not before["regain"]
        share = GRIND_SHARE if settled or today >= SAME_DAY_FULL else 1.0
        help_note = {"none": "", "hint": ", after a hint", "worked": ", after the method was shown"}[e.get("help", "none")]
        add(answer_xp(e, share), f"{e['kind']} at L{e['aim']}, showed L{e['shows']}{help_note}")
        if fact["confidence"] and e["shows"] >= 1:
            add(confidence_xp(e, share), f"said {e['confidence']:g}% sure")
        if not any(p["kind"] != "self" for p in prior):
            add(FIRST_XP, "first answer on this topic")
        if fact["review"]:
            add(REVIEW_XP, "review passed")
        elif fact["regained"]:
            add(REVIEW_XP, f"won back L{after['level']}")
        if fact["mended"]:
            add(MEND_XP, "misstep closed")
        for level in range(max(2, paid.get(tid, 1) + 1), after["level"] + 1):
            fact["climbed"].append(level)
            add(LEVEL_XP[level], f"reached L{level}")
            paid[tid] = level
        if after["mastered"] and tid not in mastered:
            mastered.add(tid)
            add(MASTERED_XP, "mastered")
        prior.append(e)
        facts.append(fact)
    return facts, pay


def daily_state(checkin, facts):
    """Which of a day's challenges are done. One answer settles at most one challenge."""
    free = [f for f in facts if f["date"] == checkin["date"] and f["unaided"] and f["shows"] >= 1]
    out = []
    for c in checkin["daily"]:
        hit = next((f for f in free if (f["topic"], f["kind"], f["aim"]) == (c["topic"], c["kind"], c["aim"])), None)
        if hit:
            free.remove(hit)
        out.append(dict(c, done=bool(hit)))
    return out


# Each weekly challenge: what it asks for, and how much of it one answer is worth.
WEEKLY = {
    "missteps": ("Close {n} open missteps", lambda f: int(f["mended"])),
    "reviews": ("Pass {n} reviews on the day they are due, or later", lambda f: int(f["review"])),
    "climb": ("Earn {n} new levels, L2 or higher, on any topics", lambda f: len(f["climbed"])),
    "calibrate": ("Say how sure you are before {n} answers", lambda f: int(f["confidence"])),
    "days": ("Answer something on {n} different days", None),
}


def weekly_state(entry, facts):
    week, goal = iso_week(entry["date"]), entry["goal"]
    count, done_on, days = 0, None, set()
    for f in facts:
        if iso_week(f["date"]) != week or f["date"] < entry["date"] or not f["unaided"]:
            continue
        days.add(f["date"])
        worth = WEEKLY[entry["challenge"]][1]
        count = len(days) if worth is None else count + worth(f)
        if count >= goal:
            done_on = f["date"]
            break
    sunday = L.day(entry["date"]) + datetime.timedelta(days=7 - L.day(entry["date"]).isoweekday())
    return {"week": week, "text": WEEKLY[entry["challenge"]][0].format(n=goal), "goal": goal, "have": min(count, goal),
            "done": bool(done_on), "done_on": done_on, "ends": sunday.isoformat()}


def fight_state(entry, facts, today):
    """Four points a question: the level the first answer showed. A hint scores nothing."""
    got = {}
    for f in facts:
        if f["date"] == entry["date"] and f["kind"] == "transfer" and f["topic"] in entry["topics"] and f["topic"] not in got:
            got[f["topic"]] = min(FIGHT_POINTS, f["shows"]) if f["unaided"] else 0
    total = FIGHT_POINTS * len(entry["topics"])
    need, points = math.ceil(FIGHT_PASS * total - 1e-9), sum(got.values())
    over = len(got) == len(entry["topics"]) or today > entry["date"]
    return dict(entry, answered=got, points=points, total=total, need=need,
                status="open" if not over else "won" if points >= need else "lost")


def replay(events, log, today):
    """Everything the scoreboard needs from the two logs."""
    facts, pay = replay_answers(events)
    fights, beaten = [], {}
    for entry in log:
        if entry["type"] == "checkin":
            rows = daily_state(entry, facts)
            done = [c for c in rows if c["done"]]
            pay += [{"date": entry["date"], "topic": c["topic"], "xp": DAILY_XP, "what": "daily challenge"} for c in done]
            if rows and len(done) == len(rows):
                pay.append({"date": entry["date"], "topic": None, "xp": DAILY_ALL_XP, "what": "every challenge of the day"})
        elif entry["type"] == "weekly":
            s = weekly_state(entry, facts)
            if s["done"]:
                pay.append({"date": s["done_on"], "topic": None, "xp": WEEKLY_XP, "what": "weekly challenge"})
        elif entry["type"] == "fight":
            s = fight_state(entry, facts, today)
            fights.append(s)
            if s["status"] == "won" and entry["boss"] not in beaten:
                beaten[entry["boss"]] = entry["date"]
                pay.append({"date": entry["date"], "topic": None, "xp": BOSS_XP[entry["sort"]] * len(entry["topics"]), "what": f"beat {entry.get('title', entry['boss'])}"})
    pay.sort(key=lambda p: p["date"])
    return {"facts": facts, "pay": pay, "xp": sum(p["xp"] for p in pay), "fights": fights, "beaten": beaten,
            "streak": streak(facts, today)}


def by_answer(pay, n):
    """The last n things that paid, newest first, with everything one answer earned on one row."""
    rows = []
    for p in pay:
        if rows and p.get("answer") is not None and rows[-1].get("answer") == p["answer"]:
            rows[-1]["xp"] += p["xp"]
            rows[-1]["what"] += "; " + p["what"]
        else:
            rows.append(dict(p))
    return rows[::-1][:n]


def rank_of(xp):
    """Rank r starts at 50·r·(r − 1) XP, so each rank costs 100 XP more than the one before."""
    r = 1
    while 50 * (r + 1) * r <= xp:
        r += 1
    floor = 50 * r * (r - 1)
    return {"rank": r, "xp": xp, "into": xp - floor, "size": 100 * r}


def streak(facts, today):
    """Days with an unaided answer, in a run that forgives one missed day at a time."""
    days = sorted({f["date"] for f in facts if f["unaided"] and f["date"] <= today})
    best = run = 0
    last = None
    for d in days:
        run = run + 1 if last and days_between(last, d) <= 1 + MAX_REST else 1
        best, last = max(best, run), d
    alive = bool(last) and days_between(last, today) <= 1 + MAX_REST
    return {"days": run if alive else 0, "best": best, "today": last == today,
            "last_chance": alive and days_between(last, today) == 1 + MAX_REST}


# ------------------------------------------------------------------------------- courses, gates, bosses

def courses_of(rec):
    """The learner's courses that have a curriculum: the one being taken first, a finished one last."""
    order = {"now": 0, "next": 1, "done": 3}
    over = {e.get("course") for e in rec.profile.get("exams", []) or []
            if e.get("name") == "FINAL" and str(e.get("date", "9999")) < rec.today}
    mine = [(2 if status == "now" and c in over else order.get(status, 3), c)
            for c, status in rec.profile.get("courses", {}).items() if c in rec.curricula]
    return [c for _, c in sorted(mine)]


def pick_course(rec, course):
    mine = courses_of(rec)
    if course and course not in mine:
        raise GameError(f"{course} is not one of your courses with a curriculum. Those are: {', '.join(mine) or 'none yet'}.")
    if not mine:
        raise GameError("None of the courses in learner/profile.md has a curriculum yet, so there is nothing to climb.")
    return course or mine[0]


def foundations(rec, course):
    """topic id -> the topics of the same course it rests on, from the links on the map."""
    inside = {tid for tid, _, _, _ in rec.concepts(course)}
    out = {tid: [] for tid in inside}
    for link in m.load_map([])["links"]:
        a, b = m.resolve_id(link["from"], rec.renames), m.resolve_id(link["to"], rec.renames)
        if a in inside and b in inside and a not in out[b]:
            out[b].append(a)
    return out


def weak_foundations(rec, base, tid):
    return [p for p in base.get(tid, []) if rec.state(p)["level"] < READY_LEVEL]


def bosses(rec, course):
    """A boss per unit, and one per exam. Health is the assessed weight still short of target."""
    cur, slug = rec.curricula[course], m.course_slug(course)
    dates = {e["name"]: e["date"] for e in rec.profile.get("exams", []) or [] if e.get("course") == course}
    rows = []
    for c in cur.get("concepts", []):
        tid = m.resolve_id(c.get("topic", ""), rec.renames)
        if tid in rec.topics:
            items = [p for p in map(m.parse_assessed, c.get("assessed", [])) if p and p["exam"]]
            rows.append((tid, c, {p["kind"] for p in items}, items))
    terms = [(p["year"], p["term"].startswith("FA"), p["kind"]) for _, _, _, items in rows for p in items]
    newest = max((t[:2] for t in terms), default=None)
    kinds = {k for y, f, k in terms if (y, f) == newest or k == "FINAL"} | set(dates)
    out = []

    def boss(bid, title, sort, members, date=None):
        full = sum(w * t for _, t, w in members)
        if not full:
            return
        done = sum(w * min(t, rec.state(tid)["level"]) for tid, t, w in members)
        out.append({"id": f"{slug}-{bid}", "title": title, "sort": sort, "xp": BOSS_XP[sort] * min(FIGHT_QUESTIONS, len(members)), "date": date, "health": round(1 - done / full, 4),
                    "open": done / full >= UNLOCK_DAMAGE - 1e-9, "concepts": len(members),
                    "at_target": sum(rec.state(tid)["level"] >= t for tid, t, _ in members),
                    "topics": [tid for tid, _, _ in sorted(members, key=lambda x: (-x[2], x[0]))]})

    for kind in sorted(kinds):
        members = [(tid, c.get("target", 3), m.concept_weight(c, cur, kind)[1]) for tid, c, ks, _ in rows if kind in ks]
        boss(kind.lower(), f"{course} {kind}", "exam", members, dates.get(kind))
    for unit in cur.get("units", []):
        # a concept nobody has assessed yet still belongs to its unit, so it counts a little
        members = [(tid, c.get("target", 3), max(0.25, m.concept_weight(c, cur)[0])) for tid, c, _, _ in rows if c.get("unit") == unit["id"]]
        boss(unit["id"], unit["title"], "unit", members)
    return out


# --------------------------------------------------------------------------------------------- dealing

def cost(item):
    return MINUTES[item["kind"]] + (LEARN_MINUTES if item["level"] == 0 else 0)


def deal(rec, course, minutes):
    """Today's challenges: reviews that are due, for up to half the time, then the next steps up."""
    base, picked, used = foundations(rec, course), [], 0
    due = [it for it in L.queue_due(rec, len(rec.states)) if rec.state(it["topic"])["last"] != rec.today]
    grow = []
    for tid, target, w, _ in rec.concepts(course):
        st = rec.state(tid)
        if st["level"] < target and st["last"] != rec.today and not st["due"] and not st["regain"]:
            weak = len(weak_foundations(rec, base, tid))
            grow.append(((weak, not st["misstep"], -w * (target - st["level"]), tid), rec.item(tid, "grow", target, w)))
    grow = L.interleave([it for key, it in sorted(grow, key=lambda x: x[0]) if key[0] == 0] or
                        [it for _, it in sorted(grow, key=lambda x: x[0])][:MAX_DAILY])

    def take(items, limit):
        nonlocal used
        for it in items:
            if len(picked) < MAX_DAILY and it not in picked and (used + cost(it) <= limit or not picked):
                picked.append(it)
                used += cost(it)

    take(due, minutes / 2)
    take(grow, minutes)
    take(due, minutes)
    return [{"topic": it["topic"], "kind": it["kind"], "aim": it["aim"], "mode": it["mode"], "minutes": cost(it),
             "learn": it["level"] == 0, "why": it["why"]} for it in L.interleave(picked)]


def deal_weekly(rec):
    """One challenge for the week, chosen by the calendar from those the record can support."""
    week_end = L.add_days(rec.today, 7 - L.day(rec.today).isoweekday())
    missteps = sum(1 for st in rec.states.values() if st["misstep"])
    reviews = sum(1 for st in rec.states.values() if st["level"] >= 2 and st["next_review"] and st["next_review"] <= week_end)
    left = days_between(rec.today, week_end) + 1
    goals = {"missteps": min(3, missteps), "reviews": min(5, reviews) if reviews >= 2 else 0, "climb": 2, "calibrate": 10,
             "days": 4 if left >= 5 else 0}
    ready = [name for name in WEEKLY if goals[name]]
    name = ready[L.day(rec.today).isocalendar()[1] % len(ready)]
    return {"type": "weekly", "date": rec.today, "challenge": name, "goal": goals[name]}


class Game:
    """The learner's record and the game log, read fresh, on one day."""

    def __init__(self, folder, today):
        self.folder, self.today = Path(folder), today
        self.rec = L.Record(folder, today)
        self.problems = []
        self.log = read_log(folder, set(self.rec.topics), self.rec.renames, self.problems)
        self.play = replay(valid_events(self.rec), self.log, today)
        self.drills = D.load()

    def entry(self, kind):
        same = (lambda d: iso_week(d) == iso_week(self.today)) if kind == "weekly" else (lambda d: d == self.today)
        return next((e for e in self.log if e["type"] == kind and same(e["date"])), None)

    def can_write(self):
        if self.problems:
            raise GameError("learner/game.jsonl has a problem. Fix it first: " + self.problems[0])
        if self.log and self.log[-1]["date"] > self.today:
            raise GameError(f"The game log already has a line dated {self.log[-1]['date']}, after today.")

    def checkin(self, minutes, course=None):
        self.can_write()
        if self.entry("checkin"):
            raise GameError("You have already checked in today. The challenges stay as dealt.")
        if isinstance(minutes, bool) or not isinstance(minutes, int) or not 5 <= minutes <= 240:
            raise GameError("Minutes must be a whole number from 5 to 240.")
        course = pick_course(self.rec, course)
        new = [{"type": "checkin", "date": self.today, "minutes": minutes, "course": course,
                "daily": deal(self.rec, course, minutes)}]
        if not self.entry("weekly"):
            new.append(deal_weekly(self.rec))
        append_log(self.folder, new, f"game: check-in {self.today}")

    def fight(self, boss_id):
        self.can_write()
        if self.entry("fight"):
            raise GameError("One fight a day. Come back tomorrow.")
        found = next((b for c in courses_of(self.rec) for b in bosses(self.rec, c) if b["id"] == boss_id), None)
        if not found:
            raise GameError(f"There is no boss called {boss_id!r}. python3 scripts/game.py status lists them.")
        if not found["open"]:
            raise GameError(f"{found['title']} is still at {found['health']:.0%} health. It can be fought from {1 - UNLOCK_DAMAGE:.0%}.")
        last = next((f["topics"] for f in reversed(self.play["fights"]) if f["boss"] == boss_id), [])
        fresh = [t for t in found["topics"] if self.rec.state(t)["last"] != self.today]
        topics = sorted(fresh, key=lambda t: t in last)[:FIGHT_QUESTIONS]      # heaviest first, last time's topics at the back
        if len(topics) < min(FIGHT_QUESTIONS, found["concepts"]):
            raise GameError("Too many of its topics were already answered today. Fight it tomorrow.")
        append_log(self.folder, [{"type": "fight", "date": self.today, "boss": boss_id, "title": found["title"], "sort": found["sort"],
                                  "minutes": MINUTES["transfer"] * len(topics), "topics": topics}], f"game: fight {boss_id}")

    # ---- drills: dealt here, marked by scripts/drill.py, recorded like any other answer

    def open_drill(self):
        """Today's drill that has no answer yet, with its question, or None."""
        answered = {e.get("session") for e in self.rec.events}
        for e in reversed(self.log):
            if e["type"] == "drill" and e["date"] == self.today and e["id"] not in answered and e["topic"] in self.drills:
                if e["form"] in self.drills[e["topic"]]:
                    return e, D.question(e["form"], e["seed"])
        return None

    def forms_left(self, tid):
        """The topic's forms not yet dealt today, the longest unseen first."""
        dealt = [e for e in self.log if e["type"] == "drill" and e["topic"] == tid]
        today = {e["form"] for e in dealt if e["date"] == self.today}
        seen = {e["form"]: n for n, e in enumerate(dealt)}
        return sorted((f for f in self.drills.get(tid, []) if f not in today), key=lambda f: seen.get(f, -1))

    def drillable(self, tid):
        """Can a right answer at L2 move this topic today, and is there a form of question left?"""
        st = self.rec.state(tid)
        if st["regain"]:
            moves = st["regain"] == D.AIM and st["last"] != self.today      # a lost level comes back on a later day
        else:
            moves = st["level"] < D.AIM or (st["level"] == D.AIM and st["due"])
        return moves and bool(self.forms_left(tid))

    def drill(self, tid):
        self.can_write()
        if self.open_drill():
            raise GameError("There is a drill open. Answer it first, or say that you do not know.")
        if tid not in self.drills:
            raise GameError("There is no drill on that topic yet. Ask Claude for a question on it.")
        if not self.drillable(tid):
            raise GameError("A drill cannot move that topic today. Each form of question is asked once a day, and a drill goes no further than L2.")
        n = 1 + sum(e["type"] == "drill" and e["date"] == self.today for e in self.log)
        append_log(self.folder, [{"type": "drill", "date": self.today, "id": f"drill-{self.today}-{n}", "topic": tid,
                                  "form": self.forms_left(tid)[0], "seed": random.SystemRandom().randrange(2 ** 31)}], f"game: drill {tid}")

    def answer(self, text, confidence=None):
        """Mark the open drill and record the evidence. text is None for "I do not know"."""
        self.can_write()
        found = self.open_drill()
        if not found:
            raise GameError("There is no drill open.")
        entry, q = found
        if confidence is not None and (isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 100):
            raise GameError("Confidence must be a number from 0 to 100.")
        if text is None:
            shows, misstep, said = 0, None, "Said: I do not know."
        else:
            try:
                x = D.read_number(text)
            except ValueError as err:
                raise GameError(str(err)) from None                         # nothing is recorded for a typing mistake
            shows, misstep = D.mark(q, x)
            said = f"Answered {str(text).strip()}" + (f" {q.unit}." if q.unit else ".")
        right = f"{D.num(q.answer)}{' ' + q.unit if q.unit else ''}"
        event = {"date": self.today, "topic": entry["topic"], "kind": "compute", "aim": D.AIM, "shows": shows, "help": "none",
                 "confidence": None if text is None else confidence, "asked": q.ask, "note": f"{said} The answer is {right}.",
                 "misstep": misstep, "by": f"drill:{entry['form']}", "session": entry["id"]}
        try:
            L.append_events(self.folder, [event], self.today)
        except SystemExit as err:
            raise GameError(str(err)) from None
        after = L.Record(self.folder, self.today)
        L.write_generated(after)
        L.commit(self.folder, f"evidence: {entry['topic']} (drill)")
        return {"topic": entry["topic"], "title": self.rec.topics[entry["topic"]].get("title"), "ask": q.ask, "right": shows >= D.AIM,
                "said": said, "answer": right, "misstep": misstep, "steps": q.steps, "unsure": text is None,
                "level": after.state(entry["topic"])["level"], "was": self.rec.state(entry["topic"])["level"]}

    def questions(self):
        """What is still open today, in the shape of `learner.py next`, so the quiz loop runs unchanged."""
        fight = next((f for f in self.play["fights"] if f["status"] == "open"), None)
        if fight:
            step = (4, "transfer", f"boss fight: {fight['title']}")
            return {"mode": "fight", "boss": fight["title"], "minutes": fight["minutes"],
                    "questions": [self.rec.item(t, "fight", step=step) for t in fight["topics"] if t not in fight["answered"]]}
        checkin = self.entry("checkin")
        rows = daily_state(checkin, self.play["facts"]) if checkin else []
        return {"mode": "daily", "checked_in": bool(checkin),
                "questions": [dict(self.rec.item(c["topic"], c["mode"], step=(c["aim"], c["kind"], c["why"])),
                                   learn=c.get("learn", False), minutes=c["minutes"]) for c in rows if not c["done"]]}

    def state(self, course=None):
        """The whole scoreboard, as plain data for the page."""
        rec, play = self.rec, self.play
        checkin, weekly = self.entry("checkin"), self.entry("weekly")
        course = pick_course(rec, course or (checkin or {}).get("course"))
        base = foundations(rec, course)
        title = lambda t: rec.topics[t].get("title", t) if t else None  # noqa: E731
        concepts = {}
        for tid, target, w, _ in rec.concepts(course):
            st = rec.state(tid)
            aim, kind, why = L.next_step(st)
            concepts[tid] = {"id": tid, "title": title(tid), "level": st["level"], "earned": st["earned"], "target": target,
                             "due": st["due"], "mastered": st["mastered"], "next": f"{kind} at L{aim}", "why": why,
                             "needs": [title(p) for p in weak_foundations(rec, base, tid)] if st["level"] < READY_LEVEL else [],
                             "drill": self.drillable(tid)}
        units = []
        for u in rec.curricula[course].get("units", []):
            mine = [m.resolve_id(c["topic"], rec.renames) for c in rec.curricula[course]["concepts"] if c.get("unit") == u["id"]]
            units.append({"id": u["id"], "title": u["title"], "concepts": [concepts[t] for t in mine if t in concepts]})
        listed = [dict({k: b[k] for k in ("id", "title", "sort", "xp", "date", "health", "open", "concepts", "at_target")},
                       beaten=play["beaten"].get(b["id"])) for b in bosses(rec, course)]
        fight = next((f for f in play["fights"] if f["date"] == self.today), None)
        drill = self.open_drill()

        def task(c):
            """A challenge for the page: with the picture and the tools when it is new, and whether a drill settles it."""
            t = rec.topics[c["topic"]]
            return dict(c, title=title(c["topic"]), picture=t.get("essence") if c.get("learn") else None,
                        tools=t.get("tools", []) if c.get("learn") else [],
                        drill=not c["done"] and (c["kind"], c["aim"]) == ("compute", D.AIM) and self.drillable(c["topic"]))

        return {
            "today": self.today, "handle": rec.profile.get("handle"), "problems": self.problems + rec.problems,
            "rank": rank_of(play["xp"]), "xp_today": sum(p["xp"] for p in play["pay"] if p["date"] == self.today),
            "streak": play["streak"], "due": sum(st["due"] for st in rec.states.values()),
            "courses": courses_of(rec), "course": course,
            "checkin": {"minutes": checkin["minutes"], "course": checkin["course"],
                        "daily": [task(c) for c in daily_state(checkin, play["facts"])]} if checkin else None,
            "drill": {"id": drill[0]["id"], "topic": drill[0]["topic"], "title": title(drill[0]["topic"]), "ask": drill[1].ask,
                      "unit": drill[1].unit} if drill else None,
            "weekly": weekly_state(weekly, play["facts"]) if weekly else None,
            "fight": dict({k: fight[k] for k in ("boss", "title", "minutes", "points", "need", "total", "status")},
                          questions=[{"title": title(t), "points": fight["answered"].get(t)} for t in fight["topics"]]) if fight else None,
            "bosses": listed, "units": units,
            "recent": [dict(p, title=title(p["topic"])) for p in by_answer(play["pay"], 8)],
        }


# ------------------------------------------------------------------------------------------ the server

class Handler(BaseHTTPRequestHandler):
    """Serves the page, the map and the tools, and a few small endpoints, to this machine only."""
    folder, fixed_today, lock = None, None, threading.Lock()

    def log_message(self, *args):
        pass

    def today(self):
        return self.fixed_today or datetime.date.today().isoformat()

    def send(self, code, body, kind="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def trusted(self):
        # another website open in the same browser must not be able to read the record or write to it
        port = self.server.server_address[1]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in hosts and (origin is None or origin in {"http://" + h for h in hosts})

    def reply(self, work):
        try:
            with self.lock:
                self.send(200, work())
        except GameError as err:
            self.send(409, {"error": str(err)})

    def do_GET(self):
        if not self.trusted():
            return self.send(403, {"error": "This page only answers to this machine."})
        url = urlparse(self.path)
        if url.path == "/api/state":
            course = parse_qs(url.query).get("course", [None])[0]
            return self.reply(lambda: Game(self.folder, self.today()).state(course))
        path = unquote(url.path).lstrip("/") or "game.html"
        file = (m.ROOT / path).resolve()
        if path == "learner/levels.js":
            file = Path(self.folder).resolve() / "levels.js"
        elif path not in ("game.html", "index.html") and not (
                file.suffix == ".html" and m.ROOT in file.parents and file.relative_to(m.ROOT).parts[0] in m.TOP_FOLDERS):
            return self.send(404, {"error": "Not found."})
        if not file.is_file():
            return self.send(404, {"error": "Not found."})
        self.send(200, file.read_bytes(), ("text/javascript" if file.suffix == ".js" else "text/html") + "; charset=utf-8")

    def do_POST(self):
        if not self.trusted() or self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.send(403, {"error": "This page only answers to this machine."})
        try:
            size = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(size)) if 0 < size <= 4096 else {}
        except ValueError:
            body = None
        if not isinstance(body, dict):
            return self.send(400, {"error": "The request was not a JSON object."})

        def work():
            game, result = Game(self.folder, self.today()), None
            if self.path == "/api/checkin":
                game.checkin(body.get("minutes"), body.get("course"))
            elif self.path == "/api/fight":
                game.fight(body.get("boss"))
            elif self.path == "/api/drill":
                game.drill(body.get("topic"))
            elif self.path == "/api/answer":
                if not isinstance(body.get("text"), (str, type(None))):
                    raise GameError("The answer must be text.")
                result = game.answer(body.get("text"), body.get("confidence"))
            else:
                raise GameError("There is no such action.")
            return dict(Game(self.folder, self.today()).state(body.get("course")), **({"result": result} if result else {}))
        self.reply(work)


def cmd_play(args, folder):
    Handler.folder, Handler.fixed_today = folder, args.fixed_today
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        sys.exit(f"Port {args.port} is in use, perhaps by a game that is already open: http://127.0.0.1:{args.port}/ "
                 f"To start another, add --port {args.port + 1}.")
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"The game is at {url} (this machine only). Stop it with Ctrl-C.", flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


# -------------------------------------------------------------------------------------- the other commands

def cmd_status(args, folder):
    s = Game(folder, args.today).state(args.course)
    r, k = s["rank"], s["streak"]
    print(f"Rank {r['rank']}: {r['xp']} XP, {r['size'] - r['into']} to rank {r['rank'] + 1}. Today: {s['xp_today']} XP.")
    print(f"Streak: {k['days']} days (best {k['best']})." + (" Answer one question today to keep it." if k["last_chance"] else ""))
    if s["checkin"]:
        print(f"\nToday's challenges ({s['checkin']['minutes']} minutes, {s['checkin']['course']}):")
        for c in s["checkin"]["daily"]:
            print(f"  [{'x' if c['done'] else ' '}] {c['title']}: {'learn it, then ' if c.get('learn') else ''}{c['kind']} at L{c['aim']}, {c['minutes']} min")
    else:
        print("\nNot checked in today: python3 scripts/game.py checkin --minutes 30")
    if s["weekly"]:
        w = s["weekly"]
        print(f"This week: {w['text']} ({w['have']} of {w['goal']}{', done' if w['done'] else ', until ' + w['ends']}).")
    if s["fight"]:
        f = s["fight"]
        print(f"\nFight: {f['title']}, {f['points']} of {f['total']} points, {f['need']} to win ({f['status']}).")
    print(f"\n{s['course']} bosses:")
    for b in s["bosses"]:
        note = f"beaten {b['beaten']}" if b["beaten"] else "can be fought" if b["open"] else "locked until 50%"
        print(f"  {b['health']:4.0%}  {b['title']}  ({b['id']}, {note})")
    for text in s["problems"]:
        print("  ERROR    " + text)


def cmd_checkin(args, folder):
    Game(folder, args.today).checkin(args.minutes, args.course)
    cmd_status(args, folder)


def cmd_fight(args, folder):
    Game(folder, args.today).fight(args.boss)
    f = Game(folder, args.today).state()["fight"]
    print(f"{f['title']}: {len(f['questions'])} transfer problems, {f['minutes']} minutes, no help. {f['need']} of {f['total']} points wins.")


def cmd_drill(args, folder):
    Game(folder, args.today).drill(args.topic)
    print(Game(folder, args.today).open_drill()[1].ask)


def cmd_answer(args, folder):
    r = Game(folder, args.today).answer(None if args.text == "?" else args.text, args.confidence)
    print(("Right. " if r["right"] else "Not right. ") + (r["misstep"] + " " if r["misstep"] else "") + f"The answer is {r['answer']}.")
    print(r["steps"])
    print(f"{r['topic']}: L{r['level']}.")


def cmd_questions(args, folder):
    print(json.dumps(dict({"today": args.today}, **Game(folder, args.today).questions()), indent=1, ensure_ascii=False))


def cmd_check(args, folder):
    problems = Game(folder, args.today).problems
    for text in problems:
        print("  ERROR    " + text)
    print("The game log is valid." if not problems else f"{len(problems)} problem(s).")
    return 1 if problems else 0


def cmd_selftest(args, folder):
    def ev(date, kind, aim, shows, help_="none", topic="t", **more):
        return dict({"date": date, "topic": topic, "kind": kind, "aim": aim, "shows": shows, "help": help_}, **more)

    def xp(events, log=(), today="2026-01-31"):
        return replay(events, list(log), today)["xp"]

    def run(days, today):
        return streak([{"date": d, "unaided": True} for d in days], today)["days"]

    d1, d2 = "2026-01-05", "2026-01-06"                                   # a Monday and a Tuesday
    one = [ev(d1, "compute", 2, 2)]
    l2 = one * 2
    l3 = [ev(d1, "predict", 3, 3), ev(d2, "predict", 3, 3), ev(d2, "explain", 3, 3)]
    daily = {"type": "checkin", "date": d1, "daily": [{"topic": "t", "kind": "compute", "aim": 2}]}
    weekly = {"type": "weekly", "date": d1, "challenge": "calibrate", "goal": 2}
    fight = {"type": "fight", "date": d1, "boss": "b", "sort": "unit", "topics": ["a", "b", "c", "d", "e"]}

    def hits(*shows, help_="none"):
        return [ev(d1, "transfer", 4, s, help_, topic=t) for t, s in zip("abcde", shows)]

    def result(events, today):
        return replay(events, [fight], today)["fights"][0]["status"]

    cases = [
        ("a self-rating pays nothing", xp([{"date": d1, "topic": "t", "kind": "self", "shows": 4}]), 0),
        ("checking in pays nothing", xp([], [daily, weekly]), 0),
        ("a first right answer pays the answer and the first", xp(one), 20),
        ("two answers reach L2, which pays once", xp(l2), 20 + 10 + 50),
        ("a third the same day pays a quarter", xp(l2 + one) - xp(l2), 3),
        ("an easy question on a settled topic pays a quarter", xp(l3 + [ev("2026-01-07", "compute", 2, 2)]) - xp(l3), 3),
        ("an honest miss still pays a little", xp([ev(d1, "transfer", 4, 1)]), 4 + 10),
        ("a hinted answer pays half", xp([ev(d1, "compute", 2, 2, "hint")]), 5 + 10),
        ("a passed review pays the bonus", xp(l3 + [ev("2026-01-09", "predict", 3, 3)]) - xp(l3), 20 + 15),
        ("losing a level and winning it back does not pay the level again",
         xp(l3 + [ev("2026-01-07", "predict", 3, 1), ev("2026-01-08", "predict", 3, 3)]) - xp(l3), 1 + 20 + 15),
        ("right and sure beats right and unsure", confidence_xp(ev(d1, "compute", 2, 2, confidence=90), 1) >
         confidence_xp(ev(d1, "compute", 2, 2, confidence=40), 1), True),
        ("wrong and sure pays less than wrong and unsure", confidence_xp(ev(d1, "predict", 3, 1, confidence=90), 1) <
         confidence_xp(ev(d1, "predict", 3, 1, confidence=20), 1), True),
        ("a matching answer completes a daily challenge", xp(one, [daily]) - xp(one), 15 + 25),
        ("a hinted answer does not", replay([ev(d1, "compute", 2, 2, "hint")], [daily], d1)["xp"], 15),
        ("an answer on another day does not", xp([ev(d2, "compute", 2, 2)], [daily]), 20),
        ("one answer settles one challenge", sum(c["done"] for c in daily_state(dict(daily, daily=daily["daily"] * 2), replay_answers(one)[0])), 1),
        ("a weekly challenge pays when its count is reached",
         [p["what"] for p in replay([ev(d1, "compute", 2, 2, confidence=50), ev(d2, "compute", 2, 2, confidence=50)], [weekly], d2)["pay"]].count("weekly challenge"), 1),
        ("next week's answers do not count toward it", weekly_state(weekly, replay_answers([ev("2026-01-12", "compute", 2, 2, confidence=50)])[0])["have"], 0),
        ("14 of 20 wins a fight", result(hits(3, 3, 3, 3, 2), d1), "won"),
        ("13 of 20 does not", result(hits(3, 3, 3, 2, 2), d1), "lost"),
        ("a fight with answers missing is open that day", result(hits(4, 4, 4), d1), "open"),
        ("and over the next", result(hits(4, 4, 4), d2), "lost"),
        ("hinted answers score nothing in a fight", result(hits(4, 4, 4, 4, 4, help_="hint"), d1), "lost"),
        ("a boss pays once", [p["what"] for p in replay(hits(4, 4, 4, 4, 4) + [dict(e, date=d2) for e in hits(4, 4, 4, 4, 4)],
                                                      [fight, dict(fight, date=d2)], d2)["pay"]].count("beat b"), 1),
        ("a streak forgives one missed day", run([d1, "2026-01-07"], "2026-01-08"), 2),
        ("two missed days end it", run([d1, "2026-01-08"], "2026-01-08"), 1),
        ("a streak left alone runs out", run([d1, d2], "2026-01-09"), 0),
        ("rank 2 starts at 100 XP", (rank_of(99)["rank"], rank_of(100)["rank"], rank_of(299)["rank"], rank_of(300)["rank"]), (1, 2, 2, 3)),
    ]

    # the parts that read the repo, on an empty record in a temporary folder
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        course = next((c["course"] for c in m.load_curricula([]) if c.get("concepts") and c.get("units")), None)
        if course:
            (tmp / "profile.md").write_text("```json\n" + json.dumps({"schema": 1, "handle": "test", "started": d1, "courses": {course: "now"}}) + "\n```\n", encoding="utf-8")
            (tmp / "evidence.jsonl").write_text("", encoding="utf-8")
            Game(tmp, d1).checkin(60)
            g = Game(tmp, d1)
            dealt = g.entry("checkin")["daily"]
            base = foundations(g.rec, course)
            cases += [
                ("a check-in deals challenges that fit the time", bool(dealt) and sum(c["minutes"] for c in dealt) <= 60, True),
                ("a new learner starts on concepts with no foundations in the course", all(not base[c["topic"]] for c in dealt), True),
                ("the questions left are the ones dealt", [q["topic"] for q in g.questions()["questions"]], [c["topic"] for c in dealt]),
                ("the log it writes is valid", g.problems, []),
                ("a boss starts at full health", {b["health"] for b in g.state()["bosses"]}, {1.0}),
            ]
            for name, act in (("a second check-in is refused", lambda: g.checkin(60)),
                              ("a boss at full health cannot be fought", lambda: g.fight(g.state()["bosses"][0]["id"]))):
                try:
                    act()
                    cases.append((name, "allowed", "refused"))
                except GameError:
                    cases.append((name, "refused", "refused"))
            (tmp / "evidence.jsonl").write_text("".join(json.dumps(dict(ev(d1, c["kind"], c["aim"], c["aim"], topic=c["topic"]), asked="q", note="n")) + "\n" for c in dealt), encoding="utf-8")
            cases.append(("answering them all completes the day", [c["done"] for c in Game(tmp, d1).state()["checkin"]["daily"]], [True] * len(dealt)))

    # drills, on another empty record
    topic = next(iter(D.load()), None)
    if topic:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "profile.md").write_text("```json\n" + json.dumps({"schema": 1, "handle": "test", "started": d1, "courses": {}}) + "\n```\n", encoding="utf-8")
            (tmp / "evidence.jsonl").write_text("", encoding="utf-8")

            def refused(act):
                try:
                    act()
                except GameError:
                    return "refused"
                return "allowed"

            def level(day):
                return Game(tmp, day).rec.state(topic)["level"]

            def play(day, right=True):
                Game(tmp, day).drill(topic)
                g = Game(tmp, day)
                return g.answer(repr(g.open_drill()[1].answer) if right else None, 80)

            Game(tmp, d1).drill(topic)
            g = Game(tmp, d1)
            cases += [
                ("a second drill waits for the first", refused(lambda: g.drill(topic)), "refused"),
                ("a typing mistake is refused", refused(lambda: g.answer("three")), "refused"),
                ("and records nothing", len(Game(tmp, d1).rec.events), 0),
                ("the same question is there after a reload", Game(tmp, d1).open_drill()[1].ask, g.open_drill()[1].ask),
                ("a right number shows L2", (g.answer(repr(g.open_drill()[1].answer), 80)["right"], level(d1)), (True, 1)),
            ]
            forms = {e["form"] for e in Game(tmp, d1).log}
            play(d1)
            cases += [
                ("two right answers, to two forms of question, make L2", (level(d1), len({e["form"] for e in Game(tmp, d1).log} - forms)), (2, 1)),
                ("a drill goes no further than L2", refused(lambda: Game(tmp, d1).drill(topic)), "refused"),
                ("and is refused before the review is due", refused(lambda: Game(tmp, d2).drill(topic)), "refused"),
                ("a drill passes the review when it is due", (play("2026-01-08")["level"], replay(valid_events(Game(tmp, "2026-01-08").rec), [], "2026-01-08")["facts"][-1]["review"]), (2, True)),
                ("not knowing at a review costs the level", play("2026-01-15", right=False)["level"], 1),
                ("which a drill cannot win back the same day", refused(lambda: Game(tmp, "2026-01-15").drill(topic)), "refused"),
                ("but can the next", play("2026-01-16")["level"], 2),
                ("the record and the log it leaves are valid", (Game(tmp, "2026-01-16").problems, L.read_events(tmp, []) and Game(tmp, "2026-01-16").rec.problems), ([], [])),
            ]

    failed = [f"{name}: got {got!r}, expected {want!r}" for name, got, want in cases if got != want]
    for line in failed:
        print("  FAIL  " + line)
    print(f"{len(cases) - len(failed)} of {len(cases)} game-rule scenarios pass.")
    return 1 if failed else 0


def main():
    p = argparse.ArgumentParser(description="The game. See docs/game.md.")
    p.add_argument("--dir", help="the record's folder (default: learner/, or $MOMENTOS_LEARNER)")
    p.add_argument("--today", help="pretend today is this date, YYYY-MM-DD (for testing)")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("play"); s.add_argument("--port", type=int, default=PORT); s.add_argument("--no-open", action="store_true")
    s = sub.add_parser("status"); s.add_argument("--course")
    s = sub.add_parser("checkin"); s.add_argument("--minutes", type=int, default=30); s.add_argument("--course")
    s = sub.add_parser("fight"); s.add_argument("boss")
    s = sub.add_parser("drill"); s.add_argument("topic")
    s = sub.add_parser("answer"); s.add_argument("text", help='the answer, or "?" for "I do not know"'); s.add_argument("--confidence", type=float)
    for name in ("questions", "check", "selftest"):
        sub.add_parser(name)
    args = p.parse_args()
    if args.today and not L.is_date(args.today):
        sys.exit("--today must be YYYY-MM-DD.")
    args.fixed_today, args.today = args.today, args.today or datetime.date.today().isoformat()
    folder = Path(args.dir or os.environ.get("MOMENTOS_LEARNER") or m.ROOT / "learner")
    if args.command != "selftest":
        L.need_record(folder)
    commands = {"play": cmd_play, "status": cmd_status, "checkin": cmd_checkin, "fight": cmd_fight, "drill": cmd_drill, "answer": cmd_answer,
                "questions": cmd_questions, "check": cmd_check, "selftest": cmd_selftest}
    try:
        return commands[args.command](args, folder) or 0
    except GameError as err:
        sys.exit(str(err))


if __name__ == "__main__":
    sys.exit(main())

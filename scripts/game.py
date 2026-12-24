#!/usr/bin/env python3
"""The game: XP, rank, challenges, badges and boss fights, computed from the learner's evidence. This is also its server.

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
answer per line. learner/game.jsonl says what the game dealt and what the page saw: a check-in, a challenge, a fight, a
drill, a sheet, a rung of its ladder. It has no field for a result. Everything on the scoreboard is worked out from the
two, the same way every time, so no model ever awards a point. The rules are in docs/game.md.

The parts: gamebase.py (the log, the courses), quests.py (challenges and badges, from the tables in game/), sheet.py (paper
sheets), drill.py (drills), and this file (XP, bosses, the state of the page, the server). Standard library only.
"""

import argparse
import datetime
import http.client
import json
import math
import os
import random
import re
import sys
import tempfile
import threading
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drill as D  # noqa: E402
import foundations as F  # noqa: E402
import gamebase as B  # noqa: E402
import learner as L  # noqa: E402
import momentos as m  # noqa: E402
import quests as Q  # noqa: E402
import ranked as R  # noqa: E402
import sheet as S  # noqa: E402
from gamebase import GameError, courses_of, days_between, foundations, iso_week, pick_course, rounded, valid_events, weak_foundations  # noqa: E402

PORT = 8127
PAGE = m.ROOT / "game" / "page"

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
DAILY_XP, DAILY_ALL_XP = 15, 25
WEEKLY_XP, WEEKLY_ALL_XP = 60, 60
SHEET_XP, SHEET_MINUTES = 25, 30                  # a sheet of this many minutes or more, graded to the last part
EXAM_XP = 200                                     # times the share of the points, the first time a past exam is sat
SETTLED_XP = 25                                   # a question that beat the learner once, and not the second time
BOSS_XP = {"unit": 40, "exam": 100}               # per problem, the first time a boss is beaten

MAX_REST = 1                                      # missed days in a row that a streak survives
FIGHT_QUESTIONS, FIGHT_POINTS, FIGHT_PASS = 5, 4, 0.7
UNLOCK_DAMAGE = 0.5                               # a boss can be fought once its health is down to half
CALENDAR_DAYS = 26 * 7                            # how far back the page's calendar goes
DAY_MINUTES = 30                                  # a check-in, when nobody says how long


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


def answered_by(e):
    """Who asked: a drill, a paper sheet, or Claude."""
    return "drill" if str(e.get("by", "")).startswith("drill:") else "sheet" if str(e.get("session", "")).startswith("sheet-") else "claude"


def good_call(e):
    """Was the stated confidence right? Sure and passed, or unsure and short. An empty answer is no call."""
    outcome = 1.0 if e["shows"] >= e["aim"] else 0.5 if e["shows"] == e["aim"] - 1 else 0.0
    return e["shows"] >= 1 and abs(e["confidence"] / 100 - outcome) <= Q.GOOD_CALL + 1e-9


def replay_answers(events, area=None, keystones=()):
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
                "sure": unaided and e.get("confidence") is not None, "area": area(tid) if area else None, "by": answered_by(e),
                "review": before["due"] and unaided and e["aim"] >= held and e["shows"] >= held,
                "regained": bool(before["regain"]) and after["level"] > held,
                "mended": bool(before["misstep"]) and not after["misstep"], "climbed": [], "first": not any(p["kind"] != "self" for p in prior),
                "keystone": tid in keystones}
        fact["call"] = fact["sure"] and good_call(e)

        def add(xp, what):
            if xp > 0:
                pay.append({"date": date, "topic": tid, "xp": xp, "what": what, "answer": number})

        today = sum(1 for p in prior if p["date"] == date and p.get("aim") == e["aim"])
        settled = e["aim"] <= held and not before["due"] and not before["regain"]
        share = GRIND_SHARE if settled or today >= SAME_DAY_FULL else 1.0
        help_note = {"none": "", "hint": ", after a hint", "worked": ", after the method was shown"}[e.get("help", "none")]
        add(answer_xp(e, share), f"{e['kind']} at L{e['aim']}, showed L{e['shows']}{help_note}")
        if fact["sure"] and e["shows"] >= 1:
            add(confidence_xp(e, share), f"said {e['confidence']:g}% sure")
        if fact["first"]:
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


def replay(events, log, today, area=None, units=None, exams=(), keystones=()):
    """Everything the scoreboard needs from the two logs. units: a function from the facts to (date, unit) of each cleared unit."""
    facts, pay = replay_answers(events, area, keystones)
    sheets, sat, beaten = S.sheets_of(log, events), set(), {}
    fights = [fight_state(e, facts, today) for e in log if e["type"] == "fight"]
    world = Q.World(facts, sheets, fights, units(facts) if units else (), exams, today)

    def add(date, xp, what, topic=None):
        if xp > 0:
            pay.append({"date": date, "topic": topic, "xp": xp, "what": what})

    for s in sheets:
        for q in s["questions"]:
            if q["better"]:
                add(s["handed"], SETTLED_XP, f"settled {q['question']}")
        if s["status"] != "graded":
            continue
        if s["minutes"] >= SHEET_MINUTES:
            add(s["handed"], SHEET_XP, "a whole sheet, graded")
        paper = s["questions"][0]["source"]
        if s["mode"] == "exam" and paper not in sat:
            sat.add(paper)
            add(s["handed"], rounded(EXAM_XP * s["share"]), f"sat {paper}: {s['share']:.0%}")
    for f in fights:
        if f["status"] == "won" and f["boss"] not in beaten:
            beaten[f["boss"]] = f["date"]
            add(f["date"], BOSS_XP[f["sort"]] * len(f["topics"]), f"beat {f.get('title', f['boss'])}")
    for entry in (e for e in log if e["type"] == "checkin"):
        rows = Q.day_state(entry, world)
        for c in rows:
            if c["done"]:
                add(entry["date"], DAILY_XP, "daily challenge", c.get("topic"))
        if rows and all(c["done"] for c in rows):
            add(entry["date"], DAILY_ALL_XP, "every challenge of the day")
            world.sweeps.append(entry["date"])
    weeks = {}
    for entry in (e for e in log if e["type"] == "weekly"):
        weeks.setdefault(iso_week(entry["date"]), []).append(Q.week_state(entry, world))
    for rows in weeks.values():
        for w in rows:
            if w["done"]:
                add(w["done_on"], WEEKLY_XP, f"weekly challenge: {w['name']}")
        if all(w["done"] for w in rows) and {w["group"] for w in rows} >= set(Q.GROUPS["weekly"]):
            last = max(w["done_on"] for w in rows)
            add(last, WEEKLY_ALL_XP, "every challenge of the week")
            world.weeks.append(last)
    pay.sort(key=lambda p: p["date"])
    return {"facts": facts, "pay": pay, "xp": sum(p["xp"] for p in pay), "fights": fights, "beaten": beaten, "sheets": sheets, "world": world,
            "weeks": weeks, "badges": Q.badge_state(world), "streak": streak(facts, today)}


def cleared_units(rec, facts):
    """(date, unit) for every unit of the learner's courses whose topics have all reached their targets."""
    first, out = {}, []
    for f in facts:
        for level in f["climbed"]:
            first.setdefault((f["topic"], level), f["date"])
    for course in courses_of(rec):
        for unit in rec.curricula[course].get("units", []):
            rows = [(m.resolve_id(c.get("topic", ""), rec.renames), c.get("target", 3)) for c in rec.curricula[course]["concepts"] if c.get("unit") == unit["id"]]
            dates = [first.get(row) for row in rows if row[0] in rec.topics]
            if dates and all(dates):
                out.append((max(dates), f"{m.course_slug(course)}-{unit['id']}"))
    return out


def real_exams(rec):
    """(date, share, name) for the exams in the profile that have a score, in percent."""
    return [(e["date"], e["score"] / 100, f"{e.get('course')} {e.get('name')}") for e in rec.profile.get("exams", []) or []
            if isinstance(e, dict) and B.amount(e.get("score")) and L.is_date(e.get("date", "")) and e["date"] <= rec.today]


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
                    "topics": [tid for tid, _, _ in sorted(members, key=lambda x: (-x[2], x[0]))],
                    "wall": [[tid, round(1 - min(t, rec.state(tid)["level"]) / t, 2)] for tid, t, _ in sorted(members, key=lambda x: (-x[2], x[0]))]})

    for kind in sorted(kinds):
        members = [(tid, c.get("target", 3), m.concept_weight(c, cur, kind)[1]) for tid, c, ks, _ in rows if kind in ks]
        boss(kind.lower(), f"{course} {kind}", "exam", members, dates.get(kind))
    for unit in cur.get("units", []):
        # a concept nobody has assessed yet still belongs to its unit, so it counts a little
        members = [(tid, c.get("target", 3), max(0.25, m.concept_weight(c, cur)[0])) for tid, c, _, _ in rows if c.get("unit") == unit["id"]]
        boss(unit["id"], unit["title"], "unit", members)
    return out


def fits_a_day(minutes):
    """Whether a check-in can be made for so many minutes."""
    return B.whole(minutes, 5) and minutes <= 240


class Game:
    """The learner's record and the game log, read fresh, on one day."""

    def __init__(self, folder, today):
        self.folder, self.today = Path(folder), today
        self.rec = rec = L.Record(folder, today)
        self.problems = []
        self.log = B.read_log(folder, set(rec.topics), rec.renames, Q.names(), self.problems)
        self.events = valid_events(rec)
        self.replayed = replay(self.events, self.log, today, lambda t: B.area_of(rec, t), lambda facts: cleared_units(rec, facts), real_exams(rec), B.keystones(rec))
        self.sheets, self.stands = self.replayed["sheets"], {}
        self.drills = D.load()

    def entry(self, kind):
        return next((e for e in self.log if e["type"] == kind and e["date"] == self.today), None)

    def this_week(self):
        return self.replayed["weeks"].get(iso_week(self.today), [])

    def can_write(self):
        if self.problems:
            raise GameError("learner/game.jsonl has a problem. Fix it first: " + self.problems[0])
        if self.log and self.log[-1]["date"] > self.today:
            raise GameError(f"The game log already has a line dated {self.log[-1]['date']}, after today.")

    def checkin(self, minutes, course=None):
        self.can_write()
        if self.entry("checkin"):
            raise GameError("You have already checked in today. The challenges stay as dealt.")
        if not fits_a_day(minutes):
            raise GameError("Minutes must be a whole number from 5 to 240.")
        B.append_log(self.folder, self.new_day(minutes, pick_course(self.rec, course)), f"game: check-in {self.today}")

    def new_day(self, minutes, course):
        """The log's lines for a check-in: the challenges of the day, and those that the week does not have yet."""
        questions = S.pool(self.rec, course)
        kept = S.reserved(self.rec, questions, self.sheets)
        free = [q for q in questions.values() if q["source"] not in kept]
        deck = Q.Deck(self.rec, course, self.log, paper=len(free), terms=len({q["term"] for q in free}),
                      rematches=len(S.beaten_by(self.sheets, self.today)), drillable=self.drillable, world=self.replayed["world"])
        new = [{"type": "checkin", "date": self.today, "minutes": minutes, "course": course, "daily": Q.deal_day(deck, minutes)}]
        return new + Q.deal_week(deck, {w["group"] for w in self.this_week()})

    def fight(self, boss_id):
        self.can_write()
        if self.entry("fight"):
            raise GameError("One fight a day. Come back tomorrow.")
        found = next((b for c in courses_of(self.rec) for b in bosses(self.rec, c) if b["id"] == boss_id), None)
        if not found:
            raise GameError(f"There is no boss called {boss_id!r}. python3 scripts/game.py status lists them.")
        if not found["open"]:
            raise GameError(f"{found['title']} is still at {found['health']:.0%} health. It can be fought from {1 - UNLOCK_DAMAGE:.0%}.")
        last = next((f["topics"] for f in reversed(self.replayed["fights"]) if f["boss"] == boss_id), [])
        fresh = [t for t in found["topics"] if self.rec.state(t)["last"] != self.today]
        topics = sorted(fresh, key=lambda t: t in last)[:FIGHT_QUESTIONS]      # heaviest first, last time's topics at the back
        if len(topics) < min(FIGHT_QUESTIONS, found["concepts"]):
            raise GameError("Too many of its topics were already answered today. Fight it tomorrow.")
        B.append_log(self.folder, [{"type": "fight", "date": self.today, "boss": boss_id, "title": found["title"], "sort": found["sort"],
                                    "minutes": Q.MINUTES["transfer"] * len(topics), "topics": topics}], f"game: fight {boss_id}")

    # ---- paper sheets: dealt here, and everything the page sees while one is worked. The rules are in sheet.py and ranked.py

    def standing(self, course):
        """Where the learner stands in the ranked questions of a course."""
        if course not in self.stands:
            self.stands[course] = R.Standing(self.rec, self.folder, course, self.sheets, self.events)
        return self.stands[course]

    def ranked_line(self, course, before):
        """What the ranked number of a course is now, and what it was in an earlier state of the game."""
        now, was = self.standing(course).state(), before.standing(course).state()
        if now["number"] is None:
            return f"Ranked: {now['placed']} of the {now['place']} questions that place the learner have a result."
        best = R.words(now["best"]) if now["best"] else ""
        return (f"Ranked: {now['number']:g} of 100, {R.words(now['tier'])}" + ("" if was["number"] is None else f". It was {was['number']:g}" + (", by the learner's count" if was["counted"] else ""))
                + (f". Best tier: {best}" + (", new" if not was["best"] or was["best"]["from"] < now["best"]["from"] else "") if best else "") + ".")

    def view(self, s):
        """A sheet for the page. A ranked one says what each question did to the number."""
        seen = S.view(self.rec, self.folder, s)
        return self.standing(s["course"]).dress(seen) if s["mode"] == "ranked" and s["course"] in self.rec.curricula else seen

    def new_sheet(self, course, minutes, sorts=None, unit=None, topic=None, exam=None, mode=None, ready=False):
        """The log's line for a new sheet. Raises GameError when there is none to be had."""
        if mode not in (None, "practice", "ranked"):
            raise GameError("A sheet is dealt for practice or ranked. A whole paper is dealt by its name.")
        if mode == "ranked":
            if sorts or unit or topic or exam:
                raise GameError("A ranked sheet draws its own questions. Only its length can be chosen.")
            return self.standing(course).deal(minutes)
        return S.deal(self.rec, self.sheets, self.folder, course, minutes, sorts, unit, topic, exam, ready)

    def deal_sheet(self, course=None, minutes=50, sorts=None, unit=None, topic=None, exam=None, mode=None):
        self.can_write()
        if exam and not course:
            course = next((c for c in courses_of(self.rec) if str(exam).startswith(c + " ")), None)
        entry = self.new_sheet(pick_course(self.rec, course), minutes, sorts, unit, topic, exam, mode)
        B.append_log(self.folder, [entry], f"game: {entry['id']}")

    def play(self, minutes, course=None, mode=None):
        """The Play button: one press, one sheet, from the shelf when that holds enough. A day without a check-in gets one, as long as
        the last. With a sheet open nothing is dealt: the page goes to that one."""
        self.can_write()
        if any(s["status"] == "open" for s in self.sheets):
            return
        course = pick_course(self.rec, course)
        new = [self.new_sheet(course, minutes, mode=mode, ready=True)]       # first, so that nothing is written when there is nothing to deal
        if not self.entry("checkin"):
            last = next((e.get("minutes") for e in reversed(self.log) if e["type"] == "checkin"), None)
            new = self.new_day(last if fits_a_day(last) else DAY_MINUTES, course) + new
        B.append_log(self.folder, new, f"game: {new[-1]['id']}")

    def part_in_hand(self, sheet_id, question, part=None, status=("open",)):
        self.can_write()
        s = next((s for s in self.sheets if s["id"] == sheet_id), None)
        if not s:
            raise GameError("There is no such sheet.")
        if s["status"] not in status:
            raise GameError("That sheet is " + {"open": "still open", "handed": "handed in", "graded": "graded", "closed": "put away"}[s["status"]] + ".")
        q = next((q for q in s["questions"] if q["question"] == question), None) if question else None
        p = next((p for p in q["parts"] if p["part"] == part), None) if q and part is not None else None
        if question and not q or part is not None and not p:
            raise GameError("That question is not on the sheet.")
        return s, q, p

    def note(self, kind, s, q=None, p=None, **more):
        """One line about a sheet, for the log."""
        B.append_log(self.folder, [dict({"type": kind, "date": self.today, "sheet": s["id"]}, **({"question": q["question"]} if q else {}),
                                        **({"part": p["part"]} if p else {}), **more)])

    def open_rung(self, sheet_id, question, part, rung):
        s, q, p = self.part_in_hand(sheet_id, question, part, ("open", "handed"))
        if s["mode"] == "exam" and s["status"] == "open":
            raise GameError("The ladder stays closed until the paper is handed in.")
        if s["mode"] == "ranked" and s["status"] == "open" and not p["locked"]:
            raise GameError("In a ranked question the ladder opens once the answer is locked.")
        there = next(x for x in S.view(self.rec, self.folder, s)["questions"][q["n"] - 1]["parts"] if x["part"] == part)
        if rung not in there["steps"]:
            raise GameError("That rung has not been written yet. Ask Claude for the ladder of this sheet.")
        if rung in there["opened"]:
            return
        if rung != there["next"]:
            raise GameError(f"One rung at a time. The next one is the {there['next']}.")
        self.note("rung", s, q, p, rung=rung)

    def lock(self, sheet_id, question, part, confidence=None):
        s, q, p = self.part_in_hand(sheet_id, question, part)
        if p["locked"]:
            raise GameError("That answer is locked already.")
        if confidence is not None and (not B.amount(confidence) or confidence > 100):
            raise GameError("Confidence must be a number from 0 to 100.")
        self.note("lock", s, q, p, confidence=confidence)

    def mark(self, sheet_id, question, part, mark):
        """What the learner says of a locked answer. A claim: only the ranked number reads it, and only until the grade is there."""
        s, q, p = self.part_in_hand(sheet_id, question, part, ("open", "handed"))
        if not p:
            raise GameError("Say which part.")
        if mark not in list(B.MARKS):
            raise GameError(f"A mark is one of: {', '.join(B.MARKS)}.")
        if p["part"] == "twist":
            raise GameError("A twist has no mark. The grade says how it went.")
        if p["result"] or p["blank"]:
            raise GameError("That part has its grade already.")
        if s["mode"] == "exam" and not s["handed"]:
            raise GameError("The answers stay closed until the paper is handed in.")
        if not p["locked"] and not s["handed"]:
            raise GameError("Lock the answer first.")
        there = next(x for x in S.view(self.rec, self.folder, s)["questions"][q["n"] - 1]["parts"] if x["part"] == part)
        if not there["answer"]:
            raise GameError("The answer to that part has not been written yet. Claude writes it with the ladder, or grades your work.")
        if mark != p["mark"]:
            self.note("mark", s, q, p, mark=mark)

    def lap(self, sheet_id, question, seconds):
        s, q, _ = self.part_in_hand(sheet_id, question)
        if not B.whole(seconds, 1) or seconds > 4 * 3600:
            raise GameError("A lap is a whole number of seconds, up to four hours.")
        self.note("lap", s, q, seconds=seconds)

    def hand_in(self, sheet_id):
        s, _, _ = self.part_in_hand(sheet_id, None)
        self.note("handin", s)
        L.commit(self.folder, f"game: {sheet_id} handed in")

    def close_sheet(self, sheet_id):
        s, _, _ = self.part_in_hand(sheet_id, None, status=("open", "handed"))
        self.note("close", s)
        L.commit(self.folder, f"game: {sheet_id} put away")

    def scan(self, sheet_id, kind, data):
        s, _, _ = self.part_in_hand(sheet_id, None, status=("open", "handed"))
        S.save_scan(self.folder, s, kind, data)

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
        B.append_log(self.folder, [{"type": "drill", "date": self.today, "id": f"drill-{self.today}-{n}", "topic": tid,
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

    def challenges(self):
        """Today's challenges with how far each has got, or [] before the check-in."""
        checkin = self.entry("checkin")
        return Q.day_state(checkin, self.replayed["world"]) if checkin else []

    def named(self, c):
        """A challenge with the words from its row in game/daily.json."""
        title = lambda t: self.rec.topics[t].get("title", t) if t else None  # noqa: E731
        plain = "review" if c.get("mode") in ("review", "regain") else "ground" if c.get("learn") else "climb"      # rows dealt before the types existed
        row = Q.table("daily")[c.get("type") or plain]
        words = {"topic": title(c.get("topic")), "with": title(c.get("with")), "goal": c.get("goal")}
        return dict(c, type=row["id"], name=row["name"], group=row["group"], icon=row["icon"], where=row["where"], title=words["topic"], line=row["line"].format(**words),
                    why=c.get("why") or row.get("why"), brief=row.get("ask"))

    def questions(self):
        """What is still open today, in the shape of `learner.py next`, so the quiz loop runs unchanged."""
        fight = next((f for f in self.replayed["fights"] if f["status"] == "open"), None)
        if fight:
            step = (4, "transfer", f"boss fight: {fight['title']}")
            return {"mode": "fight", "boss": fight["title"], "minutes": fight["minutes"],
                    "questions": [self.rec.item(t, "fight", step=step) for t in fight["topics"] if t not in fight["answered"]]}
        rows = [self.named(c) for c in self.challenges()]
        out = {"mode": "daily", "checked_in": bool(self.entry("checkin")), "questions": [], "side_quests": []}
        for c in rows:
            if c["done"]:
                continue
            if not c.get("topic"):
                out["side_quests"].append({k: c[k] for k in ("name", "line", "have", "goal", "where")})
                continue
            item = dict(self.rec.item(c["topic"], c.get("mode", "grow"), step=(c["aim"], c["kind"], c["why"])), challenge=c["name"], line=c["line"], brief=c["brief"],
                        learn=c.get("learn", False), minutes=c["minutes"], answer_on="paper" if c["aim"] >= 3 else "typed")
            if c.get("learn"):
                item["builds_on"] = [{"title": self.rec.topics[a].get("title", a), "level": self.rec.state(a)["level"]} for a in F.direct(self.rec, c["topic"])]
            if c.get("with"):
                item["with"] = {k: self.rec.topics[c["with"]].get(k) for k in ("id", "title", "essence")}
            out["questions"].append(item)
        waiting = [s["id"] for s in self.sheets if s["status"] == "handed"]
        if waiting:
            out["sheets_to_grade"] = waiting
        return out

    def state(self, course=None):
        """The whole scoreboard, as plain data for the page. docs/game-page.md describes every field."""
        rec, play = self.rec, self.replayed
        checkin, week = self.entry("checkin"), self.this_week()
        course = pick_course(rec, course or (checkin or {}).get("course"))
        base = foundations(rec, course)
        title = lambda t: rec.topics[t].get("title", t) if t else None  # noqa: E731
        concepts = {}
        for tid, target, w, _ in rec.concepts(course):
            st = rec.state(tid)
            aim, kind, why = L.next_step(st)
            concepts[tid] = {"id": tid, "title": title(tid), "area": B.area_of(rec, tid), "level": st["level"], "earned": st["earned"], "target": target,
                             "due": st["due"], "mastered": st["mastered"], "next": f"{kind} at L{aim}", "why": why, "misstep": (st["misstep"] or {}).get("text"),
                             "needs": [title(p) for p in weak_foundations(rec, base, tid)] if st["level"] < B.READY_LEVEL else [],
                             "builds": F.tower(rec, course).builds[tid],
                             "drill": self.drillable(tid)}
        units = []
        for u in rec.curricula[course].get("units", []):
            mine = [m.resolve_id(c["topic"], rec.renames) for c in rec.curricula[course]["concepts"] if c.get("unit") == u["id"]]
            units.append({"id": u["id"], "title": u["title"], "concepts": [concepts[t] for t in mine if t in concepts]})
        listed = [dict({k: b[k] for k in ("id", "title", "sort", "xp", "date", "health", "open", "concepts", "at_target", "wall")},
                       beaten=play["beaten"].get(b["id"])) for b in bosses(rec, course)]
        fight = next((f for f in play["fights"] if f["date"] == self.today), None)
        drill = self.open_drill()

        def task(c):
            """A challenge for the page: with the picture and the tools when it is new, and whether a drill settles it."""
            c = self.named(c)
            t = rec.topics[c["topic"]] if c.get("topic") else {}
            show = c.get("learn") or c["type"] == "foresee"
            return dict({k: c.get(k) for k in ("type", "name", "group", "icon", "where", "line", "why", "minutes", "have", "goal", "done", "topic", "title", "kind", "aim", "learn")},
                        picture=t.get("essence") if c.get("learn") else None, recall=[F.brief(rec, a) for a in F.direct(rec, c["topic"])] if c.get("learn") else [], tools=t.get("tools", []) if show else [],
                        drill=bool(c.get("topic")) and not c["done"] and (c["kind"], c["aim"]) == ("compute", D.AIM) and self.drillable(c["topic"]))

        days, first = {}, L.add_days(self.today, 1 - CALENDAR_DAYS)
        for p in play["pay"]:
            if first <= p["date"] <= self.today:
                days[p["date"]] = days.get(p["date"], 0) + p["xp"]
        mine = [s for s in self.sheets if s["status"] != "open"]
        in_hand = S.current(self.sheets) or next((s for s in reversed(self.sheets) if s["status"] == "graded" and s["handed"] >= L.add_days(self.today, -2)), None)
        return {
            "today": self.today, "handle": rec.profile.get("handle"), "problems": self.problems + rec.problems,
            "rank": rank_of(play["xp"]), "xp_today": days.get(self.today, 0),
            "xp_week": sum(p["xp"] for p in play["pay"] if iso_week(p["date"]) == iso_week(self.today)),
            "streak": play["streak"], "due": sum(st["due"] for st in rec.states.values()),
            "courses": courses_of(rec), "course": course,
            "day": {"checked_in": bool(checkin), "minutes": (checkin or {}).get("minutes"), "course": (checkin or {}).get("course"), "xp": DAILY_XP, "all_xp": DAILY_ALL_XP,
                    "challenges": [task(c) for c in self.challenges()]},
            "week": {"ends": B.week_end(self.today), "days_left": days_between(self.today, B.week_end(self.today)) + 1, "xp": WEEKLY_XP, "all_xp": WEEKLY_ALL_XP, "challenges": week},
            "drill": {"id": drill[0]["id"], "topic": drill[0]["topic"], "title": title(drill[0]["topic"]), "ask": drill[1].ask,
                      "unit": drill[1].unit} if drill else None,
            "fight": dict({k: fight[k] for k in ("boss", "title", "minutes", "points", "need", "total", "status")},
                          questions=[{"title": title(t), "points": fight["answered"].get(t)} for t in fight["topics"]]) if fight else None,
            "bosses": listed, "units": units, "badges": play["badges"], "foundations": F.board(rec, course, self.drillable),
            "ranked": self.standing(course).state(self.drillable), "eye": S.eye(self.sheets),
            "sheet": self.view(in_hand) if in_hand else None,
            "waiting": [s["id"] for s in self.sheets if s["status"] == "handed"],
            "sheets": [{"id": s["id"], "date": s["handed"] or s["date"], "course": s["course"], "mode": s["mode"], "status": s["status"], "minutes": s["minutes"], "seconds": s["seconds"],
                        "points": s["points"], "of": s["of"], "share": s["share"], "questions": [q["question"] for q in s["questions"]]} for s in reversed(mine)][:20],
            "stock": S.stock(rec, self.sheets, self.folder, course),
            "calendar": [{"date": d, "xp": x} for d, x in sorted(days.items())],
            "recent": [dict(p, title=title(p["topic"])) for p in by_answer(play["pay"], 12)],
        }

    def topic(self, tid, course=None):
        """One topic with what it builds on and what it leads to, for the page's foundations."""
        return F.page(self.rec, tid, course, self.drillable)

    def past_sheet(self, sheet_id):
        """One finished sheet, for the page's review."""
        s = next((s for s in self.sheets if s["id"] == sheet_id), None)
        if not s:
            raise GameError("There is no such sheet.")
        return self.view(s)


def fields(value):
    """Every field name in a piece of the state, at any depth."""
    if isinstance(value, dict):
        return set(value).union(*map(fields, value.values()))
    return set().union(*map(fields, value)) if isinstance(value, list) else set()


# ------------------------------------------------------------------------------------------ the server

def stamp(folder, today):
    """Changes whenever something the page shows could have changed. Cheap, because the page asks every few seconds."""
    folder, seen = Path(folder), [today]
    spots = [folder / "evidence.jsonl", folder / B.LOG, folder / "profile.md", S.PICTURES / "index.json", folder / "scans", folder / "ladders"]
    spots += [p for name in ("scans", "ladders") for p in sorted((folder / name).glob("*")) if p.is_dir()]
    spots += [p for p in sorted((folder / "ladders").glob("*/*.json"))] + [Q.FOLDER / f"{name}.json" for name in Q.TABLES]
    for path in spots:
        if path.exists():
            seen.append(f"{path.name}:{path.stat().st_mtime_ns}")
    return f"{abs(hash(tuple(seen))):x}"


class Handler(BaseHTTPRequestHandler):
    """Serves the page, the map, the tools and the learner's own papers, and a few small endpoints, to this machine only."""
    folder, fixed_today, lock = None, None, threading.Lock()
    KINDS = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".png": "image/png", ".jpg": "image/jpeg",
             ".webp": "image/webp", ".heic": "image/heic", ".pdf": "application/pdf", ".svg": "image/svg+xml"}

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
        if self.command != "HEAD":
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

    def file_for(self, path):
        """The file behind an address, or None. Everything that is served is named here."""
        if path in ("game.html", "index.html"):
            return m.ROOT / path
        if path == "learner/levels.js":
            return Path(self.folder).resolve() / "levels.js"
        if re.fullmatch(r"game/page/[a-z0-9-]+\.(js|css|svg)", path):
            return PAGE / path.rsplit("/", 1)[1]
        if path.startswith("course/"):                                    # a picture of a question, if the index of pictures names it
            name = path[len("course/"):]
            known = {p for source in S.pictures().values() for q in (source.get("questions") or {}).values() for p in q.get("pictures") or []}
            return S.PICTURES / name if name in known else None
        if path.startswith("paper/"):                                     # a past paper, if the index of pictures names it
            name = path[len("paper/"):]
            found = next((v["file"] for k, v in S.pictures().items() if f"{S.slug(k)}.pdf" == name and str(v.get("file", "")).endswith(".pdf")), None)
            file = (S.MATERIALS / found).resolve() if found else None
            return file if file and S.MATERIALS.resolve() in file.parents else None
        if path.startswith("scan/") and path.count("/") == 2:             # the learner's own page
            _, sheet_id, name = path.split("/")
            return next((p for p in S.scans(self.folder, sheet_id) if p.name == name), None) if re.fullmatch(r"sheet-[0-9-]+", sheet_id) else None
        file = (m.ROOT / path).resolve()                                  # a tool
        inside = file.suffix == ".html" and m.ROOT in file.parents and file.relative_to(m.ROOT).parts[0] in m.TOP_FOLDERS
        return file if inside else None

    def do_GET(self):
        if not self.trusted():
            return self.send(403, {"error": "This page only answers to this machine."})
        url = urlparse(self.path)
        ask = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/api/state":
            def work():
                now = stamp(self.folder, self.today()) + S.slug(ask.get("course", ""))
                return {"same": True} if ask.get("since") == now else dict(Game(self.folder, self.today()).state(ask.get("course")), stamp=now)
            return self.reply(work)
        if url.path == "/api/sheet":
            return self.reply(lambda: Game(self.folder, self.today()).past_sheet(ask.get("id")))
        if url.path == "/api/topic":
            return self.reply(lambda: Game(self.folder, self.today()).topic(ask.get("id"), ask.get("course")))
        file = self.file_for(unquote(url.path).lstrip("/") or "game.html")
        if not file or not file.is_file():
            return self.send(404, {"error": "Not found."})
        self.send(200, file.read_bytes(), self.KINDS.get(file.suffix, "application/octet-stream"))

    def do_POST(self):
        kind = self.headers.get("Content-Type", "").split(";")[0].strip().lower()
        url = urlparse(self.path)
        limit = S.SCAN_BYTES if url.path == "/api/scan" and kind in S.SCAN_TYPES else 4096 if kind == "application/json" else 0
        if not self.trusted() or not limit:
            return self.send(403, {"error": "This page only answers to this machine."})
        try:
            size = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            size = -1
        if not 0 <= size <= limit:
            self.close_connection = True
            return self.send(413, {"error": f"That is too large. The limit is {limit // 1024 // 1024} MB." if limit > 4096 else "That request is too large."})
        data = self.rfile.read(size)
        if url.path == "/api/scan":
            ask = {k: v[0] for k, v in parse_qs(url.query).items()}

            def keep():
                game = Game(self.folder, self.today())
                game.scan(ask.get("sheet"), kind, data)
                return game.state(ask.get("course") if ask.get("course") in courses_of(game.rec) else None)
            return self.reply(keep)
        try:
            body = json.loads(data) if data else {}
        except ValueError:
            body = None
        if not isinstance(body, dict):
            return self.send(400, {"error": "The request was not a JSON object."})
        get = body.get

        def work():
            game, result = Game(self.folder, self.today()), None
            if url.path == "/api/checkin":
                game.checkin(get("minutes"), get("course"))
            elif url.path == "/api/fight":
                game.fight(get("boss"))
            elif url.path == "/api/drill":
                game.drill(get("topic"))
            elif url.path == "/api/answer":
                if not isinstance(get("text"), (str, type(None))):
                    raise GameError("The answer must be text.")
                result = game.answer(get("text"), get("confidence"))
            elif url.path in ("/api/play", "/api/sheet"):
                if not isinstance(get("sorts"), (list, type(None))) or any(not isinstance(get(k), (str, type(None))) for k in ("course", "unit", "topic", "exam", "mode")) \
                        or any(not isinstance(x, str) for x in get("sorts") or []):
                    raise GameError("That is not a sheet that can be dealt.")
                if url.path == "/api/play":
                    game.play(get("minutes"), get("course"), get("mode"))
                else:
                    game.deal_sheet(get("course"), get("minutes", 50), get("sorts"), get("unit"), get("topic"), get("exam"), get("mode"))
            elif url.path == "/api/rung":
                game.open_rung(get("sheet"), get("question"), get("part"), get("rung"))
            elif url.path == "/api/lock":
                game.lock(get("sheet"), get("question"), get("part"), get("confidence"))
            elif url.path == "/api/mark":
                game.mark(get("sheet"), get("question"), get("part"), get("mark"))
            elif url.path == "/api/lap":
                game.lap(get("sheet"), get("question"), get("seconds"))
            elif url.path == "/api/handin":
                game.hand_in(get("sheet"))
            elif url.path == "/api/close":
                game.close_sheet(get("sheet"))
            else:
                raise GameError("There is no such action.")
            now = stamp(self.folder, self.today()) + S.slug(get("course") or "")
            return dict(Game(self.folder, self.today()).state(get("course") if get("course") in courses_of(game.rec) else None), stamp=now, **({"result": result} if result else {}))
        self.reply(work)


class Server(ThreadingHTTPServer):
    request_queue_size = 64               # a page asks for its scripts and pictures all at once, and five places were too few
    daemon_threads = True
    allow_reuse_port = False              # a second start must find the port taken, so that it opens the page of the first


def a_game_answers(url):
    """Whether the program at this address is a game: its state is JSON with a stamp. It has a second to say so."""
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url + "api/state", timeout=1) as said:
            state = json.loads(said.read())
    except (OSError, ValueError, http.client.HTTPException):
        return False
    return isinstance(state, dict) and "stamp" in state


def cmd_play(args, folder):
    Handler.folder, Handler.fixed_today = folder, args.fixed_today
    try:
        server = Server(("127.0.0.1", args.port), Handler)
    except OSError:
        url = f"http://127.0.0.1:{args.port}/"
        if not a_game_answers(url):
            sys.exit(f"Port {args.port} is in use, perhaps by a game that is already open: {url} To start another, add --port {args.port + 1}.")
        print(f"The game is open already, at {url} This window can be closed. To start another game, add --port {args.port + 1}.")
        if not args.no_open:
            webbrowser.open(url)
        return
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
    if s["day"]["checked_in"]:
        print(f"\nToday's challenges ({s['day']['minutes']} minutes, {s['day']['course']}):")
        for c in s["day"]["challenges"]:
            how = f"{'learn it, then ' if c['learn'] else ''}{c['kind']} at L{c['aim']}" if c["topic"] else f"{c['have']} of {c['goal']}"
            print(f"  [{'x' if c['done'] else ' '}] {c['name']}. {c['line']} ({how}, {c['minutes']} min)")
    else:
        print("\nNot checked in today: python3 scripts/game.py checkin --minutes 30")
    if s["week"]["challenges"]:
        print(f"\nThis week, until {s['week']['ends']}:")
        for w in s["week"]["challenges"]:
            print(f"  [{'x' if w['done'] else ' '}] {w['name']}. {w['text']} ({w['have']} of {w['goal']})")
    if s["sheet"]:
        print(f"\nSheet: {s['sheet']['id']}, {len(s['sheet']['questions'])} questions, {s['sheet']['minutes']} minutes ({s['sheet']['status']}).")
    if s["ranked"]:
        print("\n" + R.report(s["course"], s["ranked"]).split("\n")[0])
    got = [(b["name"], sum(bool(t["on"]) for t in b["tiers"])) for b in s["badges"]]
    print(f"\nBadges: {sum(n for _, n in got)} earned. " + ", ".join(f"{name} {n}" for name, n in got if n))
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
    problems = Q.table_problems() + Game(folder, args.today).problems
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

    def sheet(day, name, mode="exam", minutes=80):
        return {"type": "sheet", "date": day, "id": name, "course": "X", "mode": mode, "minutes": minutes,
                "questions": [{"question": "X SP20 MT Q1", "minutes": minutes, "parts": [{"part": "a", "topic": "t", "kind": "compute", "aim": 2, "of": 4, "minutes": minutes}]}]}

    def worked(day, name, points):
        return ev(day, "compute", 2, 2 if points > 2 else 1, session=name, item="X SP20 MT Q1a", points=points, of=4)

    def extra(events, log):
        """What the log adds to the XP of the answers themselves."""
        return xp(events, log) - xp(events)

    def paper(points, mode, twice=False):
        days = [(d1, "sheet-1")] + ([("2026-01-20", "sheet-2")] if twice else [])
        return extra([worked(d, name, points) for d, name in days], [x for d, name in days for x in (sheet(d, name, mode), {"type": "handin", "date": d, "sheet": name})])

    def settled():
        log = [x for d, name in ((d1, "sheet-1"), ("2026-01-20", "sheet-2")) for x in (sheet(d, name, "practice", 10), {"type": "handin", "date": d, "sheet": name})]
        return extra([worked(d1, "sheet-1", 1), worked("2026-01-20", "sheet-2", 4)], log)

    cases = [
        ("a page opened from disk looks for the game on the port that the program uses", f'data-game="http://127.0.0.1:{PORT}/"' in (m.ROOT / "game.html").read_text(encoding="utf-8"), True),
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
        ("one answer settles one challenge", sum(c["done"] for c in Q.day_state(dict(daily, daily=daily["daily"] * 2), Q.World(replay_answers(one)[0]))), 1),
        ("a weekly challenge pays when its count is reached",
         [p["what"] for p in replay([ev(d1, "compute", 2, 2, confidence=50), ev(d2, "compute", 2, 2, confidence=50)], [weekly], d2)["pay"]].count("weekly challenge: Name the odds"), 1),
        ("next week's answers do not count toward it", Q.week_state(weekly, Q.World(replay_answers([ev("2026-01-12", "compute", 2, 2, confidence=50)])[0]))["have"], 0),
        ("sure and right is a good call", good_call(ev(d1, "compute", 2, 2, confidence=80)), True),
        ("sure and wrong is not", good_call(ev(d1, "predict", 3, 1, confidence=80)), False),
        ("an empty answer is no call at all", good_call(ev(d1, "predict", 3, 0, confidence=0)), False),
        ("the course that is taken comes first, then the one whose final is nearest, then a later term's, and a finished one last", courses_of(SimpleNamespace(
            curricula=dict.fromkeys("ABCDEF"), today=d1, profile={"courses": {"A": "next", "B": "done", "C": "next", "D": "now", "E": "now", "F": "later", "G": "now"},
                                                                  "exams": [{"course": "C", "name": "FINAL", "date": d2}, {"course": "E", "name": "FINAL", "date": "2025-12-01"}]})), ["D", "C", "A", "E", "F", "B"]),
        ("a perfect paper pays in full", paper(4, "exam"), 200 + 25),
        ("half the points pay half, and the second sitting pays no exam XP", (paper(2, "exam"), paper(4, "exam", twice=True) - paper(4, "exam")), (100 + 25, 25)),
        ("a practice sheet pays for being finished", paper(4, "practice"), 25),
        ("settling a question that beat you pays once", settled(), 25),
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

    def refused(act):
        try:
            act()
        except GameError:
            return "refused"
        return "allowed"

    def unit_case(folder, day, course):
        """Is the course's first unit cleared exactly when each of its topics has reached its target?"""
        rec = L.Record(folder, day)
        unit = rec.curricula[course]["units"][0]["id"]
        rows = [(m.resolve_id(c["topic"], rec.renames), c.get("target", 3)) for c in rec.curricula[course]["concepts"] if c.get("unit") == unit]
        facts = [{"topic": t, "date": d2 if n == len(rows) - 1 else d1, "climbed": [2, 3, 4][:target - 1]} for n, (t, target) in enumerate(rows)]
        name = f"{m.course_slug(course)}-{unit}"
        return (d2, name) in cleared_units(rec, facts) and name not in [u for _, u in cleared_units(rec, facts[:-1])]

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
            asked = [c for c in dealt if c.get("topic")]
            base = foundations(g.rec, course)
            cases += [
                ("a check-in deals challenges that fit the time", bool(asked) and sum(c["minutes"] for c in dealt) <= 60, True),
                ("a new learner starts on concepts with no foundations in the course", all(not base.get(c["topic"]) for c in asked), True),
                ("and one of them tests a foundation at the level where it holds", [(c["kind"], c["aim"], c["topic"] in F.tower(g.rec, course).leads) for c in asked if c["type"] == "footing"],
                 [("compute", B.READY_LEVEL, True)]),
                ("a new topic comes with what it builds on", [[x["title"] for x in q["builds_on"]] for q in g.questions()["questions"] if q["learn"]],
                 [[g.rec.topics[a]["title"] for a in F.direct(g.rec, c["topic"])] for c in asked if c.get("learn")]),
                ("every topic of the course stands in one row", sorted(t for row in g.state()["foundations"]["rows"] for t in row), sorted(base)),
                ("a topic of the map can be asked for", (g.topic(asked[0]["topic"])["id"], refused(lambda: g.topic("no-such-topic"))), (asked[0]["topic"], "refused")),
                ("a keystone is known from the map", replay_answers([ev(d1, "compute", 2, 2)], None, {"t"})[0][0]["keystone"], True),
                ("the questions left are the ones dealt", [q["topic"] for q in g.questions()["questions"]], [c["topic"] for c in asked]),
                ("no two challenges of a day are of the same side quest", len({c["type"] for c in dealt if not c.get("topic")}), len(dealt) - len(asked)),
                ("a week holds one challenge from each group", [w["group"] for w in g.this_week()], list(Q.GROUPS["weekly"])),
                ("the log it writes is valid", g.problems, []),
                ("a boss starts at full health", {b["health"] for b in g.state()["bosses"]}, {1.0}),
                ("a new learner has no badges", sum(bool(t["on"]) for b in g.state()["badges"] for t in b["tiers"]), 0),
            ]
            for name, act in (("a second check-in is refused", lambda: g.checkin(60)),
                              ("a boss at full health cannot be fought", lambda: g.fight(g.state()["bosses"][0]["id"]))):
                cases.append((name, refused(act), "refused"))
            Game(tmp, d2).checkin(30)
            cases.append(("the next day's check-in leaves the week as it is", len(Game(tmp, d2).this_week()), 3))
            (tmp / "evidence.jsonl").write_text("".join(json.dumps(dict(ev(d1, c["kind"], c["aim"], c["aim"], topic=c["topic"]), asked="q", note="n")) + "\n" for c in asked), encoding="utf-8")
            cases.append(("answering them completes them", [c["done"] for c in Game(tmp, d1).state()["day"]["challenges"] if c["topic"]], [True] * len(asked)))
            cases.append(("a unit is cleared on the day its last topic reaches its target", unit_case(tmp, d1, course), True))

            # a week that was dealt when there was only one challenge in it
            (tmp / B.LOG).write_text(json.dumps({"type": "weekly", "date": d1, "challenge": "climb", "goal": 2}) + "\n", encoding="utf-8")
            Game(tmp, d2).checkin(30)
            cases.append(("a week with one challenge is filled up to three", [w["group"] for w in Game(tmp, d2).this_week()], ["progress", "craft", "habit"]))

            # a sheet, from the deal to the grade, with a ladder made up for its first question
            (tmp / B.LOG).unlink()
            Game(tmp, d1).deal_sheet(course, 40)
            g = Game(tmp, d1)
            s = g.sheets[0]
            q = s["questions"][0]
            name, parts = q["question"], [p["part"] for p in q["parts"]]

            def made_up(question, names):
                path = S.ladder_file(tmp, course, question)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps({"schema": 1, "question": question, "check": None, "why_no_check": "made up", "parts": {
                    x: {"cue": "the cue", "hint": "the hint", "solution": "SECRET", "answer": "ANSWER", "move": "SECRET"} for x in names}}), encoding="utf-8")

            def without(log):
                """The scoreboard as it would be with this log."""
                p = replay(g.events, log, d2, lambda t: B.area_of(g.rec, t), lambda facts: cleared_units(g.rec, facts))
                return p["xp"], p["weeks"], p["badges"], p["streak"], p["fights"]

            made_up(name, parts)
            first = lambda day=d1: Game(tmp, day).state()["sheet"]["questions"][0]["parts"][0]  # noqa: E731
            cases += [
                ("a rung that is still closed never leaves the server, and neither does the answer", [x in json.dumps(Game(tmp, d1).state()) for x in ("SECRET", "ANSWER")], [False, False]),
                ("an answer that is not locked cannot be marked", refused(lambda: Game(tmp, d1).mark(s["id"], name, parts[0], "right")), "refused"),
                ("the solution cannot be opened first", refused(lambda: Game(tmp, d1).open_rung(s["id"], name, parts[0], "solution")), "refused"),
            ]
            Game(tmp, d1).open_rung(s["id"], name, parts[0], "cue")
            cases.append(("a cue opens, and counts as help", (first()["opened"], first()["help"], first()["next"]), ({"cue": "the cue"}, "hint", "hint")))
            Game(tmp, d1).lock(s["id"], name, parts[0], 70)
            locked = Game(tmp, d1).state()
            Game(tmp, d1).mark(s["id"], name, parts[0], "wrong")
            cases += [
                ("the lock shows the answer, and nothing more", ("ANSWER" in json.dumps(locked), "SECRET" in json.dumps(locked)), (True, False)),
                ("the learner's mark is there", first()["mark"], "wrong"),
                ("the grader is not told of it", "mark" in fields(S.briefing(g.rec, tmp, Game(tmp, d1).sheets[0])), False),
            ]
            Game(tmp, d1).open_rung(s["id"], name, parts[0], "hint")
            Game(tmp, d1).open_rung(s["id"], name, parts[0], "solution")
            Game(tmp, d1).lap(s["id"], name, 300)
            cases += [
                ("after the answer is locked, the solution is not help", (first()["help"], first()["opened"]["solution"], first()["confidence"]), ("hint", "SECRET", 70)),
                ("a second sheet waits for the first", refused(lambda: Game(tmp, d1).deal_sheet(course, 40)), "refused"),
                ("a sheet is not graded before it is handed in", refused(lambda: S.write_grades(tmp, d1, Game(tmp, d1).sheets[0], [{"part": "1" + parts[0], "blank": True}], "x")), "refused"),
            ]
            Game(tmp, d1).hand_in(s["id"])
            cases.append(("a sheet that waits for its grade is in the list of old sheets", [(x["id"], x["status"]) for x in Game(tmp, d1).state()["sheets"]], [(s["id"], "handed")]))
            labels = [(p["label"], p["of"], p["aim"]) for x in Game(tmp, d1).sheets[0]["questions"] for p in x["parts"]]
            rows = [{"part": label, "points": of, "shows": aim if aim != 4 else 4, "note": "n"} for label, of, aim in labels]
            cases.append(("one bad grade stops them all", (refused(lambda: S.write_grades(tmp, d2, Game(tmp, d2).sheets[0], rows[:-1] + [dict(rows[-1], points=99)], "x")),
                                                          len(Game(tmp, d2).rec.events)), ("refused", len(asked))))
            S.write_grades(tmp, d2, Game(tmp, d2).sheets[0], rows, "x")
            g = Game(tmp, d2)
            graded = [e for e in g.rec.events if e.get("session") == s["id"]]
            cases += [
                ("the grades finish the sheet, with every point", (g.sheets[0]["status"], g.sheets[0]["share"]), ("graded", 1.0)),
                ("each is dated on the day of the work", {e["date"] for e in graded}, {d1}),
                ("the help comes from the log and not from the grader", graded[0]["help"], "hint"),
                ("a graded part shows its topic", bool(first(d2)["topic"]), True),
                ("the log is valid after all that", (g.problems, g.rec.problems), ([], [])),
                ("a part with its grade cannot be marked", refused(lambda: Game(tmp, d2).mark(s["id"], name, parts[0], "right")), "refused"),
                ("twenty marks move no XP, no challenge, no badge and no streak",
                 without([e for e in g.log if e["type"] != "mark"]) == without(g.log + [{"type": "mark", "date": d2, "sheet": s["id"], "question": name, "part": parts[0], "mark": "right"}] * 20), True),
            ]

            # an exam keeps its ladder closed until it is handed in
            paper_ = next(iter(S.whole_exams(S.pool(g.rec, course))))
            Game(tmp, d2).deal_sheet(exam=paper_)
            g = Game(tmp, d2)
            s, q = g.sheets[-1], g.sheets[-1]["questions"][0]
            at = (s["id"], q["question"], q["parts"][0]["part"])
            made_up(q["question"], [p["part"] for p in q["parts"]])
            Game(tmp, d2).lock(*at, 50)
            cases += [
                ("in an exam no rung opens before the hand-in", refused(lambda: Game(tmp, d2).open_rung(*at, "cue")), "refused"),
                ("no answer is shown, though it is locked", "ANSWER" in json.dumps(Game(tmp, d2).view(Game(tmp, d2).sheets[-1])), False),
                ("and nothing can be marked", refused(lambda: Game(tmp, d2).mark(*at, "right")), "refused"),
            ]
            in_hand = Game(tmp, d2).state()
            Game(tmp, d2).close_sheet(s["id"])
            cases.append(("a paper that was put away keeps its answers: it can still be sat", "ANSWER" in json.dumps(Game(tmp, d2).past_sheet(s["id"])), False))

            told = set(re.findall(r"[a-z_]+", (m.ROOT / "docs" / "game-page.md").read_text(encoding="utf-8")))
            cases.append(("docs/game-page.md names every field of the state", sorted((fields(Game(tmp, d1).state()) | fields(in_hand) | fields(Game(tmp, d2).state())) - told), []))

            Handler.folder = tmp
            serve = lambda path: Handler.file_for(Handler.__new__(Handler), path)  # noqa: E731
            cases.append(("the server hands out nothing that is not named", [path for path in (
                "learner/evidence.jsonl", "evidence.jsonl", "../learner/profile.md", "course/../index.json", "course/index.json", "paper/../../AGENTS.md", "paper/none.pdf",
                "game/page/../../AGENTS.md", "game/page/x.json", "scan/sheet-1/../../evidence.jsonl", "scan/../evidence.jsonl", "scripts/game.py", "AGENTS.md", ".git/config",
                "maths/../learner/profile.md") if serve(path)], []))

    # the Play button, on a record of its own
    if course:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "profile.md").write_text("```json\n" + json.dumps({"schema": 1, "handle": "test", "started": d1, "courses": {course: "now"}}) + "\n```\n", encoding="utf-8")
            (tmp / "evidence.jsonl").write_text("", encoding="utf-8")
            lines = lambda: (tmp / B.LOG).read_text(encoding="utf-8").splitlines() if (tmp / B.LOG).is_file() else []  # noqa: E731
            pay = lambda day: {k: v for k, v in Game(tmp, day).state().items() if k in ("rank", "xp_today", "xp_week", "streak", "badges")}  # noqa: E731

            def press(day, minutes=25, mode=None):
                """What becomes of a press, and the types of the lines that it writes."""
                before = len(lines())
                return refused(lambda: Game(tmp, day).play(minutes, course, mode)), [json.loads(x)["type"] for x in lines()[before:]]

            def day_of(day):
                return Game(tmp, day).entry("checkin")["minutes"]

            poor, nothing, first_day = pay(d1), ("refused", []), ["checkin", "weekly", "weekly", "weekly", "sheet"]
            cases += [("a press that is refused writes nothing, not even the check-in: Ranked is not open here, and a sheet needs its minutes", (press(d1, mode="ranked"), press(d1, 0)), (nothing, nothing)),
                      ("a first press makes the check-in, of 30 minutes, and deals a sheet that fits", (press(d1), day_of(d1), Game(tmp, d1).sheets[0]["minutes"] <= 27.5), (("allowed", first_day), 30, True)),
                      ("a press with a sheet open writes nothing, on the next day as well", (press(d1), press(d2), press(d1, mode="ranked")), (("allowed", []),) * 3)]
            Game(tmp, d1).hand_in(Game(tmp, d1).sheets[0]["id"])
            cases.append(("a sheet that waits for its grade does not stand in the way, and the day has its check-in already", press(d1), ("allowed", ["sheet"])))
            Game(tmp, d1).close_sheet(Game(tmp, d1).sheets[1]["id"])
            cases.append(("pressing Play pays nothing", pay(d1), poor))
            Game(tmp, d2).checkin(45)

            # what practice would never pick for this time is alone on the shelf. The press takes it
            g = Game(tmp, d2)
            questions = S.pool(g.rec, course)
            least = min((name for _, name in S.weighed(g.rec, course, g.sheets, tmp)), key=lambda name: (questions[name]["minutes"], name))
            made_up(least, [p["part"] for p in questions[least]["parts"]])
            minutes = max(10, 2 * questions[least]["minutes"])
            cases.append(("a press deals from the shelf", ([q["question"] for q in S.deal(g.rec, g.sheets, tmp, course, minutes)["questions"]] == [least], press(d2, minutes),
                                                          [q["question"] for q in Game(tmp, d2).sheets[-1]["questions"]]), (False, ("allowed", ["sheet"]), [least])))
            Game(tmp, d2).close_sheet(Game(tmp, d2).sheets[-1]["id"])
            cases.append(("the check-in that a press makes is as long as the last one", (press("2026-01-07"), day_of("2026-01-07")), (("allowed", ["checkin", "sheet"]), 45)))
            Game(tmp, "2026-01-07").hand_in(Game(tmp, "2026-01-07").sheets[-1]["id"])

            # every question of the course was on a sheet: there is nothing left to deal
            all_ = S.lines_for(g.rec, tmp, course, "2026-01-07", list(questions.values()), "practice", 9)
            B.append_log(tmp, [all_, {"type": "handin", "date": "2026-01-07", "sheet": all_["id"]}])
            cases.append(("with nothing to deal nothing is written, and the day has no check-in", (press("2026-01-08"), Game(tmp, "2026-01-08").entry("checkin")), (nothing, None)))

            # Ranked opens once every topic was met
            (tmp / B.LOG).unlink()
            met = sorted({t for t, _, _, _ in g.rec.concepts(course)})
            (tmp / "evidence.jsonl").write_text("".join(json.dumps(dict(ev(d1, "compute", 2, 1, topic=t), asked="q", note="n")) + "\n" for t in met), encoding="utf-8")
            cases.append(("with Ranked chosen a press deals a ranked sheet", (press(d2, 25, "ranked"), Game(tmp, d2).sheets[0]["mode"], Game(tmp, d2).problems), (("allowed", first_day), "ranked", [])))

            # a second start asks the program on the port whether it is a game
            class Other(BaseHTTPRequestHandler):
                def do_GET(self):
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b'["stamp"]')

                def log_message(self, *args):
                    pass

            def asked(handler):
                server = Server(("127.0.0.1", 0), handler)
                threading.Thread(target=server.serve_forever, daemon=True).start()
                url = f"http://127.0.0.1:{server.server_address[1]}/"
                try:
                    Server(server.server_address, handler).server_close()
                    twice = "allowed"
                except OSError:
                    twice = "refused"
                try:
                    return twice, a_game_answers(url)
                finally:
                    server.shutdown()
                    server.server_close()

            Handler.folder, Handler.fixed_today = tmp, d2
            cases.append(("a port holds one game, and a second start knows a game from another program", (asked(Handler), asked(Other)), (("refused", True), ("refused", False))))

    # drills, on another empty record
    topic = next(iter(D.load()), None)
    if topic:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "profile.md").write_text("```json\n" + json.dumps({"schema": 1, "handle": "test", "started": d1, "courses": {}}) + "\n```\n", encoding="utf-8")
            (tmp / "evidence.jsonl").write_text("", encoding="utf-8")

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
    s = sub.add_parser("checkin"); s.add_argument("--minutes", type=int, default=DAY_MINUTES); s.add_argument("--course")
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

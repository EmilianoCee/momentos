#!/usr/bin/env python3
"""Challenges and badges: rows of data in game/*.json, and the few things that code can count.

    python3 scripts/quests.py list                 every daily challenge, weekly challenge and badge
    python3 scripts/quests.py check                validate the tables
    python3 scripts/quests.py selftest             run the built-in scenarios

A row says what it counts, as in {"of": "problems", "ladder": false, "share": 0.5}. "of" names a measure below, and the
rest are its filters. A daily challenge is a measure, one day and a goal. A weekly challenge is a measure, one week and a
goal. A badge is a measure, no end date, and a list of goals. So a new challenge or badge is one row, and code is needed only
to count something that nothing here counts yet. docs/game-framework.md explains the fields. Standard library only.
"""

import argparse
import inspect
import json
import math
import random
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foundations as F  # noqa: E402
import gamebase as B  # noqa: E402
import learner as L  # noqa: E402
import momentos as m  # noqa: E402

FOLDER = m.ROOT / "game"
TABLES = ("daily", "weekly", "badges")
GROUPS = {"daily": ("core", "twist", "side"), "weekly": ("progress", "craft", "habit")}
FAMILIES = ("areas", "exams", "paper", "craft", "habit")
WHERE = ("ask", "page", "paper", "any")            # who asks: Claude, the page itself, a paper sheet, or any of them

PLACES = ("core", "twist", "side", "core", "core", "twist")     # a day's challenges, in the order the time is given out
MINUTES = {"recall": 2, "compute": 6, "predict": 6, "explain": 6, "sketch": 6, "limit": 8, "connect": 6,
           "transfer": 10, "derive": 12}
LEARN_MINUTES = 12                                 # added when the topic is at L0: it is taught first
GOOD_CALL = 0.3                                    # a call is good when confidence and outcome are this close, or closer
AWAY_DAYS = 8                                      # coming back after this many days counts as a return


# ------------------------------------------------------------------------------------------ the tables

_read = {}


def table(name, folder=None):
    """{id: row} of game/<name>.json, in the file's order. Read again only when the file changes."""
    path = Path(folder or FOLDER) / f"{name}.json"
    if not path.is_file():
        return {}
    key = (str(path), path.stat().st_mtime_ns)
    if key not in _read:
        _read[key] = {row["id"]: row for row in json.loads(path.read_text(encoding="utf-8"))["rows"]}
    return _read[key]


def names():
    """The ids in each table, for validating the log."""
    return {name: set(table(name)) for name in TABLES}


def tier_names():
    return json.loads((FOLDER / "badges.json").read_text(encoding="utf-8"))["tiers"]


# ---------------------------------------------------------------------------- the world, and what can be counted in it

class World:
    """What has happened so far, for the measures to count.

    facts: one per graded answer, from game.replay_answers. sheets: from sheet.sheets_of. fights: from game.fight_state.
    units: (date, unit id) when a unit reached its targets. exams: (date, share, name) of the learner's real exams.
    sweeps and weeks: the dates on which every challenge of a day, or of a week, was done. Those two are filled in last.
    """

    def __init__(self, facts=(), sheets=(), fights=(), units=(), exams=(), today="9999-12-31"):
        self.facts, self.sheets, self.fights, self.units, self.exams, self.today = list(facts), list(sheets), list(fights), list(units), list(exams), today
        self.sweeps, self.weeks = [], []


# A measure yields (date, how much, key). Things with the same key count once in a window. None means that each one counts.
# Its filters are its arguments. The first line of its docstring goes into the generated catalog.

def answers(w, kind=None, shows=1, passed=False, by=None, sure=False, area=None):
    """Answers with no help. kind: one or several. shows: the least level shown. passed: showed what was asked. by: drill. sure: with a stated confidence."""
    kinds = [kind] if isinstance(kind, str) else kind
    for f in w.facts:
        if f["unaided"] and f["shows"] >= shows and (not kinds or f["kind"] in kinds) and (not passed or f["shows"] >= f["aim"]) \
                and (not by or f["by"] == by) and (not sure or f["sure"]) and (not area or f["area"] == area):
            yield f["date"], 1, None


def distinct(w, each):
    """Different areas, kinds of question, topics or days among the answers with no help. each: area, kind, topic or day."""
    for f in w.facts:
        if f["unaided"] and f["shows"] >= 1:
            yield f["date"], 1, f["date"] if each == "day" else f[each]


def calls(w):
    """Answers where the stated confidence was right: sure and passed, or unsure and short."""
    for f in w.facts:
        if f["call"]:
            yield f["date"], 1, None


def levels(w, level=None, area=None, keystone=False):
    """Levels reached for the first time, L2 and up. level: only this one. area: only this part of the map. keystone: only topics that four or more others build on."""
    for f in w.facts:
        for got in f["climbed"]:
            if (level is None or got == level) and (not area or f["area"] == area) and (not keystone or f["keystone"]):
                yield f["date"], 1, None


def flagged(name, text):
    def measure(w):
        for f in w.facts:
            if f[name]:
                yield f["date"], 1, None
    measure.__doc__ = text
    return measure


def problems(w, ladder=None, share=0.0, on_pace=False, better=False, sort=None):
    """Whole questions worked on paper and graded. ladder: false means no rung was opened. share: the least part of the points earned. on_pace: inside its time. better: it beat you before and not now. sort: exam, quiz, homework or discussion."""
    for s in w.sheets:
        for q in s["questions"]:
            if q["graded"] and q["tried"] and (ladder is not False or not q["helped"]) and q["share"] >= share - 1e-9 \
                    and (not on_pace or q["on_pace"]) and (not better or q["better"]) and (not sort or q["sort"] == sort):
                yield s["handed"], 1, None


def terms(w):
    """Different terms, such as SP24 and FA23, among the past questions finished on paper."""
    for s in w.sheets:
        for q in s["questions"]:
            if q["graded"] and q["tried"]:
                yield s["handed"], 1, q["source"].split()[-2]           # a source is "<course> <term> <paper>"


def sheets(w, mode=None, share=0.0, minutes=0):
    """Whole sheets, graded to the last part. mode: exam means a past exam against the clock, and each exam counts once. share: the least part of the points earned. minutes: the least length."""
    for s in w.sheets:
        if s["status"] == "graded" and (not mode or s["mode"] == mode) and s["share"] >= share - 1e-9 and s["minutes"] >= minutes:
            yield s["handed"], 1, s["questions"][0]["source"] if s["mode"] == "exam" else None


def bosses(w, share=0.0):
    """Bosses beaten, each once. share: the least part of the points."""
    for f in w.fights:
        if f["status"] == "won" and f["points"] >= share * f["total"] - 1e-9:
            yield f["date"], 1, f["boss"]


def units(w):
    """Course units where every topic has reached its target."""
    for date, unit in w.units:
        yield date, 1, unit


def exams(w, share=0.0):
    """Real exams of the learner's courses, from the scores written in learner/profile.md. share: the least part of the points."""
    for date, got, name in w.exams:
        if got >= share - 1e-9:
            yield date, 1, name


def sweeps(w):
    """Days on which every challenge was done."""
    for date in w.sweeps:
        yield date, 1, None


def weeks(w):
    """Weeks in which every challenge was done."""
    for date in w.weeks:
        yield date, 1, None


def streak(w):
    """The longest run of days with an answer. One missed day in a row is forgiven."""
    best = run = 0
    last = None
    for day in sorted({f["date"] for f in w.facts if f["unaided"]}):
        run = run + 1 if last and B.days_between(last, day) <= 2 else 1
        last = day
        if run > best:
            best = run
            yield day, 1, None


def returns(w):
    """Coming back after a week or more without an answer."""
    last = None
    for day in sorted({f["date"] for f in w.facts if f["unaided"]}):
        if last and B.days_between(last, day) >= AWAY_DAYS:
            yield day, 1, None
        last = day


MEASURES = {
    "answers": answers, "distinct": distinct, "calls": calls, "levels": levels,
    "reviews": flagged("review", "Reviews passed on the day they were due, or later."),
    "mended": flagged("mended", "Open missteps closed by a right answer."),
    "regained": flagged("regained", "Lost levels won back."),
    "firsts": flagged("first", "First answers on a topic."),
    "problems": problems, "terms": terms, "sheets": sheets, "bosses": bosses, "units": units, "exams": exams,
    "sweeps": sweeps, "weeks": weeks, "streak": streak, "returns": returns,
}
LATE = ("sweeps", "weeks")                         # worked out from the challenges, so a daily challenge cannot count them


def ticks(count, world, since="", until="9999-12-31"):
    """What a count adds up between two dates: [(date, how much)], oldest first."""
    seen, out = set(), []
    found = MEASURES[count["of"]](world, **{k: v for k, v in count.items() if k != "of"})
    for date, much, key in sorted(found, key=lambda t: t[0]):
        if since <= date <= until and (key is None or key not in seen):
            seen.add(key)
            out.append((date, much))
    return out


def progress(count, goal, world, since="", until="9999-12-31"):
    """How far a count has got: {"have", "goal", "done", "done_on"}."""
    have, done_on = 0, None
    for date, much in ticks(count, world, since, until):
        have += much
        if have >= goal and not done_on:
            done_on = date
    return {"have": min(have, goal), "goal": goal, "done": bool(done_on), "done_on": done_on}


# ----------------------------------------------------------------------- where the dealt challenges and the badges stand

def day_state(checkin, world):
    """The day's challenges with how far each has got. One answer settles at most one question."""
    date = checkin["date"]
    free = [f for f in world.facts if f["date"] == date and f["unaided"] and f["shows"] >= 1]
    out = []
    for c in checkin["daily"]:
        row = table("daily").get(c.get("type"), {})
        if c.get("topic"):
            if row.get("needs"):
                hit = next((f for f in free if f["topic"] == c["topic"] and f[row["needs"]]), None)
            else:
                hit = next((f for f in free if (f["topic"], f["kind"], f["aim"]) == (c["topic"], c["kind"], c["aim"])), None)
            if hit:
                free.remove(hit)
            out.append(dict(c, have=int(bool(hit)), goal=1, done=bool(hit)))
        else:
            p = progress(row["count"], c["goal"], world, date, date)
            out.append(dict(c, have=p["have"], done=p["done"]))
    return out


def week_state(entry, world):
    """A weekly challenge with how far it has got. Only what happened after it was dealt counts."""
    row, ends = table("weekly")[entry["challenge"]], B.week_end(entry["date"])
    return dict({"id": row["id"], "name": row["name"], "group": row["group"], "icon": row["icon"], "ends": ends, "week": B.iso_week(entry["date"]),
                 "text": row["line"].format(goal=entry["goal"])}, **progress(row["count"], entry["goal"], world, entry["date"], ends))


def badge_state(world):
    """Every badge: how much there is of it, and the date each tier was reached."""
    out, tier = [], tier_names()
    for row in table("badges").values():
        found = ticks(row["count"], world)
        have, dates = 0, []
        for date, much in found:
            have += much
            while len(dates) < len(row["tiers"]) and have >= row["tiers"][len(dates)]:
                dates.append(date)
        if row.get("retired") and not dates:
            continue
        out.append({"id": row["id"], "name": row["name"], "family": row["family"], "icon": row["icon"], "line": row["line"], "have": have,
                    "next": row["tiers"][len(dates)] if len(dates) < len(row["tiers"]) else None,
                    "tiers": [{"name": tier[n], "need": need, "on": dates[n] if n < len(dates) else None} for n, need in enumerate(row["tiers"])]})
    return out


# --------------------------------------------------------------------------------------------- dealing

class Deck:
    """What there is to deal from today. paper and rematches are how many past questions can be put on a sheet."""

    def __init__(self, rec, course, log=(), paper=0, rematches=0, drillable=None, world=None, terms=0):
        self.rec, self.course, self.log, self.today = rec, course, list(log), rec.today
        self.paper, self.rematches, self.terms, self.world = paper, rematches, terms, world or World()
        self.answered = {(f["topic"], f["kind"], f["aim"]) for f in self.world.facts if f["date"] == self.today and f["unaided"] and f["shows"] >= 1}
        self.base = B.foundations(rec, course)
        self.drills = [t for t, _, _, _ in rec.concepts(course) if drillable and drillable(t)]
        self.due = [it for it in L.queue_due(rec, len(rec.states)) if rec.state(it["topic"])["last"] != rec.today]
        self.held = [t for t, st in rec.states.items() if st["level"] >= 2]
        self.climb = self._climb()

    def _climb(self):
        """The next steps up in the course, best first: topics whose foundations hold, those with an open misstep, then the ones where a step is worth the most."""
        rows, tower = [], F.tower(self.rec, self.course)
        for tid, target, w, _ in self.rec.concepts(self.course):
            st = self.rec.state(tid)
            if st["level"] < target and st["last"] != self.today and not st["due"] and not st["regain"]:
                weak = len(B.weak_foundations(self.rec, self.base, tid))
                rows.append(((weak, not st["misstep"], -tower.pull(tid), tid), self.rec.item(tid, "grow", target, w)))
        rows.sort(key=lambda x: x[0])
        return L.interleave([it for key, it in rows if key[0] == 0] or [it for _, it in rows[:5]])

    def last_dealt(self, table_name, row_id):
        """The date a row was last dealt, or "" if it never was. The day, and the week, deal what has waited longest."""
        for e in reversed(self.log):
            if table_name == "daily" and e["type"] == "checkin" and any(c.get("type") == row_id for c in e["daily"]):
                return e["date"]
            if table_name == "weekly" and e["type"] == "weekly" and e["challenge"] == row_id:
                return e["date"]
        return ""


# A supply says how much of something the record can give, so that nothing impossible is dealt. The goal is cut down to it.
SUPPLIES = {
    "growable": (lambda d: len(d.climb), "topics of the course that can go up"),
    "fresh": (lambda d: sum(it["level"] == 0 for it in d.climb), "open topics that have no answer yet"),
    "keystones": (lambda d: sum(d.rec.state(t)["level"] < B.READY_LEVEL for t in B.keystones(d.rec) if t in F.tower(d.rec, d.course).leads), "topics below L2 that four or more others build on, among what the course builds on"),
    "near": (lambda d: sum(st["level"] == 2 for st in d.rec.states.values()), "topics at L2"),
    "held": (lambda d: len(d.held), "topics at L2 or higher"),
    "reviews": (lambda d: sum(1 for st in d.rec.states.values() if st["level"] >= 2 and st["next_review"] and st["next_review"] <= B.week_end(d.today)), "reviews due by Sunday"),
    "missteps": (lambda d: sum(bool(st["misstep"]) for st in d.rec.states.values()), "open missteps"),
    "paper": (lambda d: d.paper, "past questions that can be put on a sheet"),
    "terms": (lambda d: d.terms, "terms among the past questions that can be put on a sheet"),
    "rematches": (lambda d: d.rematches, "past questions that beat the learner and are ready to be tried again"),
    "drills": (lambda d: len(d.drills), "topics that a drill can move today"),
    "areas": (lambda d: len({B.area_of(d.rec, t) for t in d.held + [it["topic"] for it in d.climb]}), "areas of the map with something to answer"),
    "askable": (lambda d: 99 if d.climb or d.held else 0, "anything at all to answer"),
}


# A pick chooses the topic of a challenge. It yields the topics that fit, best first, each with what else the row needs.

def rested(deck, tids):
    """Topics not answered today, those at L2 first, then the ones left alone longest. A twist on a topic that is due is its review."""
    state = deck.rec.state
    free = [t for t in tids if state(t)["last"] != deck.today and not state(t)["regain"]]
    return sorted(free, key=lambda t: (state(t)["level"] > 2, state(t)["last"] or "", t))


def pick_held(deck):
    """a topic at L2 or higher, the one left alone longest first"""
    for t in rested(deck, deck.held):
        yield t, {}


def pick_tool(deck):
    """a topic at L1 or higher that has a tool"""
    for t in rested(deck, [t for t, st in deck.rec.states.items() if st["level"] >= 1 and deck.rec.topics[t].get("tools")]):
        yield t, {}


def pick_bridge(deck):
    """two linked topics that the learner knows, at least one of them at L2"""
    level = lambda t: deck.rec.state(t)["level"]  # noqa: E731
    known = set(rested(deck, [t for t, st in deck.rec.states.items() if st["level"] >= 1]))
    pairs = sorted({(a, b) for a, b in B.links_of(deck.rec) if a in known and b in known and max(level(a), level(b)) >= 2},
                   key=lambda p: (level(p[1]) != 2, deck.rec.state(p[1])["last"] or "", p))
    for a, b in pairs:
        yield b, {"with": a}


def pick_misstep(deck):
    """a topic with an open misstep, the oldest first"""
    rows = sorted((st["misstep"]["date"], t) for t, st in deck.rec.states.items() if st["misstep"] and st["last"] != deck.today)
    for _, t in rows:
        st = deck.rec.state(t)
        aim, kind, _ = L.review_step(st) if st["level"] >= 2 else L.next_step(st)
        if aim < st["misstep"]["aim"]:                                   # it closes only at the level where it happened
            aim, kind, _ = L.next_step(st)
        if aim >= st["misstep"]["aim"]:
            yield t, {"kind": kind, "aim": aim}


def pick_footing(deck):
    """a foundation of the course that is below L2, also one from an earlier course, the one that most waits on first"""
    tower = F.tower(deck.rec, deck.course)
    for t in tower.first(most=len(tower.leads)):
        st = deck.rec.state(t)
        if st["last"] != deck.today and not st["regain"]:
            yield t, {}


PICKS = {"held": pick_held, "tool": pick_tool, "bridge": pick_bridge, "misstep": pick_misstep, "footing": pick_footing}


def cost(item):
    return MINUTES[item["kind"]] + (LEARN_MINUTES if item["level"] == 0 else 0)


def goal_of(row, deck):
    """The goal to deal, cut down to what the record can give, or 0 when there is too little, or when today's work has reached it already."""
    least, most = row["goal"] if isinstance(row["goal"], list) else [row["goal"]] * 2
    have = SUPPLIES[row["supply"]][0](deck) if row.get("supply") else most
    goal = min(most, have) if have >= least else 0
    return 0 if goal and progress(row["count"], goal, deck.world, deck.today)["done"] else goal


def in_turn(deck, name, group, key):
    """The rows of a group, the longest unseen first. Ties go by a shuffle that is the same all day, or all week."""
    rows = [r for r in table(name).values() if r["group"] == group and not r.get("retired")]
    random.Random(f"{name} {key}").shuffle(rows)
    return sorted(rows, key=lambda r: deck.last_dealt(name, r["id"]))


def deal_day(deck, minutes):
    """Today's challenges: a mix of plain questions, twists and side quests that fits the time."""
    picked, used, topics, types = [], 0, set(), set()
    reviews, climbs = list(deck.due), list(deck.climb)
    spent = 0                                                            # on reviews: at most half the time

    def fits(cost_):
        return not picked or used + cost_ <= minutes

    def add(entry):
        nonlocal used
        picked.append(entry)
        used += entry["minutes"]
        types.add(entry["type"])
        if entry.get("topic"):
            topics.add(entry["topic"])

    def core():
        nonlocal spent
        review_first = not any(c["type"] == "review" for c in picked)
        for queue in ((reviews, climbs) if review_first else (climbs, reviews)):
            for it in list(queue):
                spend = cost(it)
                if it["topic"] in topics or (it["topic"], it["kind"], it["aim"]) in deck.answered or not fits(spend) or (queue is reviews and picked and spent + spend > minutes / 2):
                    continue
                queue.remove(it)
                if queue is reviews:
                    spent += spend
                kind = "review" if queue is reviews else "ground" if it["level"] == 0 else "climb"
                return add({"type": kind, "topic": it["topic"], "kind": it["kind"], "aim": it["aim"], "mode": it["mode"], "minutes": spend,
                            "learn": it["level"] == 0, "why": it["why"]})

    def twist():
        for row in in_turn(deck, "daily", "twist", deck.today):
            if row["id"] in types or not fits(row["minutes"]):
                continue
            for tid, more in PICKS[row["pick"]](deck):
                entry = dict({"type": row["id"], "topic": tid, "kind": row.get("kind"), "aim": row.get("aim"), "mode": "twist",
                              "minutes": row["minutes"], "why": row["why"]}, **more)
                if tid not in topics and more.get("with") not in topics and (tid, entry["kind"], entry["aim"]) not in deck.answered:
                    return add(entry)

    def side():
        for row in in_turn(deck, "daily", "side", deck.today):
            goal = goal_of(row, deck)
            if goal and row["id"] not in types and fits(row["minutes"]) and minutes >= row.get("from_minutes", 0):
                return add({"type": row["id"], "goal": goal, "minutes": row["minutes"], "why": row["why"]})

    for place in PLACES:
        {"core": core, "twist": twist, "side": side}[place]()
    return picked


def deal_week(deck, groups=()):
    """One challenge from each group that this week does not have yet, as lines for the log."""
    out, left = [], B.days_between(deck.today, B.week_end(deck.today)) + 1
    for group in GROUPS["weekly"]:
        if group in groups:
            continue
        for row in in_turn(deck, "weekly", group, B.iso_week(deck.today)):
            goal = goal_of(row, deck)
            if goal and left >= row.get("needs_days", 0):
                out.append({"type": "weekly", "date": deck.today, "challenge": row["id"], "goal": goal})
                break
    return out


# --------------------------------------------------------------------------------- checking the tables

COUNTED = {"answers": {"by": ("drill", "sheet", "claude")}, "distinct": {"each": ("area", "kind", "topic", "day")},
           "problems": {"sort": ("exam", "quiz", "homework", "discussion")}, "sheets": {"mode": B.SHEET_MODES}}
AREAS = tuple(f for f in m.TOP_FOLDERS if f != "unspecified")


def count_problems(count, late=True):
    """What is wrong with the count of a row, as a list of sentences."""
    if not isinstance(count, dict) or count.get("of") not in MEASURES:
        return [f"count.of must be one of {', '.join(MEASURES)}"]
    if not late and count["of"] in LATE:
        return [f"a daily challenge cannot count {count['of']}"]
    allowed = list(inspect.signature(MEASURES[count["of"]]).parameters)[1:]
    out = [f"{count['of']} has no filter called {k}. It has: {', '.join(allowed) or 'none'}" for k in count if k != "of" and k not in allowed]
    for k, v in count.items():
        choices = AREAS if k == "area" else tuple(L.AIMS) if k == "kind" else COUNTED.get(count["of"], {}).get(k)
        if choices and any(x not in choices for x in (v if isinstance(v, list) else [v])):
            out.append(f"{k} must be one of {', '.join(choices)}")
    if count["of"] == "distinct" and "each" not in count:
        out.append("distinct needs each")
    return out


def table_problems(folder=None, icons=None):
    """What is wrong with game/*.json. icons: the names the page can draw, or None to skip that check."""
    out = []

    def bad(name, row, text):
        out.append(f"game/{name}.json, {row.get('id', '?')}: {text}.")

    for name in TABLES:
        path = Path(folder or FOLDER) / f"{name}.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            rows = data["rows"]
        except (OSError, ValueError, KeyError, TypeError) as err:
            out.append(f"game/{name}.json: cannot be read ({type(err).__name__}).")
            continue
        seen = set()
        for row in rows:
            need = {"daily": ("id", "name", "group", "icon", "where", "line", "why"), "weekly": ("id", "name", "group", "icon", "line", "count", "goal"),
                    "badges": ("id", "name", "family", "icon", "line", "count", "tiers")}[name]
            for field in need:
                if field not in row:
                    bad(name, row, f"has no {field}")
            extra = set(row) - set(need) - {"retired"} - {"daily": {"count", "goal", "supply", "minutes", "from_minutes", "kind", "aim", "pick", "needs", "ask"},
                                                          "weekly": {"supply", "needs_days"}, "badges": set()}[name]
            if extra:
                bad(name, row, f"has fields that nothing reads: {', '.join(sorted(extra))}")
            if row.get("id") in seen:
                bad(name, row, "the id is used twice")
            seen.add(row.get("id"))
            if icons is not None and row.get("icon") not in icons:
                bad(name, row, f"game/page/icons.js has no icon called {row.get('icon')}")
            if name == "badges":
                if row.get("family") not in FAMILIES:
                    bad(name, row, f"family must be one of {', '.join(FAMILIES)}")
                tiers = row.get("tiers")
                if not isinstance(tiers, list) or not 1 <= len(tiers) <= len(data.get("tiers", [])) or any(not B.whole(t, 1) for t in tiers) or tiers != sorted(set(tiers)):
                    bad(name, row, "tiers must be 1 to 4 whole numbers that go up")
            elif row.get("group") not in GROUPS[name]:
                bad(name, row, f"group must be one of {', '.join(GROUPS[name])}")
            if name == "daily" and row.get("where") not in WHERE:
                bad(name, row, f"where must be one of {', '.join(WHERE)}")
            if "count" in row:
                for text in count_problems(row["count"], late=name != "daily"):
                    bad(name, row, text)
            if "supply" in row and row["supply"] not in SUPPLIES:
                bad(name, row, f"supply must be one of {', '.join(SUPPLIES)}")
            goal = row.get("goal")
            if goal is not None:
                pair = goal if isinstance(goal, list) else [goal, goal]
                if len(pair) != 2 or any(not B.whole(g, 1) for g in pair) or pair[0] > pair[1]:
                    bad(name, row, "goal must be a whole number, or [least, most]")
                if "{goal}" not in row.get("line", "") and pair != [1, 1]:
                    bad(name, row, "the line must say {goal}")
            if name == "daily":
                if row.get("group") == "side" and not ("count" in row and goal and B.whole(row.get("minutes"), 1)):
                    bad(name, row, "a side quest needs a count, a goal and minutes")
                if row.get("group") == "twist":
                    if row.get("pick") not in PICKS or not B.whole(row.get("minutes"), 1) or not row.get("ask"):
                        bad(name, row, f"a twist needs minutes, what to ask, and a pick: {', '.join(PICKS)}")
                    if row.get("pick") != "misstep" and row.get("aim") not in L.AIMS.get(row.get("kind"), ()):
                        bad(name, row, "a twist needs a kind of question and an aim that go together")
                if row.get("group") != "side" and "{topic}" not in row.get("line", ""):
                    bad(name, row, "the line must say {topic}")
                if row.get("needs") not in (None, "mended", "review", "regained", "first"):
                    bad(name, row, "needs must be mended, review, regained or first")
    return out


# ------------------------------------------------------------------------------------------ the commands

def counted(count):
    """A count in words, for the catalog."""
    more = ", ".join(f"{k} {'/'.join(map(str, v)) if isinstance(v, list) else str(v).lower()}" for k, v in count.items() if k != "of")
    return count["of"] + (f" ({more})" if more else "")


def catalog():
    """game/CATALOG.md, as lines: every challenge and badge, and everything that can be counted."""
    goal = lambda g: f"{g[0]} to {g[1]}" if isinstance(g, list) and g[0] != g[1] else str(g[0] if isinstance(g, list) else g)  # noqa: E731
    say = lambda row: row["line"].format(topic="*topic*", goal=goal(row.get("goal", "")), **{"with": "*topic*"})  # noqa: E731
    out = ["# What the game can deal", "", "<!-- Generated from game/*.json and scripts/quests.py by scripts/build.py. Do not edit. -->", "",
           "To add a row, read [docs/game-framework.md](../docs/game-framework.md).", "", "## Daily challenges", "",
           "| Id | Name | Group | What the learner reads | What counts |", "|---|---|---|---|---|"]
    for r in table("daily").values():
        what = counted(r["count"]) if "count" in r else "an answer on the topic" if not r.get("kind") else f"`{r['kind']}` at L{r['aim']}"
        out.append(f"| `{r['id']}` | {r['name']} | {r['group']} | {say(r)} | {what}{', retired' if r.get('retired') else ''} |")
    out += ["", "## Weekly challenges", "", "One of each group a week.", "", "| Id | Name | Group | What the learner reads | What counts |", "|---|---|---|---|---|"]
    out += [f"| `{r['id']}` | {r['name']} | {r['group']} | {say(r)} | {counted(r['count'])}{', retired' if r.get('retired') else ''} |" for r in table("weekly").values()]
    out += ["", "## Badges", "", f"The tiers are {', '.join(tier_names())}.", "", "| Id | Name | Family | What it counts | Tiers |", "|---|---|---|---|---|"]
    out += [f"| `{r['id']}` | {r['name']} | {r['family']} | {r['line']}{', retired' if r.get('retired') else ''} | {', '.join(map(str, r['tiers']))} |" for r in table("badges").values()]
    out += ["", "## What can be counted", "", "The measures in `scripts/quests.py`. A filter is a field next to `of`.", "", "| `of` | What it counts | Filters |", "|---|---|---|"]
    for name, measure in MEASURES.items():
        filters = list(inspect.signature(measure).parameters)[1:]
        out.append(f"| `{name}` | {inspect.getdoc(measure).splitlines()[0]} | {', '.join(f'`{f}`' for f in filters) or 'none'} |")
    out += ["", "## What limits a goal", "", "| `supply` | What there must be enough of |", "|---|---|"] + [f"| `{k}` | {text} |" for k, (_, text) in SUPPLIES.items()]
    out += ["", "## How a twist chooses its topic", "", "| `pick` | It takes |", "|---|---|"] + [f"| `{k}` | {inspect.getdoc(f).splitlines()[0]} |" for k, f in PICKS.items()]
    return out


def cmd_list(args):
    for name in TABLES:
        print(f"\n{name}")
        for row in table(name).values():
            goals = "/".join(map(str, row["tiers"])) if name == "badges" else row.get("goal", "")
            what = counted(row["count"]) if "count" in row else f"{row.get('kind', 'next step')} at L{row.get('aim', '?')}, {row.get('pick', 'the queue')}"
            print(f"  {row['id']:<14} {row.get('group', row.get('family')):<9} {row['name']:<24} {goals!s:<16} {what}{'  RETIRED' if row.get('retired') else ''}")


def cmd_check(args):
    found = table_problems()
    for text in found:
        print("  ERROR    " + text)
    print("The tables are valid." if not found else f"{len(found)} problem(s).")
    return 1 if found else 0


def made_up(date, topic="t", kind="compute", aim=2, shows=2, **more):
    """A fact for a scenario."""
    return dict({"date": date, "topic": topic, "area": "maths", "kind": kind, "aim": aim, "shows": shows, "unaided": True, "by": "claude", "sure": False,
                 "call": False, "review": False, "regained": False, "mended": False, "first": False, "climbed": [], "keystone": False}, **more)


def made_up_sheet(date, share=1.0, mode="practice", minutes=60, **more):
    q = dict({"question": "X SP24 MT1 Q1", "source": "X SP24 MT1", "sort": "exam", "graded": True, "tried": True, "helped": False, "share": share, "on_pace": True, "better": False}, **more)
    return {"handed": date, "status": "graded", "mode": mode, "share": share, "minutes": minutes, "questions": [q]}


def cmd_selftest(args):
    d = [f"2026-01-{n:02d}" for n in range(1, 32)]                       # the 5th is a Monday
    world = World([made_up(d[4]), made_up(d[4], kind="explain", aim=3, shows=3, area="signals"), made_up(d[6], shows=0),
                   made_up(d[6], kind="explain", aim=3, shows=2, unaided=False), made_up(d[7], by="drill", climbed=[2, 3], mended=True)],
                  [made_up_sheet(d[5]), made_up_sheet(d[6], 0.6, helped=True), made_up_sheet(d[8], 0.75, "exam", 80), made_up_sheet(d[20], 1.0, "exam", 80)])

    def have(count, since="", until="9999"):
        return sum(n for _, n in ticks(count, world, since, until))

    day = {"type": "checkin", "date": d[4], "daily": [{"type": "climb", "topic": "t", "kind": "compute", "aim": 2}, {"type": "teach", "topic": "t", "kind": "explain", "aim": 3},
                                                     {"type": "kinds", "goal": 3}]}
    old = {"type": "checkin", "date": d[4], "daily": [{"topic": "t", "kind": "compute", "aim": 2}]}
    cases = [
        ("an answer with nothing usable does not count", have({"of": "answers"}), 3),
        ("a hinted answer does not count", have({"of": "answers", "kind": "explain"}), 1),
        ("a filter can name several kinds", have({"of": "answers", "kind": ["explain", "compute"]}), 3),
        ("drills are counted apart", have({"of": "answers", "by": "drill", "passed": True}), 1),
        ("different areas count once each", have({"of": "distinct", "each": "area"}), 2),
        ("different days count once each", have({"of": "distinct", "each": "day"}), 2),
        ("a window cuts the count", have({"of": "distinct", "each": "day"}, d[5]), 1),
        ("one answer can earn two levels", have({"of": "levels"}), 2),
        ("a level can be asked for by number", have({"of": "levels", "level": 3}), 1),
        ("levels on a keystone are counted apart", [sum(n for _, n in ticks({"of": "levels", "keystone": k}, World([made_up(d[0], climbed=[2]), made_up(d[1], climbed=[2], keystone=True)])))
                                                    for k in (False, True)], [2, 1]),
        ("questions on paper", have({"of": "problems"}), 4),
        ("with the ladder closed", have({"of": "problems", "ladder": False}), 3),
        ("and at least 70% of the points", have({"of": "problems", "ladder": False, "share": 0.7}), 3),
        ("one exam sat twice counts once", have({"of": "sheets", "mode": "exam"}), 1),
        ("the second sitting can still earn the perfect paper", [t for t, _ in ticks({"of": "sheets", "mode": "exam", "share": 1.0}, world)], [d[20]]),
        ("a sheet can be asked for by length", have({"of": "sheets", "minutes": 60}), 3),
        ("a goal is dated by the day it was reached", progress({"of": "distinct", "each": "day"}, 2, world)["done_on"], d[7]),
        ("progress stops at the goal", progress({"of": "problems"}, 2, world)["have"], 2),
        ("a streak counts its longest run", sum(n for _, n in ticks({"of": "streak"}, World([made_up(x) for x in (d[0], d[1], d[3], d[9], d[10])]))), 3),
        ("a week away and back is a return", have({"of": "returns"}) + sum(n for _, n in ticks({"of": "returns"}, World([made_up(d[0]), made_up(d[8])]))), 1),
        ("the day's questions and side quests each find their answers", [c["done"] for c in day_state(day, world)], [True, True, False]),
        ("and show how far they have got", [c["have"] for c in day_state(day, world)], [1, 1, 2]),
        ("a challenge dealt before the types existed still works", [c["done"] for c in day_state(old, world)], [True]),
        ("one answer settles one question", [c["done"] for c in day_state(dict(day, daily=day["daily"][:1] * 2), world)], [True, False]),
        ("a misstep challenge needs the misstep closed", [c["done"] for date in (d[4], d[7]) for c in
                                                          day_state({"date": date, "daily": [{"type": "mend", "topic": "t", "kind": "compute", "aim": 2}]}, world)], [False, True]),
        ("the tables are valid", table_problems(), []),
        ("a filter that does not exist is caught", len(count_problems({"of": "problems", "speed": 1})), 1),
        ("a daily challenge cannot count sweeps", len(count_problems({"of": "sweeps"}, late=False)), 1),
        ("a goal that today's work has already reached is not dealt",
         [goal_of({"count": {"of": "problems"}, "goal": 1}, SimpleNamespace(world=world, today=x)) for x in (d[20], d[30])], [0, 1]),
        ("past questions from the same term count once",
         sum(n for _, n in ticks({"of": "terms"}, World(sheets=[made_up_sheet(d[0], source="X SP24 MT1"), made_up_sheet(d[1], source="X SP24 FINAL"),
                                                               made_up_sheet(d[2], source="X FA23 MT1"), made_up_sheet(d[3], source="X FA22 MT1", tried=False)]))), 2),
        ("three terms are not dealt when the past questions cover only two",
         [goal_of(table("weekly")["terms"], SimpleNamespace(world=World(), today=d[0], terms=n)) for n in (0, 2, 3, 9)], [0, 0, 3, 3]),
        ("every badge can be worked out on an empty record", {b["have"] for b in badge_state(World())}, {0}),
    ]
    week = {"type": "weekly", "date": d[6], "challenge": "days", "goal": 4}
    cases.append(("a weekly challenge counts from the day it was dealt to Sunday", (week_state(week, world)["have"], week_state(week, world)["ends"]), (1, d[10])))
    failed = [f"{name}: got {got!r}, expected {want!r}" for name, got, want in cases if got != want]
    for text in failed:
        print("  FAIL  " + text)
    print(f"{len(cases) - len(failed)} of {len(cases)} challenge and badge scenarios pass.")
    return 1 if failed else 0


def main():
    p = argparse.ArgumentParser(description="Challenges and badges. See docs/game-framework.md.")
    p.add_argument("command", choices=("list", "check", "selftest"))
    args = p.parse_args()
    return {"list": cmd_list, "check": cmd_check, "selftest": cmd_selftest}[args.command](args) or 0


if __name__ == "__main__":
    sys.exit(main())

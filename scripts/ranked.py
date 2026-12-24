#!/usr/bin/env python3
"""Ranked: the points out of 100 that the learner would earn on a past final of a course today.

    python3 scripts/ranked.py show --course "EECS 127"                 the number, what it is made of, and what would raise it
    python3 scripts/ranked.py next --course "EECS 127" --minutes 25 --count 3    the next questions with no answers written yet, for the `sheet` skill
    python3 scripts/ranked.py deal --course "EECS 127" --minutes 25    deal a ranked sheet
    python3 scripts/ranked.py selftest                                 run the built-in scenarios

The number is 100 x met x form. Met is the share of what past exams asked that lies on topics the learner has met. Form is the
share of the points earned on ranked questions, the newest counting most. Both are worked out from the evidence and from
what the game dealt, each time they are asked for. The learner's own marks count until the grade is there, and a tier is
kept only when grades have reached it. The rules, and why each is there, are in game/features/ranked.md.
Standard library only.
"""

import argparse
import collections
import datetime
import json
import math
import os
import random
import sys
import tempfile
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gamebase as B  # noqa: E402
import learner as L  # noqa: E402
import momentos as m  # noqa: E402
import sheet as S  # noqa: E402

# ---- the rules in numbers. game/features/ranked.md explains each one
PLACE = 5                             # ranked questions with a result before there is a number
OPENS = 5                             # questions that could be asked before Ranked opens in a course
FADE = 0.9                            # what each later question leaves of the weight of an earlier one
SPREAD, GUESS = 0.35, 3               # how far questions scatter, taken for granted as if three more had shown it
MODEL = 0.05                          # what the number is off by when nothing is wrong with the questions (a simulation of 300 learners)
HALF_LIFE = 4                         # years in which a past paper loses half its chance of being drawn, as in m.concept_weight
TIERS = [(0, "Foothill", "IV"), (10, "Foothill", "III"), (20, "Foothill", "II"), (30, "Foothill", "I"),
         (40, "Ridge", "IV"), (45, "Ridge", "III"), (50, "Ridge", "II"), (55, "Ridge", "I"),
         (60, "High camp", "IV"), (65, "High camp", "III"), (70, "High camp", "II"), (75, "High camp", "I"), (80, "Summit", "")]
LENGTHS = (15, 25, 50)                # minutes that a ranked sheet can take
TINY = 1e-9


# ---------------------------------------------------------------------------------------------- the number

def weights(rec, course):
    """{topic: its share of what past exams asked, the newer ones counting more}, adding up to 1, or {} when no past exam is known."""
    cur, out = rec.curricula[course], {}
    for c in cur.get("concepts", []):
        tid, w = m.resolve_id(c.get("topic", ""), rec.renames), m.concept_weight(c, cur, "FINAL")[1]
        if w and tid in rec.topics:
            out[tid] = out.get(tid, 0) + w
    total = sum(out.values())
    return {t: w / total for t, w in out.items()} if total else {}


def met_on(events):
    """{topic: the day of the first graded answer that showed L1 or more}. What the learner says of themselves does not count."""
    out = {}
    for e in events:
        if e["kind"] != "self" and e["shows"] >= 1:
            out[e["topic"]] = min(out.get(e["topic"], e["date"]), e["date"])
    return out


def rated(sheets, course, until=None):
    """The ranked questions that have a result, in the order in which the learner had them: by the grade, or until then by the
    learner's own marks. One that was started and then put away earned nothing, unless that was after the final, the day until. day: when
    it was worked. date: when the result was known. final: neither this one nor any before it waits for a grade."""
    out, final = [], True
    for s in sheets:
        last = math.inf if s["handed_at"] is None else s["handed_at"]    # the hand-in settles the order: what has no mark by then comes there
        for q in sorted(s["questions"], key=lambda q: (last if q["called_at"] is None else min(last, q["called_at"]), q["n"])) if s["mode"] == "ranked" and s["course"] == course else ():
            own = S.call(q)
            if q["graded"]:
                row = {"share": q["own"], "by": "grade", "date": max([p["result"]["date"] for p in q["parts"] if p["result"]] + [p["blanked"] for p in q["parts"] if p["blank"]] + [s["handed"] or s["date"]])}
            elif s["status"] == "closed" and s["closed"] <= (until or s["closed"]):
                if not S.started(s, q):
                    continue
                row = {"share": 0.0, "by": "away", "date": s["closed"]}
            else:
                final = False
                if not own:
                    continue
                row = {"share": own["share"], "by": "count", "date": own["date"]}
            out.append(dict(row, day=q["worked"] or s["handed"] or s["date"], final=final, sheet=s["id"], question=q["question"], of=q["of"], seconds=q["seconds"], minutes=q["minutes"],
                            parts=[{"topic": p["topic"], "of": p["of"]} for p in q["parts"]]))
    return out


def form(rows):
    """(the share of the points earned, its variance from question to question, how many equal questions the weights are worth)."""
    w = [r["of"] * FADE ** (len(rows) - 1 - k) for k, r in enumerate(rows)]
    mean = sum(a * r["share"] for a, r in zip(w, rows)) / sum(w)
    return mean, sum(a * (r["share"] - mean) ** 2 for a, r in zip(w, rows)) / sum(w), sum(w) ** 2 / sum(a * a for a in w)


def number(rows, met):
    """(the number, give or take), or None before the placement is done. met: the share of the exams on topics that were met."""
    if len(rows) < PLACE:
        return None
    mean, spread, n = form(rows)
    return 100 * met * mean, 100 * math.sqrt(met ** 2 * (n * spread + GUESS * SPREAD ** 2) / (n + GUESS) / n + MODEL ** 2)


def tier(x):
    """The tier and the division of a number, and where the division begins and ends."""
    k = max(i for i, (floor, _, _) in enumerate(TIERS) if x >= floor - TINY)
    floor, name, division = TIERS[k]
    above = TIERS[k + 1] if k + 1 < len(TIERS) else None
    return {"name": name, "division": division, "from": floor, "to": above[0] if above else 100, "above": {"name": above[1], "division": above[2]} if above else None}


def moves(rows, met):
    """Each row with what it did to the number (None while the placement lasts). met: a function of the day."""
    out = []
    for k, r in enumerate(rows):
        before, after = number(rows[:k], met(r["date"])), number(rows[:k + 1], met(r["date"]))
        out.append(dict(r, won=r["share"] >= S.OWN - TINY, change=round(after[0] - before[0], 1) if before else None, after=round(after[0], 1) if after else None))
    return out


def timeline(rows, met, days):
    """The number at the end of each of these days, and its peak: the highest that it stood at after any question of the day. From
    what is final. So a question that waits for its grade holds up those after it: a bad one cannot be left out, and a late grade
    never takes a peak away. A topic that was met counts for all of its day: the record knows days, and not hours."""
    out, k = [], 0
    for day in sorted(days):
        first = k
        while k < len(rows) and rows[k]["final"] and rows[k]["date"] <= day:
            k += 1
        stood = [number(rows[:n], met(day))[0] for n in range(max(first, PLACE), k + 1)]
        if stood:
            out.append({"date": day, "number": round(stood[-1], 1), "peak": round(max(stood), 1)})
    return out


def stakes(rows, met, of):
    """What a question worth so many points can do to the number, and the points at which it stays where it is."""
    now = number(rows, met)
    if not now:
        return None
    up, down = (number(rows + [{"share": x, "of": of}], met)[0] - now[0] for x in (1.0, 0.0))
    return {"up": round(up, 1), "down": round(-down, 1), "even": round(form(rows)[0] * of, 1)}


# ------------------------------------------------------------------------------------------- the questions

def answers_ready(folder, course, q):
    """Whether every part of a question has its answer written, so that the learner can mark it at once."""
    steps = (S.ladder(folder, course, q["question"]) or {}).get("parts") or {}
    return all((steps.get(p["part"]) or {}).get("answer") for p in q["parts"])


def last_seen(sheets):
    """{question: the day it was last on a sheet}. One that was never started, on a sheet that was put away, was not seen."""
    return {q["question"]: s["date"] for s in sheets for q in s["questions"] if s["status"] != "closed" or S.started(s, q)}


def askable(rec, course, sheets):
    """The past exam questions that Ranked may draw once their topics are met: whole ones, from papers that are not kept unseen."""
    questions = S.pool(rec, course)
    kept = S.reserved(rec, questions, sheets)
    return [q for q in questions.values() if q["sort"] == "exam" and q["source"] not in kept and not q["figure_missing"]]


def can_come(q, met, seen, today):
    """Whether every part asks about something the learner has met, and the question has not been seen for a month."""
    return all(p["topic"] in met for p in q["parts"]) and (q["question"] not in seen or B.days_between(seen[q["question"]], today) >= S.FRESH_DAYS)


def unit_of(units, parts):
    """The unit that a question is about: the one with the most of its points."""
    share = {}
    for p in parts:
        u = units.get(p["topic"], "")
        share[u] = share.get(u, 0) + p["of"]
    return max(sorted(share), key=share.get)


def early(q, newest):
    """Where a question stands in its unit, from 0 to 1, by a draw that is made once and then stays. A newer paper is likelier to be high up."""
    return random.Random(f"ranked {q['question']}").random() ** (2 ** ((newest - q["year"]) / HALF_LIFE))


def draw(rows, minutes, goal, asked, seen=(), ready=(), newest=0):
    """The next questions that fit the time, in the order they come. When none fits, the shortest one, whole.

    An exam is a mix, and the number is about an exam. So the next question comes from the unit that past exams ask for most and that
    Ranked has asked least. goal: {unit: its weight, on topics that were met}. asked: (unit, points) of every ranked question so far, weighed
    here as in the form. Inside a unit, one never seen comes first, then one with its answers written. And one never seen that has its answers
    written goes before all others: they were written so that its result can be seen at once.
    Without the mix, the end of a term would ask about the newest topics only. See game/features/ranked.md."""
    have, picked, left, whole = {}, [], list(rows), sum(goal.values()) or 1

    def add(unit, of):
        for u in have:
            have[u] *= FADE
        have[unit] = have.get(unit, 0) + of

    def behind(unit):
        return goal.get(unit, 0) / whole - have.get(unit, 0) / (sum(have.values()) or 1)

    def place(q):
        return q["question"] in seen, q["question"] not in ready, not (q["pictures"] or q["lines"]), -early(q, newest), q["question"]

    for unit, of in asked:
        add(unit, of)
    while len(picked) < S.MAX_QUESTIONS:
        fits = [q for q in left if sum(p["minutes"] for p in picked) + q["minutes"] <= minutes * 1.1]
        fits = [q for q in fits if q["question"] in ready and q["question"] not in seen] or fits
        if not fits:
            break
        unit = max(sorted({q["unit"] for q in fits}), key=behind)
        q = min((q for q in fits if q["unit"] == unit), key=place)
        picked.append(q)
        left.remove(q)
        add(unit, sum(p["of"] for p in q["parts"]))
    return picked or sorted(left, key=lambda q: (q["minutes"], place(q)))[:1]


# ------------------------------------------------------------------------------------ where the learner stands

class Standing:
    """One course, on one day."""

    def __init__(self, rec, folder, course, sheets, events):
        self.rec, self.folder, self.course, self.today, self.sheets = rec, folder, course, rec.today, sheets
        finals = [e for e in rec.profile.get("exams", []) or [] if isinstance(e, dict) and e.get("course") == course and e.get("name") == "FINAL" and L.is_date(e.get("date", ""))]
        final = max(finals, key=lambda e: e["date"], default={})
        self.until, self.score = final.get("date"), final.get("score") if B.amount(final.get("score")) else None
        self.weights, self.days = weights(rec, course), met_on(events)
        # after the final, neither new work nor a sheet that is put away moves the number. A late mark or grade of old work does
        self.rows = moves([r for r in rated(sheets, course, self.until) if r["day"] <= (self.until or r["day"])], self.met)
        self.units = {}
        for c in rec.curricula[course].get("concepts", []):
            self.units.setdefault(m.resolve_id(c.get("topic", ""), rec.renames), c.get("unit") or "")
        self.pool, self.seen = askable(rec, course, sheets), last_seen(sheets)
        self.come = [dict(q, unit=unit_of(self.units, q["parts"])) for q in self.pool if can_come(q, self.days, self.seen, self.today)]
        self.ready = {q["question"] for q in self.come if answers_ready(folder, course, q)}

    def met(self, day):
        """The share of the past exams on topics met by a day. After the learner's own final it stays what it was."""
        day = min(day, self.until or day)
        return sum(w for t, w in self.weights.items() if self.days.get(t, "9999") <= day)

    def upcoming(self, minutes, sheets=1):
        """The questions of the next sheets of a length, sheet by sheet, if nothing else happens in between."""
        goal, asked = {}, [(unit_of(self.units, r["parts"]), r["of"]) for r in self.rows]
        for t in self.days:
            if t in self.weights:
                goal[self.units.get(t, "")] = goal.get(self.units.get(t, ""), 0) + self.weights[t]
        left, out, newest = list(self.come), [], max((q["year"] for q in self.pool), default=0)
        while left and len(out) < sheets:
            out.append(draw(left, minutes, goal, asked, self.seen, self.ready, newest))
            names = {q["question"] for q in out[-1]}
            asked += [(q["unit"], sum(p["of"] for p in q["parts"])) for q in out[-1]]
            left = [q for q in left if q["question"] not in names]
        return out

    def bare(self):
        """The questions that have no result yet, on the first ranked sheet that was handed in with one: (the sheet, its questions), or (None, [])."""
        for s in self.sheets:
            left = [q for q in s["questions"] if not q["graded"] and not S.call(q)] if s["status"] == "handed" and s["mode"] == "ranked" and s["course"] == self.course else []
            if left:
                return s["id"], left
        return None, []

    def waits(self):
        """The ranked sheet that holds up the next one, or None."""
        return self.bare()[0]

    def markable(self):
        """Whether the learner's marks alone would let the next one come: every answer that they need is written."""
        return all(answers_ready(self.folder, self.course, dict(q, parts=[p for p in q["parts"] if not (p["mark"] or p["result"] or p["blank"])])) for q in self.bare()[1])

    def status(self):
        if self.until and self.until < self.today:
            return "over"
        if self.waits():
            return "wait"
        if len(self.come) < OPENS and not any(s["mode"] == "ranked" and s["course"] == self.course for s in self.sheets):
            return "shut"                                                   # once a first sheet was dealt, it does not shut again
        if not self.come:
            return "dry"
        return "rest" if [r["won"] for r in self.rows if r["day"] == self.today][-2:] == [False, False] else "open"

    def back(self):
        """The day on which waiting alone opens Ranked again, or None when it never does: the season may be over by then."""
        rested = [L.add_days(self.seen[q["question"]], S.FRESH_DAYS) for q in self.pool if q["question"] in self.seen and all(p["topic"] in self.days for p in q["parts"])]
        days = {"rest": [L.add_days(self.today, 1)], "dry": rested}.get(self.status(), [])
        return min((d for d in days if self.today < d <= (self.until or d)), default=None)

    def why_not(self):
        """Why no ranked sheet can be had now, in a sentence, or None when one can."""
        return {"over": f"The season of {self.course} ended with its final on {self.until}.",
                "wait": "A question on your last ranked sheet has no result yet. " + ("Mark it, or ask Claude to grade the sheet." if self.markable() else "Its answer is not written, so ask Claude to grade the sheet."),
                "rest": "You lost two of today's ranked questions in a row. " + ("Ranked opens again tomorrow." if self.back() else "The season ends today.") + " Practice stays open.",
                "shut": f"Ranked opens with {OPENS} past exam questions whose topics you have all met. So far there are {len(self.come)}.",
                "dry": "Every ranked question on the topics you have met was asked in the last month. Meet another topic to let more in."}.get(self.status())

    def way_in(self, drillable):
        """The topics that would open Ranked soonest, in order, with how many questions each lets in after those before it. By
        drills alone when they are enough. Greedy: the topic that completes the most questions, or else brings the most of them close."""
        asks = [{p["topic"] for p in q["parts"]} for q in self.pool if can_come(q, {p["topic"] for p in q["parts"]}, self.seen, self.today)]
        path = []
        for allowed in ({t for t in self.weights if drillable and drillable(t)}, set(self.weights)):
            met, path = set(self.days), []
            count = sum(x <= met for x in asks)
            while count < OPENS and allowed - met:
                near = {t: 0.0 for t in allowed - met}
                for x in asks:
                    left = x - met
                    for t in left if left <= allowed else ():
                        near[t] += 1000.0 if len(left) == 1 else 0.25 ** len(left)
                tid = max(sorted(near), key=lambda t: (near[t], self.weights[t]))
                met.add(tid)
                now = sum(x <= met for x in asks)
                path.append((tid, now - count))
                count = now
            if count >= OPENS:
                break
        return path

    def lifts(self, drillable=None):
        """Three topics that have not been met yet, and what meeting each would do: points on the number, and questions to ask.
        While Ranked is shut they are the shortest way in. After that they are the heaviest ones within reach."""
        def row(tid, lets_in):
            return {"id": tid, "title": self.rec.topics[tid].get("title", tid), "weight": round(self.weights[tid], 4), "gain": None if mean is None else round(100 * self.weights[tid] * mean, 1),
                    "lets_in": lets_in, "drill": bool(drillable and drillable(tid))}

        mean, status = form(self.rows)[0] if len(self.rows) >= PLACE else None, self.status()
        if status == "over":
            return []
        if status == "shut":
            return [row(tid, lets_in) for tid, lets_in in self.way_in(drillable)[:3]]
        out = [row(tid, sum(can_come(q, {**self.days, tid: ""}, self.seen, self.today) for q in self.pool) - len(self.come))
               for tid in S.in_reach(self.rec, self.course) if tid in self.weights and tid not in self.days]
        return sorted(out, key=lambda t: (-t["lets_in"] if status == "dry" else 0, -t["weight"], t["id"]))[:3]

    def past(self):
        """The number at the end of every day that moved it, and the peak of that day."""
        return timeline(self.rows, self.met, {d for t, d in self.days.items() if t in self.weights and d <= (self.until or d)} | {r["date"] for r in self.rows})

    def best(self, past):
        """The best tier of the season: the highest peak from grades, or the best that stood when an earlier ranked sheet was dealt.
        A new paper changes the weights, and with them every number of the past. A tier that the page has promised stays."""
        reached = [p["peak"] for p in past] + [s["best"] for s in self.sheets if s["mode"] == "ranked" and s["course"] == self.course and s["best"] is not None]
        return tier(max(reached)) if reached else None

    def state(self, drillable=None):
        """Everything the page shows about Ranked in this course, or None when it has no past exams."""
        if not self.weights or not self.pool:
            return None
        rows, now, past = self.rows, number(self.rows, self.met(self.today)), self.past()
        timed = [r for r in rows[-10:] if r["seconds"]]
        value, status = round(now[0], 1) if now else None, self.status()
        deals = [(n, (self.upcoming(n) or [[]])[0]) for n in LENGTHS] if status == "open" else []
        return {
            "status": status, "number": value, "give": round(now[1]) if now else None, "change": rows[-1]["change"] if rows else None,
            "counted": sum(r["by"] == "count" for r in rows), "placed": min(len(rows), PLACE), "place": PLACE,
            "bands": [{"name": name, "from": floor} for floor, name, division in TIERS if division in ("IV", "")],
            "tier": tier(value) if now else None, "best": self.best(past),
            "met": round(self.met(self.today), 4), "form": round(form(rows)[0], 4) if rows else None,
            "pace": round(sum(r["seconds"] for r in timed) / sum(60 * r["minutes"] for r in timed), 2) if timed else None,
            "come": len(self.come), "opens": OPENS,
            "deals": [{"minutes": n, "questions": len(qs), "takes": sum(q["minutes"] for q in qs), "ready": sum(q["question"] in self.ready for q in qs)} for n, qs in deals],
            "rows": [{k: r[k] for k in ("sheet", "question", "date", "share", "won", "by", "change", "after")} for r in rows[-10:]],
            "history": past[-60:], "lifts": self.lifts(drillable), "papers": self.papers(),
            "until": self.until, "score": self.score, "waits": self.waits(), "markable": bool(self.waits()) and self.markable(), "back": self.back()}

    def papers(self):
        """Whole papers that were sat, each with the number of the day before: the test of whether the number is true.
        It is made of all that was worked by then, with what is known of it now."""
        out = []
        for s in self.sheets:
            if s["mode"] == "exam" and s["status"] == "graded" and s["course"] == self.course:
                before = number([r for r in self.rows if r["day"] < s["handed"]], self.met(L.add_days(s["handed"], -1)))
                out.append({"exam": s["questions"][0]["source"], "date": s["handed"], "share": round(s["share"], 4), "number": round(before[0], 1) if before else None})
        return out

    def dress(self, view):
        """Adds to a ranked sheet, as the page gets it, what each question did to the number, or what it can still do."""
        if view and view["mode"] == "ranked":
            mine, now, over = {r["question"]: r for r in self.rows if r["sheet"] == view["id"]}, number(self.rows, self.met(self.today)), self.status() == "over"
            view["ranked"] = {"number": round(now[0], 1) if now else None, "tier": tier(round(now[0], 1)) if now else None, "placed": min(len(self.rows), PLACE), "place": PLACE, "over": over}
            for q in view["questions"]:
                r = mine.get(q["question"])
                q["rated"] = {k: r[k] for k in ("by", "won", "share", "change", "after")} if r else None
                q["stakes"] = None if r or over or view["status"] not in ("open", "handed") else stakes(self.rows, self.met(self.today), q["of"])
        return view

    def deal(self, minutes):
        """A new ranked sheet, as a line for the log. Raises GameError when there is none to be had."""
        if any(s["status"] == "open" for s in self.sheets):
            raise B.GameError("There is a sheet open. Hand it in, or put it away, before you take another.")
        if not self.weights or not self.pool:
            raise B.GameError(f"There are no past exam questions for {self.course} yet. docs/sheets.md says how to load some.")
        if isinstance(minutes, bool) or not isinstance(minutes, int) or not 10 <= minutes <= 240:
            raise B.GameError("Minutes must be a whole number from 10 to 240.")
        if self.why_not():
            raise B.GameError(self.why_not())
        entry = S.lines_for(self.rec, self.folder, self.course, self.today, self.upcoming(minutes)[0], "ranked", sum(s["date"] == self.today for s in self.sheets))
        best = self.best(self.past())
        return dict(entry, best=best["from"]) if best else entry

    def to_write(self, count, minutes):
        """The next questions that have no answers yet, for sheets of this length, described for an agent as a sheet is."""
        bare = [q for sheet in self.upcoming(minutes, 4 * count) for q in sheet if q["question"] not in self.ready][:count]
        questions = []
        if bare:
            sheet = S.sheets_of([S.lines_for(self.rec, self.folder, self.course, self.today, bare, "ranked", 0)], [])[0]
            questions = S.briefing(self.rec, self.folder, sheet)["questions"]
        return {"course": self.course, "minutes": minutes, "can_come": len(self.come), "have_answers": len(self.ready), "ladders_to_write": [q["question"] for q in bare], "questions": questions}


# ------------------------------------------------------------------------------------------ the commands

def words(t):
    """A tier in words, as in Ridge IV."""
    return f"{t['name']} {t['division']}".strip()


def signed(x):
    return "stays" if abs(x) < 0.05 else f"{'up' if x > 0 else 'down'} {abs(x):g}"


def report(course, r, why_not=None):
    """The state of Ranked in a few lines, and why it is closed when it is."""
    if not r:
        return f"{course} has no past exams, so it has no ranked number."
    out = []
    if r["number"] is None:
        out.append(f"{course}, ranked: no number yet. {r['placed']} of the {r['place']} placement questions have a result.")
    else:
        out.append(f"{course}, ranked: {r['number']:g} of 100, give or take {r['give']}. {words(r['tier'])}." + (f" Best: {words(r['best'])}." if r["best"] else ""))
        if r["tier"]["above"]:
            out.append(f"  {r['tier']['to'] - r['number']:.1f} points to {words(r['tier']['above'])}.")
        if r["counted"]:
            out.append(f"  {r['counted']} of the results " + ("is by the learner's own count, until it is graded." if r["counted"] == 1 else "are by the learner's own count, until they are graded."))
    out.append(f"  Met: {r['met']:.0%} of what past exams ask." + ("" if r["form"] is None else f" Form: {r['form']:.0%} of the points on ranked questions."))
    out.append(f"  {why_not}" if why_not else f"  {r['come']} question{'s' if r['come'] != 1 else ''} can come.")
    for d in r["deals"]:
        out.append(f"  {d['minutes']} minutes would be {d['questions']} question{'s' if d['questions'] != 1 else ''} of {d['takes']} minutes, {d['ready']} with the answers written.")
    for x in r["rows"][-5:]:
        out.append(f"  {x['date']}  {x['question']}: {'won' if x['won'] else 'lost'}, {x['share']:.0%}" + ("" if x["change"] is None else f", {signed(x['change'])}")
                   + {"count": ", by the learner's count", "away": ", put away", "grade": ""}[x["by"]])
    for t in r["lifts"]:
        out.append(f"  Not met yet: {t['title']}, {t['weight']:.0%} of what past exams ask" + (f", worth {t['gain']:g} points" if t["gain"] else "") + (f", lets {t['lets_in']} in" if t["lets_in"] else "") + (" (has a drill)" if t["drill"] else ""))
    return "\n".join(out)


def standing(args, folder):
    import game as G                                                    # game.py imports this file, so it is asked for only here
    g = G.Game(folder, args.today)
    return g, g.standing(B.pick_course(g.rec, args.course))


def cmd_show(args, folder):
    g, here = standing(args, folder)
    print(report(here.course, here.state(g.drillable), here.why_not()))


def cmd_next(args, folder):
    _, here = standing(args, folder)
    print(json.dumps(here.to_write(args.count, args.minutes), indent=1, ensure_ascii=False))


def cmd_deal(args, folder):
    g, here = standing(args, folder)
    g.deal_sheet(here.course, args.minutes, mode="ranked")
    s = standing(args, folder)[0].sheets[-1]
    print(f"{s['id']}: {len(s['questions'])} ranked questions, {s['minutes']} minutes. No cue, hint or solution opens before an answer is locked.")


def cmd_selftest(args, folder):
    import game as G

    def day(n):
        return L.add_days("2026-01-05", n)                               # day 0 is a Monday

    def name(q):
        return f"X SP20 MT Q{q}"

    def dealt(when, sid, count=3, mode="ranked"):
        return {"type": "sheet", "date": when, "id": sid, "course": "X", "mode": mode, "minutes": 10 * count, "questions": [
            {"question": name(n + 1), "minutes": 10, "parts": [{"part": "a", "topic": "t", "kind": "compute", "aim": 2, "of": 10, "minutes": 10}]} for n in range(count)]}

    def on(kind, when, sid, q=None, **more):
        return dict({"type": kind, "date": when, "sheet": sid}, **({"question": name(q)} if q else {}), **({"part": "a"} if q and kind != "lap" else {}), **more)

    def grade(when, sid, q, points):
        return {"date": when, "topic": "t", "kind": "compute", "aim": 2, "shows": 2, "session": sid, "item": name(q) + "a", "points": points, "of": 10}

    def rows(log, events=()):
        return [(r["by"], r["share"]) for r in rated(S.sheets_of(log, list(events)), "X")]

    def results(shares, by="grade", first=0, final=True):
        return [{"share": x, "of": 10, "by": by, "date": day(first + k), "day": day(first + k), "final": final and by != "count"} for k, x in enumerate(shares)]

    def season(seed):
        """Forty days on which sheets are dealt, marked, looked at again, handed in, graded, left blank and put away in any order, and new
        topics are met. Whether the best number ever fell."""
        r, log, events, best = random.Random(seed), [], [], 0.0
        for n in range(40):
            now, sheets = day(n), S.sheets_of(log, events)
            if r.random() < 0.3:
                events.append({"date": now, "topic": "a new one"})
            open_, waiting = next((s for s in sheets if s["status"] == "open"), None), [s for s in sheets if s["status"] == "handed"]
            if open_:
                for q in r.sample([1, 2, 3], r.randint(0, 3)):
                    log += [on("rung", now, open_["id"], q, rung="cue")] if open_["questions"][q - 1]["parts"][0]["locked"] else [on("lock", now, open_["id"], q)]
                    log += [on("mark", now, open_["id"], q, mark=r.choice(list(B.MARKS)))] if r.random() < 0.8 else []
                if r.random() < 0.7:
                    log.append(on(r.choice(["handin", "handin", "handin", "close"]), now, open_["id"]))
            elif waiting and r.random() < 0.6:
                s = r.choice(waiting)
                q = r.choice([q for q in s["questions"] if not q["graded"]])
                if r.random() < 0.2:
                    log.append(on("close", now, s["id"]))
                elif r.random() < 0.3 and not q["parts"][0]["mark"]:
                    log.append(on("mark", now, s["id"], q["n"], mark="right"))
                elif r.random() < 0.3:
                    log.append(on("blank", now, s["id"], q["n"]))
                else:
                    events.append(grade(max([s["handed"]] + [e["date"] for e in events]), s["id"], q["n"], r.randint(0, 10)))
            elif not any(not S.call(q) for s in waiting for q in s["questions"]):
                log.append(dealt(now, f"s{n}"))
            grown = lambda when: min(1.0, 0.4 + 0.05 * sum(e["topic"] == "a new one" and e["date"] <= when for e in events))  # noqa: E731
            peak = max([x["peak"] for x in timeline(rated(S.sheets_of(log, events), "X"), grown, {day(k) for k in range(n + 1)})], default=0.0)
            if peak < best:
                return False
            best = peak
        return True

    sheet = dealt(day(0), "s1")
    lock = [on("lock", day(0), "s1", q, confidence=60) for q in (1, 2)]
    marks = [on("mark", day(0), "s1", 1, mark="right"), on("mark", day(0), "s1", 2, mark="wrong")]
    away, handed = [on("close", day(0), "s1")], [on("handin", day(0), "s1")]
    pair = dict(sheet, questions=[dict(sheet["questions"][0], parts=[dict(sheet["questions"][0]["parts"][0], part=p, of=5) for p in "ab"])])
    both_locked = [dict(on("lock", day(0), "s1", 1), part=p) for p in "ab"]
    mark_of = lambda p, what: dict(on("mark", day(0), "s1", 1, mark=what), part=p)  # noqa: E731
    graded_a = lambda points: [dict(grade(day(1), "s1", 1, points), of=5)]  # noqa: E731
    five = results([0.4, 0.6, 0.5, 0.8, 0.7])                             # the numbers below were worked out apart from this file, with exact fractions
    all_met = lambda when: 1.0  # noqa: E731
    both = {"a": 0.3, "b": 0.1}                                          # two units, one asked three times as much as the other

    def ask(unit, minutes=10, k=0):
        return {"question": f"{unit}{k}", "unit": unit, "minutes": minutes, "year": 2020, "pictures": ["x"], "lines": None, "parts": [{"part": "", "topic": "t", "of": 10}]}

    walk = moves(five + results([1.0, 0.0, 0.5], first=5), all_met)
    peak = results([0.9] * 5) + results([0.0] * 4, first=5)
    cases = [
        ("the learner's marks count until the grade is there", rows([sheet] + lock + marks + [on("handin", day(0), "s1")]), [("count", 1.0), ("count", 0.25)]),
        ("then the grade does, and a blank counts as nothing",
         rows([sheet] + lock + marks + [on("handin", day(0), "s1"), on("blank", day(1), "s1", 3)], [grade(day(1), "s1", 1, 4), grade(day(1), "s1", 2, 6)]), [("grade", 0.4), ("grade", 0.6), ("grade", 0.0)]),
        ("a later mark takes the place of an earlier one", rows([sheet] + lock + marks + [on("mark", day(0), "s1", 1, mark="slip")])[0], ("count", 0.75)),
        ("a question that was started and put away earned nothing, whatever its mark", rows([sheet, lock[0], marks[0]] + away), [("away", 0.0)]),
        ("a minute on the clock is a start, and 59 seconds are not",
         (rows([sheet, on("lap", day(0), "s1", 1, seconds=59)] + away), rows([sheet, on("lap", day(0), "s1", 1, seconds=60)] + away)), ([], [("away", 0.0)])),
        ("handing in opens every answer, so a sheet that is put away after it counts whole", (rows([sheet] + handed + away), len(last_seen(S.sheets_of([sheet] + handed + away, [])))), ([("away", 0.0)] * 3, 3)),
        ("one that was put away with nothing started was not seen", (rows([sheet] + away), last_seen(S.sheets_of([sheet] + away, []))), ([], {})),
        ("what is put away belongs to the day of its work", [(r["day"], r["date"]) for r in rated(S.sheets_of([sheet, on("lap", day(0), "s1", 1, seconds=70), on("close", day(3), "s1")], []), "X")], [(day(0), day(3))]),
        ("to look at a finished question again is not work: not by a rung, and not by the clock",
         [r["day"] for r in rated(S.sheets_of([sheet, lock[0], marks[0], on("rung", day(1), "s1", 1, rung="cue"), on("lap", day(2), "s1", 1, seconds=90)], []), "X")], [day(0)]),
        ("a blank is known on the day it is written down", [(r["day"], r["date"]) for r in rated(S.sheets_of([sheet, lock[0]] + handed + [on("blank", day(4), "s1", 1)], []), "X")], [(day(0), day(4))]),
        ("a sheet that is put away after the final keeps the results it had",
         [[(r["by"], r["share"]) for r in rated(S.sheets_of([sheet] + lock + marks + end + [on("close", day(3), "s1")], []), "X", until)] for until in (day(2), day(3)) for end in ([], handed)],
         [[("count", 1.0), ("count", 0.25)]] * 2 + [[("away", 0.0)] * 2, [("away", 0.0)] * 3]),
        ("a part that is graded counts with its grade, and the rest with the marks", rows([pair] + both_locked + [mark_of("a", "right"), mark_of("b", "right")] + handed, graded_a(0)), [("count", 0.5)]),
        ("also when it was never marked", rows([pair] + both_locked + [mark_of("b", "right")] + handed, graded_a(5)), [("count", 1.0)]),
        ("the results stand in the order in which the learner had them, and the grades leave them there",
         (rows([sheet] + lock + marks[::-1]), rows([sheet] + lock + marks[::-1] + handed, [grade(day(1), "s1", q, q) for q in (1, 2, 3)])),
         ([("count", 0.25), ("count", 1.0)], [("grade", 0.2), ("grade", 0.1), ("grade", 0.3)])),
        ("a mark after the hand-in leaves the order as it was", rows([sheet] + handed + [on("mark", day(2), "s1", 1, mark="right")], [grade(day(1), "s1", 2, 2), grade(day(1), "s1", 3, 3)]), [("count", 1.0), ("grade", 0.2), ("grade", 0.3)]),
        ("a practice sheet is not rated", rows([dealt(day(0), "s1", mode="practice")] + lock + marks), []),
        ("the spec's form", round(form(five)[0], 5), 0.61655),
        ("a sixth question with every point", round(form(five + results([1.0]))[0], 5), 0.69839),
        ("a question counts by its points", round(form([dict(r, of=10 if k == 0 else 5) for k, r in enumerate(results([1.0, 0.5, 0.5, 0.5, 0.5]))])[0], 5), 0.63809),
        ("the number, and give or take", [round(x, 2) for x in number(five, 1.0)], [61.66, 12.03]),
        ("half of the final met is half of the number", [round(x, 2) for x in number(five, 0.5)], [30.83, 7.41]),
        ("five equal results are not certainty", round(number(results([0.5] * 5), 1.0)[1], 2), 10.96),
        ("no number before five results", number(five[:4], 1.0), None),
        ("the changes add up to the number", (walk[4]["change"], walk[5]["change"], round(walk[4]["after"] + sum(r["change"] for r in walk[5:]) - walk[-1]["after"], 0)), (None, 8.2, 0)),
        ("what a question can do", stakes(five, 1.0, 10), {"up": 8.2, "down": 13.2, "even": 6.2}),
        ("the tiers", [words(tier(x)) for x in (0, 38, 39.9, 40, 59.9, 60, 79.9, 80, 100)],
         ["Foothill IV", "Foothill I", "Foothill I", "Ridge IV", "Ridge I", "High camp IV", "High camp I", "Summit", "Summit"]),
        ("what stands above a tier", (tier(38)["to"], words(tier(38)["above"]), tier(85)["above"]), (40, "Ridge IV", None)),
        ("a bad run lowers the number and leaves the best", (max(x["peak"] for x in timeline(peak, all_met, {r["date"] for r in peak})), round(number(peak, 1.0)[0])), (90.0, 39)),
        ("a good question counts for the best, also when a bad one follows on the same day",
         [(x["number"], x["peak"]) for x in timeline([dict(r, date=day(9)) for r in five + results([1.0, 0.0])], all_met, {day(9)})], [(round(number(five + results([1.0, 0.0]), 1.0)[0], 1), 69.8)]),
        ("what waits for its grade holds up those after it", [x["date"] for x in timeline(five + results([0.0], "count", 5) + results([1.0], first=6, final=False), all_met, {day(n) for n in range(9)})], [day(n) for n in range(4, 9)]),
        ("in no order of grading does the best ever fall", [n for n in range(200) if not season(n)], []),
        ("the learner's own count never makes a best", timeline(results([1.0] * 6, by="count"), all_met, {day(9)}), []),
        ("a self-rating meets no topic, and neither does an answer that showed nothing",
         met_on([{"date": day(0), "topic": "a", "kind": "self", "shows": 4}, {"date": day(0), "topic": "b", "kind": "compute", "shows": 0},
                 {"date": day(2), "topic": "c", "kind": "compute", "shows": 1}, {"date": day(1), "topic": "c", "kind": "recall", "shows": 1}]), {"c": day(1)}),
        ("a question longer than the time comes alone", [q["minutes"] for q in draw([ask("a", 40), ask("a", 30)], 15, both, [])], [30]),
        ("a sheet takes what fits, and no more", (lambda ms: (len(ms), 30 in ms, sum(ms) <= 27))([q["minutes"] for q in draw([ask("a", x) for x in (12, 30, 8, 9)], 25, both, [])]), (2, False, True)),
        ("a sheet has the mix of the exams: three to one", collections.Counter(q["unit"] for q in draw([ask(u, 10, k) for u in "ab" for k in range(12)], 120, both, [])), {"a": 9, "b": 3}),
        ("what was asked lately counts in it", [draw([ask("a"), ask("b")], 10, both, [(u, 10) for u in before])[0]["unit"] for before in ("", "a", "ab", "aba", "bbbaaa", "aaabbb")], ["a", "b", "a", "a", "a", "a"]),
        ("a unit that is behind asks again before another asks something new", draw([ask("a"), ask("b")], 10, both, [("b", 10)], seen={"a0"})[0]["unit"], "a"),
        ("inside a unit, what was never seen comes first", draw([ask("a", 10, k) for k in range(6)], 10, both, [], seen={f"a{k}" for k in range(5)})[0]["question"], "a5"),
        ("one with its answers written goes before all others", draw([ask("a"), ask("b")], 10, both, [("b", 10)], ready={"b0"})[0]["question"], "b0"),
        ("but not if it was seen", draw([ask("a"), ask("b")], 10, both, [("b", 10)], seen={"b0"}, ready={"b0"})[0]["question"], "a0"),
        ("the day to come back is one on which something can come, and before the final",
         [Standing.back(types.SimpleNamespace(today=day(5), until=until, status=lambda: status, days={"met": day(0)}, seen={"a": day(0), "b": day(-10)},
                                              pool=[{"question": "a", "parts": [{"topic": "met"}]}, {"question": "b", "parts": [{"topic": "not met"}]}]))
          for status, until in (("dry", None), ("dry", day(25)), ("rest", day(9)), ("rest", day(5)), ("open", None))], [day(30), None, day(6), None, None]),
        ("a question belongs to the unit with the most of its points", unit_of({"s": "a", "t": "b"}, [{"topic": "s", "of": 4}, {"topic": "t", "of": 5}, {"topic": "s", "of": 2}]), "a"),
    ]

    def refused(act):
        try:
            act()
        except B.GameError:
            return "refused"
        return "allowed"

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        def write(events=(), exams=()):
            (tmp / "profile.md").write_text("```json\n" + json.dumps({"schema": 1, "handle": "test", "started": day(0), "courses": {course: "now"}, "exams": list(exams)}) + "\n```\n", encoding="utf-8")
            (tmp / "evidence.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")

        def here(n):
            return G.Game(tmp, day(n)).standing(course)

        def answered(topics, n):
            return [{"date": day(n), "topic": t, "kind": "compute", "aim": 2, "shows": 2, "help": "none", "asked": "q", "note": "n"} for t in topics]

        def steps_for(q, **more):
            """A ladder that somebody wrote, for a question on a sheet."""
            path = S.ladder_file(tmp, course, q["question"])
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"schema": 1, "question": q["question"], "check": None, "why_no_check": "made up", "parts": {
                p["part"]: {"cue": "CLOSED", "hint": "CLOSED", "solution": "CLOSED", "answer": "THE ANSWER", "move": "CLOSED"} for p in q["parts"]}}), encoding="utf-8")

        course = None
        for c in (c["course"] for c in m.load_curricula([]) if c.get("concepts") and c.get("units")):
            course = c
            write()
            if len(here(0).pool) >= 3 * OPENS and here(0).weights:
                break
            course = None
        if course:
            topics = list(here(0).weights)
            cases += [("Ranked is shut while nothing was met", (here(0).status(), here(0).state()["number"], refused(lambda: G.Game(tmp, day(0)).deal_sheet(course, 25, mode="ranked"))), ("shut", None, "refused")),
                      ("and says what would open it", (len(here(0).state()["lifts"]) > 0, sum(n for _, n in here(0).way_in(None)) >= OPENS), (True, True))]
            way = [t for t, _ in here(0).way_in(None)]
            write(answered(way[:-1], 0))
            short = here(1).status()
            write(answered(way, 0))
            cases.append(("the way in opens it, and not one topic sooner", (short, here(1).status()), ("shut", "open")))
            G.Game(tmp, day(1)).deal_sheet(course, 50, mode="ranked")
            cases.append(("a first sheet in hand does not shut it again", (len(here(1).come) < OPENS, here(1).status() == "shut"), (True, False)))
            G.Game(tmp, day(1)).close_sheet(G.Game(tmp, day(1)).sheets[-1]["id"])
            half = topics[:len(topics) // 2]
            write(answered(half, 0) + answered(topics[len(half):], 45), [{"course": course, "name": "FINAL", "date": day(40)}])
            cases += [("after the final the number is not moved by what is met", here(50).met(day(50)) == here(50).met(day(40)) < 1, True),
                      ("the season ends on the day after the final", (here(40).status() == "over", here(41).status(), refused(lambda: G.Game(tmp, day(41)).deal_sheet(course, 25, mode="ranked"))), (False, "over", "refused"))]

            write(answered(topics, 0), [{"course": course, "name": "FINAL", "date": day(40)}])
            in_line = lambda n: [q["question"] for sheet in here(n).upcoming(25, 99) for q in sheet]  # noqa: E731
            line = in_line(1)
            kept = S.reserved(here(1).rec, S.pool(here(1).rec, course), [])
            cases += [
                ("with every topic met, all of the exams is met", round(here(1).met(day(1)), 6), 1.0),
                ("the next questions are the same the next day, and every one comes once", (line == in_line(2), sorted(line) == sorted(q["question"] for q in here(1).come)), (True, True)),
                ("none comes from a paper that is kept unseen, and all come from exams", (any(q["source"] in kept for q in here(1).come), {q["sort"] for q in here(1).come}), (False, {"exam"})),
                ("the ladders to write are the next in line", here(1).to_write(2, 25)["ladders_to_write"], line[:2]),
                ("a ranked sheet takes no wishes", refused(lambda: G.Game(tmp, day(1)).deal_sheet(course, 25, topic=topics[0], mode="ranked")), "refused"),
            ]
            told, next_up = here(1).state()["deals"], [q["question"] for q in here(1).upcoming(110)[0]]
            cases.append(("the page is told what each length would deal", [(d["minutes"], d["questions"], d["takes"], d["ready"]) for d in told],
                          [(n, len(qs), sum(q["minutes"] for q in qs), 0) for n in LENGTHS for qs in here(1).upcoming(n)]))
            G.Game(tmp, day(1)).deal_sheet(course, 110, mode="ranked")
            sheet = G.Game(tmp, day(1)).sheets[-1]
            first, last = sheet["questions"][0], sheet["questions"][-1]
            for q in sheet["questions"]:
                steps_for(q)
            at = (sheet["id"], first["question"], first["parts"][0]["part"])
            shown = lambda n=1: json.dumps(G.Game(tmp, day(n)).state(course))  # noqa: E731
            cases += [
                ("it deals the next in line, without a twist", ([q["question"] for q in sheet["questions"]] == next_up,
                                                                 any(p["part"] == "twist" for q in sheet["questions"] for p in q["parts"])), (True, False)),
                ("no rung opens before the lock, and no answer is sent", (refused(lambda: G.Game(tmp, day(1)).open_rung(*at, "cue")), "CLOSED" in shown(), "THE ANSWER" in shown()), ("refused", False, False)),
                ("and nothing can be marked", refused(lambda: G.Game(tmp, day(1)).mark(*at, "right")), "refused"),
                ("a second one waits for the first", refused(lambda: G.Game(tmp, day(1)).deal_sheet(course, 25, mode="ranked")), "refused"),
            ]
            G.Game(tmp, day(1)).lock(*at, 60)
            seen = shown()
            G.Game(tmp, day(1)).open_rung(*at, "cue")
            cases += [
                ("after the lock the answer is there, and the solution is not", ("THE ANSWER" in seen, "CLOSED" in seen), (True, False)),
                ("a rung after the lock is no help", G.Game(tmp, day(1)).sheets[-1]["questions"][0]["parts"][0]["help"], "none"),
                ("a mark has four values", refused(lambda: G.Game(tmp, day(1)).mark(*at, "great")), "refused"),
            ]
            for q in sheet["questions"]:
                for p in q["parts"]:
                    if (sheet["id"], q["question"], p["part"]) != at:
                        G.Game(tmp, day(1)).lock(sheet["id"], q["question"], p["part"], None)
                    if q is not last:
                        G.Game(tmp, day(1)).mark(sheet["id"], q["question"], p["part"], "wrong")
            count = len(sheet["questions"])
            G.Game(tmp, day(1)).hand_in(sheet["id"])
            cases += [("a sheet with a question that has no result yet holds up the next one", (count > 2, here(2).status()), (True, "wait"))]
            for p in last["parts"]:
                G.Game(tmp, day(1)).mark(sheet["id"], last["question"], p["part"], "blank")
            cases += [
                ("two lost in a row close Ranked for the day", (here(1).status(), refused(lambda: G.Game(tmp, day(1)).deal_sheet(course, 25, mode="ranked"))), ("rest", "refused")),
                ("and practice stays open", refused(lambda: G.Game(tmp, day(1)).deal_sheet(course, 25)), "allowed"),
                ("the day after, Ranked is open", here(2).status(), "open"),
                ("a question that was asked rests a month", any(q["question"] in {x["question"] for x in sheet["questions"]} for q in here(2).come), False),
                ("the marks give results by the learner's count", {r["by"] for r in here(1).rows} | {len(here(1).rows)}, {"count", count}),
            ]
            at_the_back = [q for one in here(2).upcoming(25, 99) for q in one if q["minutes"] <= 25 and q["question"] not in here(2).seen][-1]
            steps_for(at_the_back)
            cases.append(("a question whose answers are written moves to the front", (here(2).upcoming(25)[0][0]["question"], here(2).state()["deals"][1]["ready"]), (at_the_back["question"], 1)))
            grades = [{"part": p["label"], "points": p["of"] / 2, "shows": 2, "note": "n"} for q in sheet["questions"] for p in q["parts"]]
            S.write_grades(tmp, day(2), G.Game(tmp, day(2)).sheets[-2], grades, "x")
            state = here(2).state()
            cases += [
                ("the grade takes the place of the count", ({r["by"] for r in here(2).rows}, state["counted"]), ({"grade"}, 0)),
                ("the state says where the learner stands", (state["placed"], state["form"], state["number"] is None), (min(count, PLACE), 0.5, count < PLACE)),
            ]
            G.Game(tmp, day(2)).close_sheet(G.Game(tmp, day(2)).sheets[-1]["id"])
            log = [json.loads(x) for x in (tmp / "game.jsonl").read_text(encoding="utf-8").splitlines()]
            (tmp / "game.jsonl").write_text("".join(json.dumps(dict(e, best=60) if e.get("mode") == "ranked" else e) + "\n" for e in log), encoding="utf-8")
            G.Game(tmp, day(2)).deal_sheet(course, 25, mode="ranked")
            cases += [
                ("a tier that an earlier sheet was dealt with stays the best, whatever the weights say now", words(here(2).state()["best"]), "High camp IV"),
                ("and the next sheet carries it on", G.Game(tmp, day(2)).sheets[-1]["best"], 60),
                ("the record and the log are valid after all that", (G.Game(tmp, day(2)).problems, G.Game(tmp, day(2)).rec.problems), ([], [])),
            ]
            late = G.Game(tmp, day(2)).sheets[-1]
            for n in (2, 3):                                                 # a question on the day of the final, and one on the day after
                for p in late["questions"][n - 2]["parts"] if len(late["questions"]) > n - 2 else ():
                    G.Game(tmp, day(n)).lock(late["id"], late["questions"][n - 2]["question"], p["part"], None)
                    if not p["result"] and (S.ladder(tmp, course, late["questions"][n - 2]["question"]) or steps_for(late["questions"][n - 2]) is None):
                        G.Game(tmp, day(n)).mark(late["id"], late["questions"][n - 2]["question"], p["part"], "right")
            (tmp / "profile.md").write_text("```json\n" + json.dumps({"schema": 1, "handle": "test", "started": day(0), "courses": {course: "now"}, "exams": [{"course": course, "name": "FINAL", "date": day(2)}]}) + "\n```\n", encoding="utf-8")
            cases.append(("work after the day of the final does not count, and it has no stakes", ([r["question"] for r in here(3).rows if r["sheet"] == late["id"]], {q["stakes"] for q in G.Game(tmp, day(3)).state(course)["sheet"]["questions"][1:]} <= {None}),
                          ([late["questions"][0]["question"]], True)))

    failed = [f"{text}: got {got!r}, expected {want!r}" for text, got, want in cases if got != want]
    for text in failed:
        print("  FAIL  " + text)
    print(f"{len(cases) - len(failed)} of {len(cases)} ranked scenarios pass.")
    return 1 if failed else 0


def main():
    p = argparse.ArgumentParser(description="The ranked number of a course. See game/features/ranked.md.")
    p.add_argument("--dir", help="the record's folder (default: learner/, or $MOMENTOS_LEARNER)")
    p.add_argument("--today", help="pretend today is this date, YYYY-MM-DD (for testing)")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("show"); s.add_argument("--course")
    s = sub.add_parser("next"); s.add_argument("--course"); s.add_argument("--count", type=int, default=3); s.add_argument("--minutes", type=int, default=25)
    s = sub.add_parser("deal"); s.add_argument("--course"); s.add_argument("--minutes", type=int, default=25)
    sub.add_parser("selftest")
    args = p.parse_args()
    if args.today and not L.is_date(args.today):
        sys.exit("--today must be YYYY-MM-DD.")
    args.today = args.today or datetime.date.today().isoformat()
    folder = Path(args.dir or os.environ.get("MOMENTOS_LEARNER") or m.ROOT / "learner")
    if args.command != "selftest":
        L.need_record(folder)
    try:
        return {"show": cmd_show, "next": cmd_next, "deal": cmd_deal, "selftest": cmd_selftest}[args.command](args, folder) or 0
    except B.GameError as err:
        sys.exit(str(err))


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Paper sheets: real questions, dealt by the game, worked on paper or a tablet, and graded from a scan.

    python3 scripts/sheet.py pool "EECS 127"                      what there is to deal from
    python3 scripts/sheet.py deal --course "EECS 127" --minutes 50   deal a sheet (also --from exam,homework --unit u3 --topic svd)
    python3 scripts/sheet.py deal --exam "EECS 127 SP24 MT"       a whole past exam, against the clock, with the ladder closed
    python3 scripts/sheet.py show                                 the sheet in hand, as JSON: what a grader or a ladder writer needs
    python3 scripts/sheet.py next --course "EECS 127" --count 6   the questions that practice wants most and that have no answers yet, as JSON
    python3 scripts/sheet.py handin                               the work is done: open it for grading
    python3 scripts/sheet.py grade 2a --points 4 --shows 3 --note "..." --misstep "..."     grade one part
    python3 scripts/sheet.py grade --from grades.json             grade many parts at once, or none if one of them is wrong
    python3 scripts/sheet.py close                                put the sheet away without grading
    python3 scripts/sheet.py ladders                              check every ladder written so far, and run their check scripts
    python3 scripts/sheet.py selftest                             run the built-in scenarios

The names of the questions and the topics they ask about are in curricula/*.json, which is shared. The questions, their
pictures, the ladders and the scans are the learner's own and are never tracked (docs/sheets.md says where each one is).
Without them a sheet still works: it names its questions, and the learner brings the paper. The grader supplies judgment
and nothing else: the points, the level shown, and the first wrong step. The topic, the kind of question and the help that
was used come from the log. Standard library only.
"""

import argparse
import concurrent.futures
import csv
import datetime
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gamebase as B  # noqa: E402
import learner as L  # noqa: E402
import momentos as m  # noqa: E402

SURVEY = m.ROOT / "course-survey"
PICTURES = SURVEY / "pictures"
MATERIALS = m.ROOT / "course-materials"

# ---- the rules in numbers. docs/sheets.md explains each one
TASKS = {   # the task in the survey: the kind of question it is, the level it is pitched at, and the minutes a part takes
    "compute": ("compute", 2, 6), "sketch": ("sketch", 3, 6), "explain": ("explain", 3, 5), "true-false": ("explain", 3, 2),
    "match": ("explain", 3, 3), "derive": ("transfer", 4, 8), "prove": ("transfer", 4, 9), "formulate": ("transfer", 4, 7),
    "design": ("transfer", 4, 10)}
PLAIN = ("compute", 2, 6)             # a question that the survey says nothing about
SORTS = {"MT": "exam", "FINAL": "exam", "MTP": "exam", "QUIZ": "quiz", "HW": "homework", "PSET": "homework", "DIS": "discussion"}
LENGTHS = {"FINAL": 170, "MT": 80, "QUIZ": 20}     # minutes, when the paper does not say
DEFAULT_POINTS = 4                    # a part with no printed points
CHECK_SECONDS = 60                    # the longest that the check script of a ladder may take
WHOLE_MINUTES = 10                    # a question this long, or longer, is a whole problem
OWN = 0.7                             # below this share of the points, earned with no help, a question beat the learner
REMATCH_DAYS = 3                      # and can be tried again after this many days
FRESH_DAYS = 30                       # a question is not dealt twice inside this many days
TOUCHED = 60                          # seconds on the clock before a question counts as started
EYE = 30                              # how many of the last marks are compared with their grades
MAX_QUESTIONS = 12
MOSTLY = 0.75                         # the share of a paper that must be about the course's topics, for it to be sat whole
TWISTS = {"predict": 3, "limit": 4}   # the extra question at the end: L3 needs predictions, L4 needs a limit
RUNG_HELP = {"cue": "hint", "hint": "hint", "solution": "worked"}
SCAN_TYPES = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp", "image/heic": ".heic", "image/heif": ".heic", "application/pdf": ".pdf"}
SCAN_BYTES = 40 * 1024 * 1024


# --------------------------------------------------------------------------------- the questions there are

_read = {}


def fresh(path, read):
    """What read(path) gives, read again only when the file changes."""
    path = Path(path)
    if not path.is_file():
        return None
    stamp = (path.stat().st_mtime_ns, path.stat().st_size)
    if _read.get(str(path), (None,))[0] != stamp:
        _read[str(path)] = (stamp, read(path))
    return _read[str(path)][1]


def survey():
    """{(source, item): row} from the local survey tables, or {} on a machine that has none."""
    out = {}
    for path in sorted(SURVEY.glob("*.tsv")) if SURVEY.is_dir() else []:
        rows = fresh(path, lambda p: list(csv.DictReader(p.read_text(encoding="utf-8").splitlines(), delimiter="\t")))
        for row in rows:
            out[(row.get("source_id"), row.get("item"))] = row
    return out


def pictures():
    """{source: {"file", "kind", "solutions", "minutes", "questions"}} from course-survey/pictures/index.json, or {}."""
    return fresh(PICTURES / "index.json", lambda p: json.loads(p.read_text(encoding="utf-8"))) or {}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def item_name(question, part):
    return question + (" " if part == "twist" else "") + part


def number(text):
    try:
        x = float(text)
    except (TypeError, ValueError):
        return None
    return (int(x) if x == int(x) else x) if x > 0 else None


def tag_topics(curriculum, rows, course):
    """survey tag -> the course topic it stands for: the topic assessed by most nearly the same questions."""
    by_topic, by_tag, best = {}, {}, {}
    for c in curriculum.get("concepts", []):
        by_topic[c["topic"]] = {f"{course} {a}" for a in c.get("assessed", [])}
    for (source, item), row in rows.items():
        if str(source).startswith(course + " "):
            for tag in filter(None, (t.strip() for t in (row.get("tags") or "").split(";"))):
                by_tag.setdefault(tag, set()).add(f"{source} {item}")
    for tag, mine in by_tag.items():
        score, topic = max(((len(mine & ids) / len(mine | ids), t) for t, ids in by_topic.items()), default=(0, None))
        if tag in by_topic:
            best[tag] = tag
        elif score > 0:
            best[tag] = topic
    return best


_pools = {}


def pool(rec, course):
    """{question: {...}} for every past question of the course that can be worked on paper.

    The part names, topics and points come from the curriculum and, on a machine that has it, from the survey.
    """
    cur = rec.curricula.get(course)
    if not cur:
        return {}
    rows, shots = survey(), pictures()
    key = (course, id(rows) if not rows else tuple(sorted((p, v[0]) for p, v in _read.items() if p.startswith(str(SURVEY)))), json.dumps(cur, sort_keys=True).__hash__())
    if key in _pools:
        return _pools[key]
    topics_of, order = {}, {}
    for c in cur.get("concepts", []):
        tid = m.resolve_id(c.get("topic", ""), rec.renames)
        if tid in rec.topics:
            for text in c.get("assessed", []):
                topics_of.setdefault(text, []).append(tid)
    stands_for = tag_topics(cur, rows, course)
    size = {}
    for tids in topics_of.values():
        for t in tids:
            size[t] = size.get(t, 0) + 1
    out = {}
    for text, tids in topics_of.items():
        p = m.parse_assessed(text)
        sort = p and SORTS.get(p["kind"].rstrip("0123456789"))
        if not sort or not p["item"]:
            continue
        source = f"{course} {p['term']} {p['kind']}"
        row = rows.get((source, p["item"]), {})
        task = row.get("task") or None
        if task is not None and task not in TASKS:
            continue                                                    # a lab, a program, or a question whose text is in a book
        if "notebook" in (row.get("note") or "").lower():
            continue                                                    # that part needs a computer. The rest of the question does not
        kind, aim, minutes = TASKS.get(task, PLAIN)
        question, part = m.split_item(p["item"])
        tagged = [stands_for.get(t.strip()) for t in (row.get("tags") or "").split(";")]
        main = next((t for t in tagged if t in tids), None) or min(tids, key=lambda t: (size[t], t))
        name = f"{source} {question}"
        q = out.setdefault(name, {"question": name, "source": source, "sort": sort, "kind": p["kind"], "term": p["term"], "year": p["year"], "parts": []})
        q["parts"].append({"part": part, "topic": main, "topics": [main] + [t for t in tids if t != main], "kind": kind, "aim": aim, "task": task,
                           "of": number(row.get("points")), "minutes": minutes, "about": row.get("note") or ""})
        order[name, part] = len(order)
    by_source = {}
    for q in out.values():
        q["parts"].sort(key=lambda x: part_order(x["part"]))
        by_source.setdefault(q["source"], []).append(q)
    for source, qs in by_source.items():
        shot = shots.get(source) or {}
        place = {q["question"]: (shot.get("questions") or {}).get(q["question"][len(source) + 1:]) or {} for q in qs}
        length, inside = None, 1
        if qs[0]["sort"] in ("exam", "quiz") and qs[0]["kind"] != "MTP":    # an exam sets its own pace: its length, shared out. A practice midterm (MTP) is a set of problems
            length = shot.get("minutes") or LENGTHS.get(qs[0]["kind"].rstrip("0123456789"), 80)
            named = {q["question"] + x["part"] for q in qs for x in q["parts"]}
            share_time([x for q in qs for x in q["parts"]], [r for (paper, item), r in rows.items() if paper == source and f"{source} {item}" not in named], length)
            inside = round(sum(x["share"] for q in qs if can_be_seen(shot, place[q["question"]]) for x in q["parts"]), 2)
        for q in qs:
            here = place[q["question"]]
            if not can_be_seen(shot, here):
                del out[q["question"]]
                continue
            q.update(length=length, inside=inside, file=shot.get("file"), solutions=shot.get("solutions"), page=here.get("page"), pictures=here.get("pictures") or [],
                     lines=[here["line"], here["end"]] if here.get("line") and here.get("end") else None, figure_missing=bool(here.get("figure_missing")),
                     minutes=B.rounded(sum(x["minutes"] for x in q["parts"])) or 1)
            for x in q["parts"]:
                x["of"] = x["of"] or DEFAULT_POINTS
    if len(_pools) > 16:
        _pools.clear()
    _pools[key] = out
    return out


def share_time(parts, rest, length):
    """Give each part its minutes, and its share of the paper: by points, or by the usual time of its task when a part has no points.

    rest: the survey's rows for the parts of the paper that no concept of the course names. They keep their share of the time.
    """
    by_points = all(x["of"] for x in parts)
    of = lambda x: x["of"] if by_points else x["minutes"]  # noqa: E731
    total = sum(map(of, parts)) + sum((number(r.get("points")) or 0) if by_points else TASKS.get(r.get("task"), PLAIN)[2] for r in rest)
    for x in parts:
        x["share"] = of(x) / total
        x["minutes"] = max(1, round(length * x["share"], 1))


def can_be_seen(shot, here):
    """False when the only file of the paper shows its answers, and nothing was cut out of it for this question."""
    return bool(not shot.get("file") or shot["file"] != shot.get("solutions") or here.get("pictures") or here.get("line"))


def part_order(part):
    """a, b, ..., and inside them i, ii, iii, iv in counting order."""
    roman = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8, "ix": 9, "x": 10}
    bits = re.findall(r"[a-z]+|\d+", part.lower())
    if len(bits) == 1 and len(bits[0]) > 1 and bits[0][1:] in roman:
        bits = [bits[0][0], bits[0][1:]]
    return [(roman.get(b, 0) if n else 0, b.zfill(4) if b.isdigit() else b) for n, b in enumerate(bits)]


def whole_exams(questions):
    """{source: [questions, in order]} for the papers that can be sat whole: MOSTLY of the paper is about the course's topics, and can be shown."""
    out = {}
    for q in questions.values():
        if q["sort"] == "exam" and q["kind"] != "MTP" and q["inside"] >= MOSTLY:
            out.setdefault(q["source"], []).append(q)
    for qs in out.values():
        qs.sort(key=lambda q: [int(n) for n in re.findall(r"\d+", q["question"][len(q["source"]):])])
    return out


def reserved(rec, questions, sheets):
    """Exams kept out of practice until they have been sat: the newest midterm, the newest final, and those named in the profile."""
    sat = {s["questions"][0]["source"] for s in sheets if s["mode"] == "exam" and s["handed"]}
    newest = {}
    for source, qs in whole_exams(questions).items():
        family, when = qs[0]["kind"].rstrip("0123456789"), (qs[0]["year"], qs[0]["term"].startswith("FA"), qs[0]["kind"])
        newest[family] = max(newest.get(family, (when, source)), (when, source))
    return ({source for _, source in newest.values()} | set(rec.profile.get("reserved") or [])) - sat


# --------------------------------------------------------------------------------------- the ladders

def ladder_file(folder, course, question):
    return Path(folder) / "ladders" / m.course_slug(course) / f"{slug(question[len(course) + 1:])}.json"


def ladder(folder, course, question):
    """The ladder of one question, or None when nobody has written it yet, or it cannot be read."""
    try:
        data = fresh(ladder_file(folder, course, question), lambda p: json.loads(p.read_text(encoding="utf-8")))
    except ValueError:
        return None
    return data if isinstance(data, dict) and isinstance(data.get("parts"), dict) else None


def answers_ready(folder, course, q):
    """Whether every part of a question has its answer written, so that the learner can mark it at once."""
    steps = (ladder(folder, course, q["question"]) or {}).get("parts") or {}
    return all((steps.get(p["part"]) or {}).get("answer") for p in q["parts"])


def run_check(script):
    """What went wrong when the check script of a ladder ran, or None when it passed."""
    try:
        done = subprocess.run([sys.executable, str(script)], cwd=script.parent, capture_output=True, text=True, timeout=CHECK_SECONDS)
    except subprocess.TimeoutExpired:
        return f"its check took more than {CHECK_SECONDS} seconds"
    said = (done.stderr.strip() or done.stdout.strip() or "it says nothing").splitlines()[-1]
    return f"its check fails: {said}" if done.returncode else None


def check_ladders(rec, folder):
    """Try every ladder in a folder: ({its name: what is wrong with it}, how many check scripts ran, whether the TeX was tried).
    The page's own renderer says which TeX commands it cannot draw, so that needs node."""
    root, wrong, checks = Path(folder) / "ladders", {}, {}
    for path in sorted(root.glob("*/*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as err:
            wrong[f"{path.parent.name}/{path.name}"] = [f"is not valid JSON ({err})"]
            continue
        name = str(data.get("question", "")) if isinstance(data, dict) else ""
        course = next((c for c in rec.curricula if name.startswith(c + " ")), None)
        known = pool(rec, course).get(name) if course else None
        found = wrong[f"{path.parent.name}/{path.name}"] = ladder_problems(data, name, [p["part"] for p in known["parts"]] if known else None)
        if course and ladder_file(folder, course, name) != path:
            found.append(f"should be called {ladder_file(folder, course, name).name}")
        check = str(data.get("check") or "") if isinstance(data, dict) else ""
        script = (root / check).resolve()
        if check and (root / "checks").resolve() not in script.parents:
            found.append("check must be a script in checks/")
        elif check and not script.is_file():
            found.append(f"there is no {check}")
        elif check:
            checks.setdefault(script, []).append(found)
    with concurrent.futures.ThreadPoolExecutor(4) as several:
        for lists, problem in zip(checks.values(), several.map(run_check, checks)):
            for found in lists if problem else ():
                found.append(problem)
    node = shutil.which("node")
    done = subprocess.run([node, str(m.ROOT / "scripts" / "test-page.js"), "--ladders", str(root)], capture_output=True, text=True) if node and wrong else None
    for line in done.stdout.splitlines() if done else ():
        name, _, commands = line.partition("\t")
        if name in wrong:
            wrong[name].append(f"uses TeX that the page cannot draw: {commands}")
    return wrong, len(checks), bool(done) and done.returncode == 0


def ladder_problems(data, question, parts=None):
    """What is wrong with a ladder, as a list of sentences. parts: the names of the question's parts, if they are known."""
    if not isinstance(data, dict) or data.get("schema") != 1 or not isinstance(data.get("parts"), dict) or not data["parts"]:
        return ["needs schema 1 and its parts"]
    out, due = [], data.get("credit_until")
    if due is not None and not L.is_date(due):
        out.append("credit_until must be a date, YYYY-MM-DD")
    if data.get("question") != question:
        out.append(f"question must be {question!r}")
    for name, p in data["parts"].items():
        for field in ("cue", "hint", "solution", "answer", "move"):
            if due and field in ("solution", "answer"):
                if isinstance(p, dict) and p.get(field):
                    out.append(f"part {name or '(whole)'} has its {field}, and the homework is open for credit until {due}")
                continue
            if not isinstance(p, dict) or not isinstance(p.get(field), str) or not p[field].strip():
                out.append(f"part {name or '(whole)'} has no {field}")
        extra = set(p) - {"cue", "hint", "solution", "answer", "move"} if isinstance(p, dict) else ()
        if extra:
            out.append(f"part {name or '(whole)'} has fields that nothing reads: {', '.join(sorted(extra))}")
    if parts is not None and set(data["parts"]) != set(parts):
        out.append(f"has parts {sorted(data['parts'])}, and the question has {sorted(parts)}")
    for kind, t in (data.get("twist") or {}).items():
        if kind not in TWISTS:
            out.append(f"a twist must be {' or '.join(TWISTS)}")
        elif not isinstance(t, dict) or not all(isinstance(t.get(k), str) and t[k].strip() for k in ("topic", "ask", "solution")):
            out.append(f"the {kind} twist needs its topic, what to ask, and a solution")
    if not data.get("check") and not data.get("why_no_check"):
        out.append("needs the name of its check script, or why there is none")
    extra = set(data) - {"schema", "question", "parts", "twist", "check", "why_no_check", "credit_until"}
    if extra:
        out.append(f"has fields that nothing reads: {', '.join(sorted(extra))}")
    return out


# ------------------------------------------------------------------------- where each dealt sheet stands

def sheets_of(log, events):
    """Every sheet in the log, oldest first, with what has happened to it. The help a part had is what the page saw."""
    out, by_id = [], {}
    for at, e in enumerate(log):
        if e["type"] == "sheet":
            s = {k: e[k] for k in ("id", "date", "course", "mode", "minutes")}
            s.update(handed=None, handed_at=None, closed=None, best=e.get("best"), questions=[])
            for n, q in enumerate(e["questions"], 1):
                source = q["question"].rsplit(" ", 1)[0]
                p = m.parse_assessed(q["question"][len(e["course"]) + 1:]) or {"kind": ""}
                s["questions"].append({"n": n, "question": q["question"], "source": source, "sort": SORTS.get(p["kind"].rstrip("0123456789"), "exam"), "seconds": 0, "worked": None, "called_at": None,
                                       "minutes": q.get("minutes") or B.rounded(sum(x["minutes"] for x in q["parts"])) or 1,
                                       "parts": [dict(x, label=f"{n}{x['part']}", rungs=[], looked=[], locked=False, confidence=None, mark=None, marked=None, blank=False, blanked=None, result=None) for x in q["parts"]]})
            out.append(s)
            by_id[s["id"]] = s
        elif e.get("sheet") in by_id:
            s = by_id[e["sheet"]]
            q = next((q for q in s["questions"] if q["question"] == e.get("question")), None)
            p = next((p for p in q["parts"] if p["part"] == e.get("part")), None) if q else None
            if not s["handed"] and (e["type"] == "lock" or e["type"] == "rung" and not p["locked"] or e["type"] == "lap" and not all(x["locked"] for x in printed(q))):
                q["worked"] = e["date"]                                  # the last day on which it was worked. To look at what is locked is not work
            if e["type"] == "mark":
                p.update(mark=e["mark"], marked=e["date"])
                if q["called_at"] is None and all(x["mark"] for x in printed(q)):
                    q["called_at"] = at                                  # its place in the log: when the learner first had a result
            elif e["type"] == "rung":
                (p["looked"] if p["locked"] or s["handed"] else p["rungs"]).append(e["rung"])
            elif e["type"] == "lock":
                p.update(locked=True, confidence=e.get("confidence"))
            elif e["type"] == "lap":
                q["seconds"] += e["seconds"]
            elif e["type"] == "blank":
                p.update(blank=True, blanked=e["date"])
            elif e["type"] == "handin":
                s.update(handed=e["date"], handed_at=at)
            elif e["type"] == "close":
                s["closed"] = e["date"]
    for e in events:
        for q in by_id.get(e.get("session"), {"questions": []})["questions"]:
            for p in q["parts"]:
                if e.get("item") == item_name(q["question"], p["part"]) and p["result"] is None:
                    p["result"] = {k: e.get(k) for k in ("date", "points", "shows", "note", "misstep")}
    before = {}                                                          # question -> the share earned with no help, last time, and the seconds it took
    for s in out:
        for q in s["questions"]:
            for p in q["parts"]:
                p["help"] = "worked" if "solution" in p["rungs"] else "hint" if p["rungs"] else "none"
            q["graded"] = all(p["result"] or p["blank"] for p in q["parts"])
            q["tried"] = any(p["result"] for p in q["parts"])
            q["helped"] = any(p["rungs"] for p in q["parts"])
            real = printed(q)
            q["of"] = sum(p["of"] for p in real)
            q["points"] = sum((p["result"] or {}).get("points") or 0 for p in real)
            q["own"] = sum((p["result"] or {}).get("points") or 0 for p in real if p["help"] == "none") / q["of"]
            q["share"] = q["points"] / q["of"]
            q["on_pace"] = 0 < q["seconds"] <= 60 * q["minutes"]
            last, took = before.get(q["question"], (None, 0))
            q["better"] = bool(q["graded"] and last is not None and last < OWN - 1e-9 <= q["own"])
            q["last_own"], q["last_seconds"] = last, took
            if q["graded"] and q["tried"]:
                before[q["question"]] = (q["own"], q["seconds"])
        s["of"], s["points"] = sum(q["of"] for q in s["questions"]), sum(q["points"] for q in s["questions"])
        s["share"] = s["points"] / s["of"]
        s["seconds"] = sum(q["seconds"] for q in s["questions"])
        s["status"] = "graded" if all(q["graded"] for q in s["questions"]) else "closed" if s["closed"] else "handed" if s["handed"] else "open"
    return out


def printed(q):
    """The parts of a question that were on the paper. The twist is ours: it counts in no score."""
    return [p for p in q["parts"] if p["part"] != "twist"] or q["parts"]


def started(s, q):
    """Whether the learner has started a question: a rung, a lock, or a minute on its clock. Handing the sheet in starts them all, since it opens every ladder."""
    return bool(s["handed"]) or q["seconds"] >= TOUCHED or any(p["locked"] or p["rungs"] or p["looked"] for p in q["parts"])


def last_seen(sheets):
    """{question: the day it was last on a sheet}. One that was never started, on a sheet that was put away, was not seen."""
    return {q["question"]: s["date"] for s in sheets for q in s["questions"] if s["status"] != "closed" or started(s, q)}


def call(q):
    """The result of a question by the learner's own marks, or None until every printed part has one. A claim, not a grade.
    A part that has its grade already counts with the grade."""
    real = printed(q)
    if any(not (p["mark"] or p["result"] or p["blank"]) for p in real):
        return None
    worth = lambda p: (p["result"].get("points") or 0) if p["result"] else 0 if p["blank"] else B.MARKS[p["mark"]] * p["of"]  # noqa: E731
    points = sum(worth(p) for p in real if p["help"] == "none")
    return {"won": points / q["of"] >= OWN - 1e-9, "points": round(points, 2), "of": q["of"], "share": points / q["of"], "helped": any(p["help"] != "none" for p in real),
            "date": max(p["result"]["date"] if p["result"] else p["marked"] or "" for p in real)}


def agrees(p):
    """Whether the grade of a part fell where the learner's mark said it would."""
    share = 0.0 if p["blank"] or not p["result"] else (p["result"].get("points") or 0) / p["of"]
    return {"right": share >= 1 - 1e-9, "slip": 0.5 - 1e-9 <= share < 1 - 1e-9, "wrong": share < 0.5 - 1e-9 and not p["blank"], "blank": share <= 1e-9}[p["mark"]]


def eye(sheets, course=None):
    """How often the learner's own marks agreed with the grade, over the last marked and graded parts."""
    both = [p for s in sheets if course in (None, s["course"]) for q in s["questions"] for p in q["parts"] if p["mark"] and (p["result"] or p["blank"])][-EYE:]
    return {"right": sum(agrees(p) for p in both), "of": len(both)} if both else None


def beaten_by(sheets, today):
    """Questions that beat the learner the last time and have rested long enough: {question: (date, own share)}."""
    last = {}
    for s in sheets:
        for q in s["questions"]:
            if q["graded"] and q["tried"]:
                last[q["question"]] = (s["handed"] or s["date"], q["own"])
    return {name: row for name, row in last.items() if row[1] < OWN - 1e-9 and B.days_between(row[0], today) >= REMATCH_DAYS}


def current(sheets):
    """The sheet in hand: the open one, or else the oldest that waits for its grade."""
    return next((s for s in sheets if s["status"] == "open"), None) or next((s for s in sheets if s["status"] == "handed"), None)


# --------------------------------------------------------------------------------------------- dealing

def in_reach(rec, course):
    """The topics a practice sheet may ask about: those met already, those whose foundations the learner holds, and the
    course's units in order, up to the first one that is less than half met. A topic that rests on nothing is not in reach
    for that reason alone: it may belong to the last week of the course."""
    base, out = B.foundations(rec, course), set()
    for tid in base:
        if rec.state(tid)["level"] or (base[tid] and not B.weak_foundations(rec, base, tid)):
            out.add(tid)
    return out.union(*B.units_open(rec, course))


def ahead(q, last, share):
    """Whether a weekly set comes from much later in its term than the learner has got. It may use ideas that nobody tagged."""
    n = re.search(r"\d+$", q["kind"])
    top = last.get((q["term"], q["sort"]))
    return bool(q["sort"] in ("homework", "discussion") and n and top and int(n.group()) / top > share + 0.3)


def need(rec, reach, tid, target):
    """How much a topic wants a question: 0 when it is out of reach, small when it is where it should be."""
    st = rec.state(tid)
    if tid not in reach:
        return 0.0
    if st["due"] or st["regain"]:
        return 1.5
    if st["misstep"]:
        return 1.4
    if st["level"] >= target:
        return 0.2
    return 1.0 if st["level"] else 0.6


def ready(rec, base, p):
    """How ready the learner is for a part, from 1 down to 0.2: fewer foundations that are still weak, and a smaller step up."""
    level = rec.state(p["topic"])["level"]
    weak = 0 if level >= B.READY_LEVEL else len(B.weak_foundations(rec, base, p["topic"]))
    step = p["aim"] - level
    return max(0.4, 1 - 0.2 * weak) * (1.0 if step <= 2 else 0.7 if step == 3 else 0.5)


def weighed(rec, course, sheets, folder, sorts=None, focus=None, spin=0):
    """Every question that practice could deal today, as [score, name]. What the learner needs most scores highest."""
    questions, today = pool(rec, course), rec.today
    kept, back, seen = reserved(rec, questions, sheets), beaten_by(sheets, today), last_seen(sheets)
    reach, base = in_reach(rec, course), B.foundations(rec, course)
    targets = {tid: (target, w) for tid, target, w, _ in rec.concepts(course)}
    heaviest = max((w for _, w in targets.values()), default=1) or 1
    newest = max((q["year"] for q in questions.values()), default=0)
    share, last = len(B.units_open(rec, course)) / max(1, len(rec.curricula[course].get("units", []))), {}
    for q in questions.values():
        last[q["term"], q["sort"]] = max(last.get((q["term"], q["sort"]), 0), int((re.findall(r"\d+$", q["kind"]) or [0])[0]))
    out = []
    for name, q in questions.items():
        if q["source"] in kept or (sorts and q["sort"] not in sorts):
            continue
        if name in seen and name not in back and B.days_between(seen[name], today) < FRESH_DAYS:
            continue
        time = sum(p["minutes"] for p in q["parts"])
        fit = {p["part"]: p["minutes"] * ready(rec, base, p) / time for p in q["parts"]}
        if focus:
            on = sum(p["minutes"] for p in q["parts"] if focus & set(p["topics"])) / time
            if on < 0.5:
                continue
            score = on * sum(fit.values())
        else:
            open_ = sum(p["minutes"] for p in q["parts"] if p["topic"] in reach) / time
            if open_ < 0.6 or ahead(q, last, share):
                continue
            score = sum(fit[p["part"]] * need(rec, reach, p["topic"], targets[p["topic"]][0]) * (0.3 + targets[p["topic"]][1] / heaviest) for p in q["parts"])
        score *= 0.5 ** ((newest - q["year"]) / 8)
        score *= 1.6 if ladder(folder, course, name) else 1.0             # a question with its ladder written comes sooner
        score *= 1.3 if q["pictures"] or q["lines"] else 1.0
        score *= min(1.0, (time / WHOLE_MINUTES) ** 0.5)                    # a sheet is for whole problems, not for one-liners
        score *= 1 + 0.3 * random.Random(f"{name} {today} {spin}").random()
        out.append([score * (1.5 if name in back else 1.0), name])
    return out


def best_first(row):
    """The order of the rows of weighed: the highest score, then the name."""
    return -row[0], row[1]


def shelf(rec, course, sheets, folder):
    """The questions that are ready, best first: practice could deal them today, and every part has its answer written."""
    questions = pool(rec, course)
    return [name for _, name in sorted(weighed(rec, course, sheets, folder), key=best_first) if answers_ready(folder, course, questions[name])]


def choose(rec, course, sheets, folder, minutes, sorts=None, focus=None, spin=0, ready=False):
    """Whole questions for a practice sheet: what the learner needs, mixed, and inside the time.
    ready: from the shelf alone, unless what it gives takes less than half of the time."""
    questions, back = pool(rec, course), beaten_by(sheets, rec.today)
    rows = weighed(rec, course, sheets, folder, sorts, focus, spin)

    def pick(names):
        left, picked, used, rematches = [list(r) for r in rows if r[1] in names], [], 0, 0
        while left and len(picked) < MAX_QUESTIONS:
            left.sort(key=best_first)
            hit = next((r for r in left if used + questions[r[1]]["minutes"] <= minutes * 1.1 and not (r[1] in back and rematches >= 1 + minutes // 60)), None)
            if not hit:
                break
            q = questions[hit[1]]
            left.remove(hit)
            picked.append(q)
            used += q["minutes"]
            rematches += hit[1] in back
            mains = {p["topic"] for p in q["parts"]}
            for r in left:                                                # the next one should be about something else, and from somewhere else
                other = questions[r[1]]
                if mains & {p["topic"] for p in other["parts"]}:
                    r[0] *= 0.35
                if other["source"] == q["source"]:
                    r[0] *= 0.6
                if other["sort"] == q["sort"] and not (sorts and len(sorts) == 1):
                    r[0] *= 0.7
        return picked

    if ready:
        picked = pick(shelf(rec, course, sheets, folder))
        if sum(q["minutes"] for q in picked) >= minutes / 2:
            return picked
    names = [name for _, name in rows]
    picked = pick(names)
    if not picked and names:                                              # nothing fits the time: the shortest one, whole
        picked = [questions[min(names, key=lambda name: (questions[name]["minutes"], name))]]
    return picked


def twist_for(rec, folder, course, name):
    """The extra question at the end, chosen by what its topic needs next, when the ladder has one written."""
    twist = (ladder(folder, course, name) or {}).get("twist") or {}
    rows = {k: t for k, t in twist.items() if k in TWISTS and m.resolve_id(str(t.get("topic")), rec.renames) in rec.topics}
    if not rows:
        return None
    level = max(rec.state(m.resolve_id(t["topic"], rec.renames))["level"] for t in rows.values())
    kind = "limit" if (level >= 3 or "predict" not in rows) and "limit" in rows else "predict"
    return {"part": "twist", "topic": m.resolve_id(rows[kind]["topic"], rec.renames), "kind": kind, "aim": TWISTS[kind], "of": DEFAULT_POINTS, "minutes": 4}


def lines_for(rec, folder, course, today, picked, mode, count):
    """The log's line for a new sheet."""
    rows = []
    for q in picked:
        parts = [{k: p[k] for k in ("part", "topic", "kind", "aim", "of", "minutes")} for p in q["parts"]]
        extra = twist_for(rec, folder, course, q["question"]) if mode == "practice" else None
        rows.append({"question": q["question"], "minutes": q["minutes"] + (extra["minutes"] if extra else 0), "parts": parts + ([extra] if extra else [])})
    return {"type": "sheet", "date": today, "id": f"sheet-{today}-{count + 1}", "course": course, "mode": mode,
            "minutes": round(picked[0]["length"] * picked[0]["inside"]) if mode == "exam" else sum(r["minutes"] for r in rows), "questions": rows}


def deal(rec, sheets, folder, course, minutes=50, sorts=None, unit=None, topic=None, exam=None, ready=False):
    """A new sheet, as a line for the log. Raises GameError when there is nothing to deal. ready: from the shelf, if it holds enough."""
    questions = pool(rec, course)
    if not questions:
        raise B.GameError(f"There are no past questions for {course} yet. docs/sheets.md says how to load some.")
    if any(s["status"] == "open" for s in sheets):
        raise B.GameError("There is a sheet open. Hand it in, or put it away, before you take another.")
    count = sum(s["date"] == rec.today for s in sheets)
    if exam:
        papers = whole_exams(questions)
        if exam not in papers:
            raise B.GameError(f"There is no past exam called {exam}. python3 scripts/sheet.py pool \"{course}\" lists them.")
        return lines_for(rec, folder, course, rec.today, papers[exam], "exam", count)
    if isinstance(minutes, bool) or not isinstance(minutes, int) or not 10 <= minutes <= 240:
        raise B.GameError("Minutes must be a whole number from 10 to 240.")
    sorts = set(sorts or [])
    if sorts - set(SORTS.values()):
        raise B.GameError(f"A question can come from: {', '.join(sorted(set(SORTS.values())))}.")
    focus = None
    if topic:
        focus = {m.resolve_id(topic, rec.renames)}
        if not focus <= {t for t, _, _, _ in rec.concepts(course)}:
            raise B.GameError(f"{topic!r} is not a topic of {course}.")
    elif unit:
        focus = {m.resolve_id(c["topic"], rec.renames) for c in rec.curricula[course]["concepts"] if c.get("unit") == unit}
        if not focus:
            raise B.GameError(f"{course} has no unit {unit!r}.")
    picked = choose(rec, course, sheets, folder, minutes, sorts, focus, spin=count, ready=ready)
    if not picked:
        raise B.GameError("No past question fits that choice yet. Allow more kinds of paper, or name a unit to go past the ones you have started.")
    return lines_for(rec, folder, course, rec.today, picked, "practice", count)


def stock(rec, sheets, folder, course):
    """What there is to practice with, for the page: how many of each sort, how many can be dealt, the exams, and the shelf."""
    questions, on = pool(rec, course), shelf(rec, course, sheets, folder)
    kept, back, now = reserved(rec, questions, sheets), beaten_by(sheets, rec.today), {}
    for s in sheets:
        for q in s["questions"]:
            if q["graded"] and q["tried"]:
                now[q["question"]] = q["own"]
    counts = {}
    for q in questions.values():
        c = counts.setdefault(q["sort"], {"sort": q["sort"], "questions": 0, "parts": 0, "minutes": 0, "shown": 0, "ladders": 0, "done": 0})
        c["questions"] += 1
        c["parts"] += len(q["parts"])
        c["minutes"] += q["minutes"]
        c["shown"] += bool(q["pictures"] or q["lines"])
        c["ladders"] += bool(ladder(folder, course, q["question"]))
        c["done"] += q["question"] in now
    sat = {}
    for s in sheets:
        if s["mode"] == "exam" and s["status"] == "graded":
            sat.setdefault(s["questions"][0]["source"], []).append({"date": s["handed"], "share": s["share"]})
    papers = [{"exam": source, "questions": len(qs), "points": sum(p["of"] for q in qs for p in q["parts"]), "minutes": round(qs[0]["length"] * qs[0]["inside"]),
               "reserved": source in kept, "sat": sat.get(source, []), "when": [qs[0]["year"], qs[0]["term"].startswith("FA")],
               "shown": all(q["pictures"] or q["lines"] for q in qs)} for source, qs in whole_exams(questions).items()]
    papers.sort(key=lambda p: (p["when"], p["exam"]), reverse=True)
    return {"sorts": [counts[s] for s in ("exam", "quiz", "homework", "discussion") if s in counts], "exams": papers, "rematches": len(back),
            "ready": sum(q["source"] not in kept for q in questions.values()), "shelf": {"questions": len(on), "minutes": sum(questions[name]["minutes"] for name in on)}}


# ---------------------------------------------------------------------------------- showing a sheet

def question_text(q):
    """The lines of a markdown source that hold a question, or None. Course text: for this machine's eyes only."""
    if not q or not q.get("lines") or not q.get("file"):
        return None
    path = (MATERIALS / q["file"]).resolve()
    if MATERIALS.resolve() not in path.parents:
        return None
    text = fresh(path, lambda p: p.read_text(encoding="utf-8", errors="replace").splitlines())
    return "\n".join(text[q["lines"][0] - 1:q["lines"][1]]) if text else None


def view(rec, folder, s):
    """A sheet for the page. A rung is sent only when it has been opened, and a topic only when the part has its grade."""
    questions, over = pool(rec, s["course"]), s["status"] == "graded"
    out = {k: s[k] for k in ("id", "date", "course", "mode", "minutes", "status", "handed", "seconds")}
    out.update(scans=[p.name for p in scans(folder, s["id"])], questions=[])
    if over:
        out.update(points=s["points"], of=s["of"], share=s["share"], called=eye([s]))
    for q in s["questions"]:
        src, rungs = questions.get(q["question"]) or {}, ladder(folder, s["course"], q["question"]) or {}
        row = {k: q[k] for k in ("n", "question", "source", "sort", "minutes", "seconds", "of")}
        row.update(pictures=["/course/" + p for p in src.get("pictures") or []], text=question_text(src), figure_missing=src.get("figure_missing", False),
                   paper=f"/paper/{slug(q['source'])}.pdf#page={src['page']}" if src.get("page") and str(src.get("file", "")).endswith(".pdf") else None,
                   ladder=bool(rungs), rematch=q["last_own"] is not None and q["last_own"] < OWN - 1e-9, parts=[], call=None)
        own = call(q)
        if own:
            real = printed(q)
            low = any(rec.state(p["topic"])["level"] < 2 for p in real)      # below L2 the time is shown, with nothing to compare it with
            row["call"] = dict({k: own[k] for k in ("won", "points", "of", "helped")}, seconds=q["seconds"], minutes=None if low else B.rounded(sum(p["minutes"] for p in real)) or 1,
                               printed=q["sort"] in ("exam", "quiz"), last=None if q["last_own"] is None else {"won": q["last_own"] >= OWN - 1e-9, "seconds": q["last_seconds"]})
        if q["graded"]:
            row.update(points=q["points"], share=q["share"], own=q["own"], on_pace=q["on_pace"], better=q["better"])
        for p in q["parts"]:
            twist = (rungs.get("twist") or {}).get(p["kind"]) if p["part"] == "twist" else None
            steps = {"solution": twist["solution"]} if twist else (rungs.get("parts") or {}).get(p["part"]) or {}
            done = bool(p["result"] or p["blank"])
            opened = list(rungs_in(steps)) if done else [r for r in B.RUNGS if r in p["rungs"] + p["looked"]]
            locked = p["locked"] or bool(s["handed"])
            shut = s["mode"] == "exam" and not s["handed"] or s["mode"] == "ranked" and not locked
            row["parts"].append({
                "part": p["part"], "label": p["label"], "of": p["of"], "minutes": p["minutes"], "locked": locked, "confidence": p["confidence"], "mark": p["mark"],
                "help": p["help"], "ask": twist["ask"] if twist else None, "steps": [] if shut else rungs_in(steps), "opened": {r: steps[r] for r in opened if steps.get(r)},
                "next": None if shut or done else next((r for r in rungs_in(steps) if r not in opened), None), "blank": p["blank"], "result": p["result"],
                "topic": {"id": p["topic"], "title": rec.topics[p["topic"]].get("title"), "level": rec.state(p["topic"])["level"]} if done else None,
                "kind": p["kind"] if done else None, "aim": p["aim"] if done else None, "move": steps.get("move") if done else None, "answer": steps.get("answer") if locked and not shut or done else None})
        out["questions"].append(row)
    return out


def rungs_in(steps):
    return [r for r in B.RUNGS if steps.get(r)]


def briefing(rec, folder, s):
    """The same sheet for an agent: everything needed to write its ladders, or to grade it."""
    questions = pool(rec, s["course"])
    out = {"sheet": s["id"], "course": s["course"], "mode": s["mode"], "status": s["status"], "minutes": s["minutes"], "minutes_used": round(s["seconds"] / 60, 1),
           "scans": [str(p.resolve()) for p in scans(folder, s["id"])], "ladders_to_write": [], "questions": []}
    for q in s["questions"]:
        src, path = questions.get(q["question"]) or {}, ladder_file(folder, s["course"], q["question"])
        rungs = ladder(folder, s["course"], q["question"])
        if not rungs and not (s["mode"] == "exam" and not s["handed"]):
            out["ladders_to_write"].append(q["question"])
        row = {"n": q["n"], "question": q["question"], "source_file": str(MATERIALS / src["file"]) if src.get("file") else None, "page": src.get("page"), "lines": src.get("lines"),
               "pictures": [str(PICTURES / p) for p in src.get("pictures") or []], "official_solutions": str(MATERIALS / src["solutions"]) if src.get("solutions") else None,
               "ladder": str(path.resolve()), "ladder_written": bool(rungs), "minutes": q["minutes"], "minutes_used": round(q["seconds"] / 60, 1), "parts": []}
        about = {p["part"]: p for p in src.get("parts", [])}
        for p in q["parts"]:
            st, topic = rec.state(p["topic"]), rec.topics[p["topic"]]
            twist = ((rungs or {}).get("twist") or {}).get(p["kind"]) if p["part"] == "twist" else None
            steps = twist or ((rungs or {}).get("parts") or {}).get(p["part"]) or {}
            row["parts"].append({"label": p["label"], "part": p["part"], "about": twist["ask"] if twist else about.get(p["part"], {}).get("about"), "of": p["of"], "minutes": p["minutes"],
                                 "topic": p["topic"], "title": topic.get("title"), "essence": topic.get("essence"), "level": st["level"], "kind": p["kind"], "aim": p["aim"],
                                 "help": p["help"], "confidence": p["confidence"], "open_misstep": (st["misstep"] or {}).get("text"), "rubric": rec.rubric(p["topic"]),
                                 "answer": steps.get("answer"), "solution": steps.get("solution"), "graded": p["result"], "blank": p["blank"]})
        out["questions"].append(row)
    return out


def brief(rec, folder, course, picked, mode):
    """Questions that are on no sheet, each one described for an agent as briefing does."""
    return briefing(rec, folder, sheets_of([lines_for(rec, folder, course, rec.today, picked, mode, 0)], [])[0])["questions"] if picked else []


def to_write(rec, course, sheets, folder, count):
    """The questions that practice wants most and that are not on the shelf yet: what to write next, so that Play finds them ready.
    Homework that is still open for credit is left out: its answers may not be written before the day has passed."""
    questions, on = pool(rec, course), shelf(rec, course, sheets, folder)
    due = lambda name: (ladder(folder, course, name) or {}).get("credit_until") or ""  # noqa: E731
    left = [name for _, name in sorted(weighed(rec, course, sheets, folder), key=best_first) if name not in on and due(name) < rec.today][:count]
    return {"course": course, "on_the_shelf": len(on), "ladders_to_write": left, "questions": brief(rec, folder, course, [questions[name] for name in left], "practice")}


# ------------------------------------------------------------------------------------ the learner's scans

def scans(folder, sheet_id):
    place = Path(folder) / "scans" / sheet_id
    return sorted(p for p in place.iterdir() if p.suffix in set(SCAN_TYPES.values())) if place.is_dir() else []


def looks_like(kind, data):
    """Does the file hold what its type says? The first bytes tell."""
    if kind == "image/webp":
        return data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if kind in ("image/heic", "image/heif"):
        return data[4:8] == b"ftyp"
    return data.startswith({"image/png": b"\x89PNG", "image/jpeg": b"\xff\xd8\xff", "application/pdf": b"%PDF"}[kind])


def save_scan(folder, s, kind, data):
    """Keep one page of the learner's work, under a name of our own."""
    if s["status"] not in ("open", "handed"):
        raise B.GameError("That sheet is finished. Its scans stay as they are.")
    if kind not in SCAN_TYPES or not looks_like(kind, data):
        raise B.GameError("A scan must be a PDF, or a PNG, JPEG, WebP or HEIC picture.")
    place = Path(folder) / "scans" / s["id"]
    place.mkdir(parents=True, exist_ok=True)
    keep_out_of_git(folder)
    n = 1 + max((int(p.stem) for p in place.iterdir() if p.stem.isdigit()), default=0)
    path = place / f"{n:02d}{SCAN_TYPES[kind]}"
    path.write_bytes(data)
    if path.suffix == ".heic" and shutil.which("sips"):                  # a Mac can turn it into a picture that a grader can open
        jpeg = path.with_suffix(".jpg")
        if subprocess.run(["sips", "-s", "format", "jpeg", str(path), "--out", str(jpeg)], capture_output=True).returncode == 0 and jpeg.is_file():
            path.unlink()
            path = jpeg
    return path


def keep_out_of_git(folder):
    """The record is its own git repository. Scans are large, so they stay out of it."""
    path = Path(folder) / ".gitignore"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    if "scans/" not in text.split():
        path.write_text(text + ("" if not text or text.endswith("\n") else "\n") + "scans/\n", encoding="utf-8")


# --------------------------------------------------------------------------------------------- grading

def find_part(s, label):
    """'2a' -> question 2, part a."""
    hit = re.match(r"^(\d+)\s*\(?(.*?)\)?$", str(label).strip())
    for q in s["questions"]:
        for p in q["parts"]:
            if hit and q["n"] == int(hit.group(1)) and p["part"] == hit.group(2).strip():
                return q, p
    raise B.GameError(f"There is no part {label!r} on {s['id']}. Its parts: {', '.join(p['label'] for q in s['questions'] for p in q['parts'])}.")


def grade_problems(p, row):
    """What is wrong with one grade, as a list of sentences."""
    points, shows, out = row.get("points"), row.get("shows"), []
    if not B.amount(points) or points > p["of"]:
        out.append(f"points must be a number from 0 to {p['of']:g}")
    if not B.whole(shows) or shows > 5:
        out.append("shows must be a whole number from 0 to 5")
    if out:
        return out
    if p["kind"] == "compute" and shows > 3:
        out.append("a compute question cannot show more than L3")
    if points == 0 and shows >= 2 or points == p["of"] and shows == 0:
        out.append(f"{points:g} of {p['of']:g} points and showing L{shows} contradict each other")
    if not isinstance(row.get("note"), str) or not row["note"].strip() or len(row["note"]) > 400 or "\n" in row["note"]:
        out.append("note must be one line of at most 400 characters: how the learner reasoned")
    if row.get("misstep") is not None and not B.line(row["misstep"], 400):
        out.append("misstep must be one line: the first step that went wrong")
    if points == p["of"] and row.get("misstep"):
        out.append("a part with every point has no misstep")
    unknown = set(row) - {"part", "points", "shows", "note", "misstep", "blank"}
    if unknown:
        out.append(f"does not take {', '.join(sorted(unknown))}: the topic, the kind and the help come from the log")
    return out


def grades(rec, s, rows, by, last):
    """The evidence, and the log's lines, for a set of grades. All of them, or a GameError and none."""
    if s["status"] == "open":
        raise B.GameError(f"{s['id']} has not been handed in yet. The learner hands it in on the page, or run: python3 scripts/sheet.py handin")
    if s["status"] in ("graded", "closed"):
        raise B.GameError(f"{s['id']} is {'already graded' if s['status'] == 'graded' else 'put away'}.")
    events, blanks, bad, seen = [], [], [], set()
    about = {(name, p["part"]): p["about"] for name, q in pool(rec, s["course"]).items() for p in q["parts"]}
    date = max(s["handed"], last)                                        # the day of the work, unless something newer is recorded
    for row in rows:
        if not isinstance(row, dict) or "part" not in row:
            bad.append("each grade needs its part, as in 2a")
            continue
        q, p = find_part(s, row["part"])
        if p["result"] or p["blank"] or p["label"] in seen:
            bad.append(f"{p['label']} is graded already. A grade is evidence, and evidence is not rewritten")
            continue
        seen.add(p["label"])
        if row.get("blank"):
            if set(row) - {"part", "blank"}:
                bad.append(f"{p['label']}: a blank part has no points, level or note")
            blanks.append({"type": "blank", "date": rec.today, "sheet": s["id"], "question": q["question"], "part": p["part"]})
            continue
        wrong = grade_problems(p, row)
        if wrong:
            bad += [f"{p['label']}: {text}" for text in wrong]
            continue
        asked = (f"{item_name(q['question'], p['part'])}: " + (about.get((q["question"], p["part"])) or p["kind"])).replace("\n", " ")
        events.append({"date": date, "topic": p["topic"], "kind": p["kind"], "aim": p["aim"], "shows": row["shows"], "help": p["help"],
                       "confidence": p["confidence"], "asked": asked[:400], "note": row["note"].strip(), "misstep": row.get("misstep"),
                       "item": item_name(q["question"], p["part"]), "points": row["points"], "of": p["of"], "by": by, "session": s["id"]})
    if bad:
        raise B.GameError("Nothing was recorded:\n  " + "\n  ".join(bad))
    if not events and not blanks:
        raise B.GameError("There are no grades to record.")
    return events, blanks


def write_grades(folder, today, s, rows, by):
    """Record a set of grades and say what they did. Returns (levels before, levels after)."""
    before = L.Record(folder, today)
    last = max([e["date"] for e in B.valid_events(before)] or [""])
    events, blanks = grades(before, s, rows, by, last)
    if events:
        try:
            L.append_events(Path(folder), events, today)
        except SystemExit as err:
            raise B.GameError(str(err)) from None
    if blanks:
        B.append_log(folder, blanks)
    after = L.Record(folder, today)
    L.write_generated(after)
    L.commit(Path(folder), f"evidence: {s['id']}, {len(events)} parts graded")
    return before, after


# ------------------------------------------------------------------------------------------ the commands

def the_game(args, folder):
    import game as G                                                    # game.py imports this file, so it is asked for only here
    return G.Game(folder, args.today)


def the_sheet(game, name=None):
    found = next((s for s in game.sheets if s["id"] == name), None) if name else current(game.sheets)
    if not found:
        raise B.GameError(f"There is no sheet {name!r}." if name else "There is no sheet in hand. Deal one with: python3 scripts/sheet.py deal")
    return found


def cmd_pool(args, folder):
    rec = L.Record(folder, args.today)
    course = B.pick_course(rec, args.course)
    s = stock(rec, the_game(args, folder).sheets, folder, course)
    print(f"{course}: {sum(c['questions'] for c in s['sorts'])} past questions. {s['ready']} can be dealt for practice, {s['rematches']} of them as a rematch.")
    for c in s["sorts"]:
        print(f"  {c['sort']:<11} {c['questions']:>4} questions, {c['parts']:>4} parts, about {c['minutes'] / 60:.0f} hours. {c['shown']} can be shown, {c['ladders']} have a ladder, {c['done']} done.")
    for p in s["exams"]:
        note = "kept for a timed run" if p["reserved"] else ", ".join(f"sat {x['date']}: {x['share']:.0%}" for x in p["sat"]) or "in the practice pool"
        print(f"  {p['exam']:<24} {p['questions']:>2} questions, {p['points']:g} points, {p['minutes']} min. {note[0].upper() + note[1:]}.")


def cmd_deal(args, folder):
    game = the_game(args, folder)
    sorts = [x.strip() for x in args.sorts.split(",")] if args.sorts else None
    game.deal_sheet(args.course, args.minutes, sorts, args.unit, args.topic, args.exam)
    s = the_sheet(the_game(args, folder))
    print(f"{s['id']}: {len(s['questions'])} questions, {s['minutes']} minutes, {'against the clock' if s['mode'] == 'exam' else 'practice'}.")
    for q in s["questions"]:
        print(f"  {q['n']}. {q['question']}  ({q['minutes']} min, {', '.join(p['label'] for p in q['parts'])})")
    left = briefing(L.Record(folder, args.today), folder, s)["ladders_to_write"]
    if s["mode"] == "exam":
        print("The ladder stays closed until the paper is handed in.")
    else:
        print(f"No ladder yet for: {', '.join(left)}. The sheet skill writes them." if left else "Every question has its ladder.")


def to_grade(game):
    """The sheet that the next grades belong to: the oldest that waits for its grade, or else the one in hand."""
    return next((s for s in game.sheets if s["status"] == "handed"), None) or the_sheet(game)


def cmd_show(args, folder):
    game = the_game(args, folder)
    s = to_grade(game) if args.waiting and not args.sheet else the_sheet(game, args.sheet)
    others = [x["id"] for x in game.sheets if x["status"] == "handed" and x["id"] != s["id"]]
    print(json.dumps(dict(briefing(game.rec, folder, s), also_waiting=others), indent=1, ensure_ascii=False))


def cmd_next(args, folder):
    game = the_game(args, folder)
    course = B.pick_course(game.rec, args.course)
    if not 1 <= args.count <= MAX_QUESTIONS:
        raise B.GameError(f"The count must be from 1 to {MAX_QUESTIONS}.")
    print(json.dumps(to_write(game.rec, course, game.sheets, folder, args.count), indent=1, ensure_ascii=False))


def cmd_handin(args, folder):
    game = the_game(args, folder)
    s = the_sheet(game, args.sheet)
    game.hand_in(s["id"])
    print(f"{s['id']} is handed in. Grade it with the grade skill, or: python3 scripts/sheet.py show")


def cmd_close(args, folder):
    game = the_game(args, folder)
    s = the_sheet(game, args.sheet)
    game.close_sheet(s["id"])
    print(f"{s['id']} is put away.")


def cmd_grade(args, folder):
    game = the_game(args, folder)
    game.can_write()
    s = the_sheet(game, args.sheet) if args.sheet else to_grade(game)
    if args.source:
        try:
            rows = json.loads(sys.stdin.read() if args.source == "-" else Path(args.source).read_text(encoding="utf-8"))
        except (OSError, ValueError) as err:
            raise B.GameError(f"The grades could not be read: {err}") from None
        rows = rows if isinstance(rows, list) else [rows]
    elif args.part and args.blank:
        rows = [{"part": args.part, "blank": True}]
    elif args.part:
        rows = [{"part": args.part, "points": args.points, "shows": args.shows, "note": args.note, "misstep": args.misstep}]
    else:
        raise B.GameError("Say which part, as in: python3 scripts/sheet.py grade 2a --points 4 --shows 3 --note \"...\"")
    before, after = write_grades(folder, args.today, s, rows, args.by)
    then = the_game(args, folder)
    now = next(x for x in then.sheets if x["id"] == s["id"])
    moved = [t for t in after.states if after.state(t)["level"] != before.state(t)["level"]]
    left = [p["label"] for q in now["questions"] for p in q["parts"] if not p["result"] and not p["blank"]]
    print(f"{s['id']}: {len(rows)} recorded. " + (f"Still to grade: {', '.join(left)}." if left else f"Finished: {now['points']:g} of {now['of']:g} points, {now['share']:.0%}."))
    for t in moved:
        print(f"  {after.topics[t].get('title')}: L{before.state(t)['level']} to L{after.state(t)['level']}")
    if s["mode"] == "ranked":
        print("  " + then.ranked_line(s["course"], game))


def cmd_ladders(args, folder):
    wrong, ran, tex = check_ladders(L.Record(folder, args.today), folder)
    for name, found in wrong.items():
        for text in found:
            print(f"  ERROR    {name}: {text}.")
    bad = sum(bool(found) for found in wrong.values())
    print(f"{len(wrong) - bad} of {len(wrong)} ladders are in order. {ran} check script{'s' if ran != 1 else ''} ran." + ("" if tex or not wrong else " The TeX was not tried: that needs node."))
    return 1 if bad else 0


def cmd_selftest(args, folder):
    d = [f"2026-01-{n:02d}" for n in range(1, 32)]
    part = lambda name, of=4, **more: dict({"part": name, "topic": "t", "kind": "compute", "aim": 2, "of": of, "minutes": 5}, **more)  # noqa: E731
    dealt = {"type": "sheet", "date": d[4], "id": "s1", "course": "X", "mode": "practice", "minutes": 20,
             "questions": [{"question": "X SP20 MT Q1", "minutes": 10, "parts": [part("a"), part("b", 6)]}, {"question": "X SP20 HW2 Q3", "minutes": 10, "parts": [part("")]}]}

    def on(kind, q="X SP20 MT Q1", p="a", **more):
        return dict({"type": kind, "date": d[4], "sheet": "s1"}, **({"question": q, "part": p} if q else {}), **more)

    def ev(q, p, points, of, sheet="s1", shows=2):
        return {"date": d[4], "topic": "t", "kind": "compute", "aim": 2, "shows": shows, "session": sheet, "item": q + p, "points": points, "of": of}

    end = on("handin", None)
    log = [dealt, on("rung", rung="cue"), on("lock", confidence=80), on("rung", rung="hint"), on("rung", p="b", rung="cue"), on("rung", p="b", rung="hint"),
           on("rung", p="b", rung="solution"), dict(on("lap", seconds=400)), dict(on("lap", seconds=150)), end]
    done = [ev("X SP20 MT Q1", "a", 4, 4), ev("X SP20 MT Q1", "b", 6, 6), ev("X SP20 HW2 Q3", "", 2, 4)]
    s = sheets_of(log, done)[0]
    first, second = s["questions"]
    again = dict(dealt, id="s2", date=d[10], questions=dealt["questions"][:1])
    better = sheets_of(log + [again, dict(end, sheet="s2", date=d[10])], done + [ev("X SP20 MT Q1", "a", 4, 4, "s2"), ev("X SP20 MT Q1", "b", 4, 6, "s2")])
    states = lambda lines, evs=(): sheets_of(lines, list(evs))[0]["status"]  # noqa: E731

    def said(a, b, *before, twist=None):
        """The first question by the learner's marks on its two parts, of 4 and of 6 points."""
        parts = dealt["questions"][0]["parts"] + ([part("twist", 4)] if twist else [])
        lines = [dict(dealt, questions=[dict(dealt["questions"][0], parts=parts)])] + list(before) + [on("mark", p=p, mark=x) for p, x in (("a", a), ("b", b), ("twist", twist)) if x]
        c = call(sheets_of(lines, [])[0]["questions"][0])
        return c and (c["won"], c["points"], c["helped"])

    marked = sheets_of(log[:1] + [on("mark", mark="right"), on("mark", p="b", mark="wrong"), on("mark", "X SP20 HW2 Q3", "", mark="slip"), end], done)
    homework = {"schema": 1, "question": "X SP20 MT Q1", "check": None, "why_no_check": "no number", "credit_until": "2026-02-01",
                "parts": {"a": {"cue": "c", "hint": "h", "move": "m"}}}
    cases = [
        ("a cue opened before the answer is help", first["parts"][0]["help"], "hint"),
        ("a rung opened after the answer is locked is not", (first["parts"][0]["rungs"], first["parts"][0]["looked"]), (["cue"], ["hint"])),
        ("opening the solution first counts as shown", first["parts"][1]["help"], "worked"),
        ("points add up", (first["points"], first["of"], round(s["share"], 3)), (10, 10, round(12 / 14, 3))),
        ("points earned with help are not the learner's own", first["own"], 0.0),
        ("laps add up, and 550 s is inside 10 minutes", (first["seconds"], first["on_pace"]), (550, True)),
        ("no laps means no claim about pace", second["on_pace"], False),
        ("a homework question knows where it is from", second["sort"], "homework"),
        ("a sheet goes from open to handed in to graded", (states(log[:1]), states(log), states(log, done)), ("open", "handed", "graded")),
        ("a blank part needs no grade", states(log[:1] + [end, on("blank", "X SP20 HW2 Q3", "")], done[:2]), "graded"),
        ("a sheet can be put away", states(log[:1] + [on("close", None)]), "closed"),
        ("a right answer and a slip win: 4 and 4.5 of 10 points", said("right", "slip"), (True, 8.5, False)),
        ("a right answer and a wrong step do not: 4 and 1.5", said("right", "wrong"), (False, 5.5, False)),
        ("a part with no mark leaves the question open", said("right", None), None),
        ("a cue before the lock takes the points of that part", said("right", "right", on("rung", p="b", rung="cue")), (False, 4.0, True)),
        ("a rung after the lock does not", said("right", "right", on("lock", p="b"), on("rung", p="b", rung="solution")), (True, 10.0, False)),
        ("the twist changes nothing", said("right", "slip", twist="blank"), (True, 8.5, False)),
        ("the last mark counts", said("right", "right", on("mark", p="a", mark="blank")), (True, 10.0, False)),
        ("a mark agrees with its grade, or does not: 4 of 4, 6 of 6 and 2 of 4", ([agrees(p) for q in marked[0]["questions"] for p in q["parts"]], eye(marked)), ([True, False, True], {"right": 2, "of": 3})),
        ("a sheet with no marks says nothing about the eye", eye([s]), None),
        ("a ladder for homework that is open for credit has no solution and no answer", ladder_problems(homework, "X SP20 MT Q1", ["a"]), []),
        ("and is refused if it has one", len(ladder_problems(dict(homework, parts={"a": {"cue": "c", "hint": "h", "move": "m", "answer": "4"}}), "X SP20 MT Q1", ["a"])), 1),
        ("a question done with help beat the learner", beaten_by([s], d[9]), {"X SP20 MT Q1": (d[4], 0.0), "X SP20 HW2 Q3": (d[4], 0.5)}),
        ("and rests three days before the rematch", beaten_by([s], d[6]), {}),
        ("a rematch with 70% of the points and no help settles it", (better[1]["questions"][0]["better"], "X SP20 MT Q1" in beaten_by(better, d[20])), (True, False)),
        ("the first try is not a rematch", first["better"], False),
        ("parts are put in order", sorted(["b", "aii", "ai", "c.i", "aiv", "a", "aiii"], key=part_order), ["a", "ai", "aii", "aiii", "aiv", "b", "c.i"]),
        ("a homework from the end of the term waits", [ahead({"sort": s, "kind": k, "term": "SP26"}, {("SP26", "homework"): 14, ("SP26", "exam"): 2}, 0.1)
                                                       for s, k in (("homework", "HW12"), ("homework", "HW3"), ("exam", "MT2"))], [True, False, False]),
        ("a paper from the nineties is old, not from the future", [m.parse_assessed(x)["year"] for x in ("SP97 MT Q1", "SP00 MT Q1", "FA26 HW1 Q1")], [1997, 2000, 2026]),
        ("an item splits into question and part", [m.split_item(x) for x in ("Q7a", "MT3.1c.i", "HW11.4", "Q3b-ii")], [("Q7", "a"), ("MT3.1", "c.i"), ("HW11.4", ""), ("Q3", "b-ii")]),
        ("a full mark that shows nothing is refused", len(grade_problems(part("a"), {"points": 4, "shows": 0, "note": "x"})), 1),
        ("so are more points than there are", len(grade_problems(part("a"), {"points": 5, "shows": 2, "note": "x"})), 1),
        ("a grader cannot set the topic", len(grade_problems(part("a"), {"points": 4, "shows": 2, "note": "x", "topic": "u"})), 1),
        ("a file that is not what it says is refused", looks_like("image/png", b"<html>"), False),
        ("a ladder with a rung missing is caught", len(ladder_problems({"schema": 1, "question": "q", "check": "c", "parts": {"a": {"cue": "x", "hint": "x", "solution": "x", "answer": "x"}}}, "q")), 1),
    ]
    mine, plain = [part("a", 10), part("b", 10)], [part("a", None, minutes=6), part("b", None, minutes=2)]
    share_time(mine, [{"points": "20", "task": "derive"}], 80)
    share_time(plain, [{"points": "", "task": "derive"}], 80)
    paper = lambda name, inside: {"question": f"X {name} Q1", "source": f"X {name}", "sort": "exam", "kind": "MT", "inside": inside}  # noqa: E731
    own, both = {"file": "a.pdf", "solutions": "a.pdf"}, {"file": "a.pdf", "solutions": "b.pdf"}
    cases += [("a part outside the course keeps its share of the paper's time: 20 of 40 points", [(x["minutes"], x["share"]) for x in mine], [(20, 0.25), (20, 0.25)]),
              ("with no points printed, the usual time of the task decides: 6, 2 and 8", [x["minutes"] for x in plain], [30, 10]),
              ("a paper is sat whole when three quarters of it can be asked", list(whole_exams({n: paper(n, i) for n, i in (("SP01 MT", 0.75), ("SP02 MT", 0.74))})), ["X SP01 MT"]),
              ("a question that can be seen only next to its answer is not asked",
               [can_be_seen(*x) for x in ((own, {}), (own, {"pictures": ["x.png"]}), (own, {"line": 3}), (both, {}), ({}, {}))], [False, True, True, True, True])]
    cases.append(("a wrong step that earned nothing is still what the learner said, and a blank is not",
                  [agrees({"blank": b, "result": None if b else {"points": 0}, "of": 4, "mark": k}) for k, b in (("wrong", False), ("wrong", True), ("blank", True), ("blank", False))], [True, False, True, True]))
    with tempfile.TemporaryDirectory() as tmp:
        place = Path(tmp) / "ladders"
        (place / "x").mkdir(parents=True)
        (place / "checks").mkdir()
        (place / "checks" / "good.py").write_text("print('all good')\n", encoding="utf-8")
        (place / "checks" / "bad.py").write_text("raise SystemExit('3 is not 4')\n", encoding="utf-8")
        for name, check, tex in (("a", "checks/good.py", "$\\frac{1}{2}$"), ("b", "checks/bad.py", "x"), ("c", "checks/none.py", "x"), ("d", "../../x.py", "x"), ("e", "checks/good.py", "$\\nosuchthing{x}$")):
            (place / "x" / f"{name}.json").write_text(json.dumps({"schema": 1, "question": name, "check": check, "parts": {"": dict({k: "x" for k in ("cue", "hint", "answer", "move")}, solution=tex)}}), encoding="utf-8")
        wrong, ran, tex = check_ladders(types.SimpleNamespace(curricula={}), tmp)
        cases += [("the check scripts run, each one once, and only from their own folder", (ran, [wrong[f"x/{n}.json"] for n in "abcd"]), (2, [[], ["its check fails: 3 is not 4"], ["there is no checks/none.py"], ["check must be a script in checks/"]])),
                  ("TeX that the page cannot draw is named, when there is node to try it", (wrong["x/e.json"], tex), (["uses TeX that the page cannot draw: \\nosuchthing"], True) if shutil.which("node") else ([], False))]
    # dealing, on an empty record in a temporary folder, from the curricula alone and from whatever this machine has
    course = next((c["course"] for c in m.load_curricula([]) if c.get("concepts") and any(m.parse_assessed(a) for x in c["concepts"] for a in x.get("assessed", []))), None)
    if course:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "profile.md").write_text("```json\n" + json.dumps({"schema": 1, "handle": "test", "started": d[4], "courses": {course: "now"}}) + "\n```\n", encoding="utf-8")
            (tmp / "evidence.jsonl").write_text("", encoding="utf-8")
            rec = L.Record(tmp, d[4])
            new = deal(rec, [], tmp, course, 50)
            names, exams = B.log_problems(new, set(rec.topics), rec.renames, {}), whole_exams(pool(rec, course))
            kept = reserved(rec, pool(rec, course), [])
            sat = deal(rec, [], tmp, course, exam=next(iter(exams)))
            cases += [("a sheet dealt for 50 minutes fits, give or take a tenth", new["minutes"] <= 55, True), ("its line in the log is valid", names, []),
                      ("it holds nothing from an exam kept for a timed run", [q["question"] for q in new["questions"] if q["question"].rsplit(" ", 1)[0] in kept], []),
                      ("the same day and the same record deal the same sheet", deal(rec, [], tmp, course, 50), new),
                      ("an exam is dealt whole", len(sat["questions"]), len(next(iter(exams.values()))))]

            one = new["questions"][0]

            def waits(*more):
                """The questions of the sheet that wait 30 days, when this had happened to its first question before it was put away."""
                log = [new] + [dict(e, date=d[4], sheet=new["id"], question=one["question"]) for e in more] + [{"type": "close", "date": d[4], "sheet": new["id"]}]
                free = {name for _, name in weighed(rec, course, sheets_of(log, []), tmp)}
                return [q["question"] for q in new["questions"] if q["question"] not in free]

            at = {"part": one["parts"][0]["part"]}
            cases += [("a question that was never touched is free again when its sheet is put away", (waits(), waits({"type": "lap", "seconds": TOUCHED - 1})), ([], [])),
                      ("a minute on its clock, a lock or a rung makes it wait, and only it",
                       [waits(e) for e in ({"type": "lap", "seconds": TOUCHED}, dict(at, type="lock"), dict(at, type="rung", rung="cue"))], [[one["question"]]] * 3)]

            questions = pool(rec, course)
            order = lambda: [name for _, name in sorted(weighed(rec, course, [], tmp), key=best_first)]  # noqa: E731
            took = lambda minutes, **how: [q["question"] for q in deal(rec, [], tmp, course, minutes, **how)["questions"]]  # noqa: E731

            def write(name, parts, **more):
                path = ladder_file(tmp, course, name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(dict({"schema": 1, "question": name, "parts": {p: {"cue": "c", "answer": "4"} for p in parts}}, **more)), encoding="utf-8")

            cases.append(("with nothing on the shelf, Play deals what practice deals", (shelf(rec, course, [], tmp), deal(rec, [], tmp, course, 50, ready=True)), ([], new)))
            # two short ones that practice would not pick, one with an answer missing, and one that is open for credit
            two = sorted(reversed(order()), key=lambda name: questions[name]["minutes"])[:2]
            half = next(name for name in order() if name not in two and len(questions[name]["parts"]) > 1)
            due = next(name for name in order() if name not in two + [half])
            for name in two:
                write(name, [p["part"] for p in questions[name]["parts"]])
            write(half, [p["part"] for p in questions[half]["parts"]][:-1])
            write(due, [], credit_until=d[5])
            time, want = sum(questions[name]["minutes"] for name in two), [name for name in order() if name not in two + [due]][:4]
            after = [to_write(L.Record(tmp, day), course, [], tmp, len(questions))["ladders_to_write"] for day in d[4:7]]
            cases += [("a question is on the shelf when each of its parts has an answer", (sorted(shelf(rec, course, [], tmp)), stock(rec, [], tmp, course)["shelf"]),
                       (sorted(two), {"questions": 2, "minutes": time})),
                      ("Play deals from the shelf alone while that fills half of the time", (sorted(took(2 * time, ready=True)), sorted(took(2 * time)) == sorted(two)), (sorted(two), False)),
                      ("and from everything when it does not", (took(2 * time + 2, ready=True), sorted(took(2 * time + 2)) == sorted(two)), (took(2 * time + 2), False)),
                      ("what to write next is what practice wants most, less the shelf and the homework that is open for credit", to_write(rec, course, [], tmp, 4)["ladders_to_write"], want),
                      ("each one described as on a sheet", [q["question"] for q in to_write(rec, course, [], tmp, 4)["questions"]], want),
                      ("after the day of the homework its answers can be written", [due in names for names in after], [False, False, True])]
            for name in two:
                ladder_file(tmp, course, name).unlink()
            longest = max(order(), key=lambda name: (questions[name]["minutes"], name))
            write(longest, [p["part"] for p in questions[longest]["parts"]])
            short = max(10, questions[longest]["minutes"] * 4 // 5)
            cases.append(("a question on the shelf that is longer than the time does not come before those that fit",
                          (shelf(rec, course, [], tmp), took(short, ready=True), longest in took(short)), ([longest], took(short), False)))
    failed = [f"{name}: got {got!r}, expected {want!r}" for name, got, want in cases if got != want]
    for text in failed:
        print("  FAIL  " + text)
    print(f"{len(cases) - len(failed)} of {len(cases)} paper-sheet scenarios pass.")
    return 1 if failed else 0


def main():
    p = argparse.ArgumentParser(description="Paper sheets. See docs/sheets.md.")
    p.add_argument("--dir", help="the record's folder (default: learner/, or $MOMENTOS_LEARNER)")
    p.add_argument("--today", help="pretend today is this date, YYYY-MM-DD (for testing)")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("pool"); s.add_argument("course", nargs="?")
    s = sub.add_parser("deal"); s.add_argument("--course"); s.add_argument("--minutes", type=int, default=50)
    s.add_argument("--from", dest="sorts", help="exam, quiz, homework, discussion, or several with commas between them")
    s.add_argument("--unit"); s.add_argument("--topic"); s.add_argument("--exam", help='a whole paper, as in "EECS 127 SP24 MT"')
    for name in ("show", "handin", "close"):
        s = sub.add_parser(name); s.add_argument("--sheet")
        if name == "show":
            s.add_argument("--waiting", action="store_true", help="the oldest sheet that waits for its grade, also when another one is open")
    s = sub.add_parser("next"); s.add_argument("--course"); s.add_argument("--count", type=int, default=6)
    s = sub.add_parser("grade"); s.add_argument("part", nargs="?"); s.add_argument("--points", type=float); s.add_argument("--shows", type=int)
    s.add_argument("--note"); s.add_argument("--misstep"); s.add_argument("--blank", action="store_true", help="the learner wrote nothing")
    s.add_argument("--from", dest="source", help="a JSON file with a list of grades, or - for standard input")
    s.add_argument("--sheet"); s.add_argument("--by", default="unknown", help="who graded: the model's name")
    sub.add_parser("ladders"); sub.add_parser("selftest")
    args = p.parse_args()
    if args.today and not L.is_date(args.today):
        sys.exit("--today must be YYYY-MM-DD.")
    args.today = args.today or datetime.date.today().isoformat()
    folder = Path(args.dir or os.environ.get("MOMENTOS_LEARNER") or m.ROOT / "learner")
    if args.command != "selftest":
        L.need_record(folder)
    commands = {"pool": cmd_pool, "deal": cmd_deal, "show": cmd_show, "next": cmd_next, "handin": cmd_handin, "close": cmd_close, "grade": cmd_grade,
                "ladders": cmd_ladders, "selftest": cmd_selftest}
    try:
        return commands[args.command](args, folder) or 0
    except B.GameError as err:
        sys.exit(str(err))


if __name__ == "__main__":
    sys.exit(main())

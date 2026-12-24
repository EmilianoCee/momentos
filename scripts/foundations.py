#!/usr/bin/env python3
"""What a course builds on: its topics in rows from the ground up, and which foundation to see to first.

A foundation is what a topic cannot do without. A link of the map that says "helps" gives a picture and not a step: it is shown with the topic, and
counts for nothing else here.

  python3 scripts/foundations.py show --course "EE 120"     the rows, with the level each topic holds
  python3 scripts/foundations.py topic convolution          what one topic builds on, and what it leads to
  python3 scripts/foundations.py selftest

It reads the links of the map (map/) and the learner's levels, and stores nothing. The rules are in game/features/foundations.md.
"""
import argparse
import sys
from datetime import date

import gamebase as B
import learner as L
import momentos as m

FIRST = 5                             # how many foundations "see to these first" names
HALF = 0.5                            # what waits on a topic counts half as much as the topic itself when the next step up is chosen
LATER = 0.5                           # a unit further on in the course counts half as much as the one before it


class Tower:
    """A course's topics and what they build on. concepts: (topic, target, weight, how many units it lies past those the learner has got to), in the
    order of the course. links: (from, to), without those that only help. level: a function from a topic to the level it holds. It reads no file, so that it can be
    tested by itself."""

    def __init__(self, concepts, links, level):
        self.target, self.weight, self.level = {t: target for t, target, _, _ in concepts}, {t: w * LATER ** far for t, _, w, far in concepts}, level
        self.builds, self.leads = {t: [] for t in self.target}, {}
        for a, b in links:
            if b in self.target and a not in self.builds[b]:
                self.builds[b].append(a)
        for t in self.target:                                            # in the order of the course, and not in that of the map's files
            for a in self.builds[t]:
                self.leads.setdefault(a, []).append(t)
        self.ground = [a for a in self.leads if a not in self.target]
        self.row = {a: 0 for a in self.ground}
        for t in self.target:
            self._place(t)

    def _place(self, t):
        """One row above the highest topic of the course that it builds on. Row 1 builds on nothing else in the course. The map has no circles."""
        if t not in self.row:
            self.row[t] = 1 + max((self._place(a) for a in self.builds[t] if a in self.target), default=0)
        return self.row[t]

    def rows(self):
        """The topics of the course, row by row, from the lowest."""
        out = [[] for _ in range(max((self.row[t] for t in self.target), default=0))]
        for t in self.target:
            out[self.row[t] - 1].append(t)
        return out

    def held(self, t):
        return self.level(t) >= B.READY_LEVEL

    def weak(self, t):
        """What it builds on directly and the learner does not hold yet, topics from outside the course included."""
        return [a for a in self.builds.get(t, []) if not self.held(a)]

    def carries(self, t):
        """Every topic of the course that builds on it, directly or through others."""
        seen, todo = set(), list(self.leads.get(t, []))
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                todo += self.leads.get(x, [])
        return seen

    def need(self, t):
        """What there is still to earn on a topic: its weight in the course times the levels that are missing. A later unit counts less."""
        return self.weight.get(t, 0) * max(0, self.target.get(t, 0) - self.level(t))

    def waits(self, t):
        """What waits on a foundation that does not hold: the need of each topic that builds on it directly, shared among all that this topic waits for."""
        return 0 if self.held(t) else sum(self.need(x) / len(self.weak(x)) for x in self.leads.get(t, []))

    def pull(self, t):
        """How much the next step on a topic is worth: its own need, and half of what waits on it."""
        return self.need(t) + HALF * self.waits(t)

    def first(self, most=FIRST):
        """The foundations to see to first: those that do not hold and can be started today, the ones with the most waiting on them first."""
        rows = [(-self.waits(t), n, t) for n, t in enumerate([*self.ground, *self.target])
                if self.leads.get(t) and self.waits(t) > 0 and not any(a in self.target for a in self.weak(t))]
        return [t for _, _, t in sorted(rows)[:most]]

    def footing(self):
        """(foundations that hold, all of them). A foundation is a topic that something in the course builds on."""
        return sum(self.held(t) for t in self.leads), len(self.leads)


def tower(rec, course):
    """The tower of one of the learner's courses, worked out once for a record."""
    kept = rec.__dict__.setdefault("towers", {})
    if course not in kept:
        units, got_to = rec.curricula[course].get("units", []), len(B.units_open(rec, course))
        far = {u["id"]: max(0, n + 1 - got_to) for n, u in enumerate(units)}
        unit = {m.resolve_id(c["topic"], rec.renames): c.get("unit") for c in rec.curricula[course]["concepts"]}
        kept[course] = Tower([(t, target, w, far.get(unit[t], 0)) for t, target, w, _ in rec.concepts(course)],
                             B.links_of(rec, needed=True), lambda t: rec.state(t)["level"])
    return kept[course]


def brief(rec, t):
    """A topic in a few words, for the page. asked: whether it ever had a question. Without one, L0 means unknown and not weak."""
    st = rec.state(t)
    return {"id": t, "title": rec.topics[t].get("title", t), "level": st["level"], "due": st["due"], "asked": st["answers"] > 0}


def board(rec, course, drillable=lambda t: False):
    """The course from the ground up, for the page's view of the foundations."""
    tw = tower(rec, course)
    held, of = tw.footing()
    return {"holds_at": B.READY_LEVEL, "keystone_at": B.KEYSTONE, "held": held, "of": of, "rows": tw.rows(),
            "keystones": sorted(B.keystones(rec) & {*tw.target, *tw.ground}),
            "ground": [dict(brief(rec, t), leads=len(tw.leads[t]), drill=drillable(t)) for t in tw.ground],
            "first": [dict(brief(rec, t), leads=[rec.topics[x].get("title", x) for x in tw.leads[t]], outside=t not in tw.target, drill=drillable(t)) for t in tw.first()]}


def whys(rec):
    """(from, to) -> the sentence on the map that says what carries over."""
    if not hasattr(rec, "map_whys"):
        rec.map_whys = {(m.resolve_id(x["from"], rec.renames), m.resolve_id(x["to"], rec.renames)): x.get("why", "") for x in m.load_map([])["links"]}
    return rec.map_whys


def direct(rec, t):
    """What a topic cannot do without, one step down, anywhere on the map."""
    return [a for a, b in B.links_of(rec, needed=True) if b == t]


def below(rec, t):
    """Every topic on the map that it cannot do without, directly or through others."""
    seen, todo = set(), [t]
    while todo:
        new = [a for a in direct(rec, todo.pop()) if a not in seen]
        seen.update(new)
        todo += new
    return seen


def home(rec, t, course=None):
    """The course to show a topic in: the one asked for if it has the topic or builds on it, else the first of the learner's courses that does."""
    mine = B.courses_of(rec)
    order = ([course] if course in mine else []) + [c for c in mine if c != course]
    return next((c for c in order if t in tower(rec, c).target), None) or next((c for c in order if t in tower(rec, c).leads), None)


def page(rec, tid, course=None, drillable=lambda t: False):
    """One topic: what it builds on and what it leads to, each with what carries over, and what only helps to picture it."""
    t = m.resolve_id(str(tid), rec.renames)
    if t not in rec.topics:
        raise B.GameError("There is no such topic on the map.")
    course, why, st, topic = home(rec, t, course), whys(rec), rec.state(t), rec.topics[t]
    tw = tower(rec, course) if course else Tower([], [], lambda x: 0)
    needed, helped = direct(rec, t), {a for a, b in B.links_of(rec) if b == t}
    helped -= set(needed)
    row = lambda x, link: dict(brief(rec, x), why=why.get(link, ""), outside=x not in tw.target)  # noqa: E731
    aim, kind, _ = L.next_step(st)
    return dict(brief(rec, t), course=course, inside=t in tw.target, target=tw.target.get(t), mastered=st["mastered"], row=tw.row.get(t),
                essence=topic.get("essence"), tools=topic.get("tools", []), next=f"{kind} at L{aim}", drill=drillable(t),
                misstep=(st["misstep"] or {}).get("text"), holds_at=B.READY_LEVEL,
                keystone=t in B.keystones(rec),
                builds=[row(a, (a, t)) for a in sorted(needed, key=lambda a: rec.state(a)["level"] >= B.READY_LEVEL)],
                helped=[row(a, (a, t)) for a in sorted(helped, key=lambda a: rec.topics[a].get("title", a))],
                leads=[row(b, (t, b)) for b in tw.leads.get(t, [])],
                below=len(below(rec, t)), carries=len(tw.carries(t)), size=len(tw.target),
                elsewhere=sum(a == t and b not in tw.target for a, b in B.links_of(rec, needed=True)))


# -------------------------------------------------------------------------------------------- the command line

def cmd_show(args):
    rec = L.Record(args.dir, args.today)
    course = B.pick_course(rec, args.course)
    tw = tower(rec, course)
    name = lambda t: f"{rec.topics[t].get('title', t)} L{tw.level(t)}"  # noqa: E731
    held, of = tw.footing()
    print(f"{course}: {held} of {of} foundations hold L{B.READY_LEVEL} or more.")
    print("  see to these first: " + ("; ".join(f"{name(t)}, {len(tw.leads[t])} build on it" for t in tw.first()) or "nothing, they all hold"))
    if tw.ground:
        print("  taken for granted: " + ", ".join(map(name, tw.ground)))
    for n, row in enumerate(tw.rows(), 1):
        print(f"  {n:>2}  " + ", ".join(map(name, row)))


def cmd_topic(args):
    rec = L.Record(args.dir, args.today)
    got = page(rec, args.topic, args.course)
    print(f"{got['title']}, L{got['level']}" + (f" of L{got['target']} in {got['course']}" if got["inside"] else f", outside {got['course']}" if got["course"] else ", in none of your courses"))
    for head, rows in ((f"builds on {len(got['builds'])} directly, {got['below']} in all", got["builds"]), ("easier to picture with", got["helped"]),
                       (f"leads to {len(got['leads'])} directly, {got['carries']} in all", got["leads"])):
        if rows:
            print(f"  {head}")
        for x in rows:
            print(f"    L{x['level']}  {x['title']}: {x['why']}")


def cmd_selftest(args):
    # a - b - d - e, with c beside b, and g from outside. c and d are the ones that count.
    concepts = [("a", 3, 1, 0), ("b", 4, 2, 0), ("c", 4, 4, 0), ("d", 4, 4, 0), ("e", 3, 1, 0), ("alone", 3, 9, 0)]
    links = [("a", "b"), ("a", "c"), ("b", "d"), ("g", "d"), ("d", "e"), ("a", "e"), ("far", "g"), ("e", "beyond"), ("a", "b")]

    def at(**levels):
        return Tower(concepts, links, lambda t: levels.get(t, 0))
    new, some = at(), at(a=2, b=1, g=2)
    cases = [
        ("a topic stands one row above the highest thing it builds on", new.rows(), [["a", "alone"], ["b", "c"], ["d"], ["e"]]),
        ("the ground is what the course builds on directly and does not teach", new.ground, ["g"]),
        ("what lies below the ground is left out", "far" in new.leads, False),
        ("so is what comes after the course", new.leads.get("e"), None),
        ("a link that is there twice counts once", (new.builds["b"], new.leads["a"]), (["a"], ["b", "c", "e"])),
        ("everything above a topic", sorted(new.carries("a")), ["b", "c", "d", "e"]),
        ("nothing above the last one", new.carries("e"), set()),
        ("a foundation holds from L2 on", (some.held("a"), some.held("b"), some.weak("d")), (True, False, ["b"])),
        ("the need is the weight times the levels that are missing", (new.need("c"), some.need("b"), at(c=4).need("c"), at(c=5).need("c")), (16, 6, 0, 0)),
        ("what waits on a topic is shared among all that it waits for", (new.waits("g"), new.waits("b"), some.waits("b")), (8, 8, 16)),
        ("nothing waits on a foundation that holds", some.waits("a"), 0),
        ("a topic two units further on counts a quarter", Tower([("a", 3, 1, 0), ("b", 4, 2, 2)], links, lambda t: 0).waits("a"), 2.0),
        ("half of what waits counts toward the next step", new.pull("a"), 3 + 0.5 * (8 + 16 + 1.5)),
        ("first come foundations that can be started, the most needed first", new.first(), ["a", "g"]),
        ("one that builds on a weak topic of the course waits its turn", "b" in new.first(), False),
        ("and comes when that holds", some.first(), ["b"]),
        ("a topic that nothing builds on is no foundation", "alone" in new.first(9), False),
        ("nothing is named when everything holds", at(a=2, b=2, d=2, g=2).first(), []),
        ("how many hold", (new.footing(), some.footing()), ((0, 4), (2, 4))),
        ("a course with no topics has no rows", (Tower([], links, lambda t: 0).rows(), Tower([], links, lambda t: 0).footing()), ([], (0, 0))),
    ]
    # the real map, with an empty record: every course can be drawn, and no topic stands below something it builds on
    with_map = L.Record("/nowhere", "2026-01-05")
    for course in sorted(with_map.curricula):
        tw = tower(with_map, course)
        cases.append((f"{course} can be put in rows", (sum(map(len, tw.rows())) == len(tw.target), all(tw.row[a] < tw.row[t] for t in tw.target for a in tw.builds[t])), (True, True)))
    cases.append(("every link says what carries over", [k for k, v in whys(with_map).items() if not v.strip()], []))
    failed = [f"{name}: got {got!r}, expected {want!r}" for name, got, want in cases if got != want]
    for text in failed:
        print("  FAIL  " + text)
    print(f"{len(cases) - len(failed)} of {len(cases)} foundation scenarios pass.")
    return 1 if failed else 0


def main():
    p = argparse.ArgumentParser(description="What a course builds on. See game/features/foundations.md.")
    p.add_argument("--dir", default=str(m.ROOT / "learner"), help="the learner's folder")
    p.add_argument("--today", default=date.today().isoformat(), help=argparse.SUPPRESS)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("show", help="the rows of a course").add_argument("--course")
    one = sub.add_parser("topic", help="what a topic builds on, and what it leads to")
    one.add_argument("topic")
    one.add_argument("--course")
    sub.add_parser("selftest")
    args = p.parse_args()
    try:
        return {"show": cmd_show, "topic": cmd_topic, "selftest": cmd_selftest}[args.command](args) or 0
    except B.GameError as err:
        print(err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

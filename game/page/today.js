// Today: the Play button, the range, the check-in, the day's challenges, the week, the badges that are close.
(function () {
  "use strict";
  const { h, s, icon, button, cap, count, clock, day, ring, rich, say, act, store } = Game;
  let minutes = +store.get("minutes") || 30, result = null, draft = { id: null, text: "", sure: null };

  // ---- the Play button: one press, and a question is on the desk with its clock running. With a sheet open, the press goes to that one
  const LENGTHS = [15, 25, 50], FEW = 3;                        // with fewer than this many questions ready, the page says how to get more
  const want = Object.assign({ minutes: 25, ranked: false }, store.get("play"));
  const keep = (k, v) => { want[k] = v; store.set("play", want); Game.draw(); };
  const open = (state) => (state.sheet && state.sheet.status === "open" ? state.sheet : null);
  const ranks = (state) => !!state.ranked && state.ranked.status === "open";
  let pressed = false, beat = null;
  async function press() {
    if (pressed) return;                                        // one press, one sheet
    pressed = true;
    let now = Game.state;
    try {
      if (!open(now)) {
        Object.assign(want, { ranked: want.ranked && ranks(now) });
        store.set("play", want);
        now = await act("/api/play", { minutes: want.minutes, mode: want.ranked ? "ranked" : "practice", course: now.course });
      }
      if (now && open(now)) await Game.goOn(open(now));
    } finally { pressed = false; }
  }
  function going(s) {
    const { next, used } = Game.underway(s);
    return next ? "question " + next.n + " of " + s.questions.length + (used ? ", " + clock(used) + " used" : "") : "every answer is locked: hand it in";
  }
  function play(state) {
    if (!state.stock.shelf) return h("p", { class: "small" }, "The program in the terminal is older than this page, so the Play button is not here yet. Stop it there with Ctrl-C and start it again.");
    const s = open(state), none = !s && !state.stock.sorts.length, ranked = want.ranked && ranks(state), ready = state.stock.shelf.questions;
    clearInterval(beat);
    if (s && Game.underway(s).runs) beat = setInterval(() => { const el = Game.$("play-under"); if (!el || !el.offsetParent) return clearInterval(beat); el.textContent = going(s); }, 1000);
    const big = h("button", { type: "button", class: "go", id: "play", onclick: press, disabled: none, title: "key P", "aria-keyshortcuts": "P" }, h("b", {}, s ? "Go on" : "Play"), " ",
      h("span", { class: "num", id: "play-under" }, s ? going(s) : none ? "nothing to deal yet" : want.minutes + " minutes of " + state.course), !none && h("kbd", { "aria-hidden": "true" }, "P"));
    const pick = (label, spot, rows) => h("div", { class: "pick " + spot, role: "group", "aria-label": label }, rows.map(([id, text, on, click, off]) => button(text, click, { "aria-pressed": String(on), disabled: !!off, id: "play-" + spot + "-" + id })));
    const shelf = [(ready ? count(ready, "question") : "No question") + (ready > 1 ? " are" : " is") + " ready" + (s ? " for the next sheet." : ready ? "." : " yet."), ready < FEW && say("fill the shelf for " + state.course)];
    const offer = !s && ranked && Game.ranked.offer(state, want.minutes);
    return h("section", { class: "panel play", "aria-label": "Play" }, big,
      s && h("p", { class: "beside" }, Game.sheetTitle(s), h("span", { class: "small" }, s.course + " · " + count(s.questions.length, "question") + " · " + s.minutes + " min")),
      !s && !none && [pick("How long", "long", LENGTHS.map((n) => [n, n + " min", n === want.minutes, () => keep("minutes", n)])),
        state.ranked && pick("Kind of sheet", "kind", [["normal", "Normal", !ranked, () => keep("ranked", false)], ["ranked", "Ranked", ranked, () => keep("ranked", true), !ranks(state)]]),
        state.ranked && !ranks(state) && h("div", { class: "why" }, Game.ranked.why(state))],
      h("div", { class: "row under small" }, none ? ["No past questions for " + state.course + " yet.", say("load the questions of " + state.course)] : offer ? [offer.size + ". " + offer.next, offer.ask] : shelf));
  }

  addEventListener("keydown", (e) => {
    const el = Game.$("play");
    if (!/^p$/i.test(e.key) || e.repeat || e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
    if (el && el.offsetParent) el.click();                      // only while Today is in front
  });

  // ---- the range: one peak for each unit, as high as its mean target, filled as high as the mean level held
  const W = 1130, H = 212, BASE = 182, STEP = 38, LEFT = 46;
  const y = (level) => BASE - level * STEP;
  function noise(text) { let n = 7; for (const c of text) n = (n * 31 + c.charCodeAt(0)) % 9973; return () => { n = (n * 271 + 89) % 9973; return n / 9973; }; }
  function range(state) {
    const units = state.units.filter((u) => u.concepts.length), wide = (W - LEFT - 6) / units.length, beaten = new Set(state.bosses.filter((b) => b.beaten).map((b) => b.id.split("-").pop()));
    const mean = (u, f) => u.concepts.reduce((sum, c) => sum + f(c), 0) / u.concepts.length;
    const now = units.findIndex((u) => mean(u, (c) => (c.level >= c.target ? 1 : 0)) < 1);
    const peaks = units.map((u, n) => {
      const rnd = noise(u.id + u.title), target = mean(u, (c) => c.target), held = mean(u, (c) => Math.min(c.level, c.target));
      const x = LEFT + wide * (n + 0.5) + (rnd() - 0.5) * wide * 0.16, half = wide * (0.72 + 0.16 * rnd()), top = y(target), side = (way) => [0.16, 0.34, 0.52, 0.7, 0.86].map((t) => [x + way * half * (t + (rnd() - 0.5) * 0.05), top + (BASE - top) * (t * 0.94 + (rnd() - 0.5) * 0.1)]);
      const left = side(-1).reverse(), right = side(1), at = (p) => p.map((v) => v.toFixed(1)).join(" ");
      const ridge = "M" + [[x - half, BASE], ...left, [x, top], ...right, [x + half, BASE]].map(at).join("L");
      const face = "M" + [[x, top], ...right, [x + half, BASE], [x + half * 0.2, BASE], [x + half * 0.07, (top + BASE) / 2]].map(at).join("L") + "Z";
      const hatch = right.slice(0, 4).map((p, i) => "M" + at(p) + "l" + (-half * 0.09 * (i + 1)).toFixed(1) + " " + ((BASE - p[1]) * 0.42).toFixed(1)).join("");
      return { u, n, x, half, top, held, ridge, face, hatch, flag: beaten.has(u.id) };
    });
    const label = (p) => p.u.title + ": mean level " + p.held.toFixed(1) + ", " + p.u.concepts.filter((c) => c.level >= c.target).length + " of " + count(p.u.concepts.length, "topic") + " at target";
    const back = peaks.filter((p) => p.n % 2), front = peaks.filter((p) => !(p.n % 2));
    return s("svg", { class: "range", viewBox: "0 0 " + W + " " + H, role: "group", "aria-label": "The course as a mountain range, a peak for each unit" },
      s("defs", {}, peaks.map((p) => s("clipPath", { id: "held-" + p.n }, s("rect", { x: p.x - p.half, y: y(p.held), width: 2 * p.half, height: BASE - y(p.held) })))),
      [1, 2, 3, 4].map((l) => [s("line", { class: "rule", x1: LEFT - 6, x2: W, y1: y(l), y2: y(l) }), s("text", { x: 8, y: y(l) + 4 }, "L" + l)]),
      [...back, ...front].map((p) => s("a", { href: "#climb/" + p.u.id, "aria-label": label(p) }, s("title", {}, label(p)),
        s("g", { class: "peak" }, s("path", { class: "outline", d: p.ridge + "Z" }), s("path", { class: "face", d: p.face }), s("path", { class: "hatch", d: p.hatch }),
          p.held > 0 && s("path", { class: "climbed", d: p.ridge + "Z", "clip-path": "url(#held-" + p.n + ")" }),
          p.flag && [s("path", { class: "mast", d: "M" + p.x + " " + p.top + "v-17" }), s("path", { class: "pennant", d: "M" + p.x + " " + (p.top - 17) + "l13 4-13 4z" })]))),
      peaks.map((p) => s("text", { x: p.x, y: BASE + 19, "text-anchor": "middle", class: p.n === now ? "now" : null }, p.n + 1)));
  }

  // ---- the check-in
  function checkin(state) {
    const go = () => act("/api/checkin", { minutes, course: state.course });
    return h("section", { class: "panel", "aria-label": "Check in" }, h("div", { class: "ask-time" },
      h("div", {}, h("h3", {}, "How long do you have today?"),
        h("div", { class: "pick", role: "group", "aria-label": "Minutes for today" }, [15, 30, 45, 60, 90, 120].map((n) => button(n + " min", () => { minutes = n; store.set("minutes", n); Game.draw(); }, { "aria-pressed": String(n === minutes), id: "min-" + n }))),
        h("p", {}, "You get a mix that fits the time: plain questions, a twist, a side quest. The new ones come from " + state.course + ", and reviews from any course.")),
      button("Deal today’s challenges", go, { class: "go", id: "checkin" })));
  }

  // ---- one challenge
  const GROUP = { core: "question", twist: "twist", side: "side quest" };
  function how(c) {
    const where = c.where === "paper" ? "on paper" : c.where === "page" ? "on this page" : c.where === "any" ? "along the way" : c.aim >= 3 ? "on paper, for Claude" : "typed, for Claude";
    return [c.minutes + " min", c.kind && c.kind + " at L" + c.aim, c.drill ? "here or with Claude" : where].filter(Boolean).join(" · ");
  }
  function action(c, state) {
    if (c.done) return h("span", { class: "small num" }, "+" + state.day.xp + " XP");
    if (c.drill) return button("Drill it", () => startDrill(c.topic), { disabled: !!state.drill });
    if (c.where === "paper") return button("Get a sheet", () => Game.go("practice"));
    if (c.where === "page") return button("Pick a drill", () => Game.go("climb"));
    return null;
  }
  const card = (c, state) => h("article", { class: "card " + c.group + (c.done ? " done" : "") },
    h("header", {}, h("div", { class: "seal" }, icon(c.done ? "tick" : c.icon, 21)), h("div", {}, h("p", { class: "small" }, GROUP[c.group] + (c.done ? ", done" : "")), h("h3", {}, c.name))),
    h("p", { class: "do" }, cap(c.line)), c.picture && !c.done && h("p", { class: "picture" }, c.picture),
    c.recall.length > 0 && !c.done && h("p", { class: "small" }, "builds on ", c.recall.map((x, n) => [n ? ", " : "", h("a", { class: "topic", href: "#foundations/" + x.id }, x.title), x.asked ? " L" + x.level : ""])),
    c.tools && c.tools.length > 0 && !c.done && h("p", { class: "small" }, "tool: ", c.tools.map((t, i) => [i > 0 && ", ", h("a", { class: "topic", href: t.path || t.href || t }, t.title || "open it")])),
    h("p", { class: "small" }, how(c)),
    h("footer", {}, h("span", {}, c.goal > 1 && h("span", { class: "pips", role: "img", "aria-label": c.have + " of " + c.goal }, Array.from({ length: c.goal }, (_, i) => h("i", { class: i < c.have ? "on" : "" })))), action(c, state)));

  function challenges(state) {
    const rows = state.day.challenges, left = rows.filter((c) => !c.done), ask = left.some((c) => c.where === "ask" && !(c.drill && c.aim <= 2));
    return h("section", { "aria-label": "Today’s challenges" },
      h("div", { class: "head" }, h("h2", {}, "Today, " + state.day.minutes + " minutes"), h("p", { class: "small num" }, rows.length - left.length + " of " + rows.length + " done, " + (left.length ? "+" + state.day.all_xp + " XP for all of them" : "+" + state.day.all_xp + " XP for the set"))),
      ask && h("div", { class: "row", style: "margin:0 0 14px" }, say("play my challenges"), h("span", { class: "small" }, "Claude asks them one at a time and grades your answers.")),
      h("div", { class: "cards" }, rows.map((c) => card(c, state))));
  }

  // ---- a drill: a number question that the program writes and marks
  function startDrill(id) { result = null; act("/api/drill", { topic: id }).then((ok) => { if (ok) { if (location.hash && location.hash !== "#today") Game.go("today"); const box = Game.$("drill-text"); if (box) box.focus(); } }); }
  Game.drill = startDrill;
  function drill(state) {
    if (result) return h("section", { class: "panel drill", "aria-label": "The drill, marked" }, h("h2", {}, "Drill: " + result.title),
      h("p", { class: "verdict" }, result.right ? "Right." : result.unsure ? "Now you have seen it." : "Not right."), result.misstep && h("p", { class: "wrong" }, result.misstep),
      h("p", {}, h("b", {}, "Answer: "), result.answer, ". ", rich(result.steps)), h("p", { class: "small" }, result.level > result.was ? "L" + result.was + " to L" + result.level + "." : "Holding L" + result.level + "."),
      button("Carry on", () => { result = null; Game.draw(); }, { class: "go", id: "drill-on" }));
    const d = state.drill;
    if (!d) return null;
    if (draft.id !== d.id) draft = { id: d.id, text: "", sure: null };
    const send = (text) => act("/api/answer", { text, confidence: text == null ? null : draft.sure }).then((got) => { if (got && got.result) { result = got.result; Game.draw(); Game.$("drill-on").focus(); } });
    return h("form", { class: "panel drill", "aria-label": "Drill", onsubmit: (e) => { e.preventDefault(); if (draft.text.trim()) send(draft.text); } },
      h("h2", {}, "Drill: " + d.title), h("p", { class: "ask" }, rich(d.ask)),
      h("div", { class: "row" }, h("input", { id: "drill-text", autocomplete: "off", "aria-label": "Your answer" + (d.unit ? ", in " + d.unit : ""), value: draft.text, placeholder: "3/4, 2pi, sqrt(2)", oninput: (e) => { draft.text = e.target.value; } }), d.unit && h("span", { class: "small" }, d.unit),
        h("span", { class: "sure", role: "group", "aria-label": "How sure are you" }, h("span", { class: "small" }, "sure?"), [20, 40, 60, 80, 95].map((n) => button(n + "%", () => { draft.sure = draft.sure === n ? null : n; Game.draw(); }, { "aria-pressed": String(draft.sure === n), id: "sure-" + n }))),
        h("button", { type: "submit", class: "go" }, "Answer"), button("I do not know", () => send(null), { class: "quiet" })));
  }

  function fight(state) {
    const f = state.fight;
    if (!f) return null;
    const open = f.status === "open";
    return h("section", { class: "panel drill", "aria-label": "Boss fight" }, h("h2", {}, "Boss fight"), h("p", { class: "verdict" }, f.title + (open ? "" : f.status === "won" ? ": beaten" : ": it stands")),
      h("p", { class: "num" }, f.points + " of " + f.total + " points. " + f.need + " wins it." + (open ? " " + f.minutes + " minutes, no help." : "")),
      h("p", { class: "small" }, f.questions.map((q) => q.title + (q.points == null ? "" : " " + q.points + "/4")).join(" · ")), open && say("start my boss fight"));
  }

  // ---- the side column
  const week = (state) => h("section", { "aria-label": "This week" }, h("div", { class: "head" }, h("h2", {}, "This week"), h("p", { class: "small" }, count(state.week.days_left, "day") + " left")),
    state.week.challenges.length ? h("ul", { class: "weekly" }, state.week.challenges.map((w) => h("li", {}, ring(w.have / w.goal, 54, icon(w.done ? "tick" : w.icon, 21), w.have + " of " + w.goal), h("div", {}, h("h3", {}, w.name), h("p", {}, w.text + "."), h("p", { class: "small num" }, w.done ? "done " + day(w.done_on) + ", +" + state.week.xp + " XP" : w.have + " of " + w.goal)))))
      : h("p", {}, "Three challenges are dealt with your first check-in of the week."),
    state.week.challenges.length > 2 && h("p", { class: "small" }, "+" + state.week.all_xp + " XP more for all three."));

  function near(state) {
    const share = (b) => { const last = b.tiers.filter((t) => t.on).length, from = last ? b.tiers[last - 1].need : 0; return (b.have - from) / (b.next - from); };
    const rows = state.badges.filter((b) => b.next && b.have > 0).sort((a, b) => share(b) - share(a) || (a.next - a.have) - (b.next - b.have)).slice(0, 3);
    return rows.length > 0 && h("section", { "aria-label": "Badges that are close" }, h("div", { class: "head" }, h("h2", {}, "Close to a badge"), h("a", { class: "small topic", href: "#badges" }, "all badges")),
      h("ul", { class: "near" }, rows.map((b) => h("li", {}, Game.disk(b, true), h("div", {}, h("h3", {}, b.name), h("p", {}, b.have + " of " + b.next + ". " + b.line + "."))))));
  }
  const recent = (state) => state.recent.length > 0 && h("section", { "aria-label": "What paid lately" }, h("h2", {}, "What paid lately"),
    h("ul", { class: "log" }, state.recent.slice(0, 6).map((p) => h("li", {}, h("b", { class: "num" }, "+" + p.xp), h("span", {}, p.title || p.what[0].toUpperCase() + p.what.slice(1), h("span", { class: "small" }, day(p.date) + (p.title ? ": " + p.what : "")))))));

  Game.view("today", "Today", "calendar", (box, state) => {
    const units = state.units.filter((u) => u.concepts.length), at = units.flatMap((u) => u.concepts).filter((c) => c.level >= c.target).length, all = units.flatMap((u) => u.concepts).length;
    Game.put(box, play(state), h("div", { class: "head" }, h("h2", {}, state.course + ": the range"), h("p", { class: "small num" }, at + " of " + all + " topics at target. A peak is a unit, and its green is the mean level you hold.")), range(state),
      h("div", { class: "columns" }, h("div", {}, fight(state), drill(state), state.day.checked_in ? challenges(state) : checkin(state)), h("aside", {}, Game.ranked.small(state), week(state), near(state), recent(state))));
  });
})();

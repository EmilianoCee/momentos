// The foundations: the topics of the course in rows, each one below what it builds on. Choose one to see what it stands on and what it carries.
(function () {
  "use strict";
  const { h, s, button, count, bar, say } = Game;
  let told = null, met = null;                                      // told: the topic last asked for, with its key. met: the last one that was looked up

  const turn = (id) => { history.pushState(null, "", "#foundations" + (id ? "/" + id : "")); Game.draw(); const at = id && document.getElementById("f-" + id); if (at) at.scrollIntoView({ block: "nearest" }); };
  const link = (x) => h("a", { class: "topic", href: "#foundations/" + x.id, onclick: (e) => { e.preventDefault(); turn(x.id); } }, x.title);
  const steps = (level) => h("span", { class: "steps", role: "img", "aria-label": "level " + level }, [1, 2, 3, 4].map((l) => h("i", { class: level >= l ? "on" : "" })));
  const stands = (x) => (x.asked ? "L" + x.level : "no answer yet");
  const work = (x, state) => (x.drill ? button("drill", () => Game.drill(x.id), { disabled: !!state.drill, "aria-label": "drill " + x.title }) : say((x.level ? "quiz me " : "teach me ") + x.title, x.level ? "quiz me" : "teach me"));

  // ---- the rows
  function chip(t, f, chosen, first) {
    const kind = (t.level >= f.holds_at ? " holds" : "") + (t.keystone ? " key" : "") + (chosen && chosen.under.has(t.id) ? " near" : "") + (chosen && chosen.over.has(t.id) ? " near" : "");
    return button([t.title, h("span", { class: "segs", "aria-hidden": "true" }, [1, 2, 3, 4].map((l) => h("i", { class: t.level >= l ? "on" : "" })))], () => turn(chosen && chosen.id === t.id ? null : t.id),
      { id: "f-" + t.id, class: "chip" + kind, "aria-pressed": String(!!chosen && chosen.id === t.id), tabindex: first ? 0 : -1, "aria-label": t.title + ", L" + t.level + (t.keystone ? ", a keystone" : "") + (t.leads ? ", " + count(t.leads, "topic builds", "topics build") + " on it" : "") });
  }
  function wires(wall, chosen) {
    const box = wall.getBoundingClientRect(), at = (id) => { const el = document.getElementById("f-" + id); return el && el.getBoundingClientRect(); }, me = chosen && at(chosen.id);
    const curve = (from, to, kind) => {
      const x1 = from.left + from.width / 2 - box.left, y1 = from.bottom - box.top, x2 = to.left + to.width / 2 - box.left, y2 = to.top - box.top, bend = Math.max(16, (y2 - y1) / 2);
      return s("path", { class: kind, d: "M" + x1 + " " + y1 + "C" + x1 + " " + (y1 + bend) + " " + x2 + " " + (y2 - bend) + " " + x2 + " " + y2 });
    };
    const lines = me ? [...[...chosen.under].map((id) => [at(id), me, "under"]), ...[...chosen.over].map((id) => [me, at(id), "over"])] : [];
    Game.put(wall.querySelector(".wires"), lines.filter(([a, b]) => a && b).map((x) => curve(...x)));
  }
  // the arrow keys walk over the topics: along a line, and to the nearest one on the line above or below
  function walk(e) {
    if (e.key === "Escape") return turn(null);
    const all = [...e.currentTarget.querySelectorAll(".chip")], me = all.indexOf(document.activeElement), side = { ArrowLeft: -1, ArrowRight: 1 }[e.key], down = { ArrowUp: -1, ArrowDown: 1 }[e.key];
    if (me < 0 || !(side || down)) return;
    e.preventDefault();
    let next = all[me + side];
    if (down) {
      const mid = (el) => { const r = el.getBoundingClientRect(); return r.left + r.width / 2; }, top = (el) => Math.round(el.getBoundingClientRect().top), here = top(all[me]);
      const line = all.map(top).filter((y) => (y - here) * down > 4).reduce((a, y) => (a === null || Math.abs(y - here) < Math.abs(a - here) ? y : a), null);
      next = all.filter((el) => Math.abs(top(el) - line) <= 4 && line !== null).reduce((a, el) => (!a || Math.abs(mid(el) - mid(all[me])) < Math.abs(mid(a) - mid(all[me])) ? el : a), null);
    }
    if (next) { all.forEach((el) => { el.tabIndex = -1; }); next.tabIndex = 0; next.focus(); }
  }

  // ---- the panel beside them
  function rest(f, state) {
    return [h("section", {}, h("h2", {}, "See to these first"), f.first.length ? h("ul", { class: "lifts" }, f.first.map((x) => h("li", {}, h("span", {}, link(x), h("span", { class: "small" }, stands(x) + " · " + count(x.leads.length, "topic builds", "topics build") + " on it" + (x.outside ? " · from another course" : ""))), work(x, state))))
      : h("p", {}, "Every foundation of this course holds.")),
    h("section", {}, h("h2", {}, "The base of " + state.course), bar(f.held / (f.of || 1), "level", "foundations that hold"), h("p", { class: "small", style: "margin-top:7px" }, f.held + " of " + f.of + " foundations hold L" + f.holds_at + ", the level at which you can compute with them.")),
    h("section", { class: "plain" }, h("h2", {}, "How much do the basics matter?"),
      h("p", {}, "What a topic uses ", h("b", {}, "directly"), " matters a lot. If that takes effort, little attention is left for the new idea."),
      h("p", {}, "What lies deeper matters when it gets in your way. Waiting until all of it is mastered costs more time than it saves, so nothing here is locked."),
      h("p", {}, "Harder topics use the base every day, and that is what makes it last."))];
  }
  function list(title, rows, needed, note) {
    return rows.length ? h("section", {}, h("h2", {}, title), note && h("p", { class: "small" }, note), h("ul", { class: "stands" }, rows.map((x) => h("li", {}, steps(x.level), h("div", {}, link(x), " ", needed > x.level && h("em", {}, stands(x)), h("p", {}, Game.rich(x.why))))))) : null;
  }
  function about(t, f, state) {
    const where = [t.inside ? "row " + t.row + " of " + t.course : t.course ? "from another course" : "in none of your courses", t.keystone && "keystone", t.due && "review due"].filter(Boolean).join(" · ");
    const weak = t.builds.filter((x) => x.level < f.holds_at).length;
    return [h("section", {}, h("div", { class: "head" }, h("p", { class: "small" }, where), button("close", () => turn(null), { class: "quiet" })), h("h3", {}, t.title),
      h("p", { class: "row small" }, steps(t.level), stands(t) + (t.inside ? ", aim L" + t.target : "")), h("p", { class: "essence" }, Game.rich(t.essence)),
      h("div", { class: "row" }, work(t, state), t.inside && button("past questions", () => Game.deal({ topic: t.id, minutes: 25 })), h("a", { class: "small topic", href: "index.html#" + t.id }, "on the map"), t.tools.map((p) => h("a", { class: "small topic", href: p }, "open the tool")))),
    list("Builds on", t.builds, f.holds_at, weak ? count(weak, "of them does", "of them do") + " not hold L" + f.holds_at + " yet." : t.builds.length ? "They all hold L" + f.holds_at + "." : null)
      || h("section", {}, h("h2", {}, "Builds on"), h("p", {}, "Nothing else on the map. You can start here.")),
    list("Easier to picture with", t.helped, 0), list("Leads to", t.leads, 0),
    h("p", { class: "small" }, count(t.below, "topic lies", "topics lie") + " below it on the whole map. " + (t.course ? count(t.carries, "topic", "topics") + " of " + t.course + " " + (t.carries === 1 ? "lies" : "lie") + " above it." : ""))];
  }

  Game.view("foundations", "Foundations", "bricks", (box, state, id) => {
    const f = state.foundations, keys = new Set(f.keystones), topics = {}, leads = {};
    for (const c of state.units.flatMap((u) => u.concepts)) { topics[c.id] = c; for (const a of c.builds) (leads[a] = leads[a] || []).push(c.id); }
    for (const g of f.ground) topics[g.id] = g;
    const show = (t) => ({ id: t.id, title: t.title, level: t.level, keystone: keys.has(t.id), leads: (leads[t.id] || []).length });
    const chosen = id ? { id, under: new Set((topics[id] && topics[id].builds) || []), over: new Set(leads[id] || []) } : null;
    const first = topics[id] ? id : (f.ground[0] || { id: f.rows[0] && f.rows[0][0] }).id, row = (name, title, ids) => h("div", { class: "layer", role: "group", "aria-label": title }, h("p", { class: "small" }, name), h("div", { class: "chips" }, ids.map((x) => chip(show(topics[x]), f, chosen, x === first))));
    const wall = h("div", { class: "layers" + (chosen && topics[id] ? " focused" : ""), onkeydown: walk }, s("svg", { class: "wires", "aria-hidden": "true" }),
      f.ground.length ? row("taken for granted", "Topics of other courses that this course takes for granted", f.ground.map((g) => g.id)) : null, f.rows.map((ids, n) => row(n ? "row " + (n + 1) : "start here", "Row " + (n + 1), ids)));
    const side = h("aside", { "aria-live": "polite" }, id ? h("p", { class: "small" }, "…") : rest(f, state));
    Game.put(box, h("div", { class: "base" }, h("section", { "aria-label": "The topics of " + state.course + " in rows" },
      h("p", { class: "small" }, "Each topic stands below what it builds on. The four bars are its level. A tinted one holds L" + f.holds_at + ". Bold: a keystone, which " + f.keystone_at + " or more topics on the map build on."), wall), side));
    wires(wall, chosen);
    if (box.watch) box.watch.disconnect();
    box.watch = new ResizeObserver(() => wires(wall, chosen));
    box.watch.observe(wall);
    if (!id) { met = null; return; }
    const key = [id, state.course, state.stamp].join(" "), paint = () => Game.put(side, about(told.topic, f, state));
    if (told && told.key === key) return paint();
    Game.call("/api/topic?id=" + encodeURIComponent(id) + "&course=" + encodeURIComponent(state.course)).then((topic) => {
      const new_ = met !== id;
      met = id;
      if (new_ && topic.course && topic.course !== state.course) return Game.turnTo(topic.course);      // it was asked for by its address, and another course has it
      told = { key, topic };
      if (side.isConnected) paint();
    }, (err) => { if (side.isConnected) Game.put(side, h("p", {}, err.told ? err.message : "The program in the terminal did not answer."), rest(f, state)); });
  });
})();

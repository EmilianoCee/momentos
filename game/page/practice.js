// Practice: take a sheet of real past questions, sit a whole paper, and look back at old sheets. The sheet itself is in desk.js.
(function () {
  "use strict";
  const { h, button, count, pct, num, clock, day, paperName, store, call } = Game;
  const want = Object.assign({ minutes: 50, sorts: [], unit: "", ranked: false }, store.get("sheet") || {});
  const keep = (k, v) => { want[k] = v; store.set("sheet", want); Game.draw(); };
  let old = null;                                              // a past sheet, once it has been asked for

  // two kinds of sheet: normal, with any help and nothing at stake, and ranked, which moves the number
  const kinds = (state) => state.ranked && h("div", { class: "row", style: "margin:0 0 16px" }, h("div", { class: "pick", role: "group", "aria-label": "Kind of sheet" }, [[false, "Normal"], [true, "Ranked"]].map(([on, text]) => button(text, () => keep("ranked", on), { "aria-pressed": String(on === want.ranked), id: "kind-" + text }))),
    h("span", { class: "small" }, want.ranked ? "past exam questions, no help before the lock, and your number moves" : "any past question, any help, and nothing at stake"));
  const choice = (label, options, on, click) => h("div", {}, h("h2", {}, label), h("div", { class: "pick", role: "group", "aria-label": label }, options.map(([value, text, off]) => button(text, () => click(value), { "aria-pressed": String(on(value)), disabled: !!off, id: "pick-" + label[0] + value }))));

  function deal(state) {
    const stock = state.stock, open = state.sheet && state.sheet.status === "open", has = new Set(stock.sorts.map((s) => s.sort)), sorts = want.sorts.filter((s) => has.has(s)), unit = state.units.some((u) => u.id === want.unit) ? want.unit : "";
    if (!stock.sorts.length) return h("section", { class: "panel" }, h("h3", {}, "No past questions for " + state.course + " yet"), h("p", { style: "margin:8px 0 12px" }, "Put its past exams, homework or discussion sheets in course-materials/, then ask Claude to index them."), Game.say("load the questions of " + state.course));
    const go = () => Game.deal({ minutes: want.minutes, sorts: sorts.length ? sorts : null, unit: unit || null });
    return h("section", { class: "panel", "aria-label": "Take a sheet" }, h("h3", { style: "font-size:27px;margin-bottom:4px" }, "Take a sheet"),
      h("p", { style: "color:var(--ink-2);max-width:64ch" }, "Real questions from " + state.course + ", weighted toward what you need next. Work them on paper or on a tablet, lock each answer, and hand in a scan."),
      h("div", { class: "deal" }, choice("How long", [25, 50, 80, 120].map((n) => [n, n + " min"]), (n) => n === want.minutes, (n) => keep("minutes", n)),
        choice("From where", [["", "a mix"], ...stock.sorts.map((s) => [s.sort, s.sort + " " + s.questions])], (s) => (s ? sorts.includes(s) : !sorts.length), (s) => keep("sorts", !s ? [] : sorts.includes(s) ? sorts.filter((x) => x !== s) : [...sorts, s])),
        h("div", { class: "wide" }, h("h2", {}, h("label", { for: "about" }, "About")), h("select", { id: "about", onchange: (e) => keep("unit", e.target.value) }, h("option", { value: "" }, "whatever I need most"), state.units.map((u, i) => h("option", { value: u.id, selected: u.id === unit }, i + 1 + ". " + u.title)))),
        h("div", { class: "wide row" }, button("Deal the sheet", go, { class: "go", id: "deal", disabled: !!open }), h("span", { class: "small" }, open ? "There is a sheet open already." : stock.rematches ? count(stock.rematches, "question") + " that beat you can come back." : stock.ready + " questions to draw from."))));
  }

  function exams(state) {
    const rows = state.stock.exams, open = state.sheet && state.sheet.status === "open", spare = rows.filter((e) => !e.reserved);
    if (!rows.length) return null;
    const row = (e) => { const name = paperName(e.exam, state.course), best = e.sat.reduce((x, y) => (x && x.share >= y.share ? x : y), null);
      return h("tr", {}, h("td", {}, name, e.reserved && h("span", { class: "small" }, "  kept unseen")), h("td", { class: "num" }, e.questions + " q, " + num(e.points) + " pt"), h("td", { class: "num" }, e.minutes + " min"), h("td", { class: "num" }, best ? pct(best.share) + ", " + day(best.date) : ""),
        h("td", {}, button("Sit it", () => { if (confirm(e.exam + "\n\n" + count(e.questions, "question") + ", " + e.minutes + " minutes. No notes, and the ladders stay closed until you hand it in. Start?")) Game.deal({ exam: e.exam }); }, { disabled: !!open || !e.shown, title: e.shown ? "" : "some of its questions have no picture yet", "aria-label": "Sit " + name }))); };
    return h("section", { style: "margin-top:36px" }, h("div", { class: "head" }, h("h2", {}, "Sit a whole paper"), h("p", { class: "small" }, "the newest midterm and final are never dealt in pieces")), h("table", { class: "list" }, h("tbody", {}, [...rows.filter((e) => e.reserved), ...spare.slice(0, 6)].map(row))),
      spare.length > 6 && h("details", {}, h("summary", { style: "margin-top:10px" }, spare.length - 6 + " older papers"), h("table", { class: "list" }, h("tbody", {}, spare.slice(6).map(row)))));
  }

  function past(state) {
    const rows = state.sheets.filter((s) => s.status !== "open");
    return rows.length > 0 && h("section", { style: "margin-top:36px" }, h("div", { class: "head" }, h("h2", {}, "Your sheets"), state.eye && h("p", { class: "small" }, "you marked " + state.eye.right + " of your last " + count(state.eye.of, "part") + " as the grade did")), h("table", { class: "list" }, h("thead", {}, h("tr", {}, ["when", "what", "time", "", ""].map((t) => h("th", {}, t)))), h("tbody", {}, rows.map((s) => h("tr", {}, h("td", { class: "num" }, day(s.date)), h("td", {}, s.course + ", " + (s.mode === "exam" ? "a whole paper" : (s.mode === "ranked" ? "ranked, " : "") + count(s.questions.length, "question")), h("span", { class: "small" }, "  " + s.questions.slice(0, 4).map((q) => paperName(q, s.course)).join(", ") + (s.questions.length > 4 ? " …" : ""))),
      h("td", { class: "num" }, s.seconds ? clock(s.seconds) : ""), h("td", { class: "num" }, s.status === "graded" ? pct(s.share) : s.status === "handed" ? "waits for a grade" : "put away"), h("td", {}, h("a", { class: "topic small", href: "#practice/" + s.id }, "look"))))))) ;
  }

  function inHand(state) {
    const s = state.sheet;
    if (!s || s.status === "open") return null;
    return h("section", { class: "panel", style: "margin-bottom:20px" }, h("div", { class: "sheet-top" }, h("div", {}, h("h3", {}, Game.sheetTitle(s)), h("p", { style: "margin:4px 0 0;color:var(--ink-2)" }, s.status === "handed" ? "Waiting for its grade." + (s.scans.length ? "" : " Your pages are not here yet.") : pct(s.share) + ", " + num(s.points) + " of " + count(s.of, "point") + ".")),
      h("div", { class: "row" }, s.status === "handed" && Game.say("grade my sheet"), button("Look at it", () => Game.go("practice", s.id), { class: "go" }))));
  }

  // a sheet that is not the one in hand was fetched once: after something was done on it, it is fetched again
  Game.again = (id) => call("/api/sheet?id=" + encodeURIComponent(id)).then((got) => { old = got; Game.draw(); });

  Game.view("practice", "Practice", "paper", (box, state, more) => {
    const s = state.sheet;
    if (more && more.startsWith("unit-")) { want.unit = more.slice(5); want.ranked = false; store.set("sheet", want); }
    if (more === "ranked" && !want.ranked) { want.ranked = true; store.set("sheet", want); }
    if (more && more.startsWith("sheet-") && !(s && s.id === more && s.status === "open")) {
      const show = s && s.id === more ? s : old && old.id === more ? old : null;
      if (!show) { Game.put(box, h("p", { class: "small" }, "Fetching the sheet.")); call("/api/sheet?id=" + encodeURIComponent(more)).then((got) => { old = got; Game.draw(); }, (err) => Game.put(box, h("p", {}, err.message))); return; }
      return Game.put(box, h("p", {}, h("a", { class: "topic small", href: "#practice" }, "← all sheets")), Game.desk(show));
    }
    if (s && s.status === "open" && more !== "all") return Game.put(box, Game.desk(s), h("p", { style: "margin-top:34px" }, h("a", { class: "topic small", href: "#practice/all" }, "past sheets and papers")));
    Game.put(box, s && s.status === "open" && h("p", {}, h("a", { class: "topic small", href: "#practice" }, "← the open sheet")), inHand(state), kinds(state), want.ranked && state.ranked ? Game.ranked.panel(state) : deal(state), exams(state), past(state));
  });
})();

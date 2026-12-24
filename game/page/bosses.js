// Bosses: one for each exam and each unit of the course. A boss is a wall with a brick for each topic it covers.
(function () {
  "use strict";
  const { h, s, button, count, pct, num, day, bar, act, icon } = Game;

  // the wall: a brick is solid while its topic is at L0, and hollow once the topic is at its target
  function wall(b, names) {
    const n = b.wall.length, W = 240, rows = Math.max(2, Math.min(6, Math.round(Math.sqrt(n / 2.6)))), across = Math.ceil(n / rows), high = 72 / rows, gap = 2.5;
    return s("svg", { class: "wall", viewBox: "0 0 " + W + " 76", role: "img", "aria-label": count(b.at_target, "brick") + " of " + n + " broken" }, b.wall.map(([id, left], i) => {
      const row = Math.floor(i / across), inRow = Math.min(across, n - row * across), wide = W / inRow, x = (i % across) * wide, y = 74 - (row + 1) * high;
      const box = { x: x + gap / 2, y: y + gap / 2, width: wide - gap, height: high - gap, rx: 1.5 }, fill = Object.assign({}, box, { y: box.y + box.height * (1 - left), height: box.height * left });
      return s("g", {}, s("title", {}, (names[id] || id) + (left === 0 ? ": at target" : left < 1 ? ": " + pct(1 - left) + " of the way" : "")), s("rect", Object.assign({ class: "brick" }, box)), left > 0 && s("rect", Object.assign({ class: "left" }, fill)));
    }));
  }
  function boss(b, state, names) {
    const foot = b.beaten ? "beaten " + day(b.beaten) : b.open ? "open to a fight" : "opens at 50% health";
    const fight = b.open && !b.beaten && button([icon("swords", 14), "Fight it"], () => { if (confirm(b.title + "\n\nUp to five unfamiliar problems, 10 minutes each, no help. One fight a day. Start?")) act("/api/fight", { boss: b.id }).then((ok) => ok && Game.go("today")); }, { disabled: !!state.fight, class: "go" });
    return h("article", { class: "boss" + (b.beaten ? " beaten" : "") }, h("h3", {}, b.title, b.beaten && icon("flag", 20)), wall(b, names), bar(b.health, "health", "health of " + b.title),
      h("p", { class: "small num", style: "margin:0" }, h("span", { class: "hp" }, pct(b.health)), " health, " + b.at_target + " of " + count(b.concepts, "topic") + " at target" + (b.date ? ", " + day(b.date) : "")),
      state.ranked && state.ranked.number != null && b.title === state.course + " FINAL" && h("p", { class: "small num", style: "margin:0" }, "Your ranked number: ", h("a", { class: "topic", href: "#practice/ranked" }, num(state.ranked.number) + " of 100")),
      h("div", { class: "foot" }, h("span", { class: "small" }, foot), fight || h("span", { class: "small num" }, "+" + b.xp + " XP")));
  }
  Game.view("bosses", "Bosses", "swords", (box, state) => {
    const names = Object.fromEntries(state.units.flatMap((u) => u.concepts).map((c) => [c.id, c.title])), of = (sort) => state.bosses.filter((b) => b.sort === sort);
    const set = (title, rows) => rows.length > 0 && [h("h2", { style: "margin-top:28px" }, title), h("div", { class: "bosses" }, rows.map((b) => boss(b, state, names)))];
    Game.put(box, h("p", { style: "max-width:66ch;color:var(--ink-2)" }, "Each boss is a wall, with a brick for every topic it covers. Raise a topic’s level and its brick wears down. Lose the level at a review and the brick grows back. When half the wall is gone, you can fight."),
      set("Exams", of("exam")), set("Units", of("unit")));
  });
})();

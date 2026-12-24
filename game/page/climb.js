// The climb: every unit and topic of the course with its level, and the calendar of the last half year.
(function () {
  "use strict";
  const { h, s, button, count, day, bar, topic, icon } = Game;
  const steps = (c) => h("span", { class: "steps", role: "img", "aria-label": "level " + c.level + ", target " + c.target }, [1, 2, 3, 4].map((l) => h("i", { class: c.level >= l ? "on" : c.earned >= l ? "was" : "" })));
  function row(c, state) {
    const note = c.mastered ? "mastered" : c.due ? "review due" : c.level >= c.target ? "at target" : c.needs.length ? "needs " + c.needs.join(", ") : "next: " + c.next;
    return h("li", { class: c.needs.length ? "shut" : "" }, steps(c), h("span", {}, topic(c.id, c.title), h("em", { class: c.due ? "due" : "", title: c.why }, note), c.misstep && h("em", { title: c.misstep, class: "due" }, "open misstep"),
      h("a", { class: "base-link", href: "#foundations/" + c.id, title: "what it builds on", "aria-label": "what " + c.title + " builds on" }, icon("bricks", 14)),
      c.drill && button("drill", () => Game.drill(c.id), { disabled: !!state.drill, "aria-label": "drill " + c.title })));
  }
  function calendar(state) {
    const xp = Object.fromEntries(state.calendar.map((d) => [d.date, d.xp])), end = new Date(state.today + "T12:00:00"), CELL = 13, out = [], months = [];
    const shift = (end.getDay() + 6) % 7, weeks = 26;
    for (let n = 0; n < weeks * 7; n++) {
      const back = (weeks - 1) * 7 + shift - n;
      if (back < 0) break;
      const d = new Date(end); d.setDate(d.getDate() - back);
      const iso = d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"), got = xp[iso] || 0, w = Math.floor(n / 7);
      if (d.getDate() === 1 || n === 0) months.push([w, d.toLocaleDateString("en-US", { month: "short" })]);
      out.push(s("rect", { class: got ? "x" : "", x: 26 + w * CELL, y: 14 + (n % 7) * CELL, width: CELL - 2.5, height: CELL - 2.5, rx: 2, opacity: got ? [0.3, 0.5, 0.75, 1][got < 30 ? 0 : got < 80 ? 1 : got < 160 ? 2 : 3] : null }, s("title", {}, day(iso) + ": " + got + " XP")));
    }
    return s("svg", { class: "calendar", viewBox: "0 0 " + (28 + weeks * CELL) + " " + (16 + 7 * CELL), role: "img", "aria-label": "XP on each day of the last 26 weeks: " + count(state.calendar.length, "day") + " with some" },
      months.filter((m, i) => i === 0 || m[0] - months[i - 1][0] > 1).map((m) => s("text", { x: 26 + m[0] * CELL, y: 9 }, m[1])), ["Mon", "Wed", "Fri"].map((t, i) => s("text", { x: 0, y: 23 + 2 * i * CELL }, t)), out);
  }
  Game.view("climb", "Climb", "peak", (box, state, unit) => {
    const all = state.units.flatMap((u) => u.concepts), held = [0, 1, 2, 3, 4].map((l) => all.filter((c) => Math.min(4, c.level) === l).length);
    Game.put(box, h("div", { class: "columns", style: "margin-top:4px" }, h("section", { "aria-label": "The last 26 weeks" }, h("h2", {}, "The last 26 weeks"), calendar(state)),
      h("section", { "aria-label": "Levels" }, h("h2", {}, state.course + ", " + all.length + " topics"), h("table", { class: "list" }, h("tbody", {}, held.map((n, l) => h("tr", {}, h("td", { class: "num" }, "L" + l), h("td", { style: "width:70%" }, bar(n / all.length, "level", n + " topics at L" + l)), h("td", { class: "num" }, n)))))),
    ), h("div", { class: "units" }, state.units.map((u, n) => {
      const sum = (f) => u.concepts.reduce((a, c) => a + f(c), 0), done = sum((c) => Math.min(c.level, c.target)) / (sum((c) => c.target) || 1);
      return h("section", { class: "unit", id: "unit-" + u.id }, h("h3", {}, n + 1 + ". " + u.title, " ", h("a", { class: "small topic", href: "#practice/unit-" + u.id }, "practice")), bar(done, "level", u.title + ", part of the way to its targets"), h("ul", { class: "topics" }, u.concepts.map((c) => row(c, state))));
    })));
    if (unit && box.dataset.at !== unit) { box.dataset.at = unit; const at = document.getElementById("unit-" + unit); if (at) setTimeout(() => at.scrollIntoView({ block: "start" }), 0); }
  });
})();

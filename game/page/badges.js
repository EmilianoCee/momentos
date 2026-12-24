// Badges: drawn like the metal disks that surveyors leave on a summit. A triangle for each tier.
(function () {
  "use strict";
  const { h, s, day, count } = Game;
  const FAMILY = { areas: ["Areas of the map", "Topics unlocked, by area. The first badge of an area counts L2, and its summits count L4."], exams: ["Exams and bosses", "Whole papers against the clock, real exams, bosses and units."],
    paper: ["Paper", "Past questions worked by hand."], craft: ["Craft", "Ways of knowing a thing, and fixing what went wrong."], habit: ["Habit", "Turning up, and coming back."] };
  let serial = 0;

  // one disk. small: without its words round the rim
  Game.disk = function (b, small) {
    const got = b.tiers.filter((t) => t.on).length, from = got ? b.tiers[got - 1].need : 0, share = b.next ? (b.have - from) / (b.next - from) : 1, id = "rim-" + ++serial, around = 2 * Math.PI * 58;
    const x = (i) => 62 + (i - (b.tiers.length - 1) / 2) * 13;
    return s("svg", { class: "disk" + (got ? (b.next ? " some" : " all") : ""), viewBox: "0 0 124 124", role: "img", "aria-label": b.name + ": " + (got ? b.tiers[got - 1].name : "not earned yet") },
      s("circle", { class: "plate", cx: 62, cy: 62, r: 54 }), s("circle", { class: "rim", cx: 62, cy: 62, r: 54 }), s("circle", { class: "inner", cx: 62, cy: 62, r: 37 }),
      share > 0 && b.next && s("circle", { class: "arc", cx: 62, cy: 62, r: 58, "stroke-dasharray": around * share + " " + around, transform: "rotate(-90 62 62)" }),
      !small && [s("defs", {}, s("path", { id, d: "M62 62m-42.5 0a42.5 42.5 0 1 1 85 0" })), s("text", {}, s("textPath", { href: "#" + id, startOffset: "50%", "text-anchor": "middle" }, b.name))],
      s("svg", { class: "icon", x: 45, y: small ? 45 : 43, width: 34, height: 34, viewBox: "0 0 24 24" }, s("path", { d: Icons[b.icon] || Icons.star })),
      b.tiers.map((t, i) => s("path", { class: "tier" + (t.on ? " on" : ""), d: "M" + x(i) + " 100l4.5 7.5h-9z" })));
  };
  function badge(b) {
    const got = b.tiers.filter((t) => t.on), last = got[got.length - 1];
    return h("article", { class: "badge" }, Game.disk(b), h("p", {}, b.line + "."), h("p", { class: "small num" }, last ? last.name + ", " + day(last.on, { year: "numeric" }) : "", last && b.next ? h("br") : null, b.next ? b.have + " of " + b.next : last ? " · complete" : ""));
  }
  Game.view("badges", "Badges", "laurel", (box, state) => {
    const tiers = state.badges.flatMap((b) => b.tiers), got = tiers.filter((t) => t.on).length;
    Game.put(box, h("p", { style: "max-width:66ch;color:var(--ink-2)" }, count(got, "tier") + " earned of " + tiers.length + ". A badge is worked out from your answers, so it is dated by the day you earned it and never taken back. It pays no XP."),
      Object.keys(FAMILY).map((f) => { const rows = state.badges.filter((b) => b.family === f); return rows.length > 0 && h("section", { class: "family" }, h("div", { class: "head" }, h("h2", {}, FAMILY[f][0]), h("p", { class: "small" }, FAMILY[f][1])), h("div", { class: "disks" }, rows.map(badge))); }));
  });
})();

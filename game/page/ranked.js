// Ranked: the number, the trail it has walked, what would raise it, and the way in. Practice shows all of it. Today, the desk
// and the bosses use its parts. The rules are in scripts/ranked.py: this file draws what it is sent.
(function () {
  "use strict";
  const { h, s, icon, button, count, pct, num, day, topic, paperName, bar, say, store } = Game;
  const words = (t) => (t.name + " " + t.division).trim();
  const moved = (x) => (Math.abs(x) < 0.05 ? "no change" : (x > 0 ? "up " : "down ") + num(Math.abs(x)));
  const pips = (have, of, label) => h("span", { class: "pips ink", role: "img", "aria-label": have + " of " + of + " " + label }, Array.from({ length: of }, (_, i) => h("i", { class: i < have ? "on" : "" })));
  let minutes = +store.get("ranked-minutes") || 25;

  // what one question did to the number, in a line
  function did(r) {
    const by = { count: ", by your count", away: ", put away", grade: "" }[r.by];
    if (r.after == null) return "It counts toward your placement" + by + ".";
    return r.change == null ? "Placed at " + num(r.after) + by + "." : num(r.after) + ", " + moved(r.change) + by + ".";
  }

  // ---- the trail: the number at the end of each day that moved it. The solid line is graded, the dashed end is the learner's own count
  const W = 560, H = 196, LEFT = 74, RIGHT = 50, TOP = 14, BASE = 180;
  function trail(r) {
    // it shows the tiers that the number has been in, and the next one up
    const seen = r.history.map((p) => ({ date: p.date, x: p.number, peak: p.peak })), values = [...seen.flatMap((p) => [p.x, p.peak]), r.number], band = (x) => r.bands.filter((b) => b.from <= x).length - 1, low = band(Math.min(...values)), high = Math.min(r.bands.length - 1, band(Math.max(...values)) + 1);
    const bands = r.bands.slice(low, high + 1), foot = bands[0].from, roof = r.bands[high + 1] ? r.bands[high + 1].from : 100, up = (x) => BASE - ((x - foot) / (roof - foot)) * (BASE - TOP);
    const own = r.counted > 0 || !seen.length || Math.abs(seen[seen.length - 1].x - r.number) >= 0.05;
    const all = own ? [...seen, { date: null, x: r.number }] : seen, wide = W - LEFT - RIGHT, at = (i) => LEFT + (all.length > 1 ? (wide * i) / (all.length - 1) : wide / 2);
    const path = (rows, from) => "M" + rows.map((p, i) => at(from + i).toFixed(1) + " " + up(p.x).toFixed(1)).join("L"), top = seen.reduce((b, p, i) => (b < 0 || p.peak > seen[b].peak ? i : b), -1), end = all.length - 1;
    return s("svg", { class: "trail", viewBox: "0 0 " + W + " " + H, role: "img", "aria-label": "Your number over the season, now " + num(r.number) + (own ? " by your own count" : "") + (top >= 0 ? ", highest graded " + num(seen[top].peak) + " on " + day(seen[top].date) : "") },
      bands.map((b, i) => [s("line", { class: "rule", x1: LEFT, x2: W - RIGHT, y1: up(b.from), y2: up(b.from) }), s("text", { x: LEFT - 6, y: up(b.from) + 4, "text-anchor": "end" }, b.from), s("text", { x: 0, y: up((b.from + (bands[i + 1] ? bands[i + 1].from : roof)) / 2) + 4 }, b.name.toLowerCase())]),
      seen.length > 1 && s("path", { class: "walked", d: path(seen, 0) }), own && seen.length > 0 && s("path", { class: "walked own", d: path(all.slice(-2), end - 1) }),
      top >= 0 && s("g", { class: "best" }, s("path", { d: "M" + at(top) + " " + (up(seen[top].x) - 2) + "V" + (up(seen[top].peak) - 15) + "l9 3.5-9 3.5" })),
      s("circle", { class: "now" + (own ? " own" : ""), cx: at(end), cy: up(r.number), r: 4.5 }), s("text", { class: "here", x: at(end) + 10, y: up(r.number) + 5 }, num(r.number)),
      all.map((p, i) => s("rect", { class: "hit", x: at(i) - wide / (2 * Math.max(1, end)), y: TOP, width: wide / Math.max(1, end), height: BASE - TOP }, s("title", {}, (p.date ? day(p.date) : "now, by your count") + ": " + num(p.x)))));
  }

  // ---- why there may be no new question now
  function shut(state) {
    const r = state.ranked;
    if (r.status === "over") return h("p", {}, "The season ended with the final on " + day(r.until) + "." + (r.score != null ? " You scored " + num(r.score) + "% on it." : ""));
    if (r.status === "wait") return h("div", { class: "row" }, h("span", {}, "Your last ranked sheet has a question with no result. " + (r.markable ? "Mark it, or ask Claude to grade the sheet." : "Its answer is not written, so ask Claude to grade the sheet.")), button("Go to it", () => Game.go("practice", r.waits), { class: "go" }));
    if (r.status === "rest") return h("p", {}, "You lost two of today’s ranked questions in a row. " + (r.back ? "Ranked opens again tomorrow, when you are fresh." : "The season ends today.") + " Normal sheets stay open.");
    if (r.status === "dry") return h("p", {}, "Every question on the topics you have met was asked in the last month. Meet another topic" + (r.back ? ", or come back on " + day(r.back) : "") + ".");
    return h("div", {}, h("p", {}, "Ranked opens with " + r.opens + " past exam questions whose topics you have all met. ", pips(Math.min(r.come, r.opens), r.opens, "questions"), h("span", { class: "small num" }, "  " + r.come + " of " + r.opens)));
  }
  // what a sheet of some length would be: its size, how many results can be seen at once, and the words for Claude when that is not all of them
  function offer(state, length) {
    const r = state.ranked, deal = r.deals.find((d) => d.minutes === length) || r.deals[1], one = deal.questions === 1, bare = deal.questions - deal.ready;
    const next = !bare ? "You see " + (one ? "the result" : "each result") + " at once: " + (one ? "its answer is" : "the answers are") + " written." : !deal.ready ? (one ? "Its answer is" : "The answers are") + " not written yet, so the " + (one ? "result waits" : "results wait") + " for the grade."
      : "You see " + count(deal.ready, "result") + " at once. The answers to the other " + (bare === 1 ? "one" : bare) + " are not written yet, so " + (bare === 1 ? "it waits" : "they wait") + " for the grade.";
    return { deal, size: count(deal.questions, "question") + ", " + deal.takes + " min", next, ask: bare > 0 && say("write the ladders for my next ranked questions, " + deal.minutes + " minutes") };
  }
  function way(state) {
    const r = state.ranked, open = state.sheet && state.sheet.status === "open";
    if (r.status !== "open") return shut(state);
    const { deal, size, next, ask } = offer(state, minutes);
    return h("div", {}, h("div", { class: "row" }, h("div", { class: "pick", role: "group", "aria-label": "Minutes" }, r.deals.map((d) => button(d.minutes + " min", () => { minutes = d.minutes; store.set("ranked-minutes", minutes); Game.draw(); }, { "aria-pressed": String(d === deal), id: "ranked-" + d.minutes }))),
      button("Play ranked", () => Game.deal({ mode: "ranked", minutes: deal.minutes }), { class: "go", id: "play-ranked", disabled: !!open }), h("span", { class: "small num" }, open ? "There is a sheet open already." : size)),
      h("p", { class: "small", style: "margin:12px 0 0" }, "Past exam questions, in the order they come. No cue, hint or solution before you lock. A question that you start and put away counts as 0 points."),
      h("div", { class: "row", style: "margin-top:10px" }, h("span", { class: "small" }, next), ask));
  }

  // ---- the parts of the panel
  function head(r) {
    if (r.number == null) return h("div", {}, h("p", { class: "placing" }, "No number yet"), r.status !== "shut" && h("p", {}, pips(r.placed, r.place, "placement questions"), "  " + r.placed + " of " + r.place + " placement questions"),
      h("p", { style: "color:var(--ink-2);margin:0" }, "The number is the points out of 100 that you would earn on a past final today." + (r.status === "shut" ? " The first " + r.place + " ranked questions place you." : "")));
    const t = r.tier;
    return h("div", { class: "standing-now" }, h("p", { class: "hero" }, h("b", { class: "num", id: "ranked-number" }, num(r.number)), h("span", {}, "of 100")),
      h("p", { class: "small num" }, "give or take " + r.give + (r.change != null ? " · last question: " + moved(r.change) : "") + (r.counted ? " · " + count(r.counted, "result") + " by your own count" : "")),
      h("p", { class: "tier" }, words(t)), bar((r.number - t.from) / (t.to - t.from), "", "the way through " + words(t)), h("p", { class: "small num", style: "margin:6px 0 0" }, t.above ? count(t.to - r.number, "point") + " to " + words(t.above) : "the highest tier"),
      h("p", { style: "margin:10px 0 0" }, icon("flag", 15), !r.best ? " No best tier yet: only grades set one." : " Best: " + words(r.best) + (r.best.from < t.from ? ". Your grades can raise it to " + words(t) + "." : ". It stays" + (r.until ? " until the final on " + day(r.until) : "") + ".")));
  }
  const made = (r) => h("dl", { class: "made" }, h("dt", {}, "met"), h("dd", {}, h("b", { class: "num" }, pct(r.met)), bar(r.met, "", "met"), h("span", { class: "small" }, "of what past exams ask is about topics you have met")),
    r.form != null && [h("dt", {}, "form"), h("dd", {}, h("b", { class: "num" }, pct(r.form)), bar(r.form, "", "form"), h("span", { class: "small" }, "of the points on your ranked questions, the newest counting most"))],
    r.pace != null && [h("dt", {}, "pace"), h("dd", {}, h("b", { class: "num" }, r.pace.toFixed(1) + "×"), h("span", { class: "small wide" }, "the printed time, over your last timed ones. It does not change the number"))]);
  const lifts = (r) => r.lifts.length > 0 && r.status !== "over" && h("section", { "aria-label": "What raises it" }, h("h2", {}, r.status === "shut" ? "What opens it" : "What raises it"),
    h("ul", { class: "lifts" }, r.lifts.map((t) => h("li", {}, h("span", {}, topic(t.id, t.title), h("span", { class: "small" }, [t.gain ? "worth about " + count(t.gain, "point") : "", t.lets_in ? "lets " + count(t.lets_in, "question") + " in" : ""].filter(Boolean).join(", ") || pct(t.weight) + " of what past exams ask")), t.drill && button("Drill it", () => Game.drill(t.id))))),
    h("p", { class: "small" }, r.status === "shut" ? "This is the shortest way in. Ranked also opens by itself as the course goes on. A topic is met once an answer on it shows L1 or more." : "A topic is met once an answer on it shows L1 or more." + (r.form == null ? "" : " Winning ranked questions raises your form.")));
  const last = (state) => { const r = state.ranked; return r.rows.length > 0 && h("section", { "aria-label": "Last ranked questions" }, h("h2", {}, "Last ranked questions"), h("table", { class: "list" }, h("tbody", {}, [...r.rows].reverse().map((x) => h("tr", {}, h("td", { class: "num" }, day(x.date)),
    h("td", {}, h("a", { class: "topic", href: "#practice/" + x.sheet }, paperName(x.question, state.course))), h("td", { class: "num" }, (x.won ? "won " : "lost ") + pct(x.share)), h("td", { class: "num" }, x.change == null ? (x.after == null ? "placement" : "placed at " + num(x.after)) : moved(x.change)), h("td", { class: "small" }, { count: "your count", away: "put away", grade: "graded" }[x.by])))))); };
  const papers = (state) => { const r = state.ranked; return r.papers.length > 0 && h("section", { style: "margin-top:30px" }, h("h2", {}, "Is the number true?"), h("p", {}, "Whole papers that you sat, next to your number the day before."),
    h("ul", { class: "lifts" }, r.papers.map((p) => h("li", {}, h("span", {}, paperName(p.exam, state.course), h("span", { class: "small" }, day(p.date))), h("span", { class: "num" }, pct(p.share) + (p.number == null ? ", no number yet" : ", your number was " + num(p.number))))))); };

  Game.ranked = {
    words, moved, did, offer, why: shut,
    panel: (state) => { const r = state.ranked; return [h("section", { class: "panel standing", "aria-label": "Ranked, " + state.course }, h("div", {}, head(r)), h("div", {}, r.number != null && trail(r), made(r)), h("div", { class: "wide" }, way(state))),
      h("div", { class: "columns even" }, [lifts(r), last(state)].filter(Boolean).map((x) => h("div", {}, x))), papers(state)]; },
    // for the side of Today
    small: (state) => { const r = state.ranked; return r && !(r.status === "over" && r.number == null) && h("section", { "aria-label": "Ranked" }, h("div", { class: "head" }, h("h2", {}, "Ranked"), h("a", { class: "small topic", href: "#practice/ranked" }, r.status === "open" ? "play" : "how it stands")),
      r.number != null ? h("p", { class: "mini" }, h("b", { class: "num" }, num(r.number)), h("span", {}, words(r.tier), h("span", { class: "small num" }, "of 100" + (r.change != null ? ", " + moved(r.change) : ""))))
        : r.status === "shut" ? h("p", {}, pips(Math.min(r.come, r.opens), r.opens, "questions"), "  opens with " + r.opens + " questions on topics you have met")
          : h("p", {}, pips(r.placed, r.place, "placement questions"), "  " + r.placed + " of " + r.place + " to your number")); },
  };
})();

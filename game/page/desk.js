// The desk: one sheet, while it is worked, while it waits for its grade, and after it.
(function () {
  "use strict";
  const { h, icon, button, count, pct, num, clock, day, topic, paperName, bar, ring, prose, say, act, store, toast } = Game;
  const SURE = [20, 40, 60, 80, 95], LONGEST = 4 * 3600;
  const KINDS = { pdf: "application/pdf", png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", heic: "image/heic", heif: "image/heif", webp: "image/webp" };
  let at = { sheet: null, n: 1 }, tick = null, waits = false;   // waits: the clock was stopped only to look back at a finished question
  const folded = new Set();                                   // rungs that the reader has folded away again

  // ---- the clock. It runs on the question in front, and lives in this browser until it stops; then it is one lap in the log
  const running = () => store.get("clock");
  const since = (c) => Math.max(0, Math.floor((Date.now() - c.from) / 1000));
  const spent = (s, q) => { const c = running(); return q.seconds + (c && c.sheet === s.id && c.question === q.question ? since(c) : 0); };
  async function stop() {
    const c = running();
    if (!c) return;
    store.set("clock", null);
    const seconds = since(c);
    if (seconds > LONGEST) return toast("The clock had run for more than four hours, so that lap is not counted.");
    if (seconds) await act("/api/lap", { sheet: c.sheet, question: c.question, seconds });
  }
  const start = (s, q) => store.set("clock", { sheet: s.id, question: q.question, from: Date.now() });
  function run(s, q) { start(s, q); Game.draw(); }
  async function turn(s, n) {
    const c = running(), q = s.questions[n - 1], inside = document.activeElement.closest("#desk");
    if (!q) return;
    at = { sheet: s.id, n };
    const on = c ? c.sheet === s.id && c.question !== q.question : waits;
    if (on) { await stop(); waits = finished(q); }                        // a finished question is not timed, and the next one goes on
    if (on && !waits) run(s, q); else Game.draw();
    if (inside) Game.land("tab-" + n);
  }
  function timer(s, q) {
    const on = running(), here = on && on.sheet === s.id && on.question === q.question, now = spent(s, q), over = now > 60 * q.minutes;
    return h("div", { class: "timer" + (over ? " over" : ""), id: "timer" }, h("span", { class: "big num", id: "clock-now" }, clock(now)), bar(now / (60 * q.minutes), "time", "time used of " + q.minutes + " minutes"),
      h("span", { class: "small num" }, "of " + q.minutes + ":00"), (here || !finished(q)) && button(here ? "Pause" : now ? "Go on" : "Start the clock", () => { waits = false; return here ? stop() : stop().then(() => run(s, q)); }, { class: here ? "" : "go", id: "clock-button", title: "key T" }));
  }
  const used = (s) => s.questions.reduce((sum, q) => sum + spent(s, q), 0);
  // the question to go on with: the one whose clock runs, or else the first with a printed part to lock, or else the first with a twist left.
  // A twist may be skipped, so it does not call the learner back. None when every answer is locked
  const goingOn = (s) => { const c = running(); return (c && c.sheet === s.id && s.questions.find((q) => q.question === c.question)) || s.questions.find((q) => !finished(q)) || s.questions.find((q) => q.parts.some((p) => !p.locked)); };
  Game.underway = (s) => { const c = running(); return { next: goingOn(s), used: used(s), runs: !!c && c.sheet === s.id }; };
  // sit down at an open sheet: at that question, with its clock running. With nothing left to lock: at the end, where the work is handed in
  Game.goOn = async function (s) {
    const c = running(), q = goingOn(s);
    if (c && c.sheet !== s.id) store.set("clock", null);                   // left over from a sheet that is closed: its time cannot be counted any more
    else if (c && since(c) > LONGEST) await stop();                        // left running since yesterday: stop() says that this lap is not counted
    at = { sheet: s.id, n: q ? q.n : s.questions.length };
    waits = false;
    if (q && !finished(q) && !running()) start(s, q);
    Game.arrive("tab-" + at.n, "practice");
  };
  function ticking(s, q) {
    clearInterval(tick);
    const c = running();
    if (!c || c.sheet !== s.id || s.status !== "open") return;
    tick = setInterval(() => {
      const el = Game.$("clock-now");
      if (!el || !running()) return clearInterval(tick);
      const now = spent(s, q);
      el.textContent = clock(now);
      el.parentNode.querySelector("i").style.width = Math.min(100, (100 * now) / (60 * q.minutes)) + "%";
      el.parentNode.classList.toggle("over", now > 60 * q.minutes);
    }, 1000);
  }

  // ---- the question, as printed
  const paper = (q, text) => q.paper && h("a", { class: "topic", href: q.paper, target: "_blank", rel: "noopener" }, text || "the whole paper");
  function printed(q) {
    if (q.pictures.length) return q.pictures.map((src, i) => h("img", { src, alt: q.question + ", as printed" + (q.pictures.length > 1 ? ", piece " + (i + 1) + " of " + q.pictures.length : "") }));
    if (q.text) return h("div", { class: "prose" }, prose(q.text), q.figure_missing && h("p", { class: "small" }, "A figure is missing here. Look at it in ", paper(q, "the paper") || "your copy of the paper", "."));
    return h("p", { style: "margin:0" }, "This question has not been cut out yet. Work from ", paper(q, "the paper") || "your copy of " + q.source, ".");
  }

  // ---- one part: lock it, mark it against its answer, climb its ladder, read its grade
  const HELP = { none: "no help", hint: "with a hint", worked: "after the solution", solution: "after the solution" };
  const MARKS = [["right", "right"], ["slip", "slip"], ["wrong", "wrong step"], ["blank", "nothing there"]];
  const THEN = { slip: "Find it before you go on.", wrong: "Find the line, and go on from there in a new colour.", blank: "Open the ladder, and write it out in a new colour." };
  const paperParts = (q) => q.parts.filter((p) => p.part !== "twist");       // the twist is ours: it is neither timed nor marked
  const finished = (q) => paperParts(q).every((p) => p.locked);
  const timed = (q) => { const c = running(); return c && c.question === q.question; };
  // post something about a sheet. One that is not the sheet in hand was fetched on its own, so it is fetched again
  async function post(s, path, body) {
    const got = await act(path, Object.assign({ sheet: s.id }, body));
    if (got && !(got.sheet && got.sheet.id === s.id)) await Game.again(s.id);
    return got;
  }
  // where the hand goes next: the marks of this part, then what is left of the question, then its result
  function onward(s, n) {
    const now = Game.state.sheet, q = now && now.id === s.id && now.questions[n - 1];
    if (!q) return;
    const mark = q.parts.find((p) => p.part !== "twist" && p.locked && p.answer && !p.mark && !p.result), open = q.parts.find((p) => !p.locked);
    const el = mark ? Game.$("mark-" + mark.label + "-right") : open ? Game.$("lock-" + open.label) : Game.$("next-question") || Game.$("tab-" + n);
    if (el) el.focus({ preventScroll: false });
  }
  async function lock(s, q, p, confidence) {
    const got = await post(s, "/api/lock", { question: q.question, part: p.part, confidence });
    if (!got) return;
    const now = got.sheet && got.sheet.questions[q.n - 1];
    if (now && timed(q) && finished(now)) await stop();          // the last lock ends the work: marking is not timed
    onward(s, q.n);
  }
  async function mark(s, q, p, what) { if (await post(s, "/api/mark", { question: q.question, part: p.part, mark: what })) onward(s, q.n); }
  function answer(s, q, p) {
    if (p.part === "twist" || !p.locked || (s.mode === "exam" && s.status === "open")) return null;
    if (!p.answer) return !p.result && !p.blank && h("p", { class: "small", style: "margin:10px 0 0" }, "No answer is written for this part yet, so its result comes with the grade.");
    const over = p.result || p.blank;
    return h("div", { class: "answer" }, h("p", {}, h("span", { class: "small" }, "The answer: "), prose(p.answer)),
      !over && h("div", { class: "marks-row", role: "group", "aria-label": "Mark " + p.label + " yourself" }, h("span", { class: "small" }, "yours is"), MARKS.map(([id, text]) => button(text, () => mark(s, q, p, id), { "aria-pressed": String(p.mark === id), id: "mark-" + p.label + "-" + id }))),
      !over && THEN[p.mark] && h("p", { class: "small", style: "margin:8px 0 0" }, THEN[p.mark]), over && p.mark && h("p", { class: "small", style: "margin:0" }, "you called it " + MARKS.find(([id]) => id === p.mark)[1]));
  }
  const sure = (s, q, p) => h("div", { class: "sure", role: "group", "aria-label": "Lock " + p.label + ". How sure are you?" }, h("span", { class: "small" }, "lock my answer, sure:"),
    SURE.map((n) => button(n + "%", () => lock(s, q, p, n), { id: "lock-" + p.label + "-" + n })),
    button([icon("lock", 13), "just lock"], () => lock(s, q, p), { class: "quiet", id: "lock-" + p.label }));
  function rungs(s, q, p) {
    if (s.mode === "exam" && s.status === "open") return null;
    if (!p.steps.length) return null;
    return h("div", { class: "rungs", role: "group", "aria-label": "The ladder of " + p.label }, p.steps.map((r) => {
      const open = r in p.opened, id = q.question + p.part + r;
      return button(r, () => { if (open) { folded.has(id) ? folded.delete(id) : folded.add(id); Game.draw(); } else post(s, "/api/rung", { question: q.question, part: p.part, rung: r }); },
        { class: open && !folded.has(id) ? "open" : "", id: "rung-" + p.label + "-" + r, disabled: !open && r !== p.next, "aria-expanded": String(open && !folded.has(id)) });
    }));
  }
  function grade(p) {
    if (p.blank) return h("p", { class: "verdict-line" }, h("span", { class: "marks num" }, "0 of " + num(p.of)), " left blank");
    if (!p.result) return null;
    const r = p.result;
    return h("div", { class: "verdict-line" }, h("p", { style: "margin:0 0 4px" }, h("span", { class: "marks num" }, num(r.points) + " of " + num(p.of)), h("span", { class: "small" }, "  " + (HELP[p.help] || p.help) + (p.kind ? ", " + p.kind + ", showed L" + r.shows : ""))),
      r.misstep && h("p", { class: "wrong", style: "margin:0 0 4px" }, r.misstep), r.note && h("p", { style: "margin:0 0 4px" }, prose(r.note)),
      p.topic && h("p", { class: "small", style: "margin:0" }, topic(p.topic.id, p.topic.title), " holds L" + p.topic.level, p.confidence != null && ". You were " + p.confidence + "% sure"));
  }
  function part(s, q, p) {
    const over = p.result || p.blank, early = s.status === "open" && !p.locked && p.help !== "none";
    return h("li", {}, h("div", { class: "part-top" },
      h("div", {}, h("b", { class: "name" }, p.part === "twist" ? "Twist" : p.label), h("span", { class: "small num" }, count(p.of, "point") + ", " + Math.max(1, Math.round(p.minutes)) + " min" + (p.locked && !over ? ", locked" + (p.confidence != null ? " at " + p.confidence + "%" : "") : "") + (early ? ", " + HELP[p.help] : ""))),
      h("div", { class: "row" }, s.status === "open" && !p.locked && sure(s, q, p), rungs(s, q, p))),
      p.ask && h("div", { class: "rung" }, h("h4", {}, "One more, on the same idea"), h("p", {}, prose(p.ask))),
      answer(s, q, p), grade(p),
      Object.keys(p.opened).filter((r) => !folded.has(q.question + p.part + r)).map((r) => h("div", { class: "rung " + r }, h("h4", {}, r), prose(p.opened[r]))),
      p.move && h("p", { class: "small", style: "margin:12px 0 0" }, "the move: ", prose(p.move)));
  }

  // ---- one question, once its last part is marked: won or lost, the time, and what it did to the number
  function verdict(s, q) {
    const c = q.call, over = s.status === "graded" || q.points != null;
    if (over) return q.rated && h("p", { class: "num small", style: "margin:14px 0 0" }, "Ranked: " + Game.ranked.did(q.rated));
    if (!c) return s.mode !== "exam" && s.status === "open" && finished(q) && paperParts(q).every((p) => p.mark || !p.answer) && h("div", { class: "row", style: "margin:20px 0" }, onwards(s, q));
    const time = c.seconds > 0 && "In " + clock(c.seconds) + (c.minutes ? " of " + (c.printed ? "" : "the usual ") + c.minutes + ":00" : "") + ".", last = c.last && " Last time: " + (c.last.won ? "won" : "lost") + (c.last.seconds ? ", " + clock(c.last.seconds) : "") + ".";
    return h("section", { class: "panel called", role: "status", "aria-label": "Your result on question " + q.n }, h("p", { class: "verdict" }, (c.won ? "Won, " : "Lost, ") + num(c.points) + " of " + count(q.of, "point") + (q.rated ? "" : " by your count") + (c.helped ? ", with help" : "") + "."),
      (time || last) && h("p", { class: "num small" }, time, last), q.rated && h("p", { class: "num moved" }, Game.ranked.did(q.rated)),
      s.status === "open" && h("div", { class: "row" }, onwards(s, q)));
  }
  // the way on, once every printed part is locked: the next question with something left to do, or the hand-in
  function onwards(s, q) {
    const next = [...s.questions.slice(q.n), ...s.questions].find((x) => x !== q && x.parts.some((p) => !p.locked)), twist = q.parts.some((p) => p.part === "twist" && !p.locked), on = q.seconds > 0;
    return [next ? button("Next question", async () => { await turn(s, next.n); if (on && !running()) run(s, next); Game.$("timer").scrollIntoView(); Game.$("tab-" + next.n).focus({ preventScroll: true }); }, { class: twist ? "" : "go", id: "next-question" }) : button("Hand it in", () => handIn(s), { class: "go", id: "next-question" }),
      h("span", { class: "small" }, next ? (on ? "its clock starts at once" : "") : "that was the last one")];
  }
  // what a ranked question can still do to the number, before it has a result
  function stake(s, q) {
    if (s.mode !== "ranked" || q.rated || s.status !== "open") return null;
    if (s.ranked.over) return h("p", { class: "small", style: "margin:0 0 10px" }, "The season is over, so this question does not move your number.");
    if (!q.stakes) return h("p", { class: "small num", style: "margin:0 0 10px" }, "Placement: " + s.ranked.placed + " of " + s.ranked.place + " questions have a result.");
    return h("p", { class: "small num", style: "margin:0 0 10px" }, "At stake: up " + num(q.stakes.up) + " with every point, down " + num(q.stakes.down) + " with none. Your number stays at " + num(q.stakes.even) + " of " + count(q.of, "point") + ".");
  }

  // ---- handing in
  async function send(s, files) {
    for (const f of files) {
      const kind = f.type || KINDS[f.name.split(".").pop().toLowerCase()];
      if (!Object.values(KINDS).includes(kind)) { toast(f.name + " is not a picture or a PDF."); continue; }
      if (!(await act("/api/scan?sheet=" + s.id + "&course=" + encodeURIComponent(Game.course || Game.state.course), f, kind))) return;
    }
    toast("Your work is in the sheet.");
  }
  function work(s) {
    const pick = h("input", { type: "file", multiple: true, accept: ".pdf,image/*,.heic", class: "unseen", id: "scan-file", onchange: (e) => send(s, [...e.target.files]) });
    const drop = h("div", { class: "drop", ondragover: (e) => { e.preventDefault(); drop.classList.add("over"); }, ondragleave: () => drop.classList.remove("over"), ondrop: (e) => { e.preventDefault(); drop.classList.remove("over"); send(s, [...e.dataTransfer.files]); } },
      h("p", { style: "margin:0 0 10px" }, "Drop your pages here: a PDF from the iPad, or photos."), h("label", { for: "scan-file", class: "unseen" }, "Your pages"), pick, button([icon("paper", 15), "Choose files"], () => pick.click(), { id: "scan-pick" }));
    return h("div", {}, s.status !== "graded" && drop, s.scans.length > 0 && h("div", { class: "thumbs" }, s.scans.map((name) => h("a", { href: "/scan/" + s.id + "/" + name, target: "_blank", rel: "noopener", title: name }, /\.pdf$/i.test(name) ? "PDF" : h("img", { src: "/scan/" + s.id + "/" + name, alt: "your page " + name })))));
  }
  function handIn(s) {
    const left = s.questions.flatMap((q) => q.parts).filter((p) => !p.locked).length, ranked = s.mode === "ranked";
    if (!confirm("Hand this sheet in?\n\n" + (left ? count(left, "part") + " not locked" + (ranked ? ". A part with no answer counts as 0 points. You can also leave the sheet open and go on another day. " : ": what you opened on " + (left === 1 ? "it" : "them") + " counts as help. ") : "") + "After this, every ladder on it is open" + (s.questions.some((q) => q.ladder && !q.call) ? ", and you can still mark what you have not marked." : "."))) return;
    stop().then(() => act("/api/handin", { sheet: s.id })).then((got) => { if (got) Game.arrive(null, "practice", ranked ? "ranked" : null); });          // what it came to
  }
  function putAway(s) {
    const ranked = s.mode === "ranked";
    if (confirm(!ranked ? "Put this sheet away without a grade?\n\nIts questions can come back another day." : "Put this ranked sheet away?\n\n" + (s.status === "handed" ? "It is handed in, so every question on it counts as 0 points, whatever you marked." : "Every question that you have started counts as 0 points, whatever you marked. The others can come back.")))
      stop().then(() => act("/api/close", { sheet: s.id })).then((got) => { if (got) Game.arrive(null, "practice", ranked ? "ranked" : null); });
  }

  // ---- a worksheet to print, or to save as a PDF and open on a tablet: each question on a page of its own
  async function print(s) {
    Game.put("print", s.questions.map((q) => h("section", {}, h("header", {}, h("b", {}, q.n + ". " + q.question), h("span", {}, count(q.of, "point") + ", " + q.minutes + " min · " + day(s.date, { year: "numeric" }))), printed(q),
      h("p", { class: "parts-line" }, q.parts.map((p) => p.label + ": " + count(p.of, "point")).join("  ·  ")), q.parts.filter((p) => p.ask).map((p) => h("p", {}, h("b", {}, p.label + ". "), prose(p.ask))))));
    await Promise.all([...document.querySelectorAll("#print img")].map((img) => img.decode().catch(() => null)));
    window.print();
  }

  // ---- the whole sheet
  const title = (s) => (s.mode === "exam" ? s.questions[0].source : (s.mode === "ranked" ? "Ranked, " : "Practice sheet, ") + day(s.date));
  function top(s) {
    const time = used(s), called = s.questions.filter((q) => q.call), won = called.filter((q) => q.call.won).length;
    const says = { open: s.mode === "exam" ? "The ladders open when you hand it in." : s.mode === "ranked" ? "Work as in the exam. Each lock shows the answer: mark yourself" + (s.ranked.over ? ". The season is over, so your number stays." : ", and your number moves.") : "Work on paper. Lock an answer, mark it, then look at its ladder.", handed: "Handed in " + day(s.handed) + ". Every ladder is open: check yourself while you wait.", graded: "Graded." };
    return h("div", { class: "sheet-top" }, h("div", {}, h("p", { class: "small", style: "margin:0" }, s.course + " · " + count(s.questions.length, "question") + " · " + s.minutes + " min" + (time ? " · " + clock(time) + " used" : "")), h("h3", {}, title(s)), h("p", { style: "margin:4px 0 0;color:var(--ink-2)" }, says[s.status]),
      s.status !== "graded" && called.length > 0 && h("p", { class: "num small", style: "margin:4px 0 0" }, won + " of " + count(s.questions.length, "question") + " won, by your count" + (s.ranked && s.ranked.number != null ? ". Your number: " + num(s.ranked.number) + " of 100, " + Game.ranked.words(s.ranked.tier) : "") + ".")),
      h("div", { class: "row" }, button([icon("paper", 15), "Worksheet"], () => print(s), { title: "print it, or save it as a PDF for a tablet", id: "print-sheet" }), s.status !== "graded" && button("Put it away", () => putAway(s), { class: "quiet" }), s.status === "open" && button("Hand it in", () => handIn(s), { class: "go", id: "hand-in" })));
  }
  function result(s) {
    if (s.status === "handed") return h("section", { class: "panel", style: "margin-top:20px" }, h("h2", {}, "Waiting for its grade"), h("p", {}, s.scans.length ? count(s.scans.length, "file") + " of your work " + (s.scans.length === 1 ? "is" : "are") + " here. Ask Claude to read " + (s.scans.length === 1 ? "it." : "them.") : "Add your pages here, or attach them in the chat. Then ask Claude to grade them."), work(s), h("div", { class: "row", style: "margin-top:14px" }, say("grade my sheet")));
    if (s.status !== "graded") return null;
    const own = s.questions.filter((q) => q.own >= 0.7).length, pace = s.questions.filter((q) => q.on_pace).length, better = s.questions.filter((q) => q.better).length;
    return h("section", { class: "panel score", style: "margin-top:20px" }, h("div", { class: "big num" }, pct(s.share)), h("div", {}, h("p", { class: "marks num", style: "margin:0" }, num(s.points) + " of " + count(s.of, "point")),
      h("p", { style: "margin:4px 0 0" }, own + " of " + count(s.questions.length, "question") + " settled on your own" + (pace ? ", " + pace + " inside the printed time" : "") + (better ? ", " + better + " that beat you last time" : "") + "."), s.called && h("p", { class: "small", style: "margin:4px 0 0" }, "You marked " + s.called.right + " of " + count(s.called.of, "part") + " as the grade did."),
      s.ranked && s.ranked.number != null && h("p", { class: "small num", style: "margin:4px 0 0" }, "Your ranked number: " + num(s.ranked.number) + " of 100, " + Game.ranked.words(s.ranked.tier) + ".")), s.scans.length > 0 && work(s));
  }
  function tabs(s) {
    return h("div", { class: "tabs", role: "tablist", "aria-label": "Questions" }, s.questions.map((q) => {
      const locked = q.parts.filter((p) => p.locked).length;
      return h("button", { type: "button", role: "tab", id: "tab-" + q.n, "aria-selected": String(q.n === at.n), "aria-pressed": String(q.n === at.n), onclick: () => turn(s, q.n) }, h("b", {}, q.n), h("span", {}, paperName(q.question, s.course)),
        h("span", {}, s.status === "graded" ? num(q.points) + " of " + num(q.of) : count(q.of, "pt") + " · " + q.minutes + " min" + (locked && s.status === "open" ? " · " + locked + "/" + q.parts.length + " locked" : "")), s.status !== "graded" && q.call && h("span", { class: "word" }, q.call.won ? "won" : "lost"), s.status === "graded" ? bar(q.share, "", "share of the points") : bar(spent(s, q) / (60 * q.minutes), "time", "time used"));
    }));
  }
  Game.desk = function (s) {
    if (at.sheet !== s.id || !s.questions[at.n - 1]) { const c = running(), there = c && c.sheet === s.id && s.questions.find((q) => q.question === c.question); at = { sheet: s.id, n: there ? there.n : 1 }; waits = false; }
    const q = s.questions[at.n - 1];
    ticking(s, q);
    return h("div", { id: "desk" }, top(s), result(s), h("div", { class: "desk" }, tabs(s), h("div", { role: "tabpanel", "aria-labelledby": "tab-" + q.n },
      s.status === "open" && timer(s, q), stake(s, q), h("p", { class: "small row", style: "margin:0 0 8px" }, h("span", {}, q.question + " · " + q.sort + (q.rematch ? " · a rematch" : "")), paper(q)),
      h("div", { class: "question" }, printed(q)),
      !q.ladder && s.status !== "graded" && s.mode !== "ranked" && !(s.mode === "exam" && s.status === "open") && h("p", { class: "row", style: "margin:14px 0 0" }, h("span", { class: "small" }, "No cues or hints are written for this one yet."), say("write the ladders for my sheet")),
      s.status === "open" && q.parts.every((p) => !p.locked && p.help === "none") && h("p", { class: "first" }, "First two minutes: write what is given, what is asked, and the name of the method."),
      h("ul", { class: "parts" }, q.parts.map((p) => part(s, q, p))), verdict(s, q), s.status === "open" && q.n === s.questions.length && h("div", { style: "margin-top:18px" }, h("h2", {}, "Your work"), work(s)))));
  };
  Game.sheetTitle = title;
  addEventListener("keydown", (e) => {
    const s = Game.state && Game.state.sheet, el = Game.$("desk");
    if (!s || !el || e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) || !location.hash.startsWith("#practice")) return;
    if (e.key === "ArrowRight" || e.key === "ArrowLeft") { turn(s, at.n + (e.key === "ArrowRight" ? 1 : -1)); e.preventDefault(); }
    if (e.key === "t" && s.status === "open" && Game.$("clock-button")) Game.$("clock-button").click();
  });
  void ring;
})();

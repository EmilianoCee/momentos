// The page's core: making elements, talking to scripts/game.py, the views and the bits that several views share.
// The page holds no rules and no numbers of its own. Every number comes from GET /api/state (docs/game-page.md).
const Game = (function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const SVG = "http://www.w3.org/2000/svg";
  const store = {
    get(key) { try { return JSON.parse(localStorage.getItem("momentos-" + key)); } catch (_) { return null; } },
    set(key, value) { try { value == null ? localStorage.removeItem("momentos-" + key) : localStorage.setItem("momentos-" + key, JSON.stringify(value)); } catch (_) { /* not remembered */ } },
  };

  // ---- elements. h("p", { class: "small" }, "text", child, ...) and s("path", { d }) for SVG. Text is never read as markup.
  function build(el, attrs, kids) {
    for (const k in attrs || {}) {
      const v = attrs[k];
      if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
      else if (k === "style") el.style.cssText = v;
      else if (v !== false && v != null) el.setAttribute(k, v === true ? "" : v);
    }
    for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) el.append(kid);
    return el;
  }
  const h = (name, attrs, ...kids) => build(document.createElement(name), attrs, kids);
  const s = (name, attrs, ...kids) => build(document.createElementNS(SVG, name), attrs, kids);
  const put = (id, ...kids) => (typeof id === "string" ? $(id) : id).replaceChildren(...kids.flat(Infinity).filter((k) => k != null && k !== false));

  const icon = (name, size) => s("svg", { class: "icon", viewBox: "0 0 24 24", width: size || 24, height: size || 24, "aria-hidden": "true" }, s("path", { d: Icons[name] || Icons.star }));
  const button = (text, click, more) => h("button", Object.assign({ type: "button", onclick: click }, more), text);
  const count = (n, one, many) => num(n) + " " + (num(n) === "1" ? one : many || one + "s");
  const pct = (x) => Math.round(100 * x) + "%";
  const cap = (text) => text.charAt(0).toUpperCase() + text.slice(1);
  const num = (x) => (Math.round(10 * x) / 10).toString();
  const clock = (sec) => Math.floor(sec / 60) + ":" + String(Math.floor(sec % 60)).padStart(2, "0");
  const day = (iso, more) => new Date(iso + "T12:00:00").toLocaleDateString("en-US", Object.assign({ day: "numeric", month: "short" }, more));
  const topic = (id, title) => h("a", { class: "topic", href: "index.html#" + encodeURIComponent(id) }, title);
  const paperName = (text, course) => (text.startsWith(course + " ") ? text.slice(course.length + 1) : text);

  // a bar for a quantity. color: the class of the quantity, one of xp, health, level, time
  const bar = (share, color, label) => h("div", { class: "track " + color, role: "progressbar", "aria-label": label, "aria-valuemin": 0, "aria-valuemax": 100, "aria-valuenow": Math.round(100 * Math.min(1, share)) },
    h("i", { style: "width:" + 100 * Math.max(0, Math.min(1, share)) + "%" }));

  // a ring that fills, with something in the middle
  function ring(share, size, middle, label) {
    const r = size / 2 - 4, around = 2 * Math.PI * r, full = Math.max(0, Math.min(1, share));
    return h("div", { class: "ring" + (share >= 1 ? " full" : ""), style: "width:" + size + "px;height:" + size + "px", role: "img", "aria-label": label },
      s("svg", { viewBox: "0 0 " + size + " " + size, width: size, height: size, "aria-hidden": "true" },
        s("circle", { class: "rail", cx: size / 2, cy: size / 2, r }),
        full > 0 && s("circle", { class: "done", cx: size / 2, cy: size / 2, r, "stroke-dasharray": around * full + " " + around, transform: "rotate(-90 " + size / 2 + " " + size / 2 + ")" })),
      h("span", {}, middle));
  }

  // e^(−3t) becomes a superscript and [1 2; 3 4] a grid: the plain notation that drills use. Everything else stays text.
  function rich(text) {
    return String(text).split(/(\^\([^()]+\)|\[[^\[\];]+(?:;[^\[\];]+)+\])/).map((part) => {
      if (part.startsWith("^(")) return h("sup", {}, part.slice(2, -1));
      if (!/^\[.*;.*\]$/.test(part)) return part;
      const rows = part.slice(1, -1).split(";").map((row) => row.trim().split(/\s+/));
      return h("span", { class: "grid", role: "img", "aria-label": "matrix with rows " + rows.map((x) => x.join(", ")).join("; "), style: "grid-template-columns:repeat(" + rows[0].length + ",auto)" },
        rows.flat().map((x) => h("span", {}, x)));
    });
  }
  if (typeof Maths === "object") document.head.append(h("style", {}, Maths.css));
  const prose = (text) => (typeof Maths === "object" ? Maths.render(text) : document.createTextNode(text));

  // ---- what to say to Claude: the page cannot ask a question or grade a scan itself, so it hands over the words
  const say = (words, label) => button([icon("speech", 15), label || "Copy “" + words + "” for Claude"], async () => {
    try { await navigator.clipboard.writeText(words); toast("Copied. Paste it into Claude Code, in this repo."); }
    catch (_) { toast("Say this to Claude: " + words); }
  }, { class: "say" });

  let waiting = [], showing = false;
  function toast(text, big) {
    waiting.push([text, big]);
    if (!showing) next();
  }
  function next() {
    const box = $("toast"), one = waiting.shift();
    showing = !!one;
    if (!one) return;
    put(box, one[0]);
    box.className = "toast show" + (one[1] ? " big" : "");
    setTimeout(() => { box.className = "toast"; setTimeout(next, 260); }, one[1] ? 5200 : 3400);
  }

  // ---- the state, and talking to the program
  let state = null, stamp = "", busy = false, course = store.get("course");
  const views = {}, order = [];

  async function call(path, body, raw) {
    const res = await fetch(path, body === undefined ? {} : { method: "POST", headers: { "Content-Type": raw || "application/json" }, body: raw ? body : JSON.stringify(body) });
    const data = await res.json();
    if (!res.ok) throw Object.assign(new Error(data.error || "Something went wrong."), { told: true });
    return data;
  }
  async function refresh() {
    if (busy) return;
    let got;
    try { got = await call("/api/state?since=" + stamp + (course ? "&course=" + encodeURIComponent(course) : "")); }
    catch (err) {
      if (err.told && course) { course = null; store.set("course", null); return refresh(); }
      return off(err.told ? err.message : null);
    }
    if (!got.same) accept(got);
  }
  // do something: post it, take the new state, and give back what the program answered (or null when it said no)
  async function act(path, body, raw) {
    busy = true;
    let got = null;
    try { got = await call(path, raw ? body : Object.assign({ course }, body), raw); }
    catch (err) { err.told ? toast(err.message) : off(null); }
    finally { busy = false; }
    if (got) accept(got);
    return got;
  }
  function off(why) {
    $("game").hidden = true;
    $("off").hidden = false;
    if (why) { put("off-title", "The game cannot start yet"); put("off-why", why); }
    $("off-how").hidden = !!why;
  }
  // Opened from disk, as the map's link does: go on to the running game, or say how to start it and wait for it.
  function fromDisk() {
    const game = $("off").dataset.game + "game.html";
    fetch(game, { mode: "no-cors" }).then(() => location.replace(game + location.hash), () => { off(null); $("off-wait").hidden = false; setTimeout(fromDisk, 1500); });
  }
  const tiers = (st) => { const out = {}; for (const b of st.badges) for (const t of b.tiers) if (t.on) out[b.id + t.name] = b.name + ", " + t.name; return out; };

  function accept(got) {
    if (!got.day || !got.badges) return off("The program running in the terminal is older than this page. Stop it there with Ctrl-C and start it again.");
    const old = state;
    state = got;
    stamp = got.stamp || "";
    $("off").hidden = true;
    $("game").hidden = false;
    if (old && old.handle === got.handle) {
      const more = got.rank.xp - old.rank.xp, had = tiers(old), has = tiers(got);
      if (more > 0) toast(h("span", {}, h("b", { class: "num" }, "+" + more + " XP"), got.rank.rank > old.rank.rank ? ". Rank " + got.rank.rank + "." : ""), got.rank.rank > old.rank.rank);
      const best = got.ranked && got.ranked.best, was = old.ranked && old.ranked.best;
      if (best && old.course === got.course && (!was || best.from > was.from)) toast([icon("peak", 26), h("span", {}, h("b", {}, got.course + " ranked. "), "Your best tier is now " + (best.name + " " + best.division).trim() + ".")], true);
      for (const key in has) if (!had[key]) toast([icon("laurel", 26), h("span", {}, h("b", {}, "Badge earned. "), has[key])], true);
    }
    draw();
  }

  // ---- the views: one file each, and one address each, as in #practice
  function view(name, title, icon_, paint) { views[name] = { title, icon: icon_, paint }; order.push(name); }
  const here = () => { const [name, more] = location.hash.slice(1).split("/"); return views[name] ? [name, more] : ["today", null]; };
  function go(name, more) { location.hash = more ? name + "/" + more : name; }
  // where the hand goes when what it held is gone: to a control, or else to the start of the view
  function land(id) { const el = (id && $(id)) || $("view-" + here()[0]); el.focus({ preventScroll: el.id.startsWith("view-") }); }
  // be somewhere at once, from the top, with the hand on one control
  function arrive(id, name, more) { history.pushState(null, "", "#" + (more ? name + "/" + more : name)); draw(); scrollTo(0, 0); land(id); }
  // take a sheet, and sit down at it
  async function deal(body) { const got = await act("/api/sheet", body); if (got) arrive("clock-button", "practice"); return got; }

  function draw() {
    if (!state) return;
    const [name, more] = here(), held = document.activeElement, kept = held && held.id;
    put("nav", order.map((n, i) => h("a", { href: "#" + n, "aria-current": n === name ? "page" : null, title: "key " + (i + 1) }, icon(views[n].icon, 18), views[n].title,
      n === "practice" && state.sheet && state.sheet.status === "open" ? h("i", { class: "dot", title: "a sheet is open" }) : null)));
    put("course", state.courses.map((c) => h("option", { value: c, selected: c === state.course }, c)));
    $("course-label").hidden = state.courses.length < 2;
    strip();
    for (const n of order) $("view-" + n).hidden = n !== name;
    document.title = views[name].title.toLowerCase() + " · the climb · momentos";
    try { views[name].paint($("view-" + name), state, more); }
    catch (err) {
      console.error(err);
      put("view-" + name, h("p", {}, "This view could not be drawn. If the program in the terminal is older than the page, stop it with Ctrl-C and start it again."), h("p", { class: "small" }, String(err)));
    }
    if (kept && $(kept)) $(kept).focus({ preventScroll: true });
    else if (held && held !== document.body && !held.isConnected) land();
  }

  function strip() {
    const r = state.rank, k = state.streak;
    put("strip",
      h("div", { class: "rank", title: "Rank " + r.rank }, h("span", {}, "rank"), h("b", { class: "num" }, r.rank)),
      h("div", { class: "xp" }, h("p", {}, h("span", {}, h("b", { class: "num" }, r.xp.toLocaleString("en-US")), " XP"), h("span", { class: "num" }, r.size - r.into + " to rank " + (r.rank + 1))), bar(r.into / r.size, "xp", "XP toward the next rank")),
      h("dl", {},
        h("div", {}, h("dt", {}, "today"), h("dd", { class: "num" + (state.xp_today ? " xp-text" : "") }, "+" + state.xp_today)),
        h("div", {}, h("dt", {}, "this week"), h("dd", { class: "num" + (state.xp_week ? " xp-text" : "") }, "+" + state.xp_week)),
        h("div", {}, h("dt", {}, "streak"), h("dd", { class: "num" }, k.days, h("small", {}, " of best " + k.best))),
        h("div", {}, h("dt", {}, "reviews due"), h("dd", { class: "num" }, state.due))));
    const notes = [...state.problems];
    if (k.last_chance) notes.push("Yesterday was a rest day. One answer today keeps the streak of " + count(k.days, "day") + ".");
    if (state.waiting.length) notes.push(h("span", {}, count(state.waiting.length, "sheet") + (state.waiting.length === 1 ? " waits" : " wait") + " for a grade. ", say("grade my sheet")));
    $("note").hidden = !notes.length;
    put("note", notes.map((n) => h("p", {}, n)));
  }

  function turnTo(name) { course = name; store.set("course", course); stamp = ""; refresh(); }

  function start() {
    $("course").addEventListener("change", (e) => turnTo(e.target.value));
    $("theme").addEventListener("click", () => {
      const root = document.documentElement, dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
      root.dataset.theme = dark ? "light" : "dark";
      try { localStorage.setItem("momentos-theme", root.dataset.theme); } catch (_) { /* not remembered */ }
    });
    addEventListener("hashchange", () => { draw(); scrollTo(0, 0); });
    addEventListener("keydown", (e) => {
      if (e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
      if (order[+e.key - 1]) go(order[+e.key - 1]);
    });
    if (location.protocol === "file:") return fromDisk();
    refresh();
    setInterval(() => { if (!document.hidden) refresh(); }, 4000);
    addEventListener("focus", refresh);
  }

  return { $, h, s, put, icon, button, count, pct, cap, num, clock, day, topic, paperName, bar, ring, rich, prose, say, toast, store, act, call, refresh, view, go, land, arrive, deal, turnTo, start, draw,
    get state() { return state; }, get course() { return course; } };
})();

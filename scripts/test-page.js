#!/usr/bin/env node
// Tests for the parts of the game's page that can run without a browser: that every script parses, and that
// game/page/maths.js draws markdown and TeX as it should.
//
//     node scripts/test-page.js                    run the cases
//     node scripts/test-page.js --corpus <folder>  read the .md files in a folder and count the TeX commands it cannot draw
//     node scripts/test-page.js --ladders <folder> name the TeX commands in each ladder of a folder that the page cannot draw
//
// No packages. The formulas here were written for these tests.
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const PAGE = path.join(__dirname, "..", "game", "page");
const Maths = require(path.join(PAGE, "maths.js"));

// The spacing is looked at by eye, not tested: a case compares what is drawn, and not how far apart.
const bare = (text) => Maths.html(Maths.tree(text)).replace(/<mspace[^>]*><\/mspace>/g, "")
  .replace(/ (?:lspace|rspace|form|fence|separator|accent|accentunder|class|style|minsize|maxsize|symmetric|movablelimits|displaystyle)="[^"]*"/g, "");
const inner = (tex) => { const got = bare("$" + tex + "$").match(/^<p><math[^>]*>([\s\S]*)<\/math><\/p>$/); return got ? got[1] : "no formula: " + bare("$" + tex + "$"); };

const cases = [];
const same = (name, got, want) => cases.push([name, got === want, "got " + got + "\n      not " + want]);
const holds = (name, got, ...want) => cases.push([name, want.every((w) => (w instanceof RegExp ? w.test(got) : got.includes(w))), "got " + got + "\n      without " + want.filter((w) => !(w instanceof RegExp ? w.test(got) : got.includes(w))).join("  or  ")]);

// ---- markdown
same("a paragraph", bare("one\ntwo"), "<p>one two</p>");
same("two paragraphs", bare("one\n\ntwo"), "<p>one</p><p>two</p>");
same("bold and italic", bare("a **b** and *c*"), "<p>a <strong>b</strong> and <em>c</em></p>");
same("code keeps its signs", bare("`a*b*c $x$`"), "<p><code>a*b*c $x$</code></p>");
same("a list", bare("- one\n- two"), "<ul><li>one</li><li>two</li></ul>");
same("a numbered list", bare("1. one\n2. two"), "<ol><li>one</li><li>two</li></ol>");
holds("a list inside a list", bare("- one\n  - deep\n- two"), /<li>(<p>)?one(<\/p>)?<ul><li>deep<\/li><\/ul><\/li>/);
holds("a table with maths in it", bare("| a | b |\n|---|---|\n| 1 | $x^2$ |"), "<th>a</th>", "<td>1</td>", "<msup><mi>x</mi><mn>2</mn></msup>");
holds("a bar inside a cell", bare("| a | b |\n|---|---|\n| $\\|x\\|$ | c \\| d |"), "c | d", "<td>");
holds("a quote", bare("> note this"), "<blockquote>", "note this");
holds("a heading", bare("### Picture"), /<h[2-6]>Picture<\/h[2-6]>/);
holds("a rule", bare("one\n\n---\n\ntwo"), "<hr>");
same("an escaped dollar", bare("costs \\$5"), "<p>costs $5</p>");
same("a lone dollar stays text", bare("costs $5 today"), "<p>costs $5 today</p>");
holds("bold around maths", bare("**so $x=1$**"), "<strong>so <math>", "</math></strong>");
holds("display maths in a list item", bare("- first\n  $$x=1$$"), "<li>", 'display="block"');
holds("display maths over several lines", bare("$$\nx\n= 1\n$$"), 'display="block"', "<mi>x</mi>");
holds("display maths ends a paragraph", bare("before\n$$x$$\nafter"), "before", 'display="block"', "after");

// ---- numbers, letters, scripts
same("a number is one piece", inner("1.25"), "<mn>1.25</mn>");
same("letters are separate", inner("ab"), "<mi>a</mi><mi>b</mi>");
same("minus is a real minus", inner("a-b"), "<mi>a</mi><mo>\u2212</mo><mi>b</mi>");
same("a power", inner("x^2"), "<msup><mi>x</mi><mn>2</mn></msup>");
same("an index", inner("x_1"), "<msub><mi>x</mi><mn>1</mn></msub>");
same("both, in either order", inner("x_1^2"), inner("x^2_1"));
same("a power of a power", inner("e^{x^2}"), "<msup><mi>e</mi><msup><mi>x</mi><mn>2</mn></msup></msup>");
holds("a prime", inner("f'(x)"), "\u2032");
holds("a prime and an index", inner("f'_1"), "\u2032", "<mn>1</mn>");
holds("Greek", inner("\\alpha\\Omega\\varepsilon"), "\u03b1", "\u03a9", "\u03b5");
holds("the transpose", inner("A^\\top"), "\u22a4");
holds("j and omega", inner("e^{j\\omega t}"), "<mi>j</mi><mi>\u03c9</mi><mi>t</mi>");

// ---- fractions, roots, brackets
same("a fraction", inner("\\frac{a}{b}"), "<mfrac><mi>a</mi><mi>b</mi></mfrac>");
same("a fraction without braces", inner("\\frac12"), "<mfrac><mn>1</mn><mn>2</mn></mfrac>");
holds("small and large fractions", inner("\\tfrac{1}{2}\\dfrac{1}{2}"), /<mfrac>.*<mfrac>/);
holds("a binomial", inner("\\binom{n}{k}"), "linethickness=\"0\"", "<mi>n</mi>");
same("a root", inner("\\sqrt{x}"), "<msqrt><mi>x</mi></msqrt>");
same("a cube root", inner("\\sqrt[3]{x}"), "<mroot><mi>x</mi><mn>3</mn></mroot>");
holds("brackets that grow", inner("\\left(\\frac{a}{b}\\right)"), 'stretchy="true">(</mo>', 'stretchy="true">)</mo>');
holds("one side only", inner("\\left.x\\right|"), "<mi>x</mi>", /[|\u2223\u007c]/);
holds("big brackets", inner("\\bigl[x\\bigr]"), "[", "]");
holds("norms", inner("\\|x\\|_2"), "\u2016", "<mn>2</mn>");
holds("angle brackets and floors", inner("\\langle x\\rangle\\lfloor y\\rfloor"), "\u27e8", "\u27e9", "\u230a", "\u230b");
holds("braces", inner("\\{x\\}"), "{", "}");

// ---- grids
holds("a matrix", inner("\\begin{bmatrix}1&2\\\\3&4\\end{bmatrix}"), "[", "<mtr><mtd><mn>1</mn></mtd><mtd><mn>2</mn></mtd></mtr><mtr><mtd><mn>3</mn></mtd><mtd><mn>4</mn></mtd></mtr>");
holds("round and straight sides", inner("\\begin{pmatrix}1\\end{pmatrix}\\begin{vmatrix}2\\end{vmatrix}"), "(", "|");
holds("cases", inner("\\begin{cases}1 & t>0\\\\0 & t<0\\end{cases}"), "{", "<mtable", "<mo>&gt;</mo>", "<mo>&lt;</mo>");
holds("aligned", inner("\\begin{aligned}a&=b\\\\&=c\\end{aligned}"), "<mtable", "<mi>c</mi>");
holds("an array with columns", inner("\\begin{array}{c|c}1&2\\end{array}"), "<mtable", "<mn>2</mn>");
cases.push(["a last empty row is dropped", inner("\\begin{matrix}1\\\\2\\\\\\end{matrix}").split("<mtr>").length === 3, inner("\\begin{matrix}1\\\\2\\\\\\end{matrix}")]);
holds("a matrix with fractions", inner("\\begin{bmatrix}\\frac{1}{2}&0\\end{bmatrix}"), "<mtd><mfrac>");

// ---- words and fonts
holds("text", inner("x\\text{ if so }"), "<mtext>", /if\sso/);
holds("maths inside text", inner("\\text{if $x$ is}"), "<mi>x</mi>", "is");
holds("bold", inner("\\mathbf{x}\\boldsymbol{\\mu}"), /\u{1d431}|bold/u, /\u{1d741}|bold/u);
holds("the real numbers", inner("\\mathbb{R}^n"), "\u211d");
holds("script letters", inner("\\mathcal{N}"), /\u{1d4a9}|script|\u2115|N/u);
holds("a named operator", inner("\\operatorname{rank}A"), "rank", "<mi>A</mi>");
holds("functions are upright words", inner("\\sin x"), ">sin<", "<mi>x</mi>");
holds("argmin", inner("\\arg\\min_x f"), "arg", "min", "<mi>x</mi>");

// ---- marks over and under
holds("a hat", inner("\\hat{x}"), "<mover", "<mi>x</mi>");
holds("a bar", inner("\\bar{x}"), "<mover", "<mi>x</mi>");
holds("a vector", inner("\\vec{x}"), "<mover", /\u2192|\u20d7/);
holds("a tilde and a dot", inner("\\tilde{x}\\dot{y}"), /<mover.*<mover/);
holds("a line under", Maths.html(Maths.tree("$\\underline{x}$")), /under/, "<mi>x</mi>");
holds("a brace with a note", inner("\\underbrace{a+b}_{c}"), "<munder", "\u23df", "<mi>c</mi>");
holds("a word on an arrow", inner("\\xrightarrow{\\text{so}}"), /\u2192|\u27f6/, "so");
holds("a box", inner("\\boxed{x=1}"), "<mi>x</mi>", "<mn>1</mn>");

// ---- sums, limits, signs
holds("limits of a sum stand above and below when shown large", bare("$$\\sum_{k=0}^{n}k$$"), "<munderover>", "\u2211");
holds("an integral keeps its limits at the side", bare("$$\\int_0^1 x\\,dx$$"), "<msubsup>", "\u222b");
holds("a limit", bare("$$\\lim_{t\\to0}f$$"), "<munder>", "lim", "\u2192");
holds("relations", inner("a\\le b\\ge c\\ne d\\approx e"), "\u2264", "\u2265", "\u2260", "\u2248");
holds("sets", inner("x\\in S\\cup T\\subset U"), "\u2208", "\u222a", "\u2282");
holds("arrows", inner("a\\to b\\implies c\\iff d"), "\u2192", /\u27f9|\u21d2/, /\u27fa|\u21d4/);
holds("dots", inner("1,\\ldots,n\\cdots\\vdots\\ddots"), "\u2026", "\u22ef", "\u22ee", "\u22f1");
holds("curly inequality", inner("A\\succeq0"), /\u2ab0|\u227d/);
holds("a struck sign", inner("a\\not=b"), /\u2260|\u0338/);
holds("a gradient and a derivative", inner("\\nabla f=\\frac{\\partial f}{\\partial x}"), "\u2207", "\u2202");

// ---- what goes wrong stays harmless
same("a tag in the text is text", bare("<img src=x onerror=alert(1)>"), "<p>&lt;img src=x onerror=alert(1)&gt;</p>");
holds("a tag inside a formula is text", bare("$\\text{<b>x</b>}$"), "&lt;b&gt;", "&lt;/b&gt;");
cases.push(["a tag inside a formula makes no element", !/<b>|<script|<img/.test(bare("$<b>x$ $\\text{<script>}$ [a](javascript:alert(1))")), bare("$<b>x$")]);
holds("a link is drawn as its words", bare("see [the page](http://example.org)"), "the page");
cases.push(["and has no address", !/href|example\.org/.test(bare("see [the page](http://example.org)")), bare("see [the page](http://example.org)")]);
holds("an unknown command shows its name", bare("$a\\foo b$"), "\\foo", "<mi>a</mi>", "<mi>b</mi>");
same("and is reported", Maths.unknown("$\\foo x$ and $\\alpha$").join(), "\\foo");
for (const [name, text] of [["an open brace", "$\\frac{1$"], ["a closing brace too many", "$x}$"], ["a sign with no base", "$^2_$"], ["an environment that never ends", "$\\begin{bmatrix}1&2$"],
  ["a left without a right", "$\\left(x$"], ["nothing at all", ""], ["an empty formula", "$$ $$"], ["a backslash at the end", "$x\\$"], ["many open braces", "$" + "{".repeat(400) + "$"]]) {
  let fine = true, why = "";
  try { Maths.html(Maths.tree(text)); } catch (err) { fine = false; why = String(err); }
  cases.push([name + " does not stop the page", fine, why]);
}

// ---- the page's scripts
for (const file of fs.readdirSync(PAGE).filter((f) => f.endsWith(".js")).sort()) {
  let why = "";
  try { new vm.Script(fs.readFileSync(path.join(PAGE, file), "utf8"), { filename: file }); } catch (err) { why = String(err); }
  cases.push([file + " parses", !why, why]);
}
const shell = fs.readFileSync(path.join(PAGE, "..", "..", "game.html"), "utf8");
for (const file of fs.readdirSync(PAGE)) cases.push([file + " is used by game.html", shell.includes("game/page/" + file), "game.html does not name it"]);
for (const file of fs.readdirSync(PAGE).filter((f) => f.endsWith(".js") && f !== "maths.js")) {
  const text = fs.readFileSync(path.join(PAGE, file), "utf8");
  cases.push([file + " never writes markup from text", !/innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function/.test(text), "it uses innerHTML, eval or the like"]);
}

const files = (dir, ending) => fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1)).flatMap((e) => (e.isDirectory() ? files(path.join(dir, e.name), ending) : e.name.endsWith(ending) ? [path.join(dir, e.name)] : []));

// One line for each ladder with something the page cannot draw: the file, a tab, the commands. A file that is not JSON is left to sheet.py.
function ladders(folder) {
  const texts = (x) => (typeof x === "string" ? [x] : x && typeof x === "object" ? Object.values(x).flatMap(texts) : []);
  for (const file of files(folder, ".json")) {
    let data = null;
    try { data = JSON.parse(fs.readFileSync(file, "utf8")); } catch (err) { continue; }
    const missing = [...new Set(texts(data).flatMap((text) => Maths.unknown(text)))];
    if (missing.length) console.log(path.relative(folder, file) + "\t" + missing.join(" "));
  }
}

function corpus(folder) {
  const all = files(folder, ".md"), seen = {};
  let formulas = 0, bad = 0;
  for (const file of all)
    for (const piece of fs.readFileSync(file, "utf8").match(/\$\$[\s\S]+?\$\$|\$[^$\n]+\$/g) || []) {
      formulas++;
      const missing = Maths.unknown(piece);
      if (missing.length) bad++;
      for (const name of missing) seen[name] = (seen[name] || 0) + 1;
    }
  console.log(all.length + " files, " + formulas + " formulas, " + bad + " with a command that is not known");
  for (const [name, n] of Object.entries(seen).sort((a, b) => b[1] - a[1]).slice(0, 40)) console.log("  " + n + "  " + name);
}

const after = (option) => { const at = process.argv.indexOf(option); return at > 0 ? process.argv[at + 1] : null; };
if (after("--corpus")) corpus(after("--corpus"));
else if (after("--ladders")) ladders(after("--ladders"));
else {
  const failed = cases.filter((c) => !c[1]);
  for (const [name, , why] of failed) console.log("FAILED: " + name + "\n      " + why);
  console.log((cases.length - failed.length) + " of " + cases.length + " page cases pass.");
  process.exit(failed.length ? 1 : 0);
}

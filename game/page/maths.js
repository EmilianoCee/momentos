/*
  Text and maths for the page: markdown with TeX in it, drawn with nothing but the browser.

  Cues, hints and worked solutions are written in markdown with TeX maths. The page has no libraries and no network,
  so this file turns them into HTML and MathML, and the browser draws the MathML itself. It is a classic script: it
  defines one global, Maths. Under node it also sets module.exports, and that is how scripts/test-page.js tests it.

      Maths.render(markdown)     a DocumentFragment, ready to append
      Maths.inline(text)         a DocumentFragment for one line, with no paragraphs, lists or tables
      Maths.tree(markdown)       the list of nodes that render draws
      Maths.inlineTree(text)     the list of nodes that inline draws
      Maths.html(tree)           nodes as an escaped string of HTML and MathML
      Maths.unknown(markdown)    the TeX commands in it that are not known here, as in ["\\foo", "\\begin{bar}"]
      Maths.css                  the style the maths needs, as a string. Put it in one <style> on the page

  A node is a string, or { tag, attrs, kids, math }. `math` is true for MathML, which has its own namespace.

  Text from a file cannot become markup. Only tags named in this file are ever made, text goes in as text nodes, and
  innerHTML is never used. HTML typed in the text stays text, and a link is drawn as its text.
  A command that is not known is drawn by its name, in <mtext class="unknown">. Nothing here throws.

  How it works:
    1. lift() takes formulas and code out of the text and leaves a marker in place of each. After that, a bar, a star
       or a dash inside a formula cannot be read as a table, a bold word or a list.
    2. blocks() and spans() read the markdown that is left.
    3. Reader reads one formula into atoms, and space() puts TeX's spacing between them.

  To add a command: a symbol goes in one of the learn() tables, a function name in FUNCTION, anything that takes an
  argument in MAKE. Then add a case to scripts/test-page.js. The comments that name an engine record what was seen in
  Chrome 159 and in WebKit on macOS with the font STIX Two Math. Look at a picture before changing those lines.
*/
var Maths = (function () {
  "use strict";

  const MATHML = "http://www.w3.org/1998/Math/MathML";
  const el = (tag, attrs, kids) => ({ tag, attrs: attrs || {}, kids: kids || [] });
  const m = (tag, attrs, kids) => ({ tag, attrs: attrs || {}, kids: kids || [], math: true });
  const em = (n) => +(n / 18).toFixed(4) + "em";                      // TeX counts space in eighteenths of an em

  // -------------------------------------------------------------------------- symbols

  // The class of a symbol decides the space around it, as in TeX: bin is a + b, rel is a = b, punct is a, b.
  const SYMBOL = Object.create(null);                                 // by TeX name
  const TYPED = Object.create(null);                                  // by the character itself, typed into a formula

  function learn(cls, words, more) {
    const list = words.trim().split(/\s+/);
    for (let k = 0; k < list.length; k += 2) {
      const sign = Object.assign({ cls, text: list[k + 1] }, more);
      SYMBOL[list[k]] = sign;
      if (!TYPED[sign.text]) TYPED[sign.text] = sign;
    }
  }

  learn("letter", `alpha α beta β gamma γ delta δ epsilon ϵ varepsilon ε zeta ζ eta η theta θ vartheta ϑ iota ι kappa κ
    varkappa ϰ lambda λ mu μ nu ν xi ξ omicron ο pi π varpi ϖ rho ρ varrho ϱ sigma σ varsigma ς tau τ upsilon υ phi ϕ
    varphi φ chi χ psi ψ omega ω digamma ϝ partial ∂ imath ı jmath ȷ ell ℓ hbar ℏ hslash ℏ wp ℘`);
  learn("letter", `Gamma Γ Delta Δ Theta Θ Lambda Λ Xi Ξ Pi Π Sigma Σ Upsilon Υ Phi Φ Psi Ψ Omega Ω Alpha Α Beta Β Epsilon Ε
    Zeta Ζ Eta Η Iota Ι Kappa Κ Mu Μ Nu Ν Omicron Ο Rho Ρ Tau Τ Chi Χ nabla ∇ ohm Ω`, { upright: true });
  learn("letter", `varGamma Γ varDelta Δ varTheta Θ varLambda Λ varXi Ξ varPi Π varSigma Σ varUpsilon Υ varPhi Φ varPsi Ψ
    varOmega Ω`);
  learn("ord", `infty ∞ emptyset ∅ varnothing ∅ forall ∀ exists ∃ nexists ∄ neg ¬ lnot ¬ angle ∠ measuredangle ∡
    sphericalangle ∢ triangle △ square □ Box □ blacksquare ■ Diamond ◊ lozenge ◊ clubsuit ♣ diamondsuit ♢ heartsuit ♡
    spadesuit ♠ flat ♭ natural ♮ sharp ♯ top ⊤ surd √ prime ′ backprime ‵ degree ° mho ℧ complement ∁ eth ð aleph ℵ beth ℶ
    gimel ℷ daleth ℸ Re ℜ Im ℑ checkmark ✓ bigstar ★ S § P ¶ copyright © pounds £ yen ¥ euro € micro µ backslash \\
    # # % % & & _ _ $ $ R ℝ N ℕ Z ℤ Q ℚ C ℂ Reals ℝ dag † textdegree °`);
  learn("bin", `pm ± mp ∓ times × div ÷ cdot ⋅ ast ∗ star ⋆ circ ∘ bullet • cap ∩ cup ∪ uplus ⊎ sqcap ⊓ sqcup ⊔ vee ∨ lor ∨
    wedge ∧ land ∧ setminus ∖ smallsetminus ∖ wr ≀ diamond ⋄ bigtriangleup △ bigtriangledown ▽ triangleleft ◃
    triangleright ▹ oplus ⊕ ominus ⊖ otimes ⊗ oslash ⊘ odot ⊙ bigcirc ◯ dagger † ddagger ‡ amalg ⨿ lhd ⊲ rhd ⊳ unlhd ⊴
    unrhd ⊵ ltimes ⋉ rtimes ⋊ boxplus ⊞ boxminus ⊟ boxtimes ⊠ boxdot ⊡ circledast ⊛ circledcirc ⊚ circleddash ⊝ dotplus ∔
    Cap ⋒ Cup ⋓ barwedge ⊼ veebar ⊻ divideontimes ⋇ intercal ⊺ curlywedge ⋏ curlyvee ⋎ centerdot ·`);
  learn("rel", `le ≤ leq ≤ ge ≥ geq ≥ ne ≠ neq ≠ equiv ≡ approx ≈ sim ∼ simeq ≃ cong ≅ propto ∝ varpropto ∝ ll ≪ gg ≫ lll ⋘
    ggg ⋙ prec ≺ succ ≻ preceq ⪯ succeq ⪰ subset ⊂ supset ⊃ subseteq ⊆ supseteq ⊇ subsetneq ⊊ supsetneq ⊋ nsubseteq ⊈
    nsupseteq ⊉ Subset ⋐ Supset ⋑ sqsubset ⊏ sqsupset ⊐ sqsubseteq ⊑ sqsupseteq ⊒ in ∈ ni ∋ owns ∋ notin ∉ vdash ⊢ dashv ⊣
    vDash ⊨ models ⊨ Vdash ⊩ nvdash ⊬ nvDash ⊭ mid ∣ nmid ∤ parallel ∥ nparallel ∦ shortparallel ∥ perp ⊥ smile ⌣ frown ⌢
    bowtie ⋈ doteq ≐ asymp ≍ triangleq ≜ coloneqq ≔ eqqcolon ≕ circeq ≗ eqcirc ≖ doteqdot ≑ Doteq ≑ bumpeq ≏ Bumpeq ≎
    lesssim ≲ gtrsim ≳ lessgtr ≶ gtrless ≷ leqslant ⩽ geqslant ⩾ lessapprox ⪅ gtrapprox ⪆ leqq ≦ geqq ≧ lneq ⪇ gneq ⪈
    nleq ≰ ngeq ≱ nless ≮ ngtr ≯ nsim ≁ ncong ≇ nprec ⊀ nsucc ⊁ precsim ≾ succsim ≿ preccurlyeq ≼ succcurlyeq ≽ lessdot ⋖
    gtrdot ⋗ lesseqgtr ⋚ gtreqless ⋛ therefore ∴ because ∵ between ≬ pitchfork ⋔ vartriangleleft ⊲ vartriangleright ⊳
    trianglelefteq ⊴ trianglerighteq ⊵ approxeq ≊ backsim ∽ backsimeq ⋍ multimap ⊸ vcentcolon : lt < gt >`);
  learn("rel", `to → rightarrow → leftarrow ← gets ← leftrightarrow ↔ Rightarrow ⇒ Leftarrow ⇐ Leftrightarrow ⇔ mapsto ↦
    longrightarrow ⟶ longleftarrow ⟵ longleftrightarrow ⟷ Longrightarrow ⟹ Longleftarrow ⟸ Longleftrightarrow ⟺
    longmapsto ⟼ uparrow ↑ downarrow ↓ updownarrow ↕ Uparrow ⇑ Downarrow ⇓ Updownarrow ⇕ nearrow ↗ searrow ↘ swarrow ↙
    nwarrow ↖ hookrightarrow ↪ hookleftarrow ↩ rightharpoonup ⇀ rightharpoondown ⇁ leftharpoonup ↼ leftharpoondown ↽
    rightleftharpoons ⇌ leftrightharpoons ⇋ rightleftarrows ⇄ leftrightarrows ⇆ leadsto ⇝ rightsquigarrow ⇝
    leftrightsquigarrow ↭ twoheadrightarrow ↠ twoheadleftarrow ↞ rightarrowtail ↣ leftarrowtail ↢ rightrightarrows ⇉
    leftleftarrows ⇇ upuparrows ⇈ downdownarrows ⇊ circlearrowleft ↺ circlearrowright ↻ curvearrowleft ↶
    curvearrowright ↷ nrightarrow ↛ nleftarrow ↚ nRightarrow ⇏ nLeftarrow ⇍ nleftrightarrow ↮ nLeftrightarrow ⇎
    upharpoonright ↾ restriction ↾ dashrightarrow ⇢ dashleftarrow ⇠`);
  learn("rel", "implies ⟹ impliedby ⟸ iff ⟺", { wide: 5 });          // LaTeX gives these a thick space more on each side
  learn("ord", "bot ⊥");
  learn("open", `lparen ( lbrack [ lbrace { { { langle ⟨ lang ⟨ lfloor ⌊ lceil ⌈ lvert | lVert ‖ lgroup ⟮ lmoustache ⎰
    ulcorner ⌜ llcorner ⌞ llbracket ⟦`);
  learn("close", `rparen ) rbrack ] rbrace } } } rangle ⟩ rang ⟩ rfloor ⌋ rceil ⌉ rvert | rVert ‖ rgroup ⟯ rmoustache ⎱
    urcorner ⌝ lrcorner ⌟ rrbracket ⟧`);
  learn("ord", "vert | Vert ‖ | ‖", { bar: true });
  learn("punct", "colon : comma , semicolon ;");
  learn("op", `sum ∑ prod ∏ coprod ∐ bigcup ⋃ bigcap ⋂ bigsqcup ⨆ bigvee ⋁ bigwedge ⋀ bigoplus ⨁ bigotimes ⨂ bigodot ⨀
    biguplus ⨄ intop ∫`, { limits: true });
  learn("op", "int ∫ iint ∬ iiint ∭ iiiint ⨌ oint ∮ oiint ∯ oiiint ∰ smallint ∫");
  learn("inner", "ldots … dotsc … dotso … cdots ⋯ dotsb ⋯ dotsm ⋯ dotsi ⋯ ddots ⋱ adots ⋰");
  learn("ord", "vdots ⋮");

  // Characters typed into a formula that do not mean what the tables above say, or are not in them.
  Object.assign(TYPED, {
    "+": { cls: "bin", text: "+" }, "-": { cls: "bin", text: "−" }, "−": { cls: "bin", text: "−" }, "*": { cls: "bin", text: "∗" },
    "=": { cls: "rel", text: "=" }, "<": { cls: "rel", text: "<" }, ">": { cls: "rel", text: ">" }, ":": { cls: "rel", text: ":" },
    ",": { cls: "punct", text: "," }, ";": { cls: "punct", text: ";" }, "!": { cls: "close", text: "!" }, "?": { cls: "close", text: "?" },
    "(": { cls: "open", text: "(" }, "[": { cls: "open", text: "[" }, ")": { cls: "close", text: ")" }, "]": { cls: "close", text: "]" },
    "|": { cls: "ord", text: "|", bar: true }, "‖": { cls: "ord", text: "‖", bar: true }, "`": { cls: "ord", text: "‘" },
    "·": { cls: "bin", text: "⋅" }, "Ω": { cls: "letter", text: "Ω", upright: true },
  });

  // Names set upright. A space in the text is a thin space. The second list takes its limits underneath in a display.
  const FUNCTION = Object.create(null);
  for (const word of `sin cos tan cot sec csc sinh cosh tanh coth sech csch arcsin arccos arctan arccot arcsec arccsc arctg tg asin
    acos atan sinc log ln lg exp arg deg dim hom ker sgn sign sup inf rect tri tr Tr trace rank diag span null range proj cond conv
    dom epi relint cov Cov var Var erf erfc adj col row nullity vol supp dist card lcm`.split(/\s+/)) FUNCTION[word] = { text: word };
  for (const word of "lim max min sup inf det gcd Pr".split(" ")) FUNCTION[word] = { text: word, limits: true };
  Object.assign(FUNCTION, {
    limsup: { text: "lim sup", limits: true }, liminf: { text: "lim inf", limits: true },
    argmax: { text: "arg max", limits: true }, argmin: { text: "arg min", limits: true },
  });

  const SPACE = Object.assign(Object.create(null), {
    ",": 3, thinspace: 3, ":": 4, ">": 4, medspace: 4, ";": 5, thickspace: 5, "!": -3, negthinspace: -3, negmedspace: -4, negthickspace: -5,
    enspace: 9, enskip: 9, quad: 18, qquad: 36, " ": 6, "\n": 6, "\t": 6, space: 6, nobreakspace: 6,
  });

  // Commands that change nothing here.
  const IGNORED = new Set(`displaystyle textstyle scriptstyle scriptscriptstyle limits nolimits nonumber notag noindent relax allowbreak
    nobreak break newline centering raggedright hfill hfil hline smallskip medskip bigskip strut protect tiny small normalsize large
    Large LARGE huge Huge bigstrut par linebreak nolinebreak - /`.split(/\s+/));
  const DROPPED = new Set("label vspace vskip color cline hypertarget pagecolor".split(" "));      // and their argument goes with them

  // -------------------------------------------------------------------------- letters in other faces

  // Bold, blackboard and script letters are characters of their own: where A, a, 0, capital alpha and alpha start.
  const FACE = {
    bf: [0x1D400, 0x1D41A, 0x1D7CE, 0x1D6A8, 0x1D6C2],
    bi: [0x1D468, 0x1D482, 0x1D7CE, 0x1D6A8, 0x1D736],                // bold as TeX has it: capital Greek stays upright
    bb: [0x1D538, 0x1D552, 0x1D7D8],
    cal: [0x1D49C, 0x1D4B6],
    frak: [0x1D504, 0x1D51E],
    sf: [0x1D5A0, 0x1D5BA, 0x1D7E2],
    tt: [0x1D670, 0x1D68A, 0x1D7F6],
  };
  // The few that Unicode had already put somewhere else.
  const MOVED = { 0x1D53A: "ℂ", 0x1D53F: "ℍ", 0x1D545: "ℕ", 0x1D547: "ℙ", 0x1D548: "ℚ", 0x1D549: "ℝ", 0x1D551: "ℤ", 0x1D49D: "ℬ", 0x1D4A0: "ℰ",
    0x1D4A1: "ℱ", 0x1D4A3: "ℋ", 0x1D4A4: "ℐ", 0x1D4A7: "ℒ", 0x1D4A8: "ℳ", 0x1D4AD: "ℛ", 0x1D4BA: "ℯ", 0x1D4BC: "ℊ", 0x1D4C4: "ℴ",
    0x1D506: "ℭ", 0x1D50B: "ℌ", 0x1D50C: "ℑ", 0x1D515: "ℜ", 0x1D51D: "ℨ" };
  const GREEK = "∂ϵϑϰϕϱϖ";                                            // these follow omega, in this order

  function dressed(c, face) {
    const start = FACE[face], k = c.codePointAt(0);
    if (!start) return c;
    let at = 0;
    if (k >= 65 && k <= 90) at = start[0] + k - 65;
    else if (k >= 97 && k <= 122) at = start[1] + k - 97;
    else if (k >= 48 && k <= 57 && start[2]) at = start[2] + k - 48;
    else if (start[3] && k >= 0x391 && k <= 0x3A9) at = start[3] + k - 0x391;
    else if (start[3] && c === "∇") at = start[3] + 25;
    else if (start[4] && k >= 0x3B1 && k <= 0x3C9) at = start[4] + k - 0x3B1;
    else if (start[4] && GREEK.includes(c)) at = start[4] + 25 + GREEK.indexOf(c);
    return at ? MOVED[at] || String.fromCodePoint(at) : c;
  }

  // The browser slants an <mi> of one letter by itself, so an upright one has to say that it is.
  const SLANTS = /^[A-Za-zΑ-Ωα-ω∇∂ϵϑϰϕϱϖıȷ]$/;
  const mi = (text, upright) => m("mi", upright && SLANTS.test(text) ? { mathvariant: "normal" } : {}, [text]);

  // Every operator says how much space it wants, so the browser's own table is never used. space() fills it in.
  const mo = (text, attrs) => m("mo", Object.assign({ lspace: "0", rspace: "0" }, attrs), [text]);
  // Brackets and arrows grow by default in MathML. In TeX they grow only when asked to.
  const GROWS = /^[()[\]{}|‖⟨⟩⌊⌋⌈⌉⌜⌝⌞⌟⟦⟧⟮⟯⎰⎱←-⇿⟵-⟿]$/;
  const still = (text) => mo(text, GROWS.test(text) ? { stretchy: "false" } : {});
  const gap = (n) => m("mspace", n < 0 ? { style: "margin-left:" + em(n) } : { width: em(n) });       // a negative width is ignored

  const atom = (cls, node, more) => Object.assign({ cls, node }, more);
  const ord = (node, more) => atom("ord", node, more);
  const pack = (nodes) => (nodes.length === 1 ? nodes[0] : m("mrow", {}, nodes));
  const unknown = (name) => ord(m("mtext", { class: "unknown" }, [name]));

  function letter(c, face, upright) {
    if (face === "rm") return ord(mi(c, true), { glyph: c });
    if (FACE[face]) return ord(mi(dressed(c, face)), face === "bi" ? {} : { glyph: dressed(c, face) });
    return ord(mi(c, upright && face !== "it"));
  }

  function draw(sign, face) {
    if (sign.cls === "letter") return letter(sign.text, face, sign.upright);
    if (sign.cls === "ord" && !sign.bar && !/^[¬′‵\\/]$/.test(sign.text)) return ord(m("mi", {}, [sign.text]));
    return atom(sign.cls, still(sign.text), { limits: sign.limits, wide: sign.wide, bar: sign.bar });
  }

  // Letters of an upright word are one <mi>, not one each.
  function joined(atoms) {
    const out = [];
    for (const a of atoms) {
      const last = out[out.length - 1];
      if (a.glyph && last && last.glyph) out[out.length - 1] = ord(m("mi", {}, [last.glyph + a.glyph]), { glyph: last.glyph + a.glyph });
      else out.push(a);
    }
    return out;
  }

  const words = (text) => pack(text.split(" ").reduce((out, w) => out.concat(out.length ? gap(3) : [], mi(w, true)), []));

  // -------------------------------------------------------------------------- the space between atoms

  // TeX's own table: what goes between an atom of the class on the left and one of the class above.
  // 1 thin, 3 medium and 4 thick, which are dropped in sub- and superscripts. 2 is a thin space everywhere.
  const CLASSES = ["ord", "op", "bin", "rel", "open", "close", "punct", "inner"];
  const BETWEEN = { ord: "02340001", op: "22040001", bin: "33003003", rel: "44004004",
    open: "00000000", close: "02340001", punct: "11011111", inner: "12341011" };
  const WIDTH = [0, 3, 3, 4, 5];
  const ALONE = new Set(["bin", "op", "rel", "open", "punct"]);        // after one of these a minus is a sign, not a subtraction
  const right = (a) => a.after || a.cls;                               // the class an atom shows to what follows it
  const bare = (a) => a.node.tag === "mo";

  function between(a, b, st) {
    let kind = +BETWEEN[right(a)][CLASSES.indexOf(b.cls)];
    if (a.cls === "op" && b.after && !a.named) kind = 1;               // a sum in front of a tall bracket is not glued to it
    const n = kind === 2 || st < 2 ? WIDTH[kind] : 0;
    return n + (st < 2 ? (a.wide || 0) + (b.wide || 0) : 0);
  }

  // Turn a row of atoms into nodes. `before` and `after` stand for what is in the next cell of an aligned equation.
  function space(atoms, st, before, after) {
    let last = before ? { cls: before } : null;
    const real = atoms.filter((a) => a.cls !== "space");
    real.forEach((a, k) => {
      const next = real[k + 1];
      if (a.dots === true) {                                           // \dots sits on the line in a list, and on the axis in a sum
        const middle = [last, next].some((x) => x && (x.cls === "bin" || x.cls === "rel"));
        a.node = mo(middle ? "⋯" : "…");
      }
      const alone = !last || ALONE.has(right(last)) || last.starts;
      if (a.cls === "bin" && (alone || (!next && !after) || (next && /^(rel|close|punct)$/.test(next.cls)))) a.cls = "ord";
      if (a.bar) a.starts = alone;                                     // the first bar of |-3| works as a bracket
      last = a;
    });
    const out = [];
    last = before ? { cls: before, node: {} } : null;
    let pending = [];
    for (const a of atoms) {
      if (a.cls === "space") { pending.push(a.node); continue; }
      const n = last ? between(last, a, st) : 0;
      if (n) {                                                         // a sign carries its own space, anything else gets an <mspace>
        if (bare(last) && /^(bin|rel|punct)$/.test(last.cls)) last.node.attrs.rspace = em(n);
        else if (bare(a) && /^(bin|rel|punct)$/.test(a.cls)) a.node.attrs.lspace = em(n);
        else pending.unshift(gap(n));
      }
      out.push(...pending, a.node);
      pending = [];
      last = a;
    }
    if (after && out.length && bare(last)) last.node.attrs.rspace = em(between(last, { cls: after }, st));
    return out.concat(pending);
  }

  // -------------------------------------------------------------------------- reading TeX

  // A style is 0 for a display, 1 for a line of text, 2 for a script and 3 for a script of a script.
  const script = (st) => (st < 2 ? 2 : 3);
  const ENDS = { "}": "}", "\\right": "\\right", "\\end": "\\end", "&": "\\end", "\\\\": "\\end", "\\cr": "\\end", "\\tabularnewline": "\\end" };
  const TOKEN = /\\(?:[A-Za-z]+|[^]|$)/uy;
  const NUMBER = /\d+(?:\.\d+)?|\.\d+/y;
  const DEEP = 80;                                                     // groups in groups. Past this a brace is only a brace

  class Reader {
    constructor(src) {
      this.src = src;
      this.at = 0;
      this.open = [];          // what the constructs around us are waiting for: "}", "\\right" or "\\end"
      this.deep = 0;           // how many constructs are around us
      this.loose = "";         // set when a formula uses & or \\ with no environment around it
    }

    peek() {
      const s = this.src;
      while (this.at < s.length && /\s/.test(s[this.at])) this.at++;
      if (this.at >= s.length) return "";
      if (s[this.at] !== "\\") return String.fromCodePoint(s.codePointAt(this.at));
      TOKEN.lastIndex = this.at;
      return TOKEN.exec(s)[0];
    }

    next() {
      const t = this.peek();
      this.at += t.length;
      return t;
    }

    take(t) {
      if (this.peek() !== t) return false;
      this.at += t.length;
      return true;
    }

    // Read atoms up to a token that something around us is waiting for. That token is left where it is.
    row(st, face) {
      const atoms = [];
      for (;;) {
        const t = this.peek();
        if (!t) return atoms;
        if (ENDS[t]) {
          if (this.open.includes(ENDS[t])) return atoms;
          this.next();
          atoms.push(...this.stray(t, st));
          continue;
        }
        if (INFIX[t] && this.deep < DEEP) {
          this.next();
          return [INFIX[t](pack(space(atoms, st)), pack(space(this.further(() => this.row(st, face)), st)))];
        }
        if (SWITCH[t]) { this.next(); face = SWITCH[t]; continue; }
        const a = this.nucleus(st, face);
        if (a) atoms.push(a.cls === "space" ? a : this.scripts(a, st, face));
      }
    }

    // A closing token with nothing to close. It is drawn, so that the mistake can be seen.
    stray(t, st) {
      if (t === "\\right") { const d = this.delimiter(); return d ? [atom("close", still(d))] : []; }
      if (t === "\\end") return [unknown("\\end{" + this.raw() + "}")];
      if (t === "}") return [ord(still("}"))];
      if (!this.open.length) this.loose = t === "&" ? "aligned" : this.loose || "gathered";
      if (t === "&") return [ord(m("mi", {}, ["&"]))];
      this.dimension();
      return [atom("space", gap(18))];
    }

    further(body) {
      this.deep++;
      const out = body();
      this.deep--;
      return out;
    }

    // Run `body` inside a construct that ends with `end`, and step over that end if it is there.
    inside(end, body) {
      this.open.push(end);
      const out = this.further(body);
      this.open.pop();
      this.shut = this.take(end);
      return out;
    }

    // One thing, without its scripts. `single` is for an argument with no braces, which is one digit and not a number.
    nucleus(st, face, single) {
      const t = this.peek();
      if (t === "^" || t === "_" || t === "'") return ord(m("mrow"));
      if (/^[\d.]$/.test(t)) {
        NUMBER.lastIndex = this.at;
        const hit = single ? /\d/.exec(t) : NUMBER.exec(this.src);
        if (hit) {
          this.at += hit[0].length;
          return ord(m("mn", {}, [Array.from(hit[0], (c) => dressed(c, face)).join("")]));
        }
      }
      this.next();
      if (t === "{") {
        if (this.deep >= DEEP) return ord(still("{"));
        return ord(pack(space(this.inside("}", () => this.row(st, face)), st)));
      }
      if (t === "~") return atom("space", gap(6));
      if (t[0] === "\\") return this.command(t.slice(1), st, face);
      if (TYPED[t]) return draw(TYPED[t], face);
      if (/\p{L}/u.test(t)) return letter(t, face);
      return ord(/\p{N}/u.test(t) ? m("mn", {}, [t]) : /[\p{S}\p{P}]/u.test(t) ? still(t) : m("mtext", {}, [t]));
    }

    command(name, st, face) {
      if (SYMBOL[name]) return draw(SYMBOL[name], face);
      if (FUNCTION[name]) return atom("op", words(FUNCTION[name].text), { limits: FUNCTION[name].limits, named: true });
      if (name in SPACE) return atom("space", gap(SPACE[name]));
      if (IGNORED.has(name)) return null;
      if (DROPPED.has(name)) { this.option(); this.raw(); return null; }
      if (MAKE[name] && this.deep < DEEP) return this.further(() => MAKE[name](this, st, face, name));
      return unknown("\\" + name);
    }

    // The atoms of one argument: what is in the braces, or the next single thing.
    several(st, face) {
      const t = this.peek();
      if (t === "{" && this.deep < DEEP) { this.next(); return this.inside("}", () => this.row(st, face)); }
      if (!t || ENDS[t] || t === "^" || t === "_" || t === "'") return [];
      const a = this.nucleus(st, face, true);
      return a ? [a] : [];
    }
    // One argument as an atom. If there is one thing in it, it keeps the class of that thing.
    piece(st, face) {
      const atoms = this.several(st, face), real = atoms.filter((a) => a.cls !== "space");
      const cls = real.length === 1 ? real[0].cls : "ord";
      return atom(cls, pack(space(atoms, st)), real.length === 1 ? { named: real[0].named, after: real[0].after } : {});
    }
    arg(st, face) { return this.piece(st, face).node; }

    // The text of an argument as it stands, for \text, \begin and the like.
    raw() {
      const t = this.peek(), s = this.src;
      if (t !== "{") return !t || ENDS[t] ? "" : this.next();
      const from = this.at + 1;
      for (let depth = 0; this.at < s.length; this.at++) {
        const c = s[this.at];
        if (c === "\\") this.at++;
        else if (c === "{") depth++;
        else if (c === "}" && --depth === 0) return s.slice(from, this.at++);
      }
      this.at = s.length;
      return s.slice(from);
    }

    // The text of an optional argument in square brackets, or null.
    option() {
      if (this.peek() !== "[") return null;
      const s = this.src;
      for (let k = this.at + 1, depth = 0; k < s.length; k++) {
        const c = s[k];
        if (c === "\\") k++;
        else if (c === "{") depth++;
        else if (c === "}") depth--;
        else if (c === "]" && depth === 0) { const text = s.slice(this.at + 1, k); this.at = k + 1; return text; }
      }
      return null;
    }

    // The [4pt] after a \\. The browser spaces the rows, so it is read and left out.
    dimension() {
      const hit = /^\s*\[\s*-?[\d.]+\s*[a-z]{2}\s*\]/.exec(this.src.slice(this.at, this.at + 40));
      if (hit) this.at += hit[0].length;
    }

    // The character of a bracket after \left, \right or \big. A dot is no bracket. If what follows is not a bracket, it is
    // left alone. \big{(} is allowed, and \left{ is taken for \left\{, which it was meant to be.
    delimiter(shuts) {
      const t = this.peek();
      if (t === ".") { this.next(); return ""; }
      if (t === "<" || t === ">") { this.next(); return t === "<" ? "⟨" : "⟩"; }
      if (t === "{") {
        const hit = /^\{\s*(\\[A-Za-z]+|\\?[^\sA-Za-z])\s*\}/.exec(this.src.slice(this.at, this.at + 30)), d = hit ? new Reader(hit[1]).delimiter() : "";
        this.at += d ? hit[0].length : 1;
        return d || "{";
      }
      if (t === "}" && !shuts) return "";
      const sign = t[0] === "\\" ? SYMBOL[t.slice(1)] : TYPED[t] || { text: t };
      if (!sign || !/^[()[\]{}|‖/\\⟨⟩⌊⌋⌈⌉⌜⌝⌞⌟⟦⟧⟮⟯⎰⎱↑↓↕⇑⇓⇕]$/.test(sign.text)) return "";
      this.next();
      return sign.text;
    }

    // Add what follows an atom: primes, ^ and _, in any order.
    scripts(a, st, face) {
      let sup = null, sub = null, primes = 0, limits = a.limits;
      for (;;) {
        const t = this.peek();
        if (t === "'" || t === "’") { this.next(); primes++; }
        else if (t === "^" || t === "_") {
          if (t === "^" ? sup : sub) return attach(a, sub, sup, primes, limits, st);       // a^b^c: the rest gets an empty base
          this.next();
          const node = this.arg(script(st), face), count = t === "^" ? primeCount(node) : 0;
          if (count) primes += count; else if (t === "^") sup = node; else sub = node;
        }
        else if (t === "\\limits") { this.next(); limits = "always"; }
        else if (t === "\\nolimits") { this.next(); limits = false; }
        else return attach(a, sub, sup, primes, limits, st);
      }
    }
  }

  // f^{\prime} is the same as f'
  const isPrime = (n) => n.tag === "mo" && n.kids[0] === "′";
  const primeCount = (n) => (isPrime(n) ? 1 : n.tag === "mrow" && n.kids.length && n.kids.every(isPrime) ? n.kids.length : 0);

  function attach(a, sub, sup, primes, limits, st) {
    let node = a.node;
    if (primes) {
      const mark = "⁗‴″′"[4 - primes] || "′".repeat(primes);
      // The prime in the font is already raised, so beside a plain letter it stands on the line. As a script it is lowered.
      if (!sub && !sup && !a.after && /^(mi|mn|mo|mtext|mover)$/.test(node.tag)) return atom(a.cls, m("mrow", {}, [node, mo(mark)]));
      const low = m("mpadded", { voffset: "-0.35em" }, [mo(mark, { class: "tex-prime" })]);
      sup = sup ? m("mrow", {}, [low].concat(sup.tag === "mrow" ? sup.kids : sup)) : low;
    }
    if (!sub && !sup) return a;
    const stacked = limits === "always" || (limits && st === 0);
    if (stacked && st && node.tag === "mo") node.attrs.movablelimits = "false";
    const tag = stacked ? (sub && sup ? "munderover" : sub ? "munder" : "mover") : sub && sup ? "msubsup" : sub ? "msub" : "msup";
    return Object.assign({}, a, { node: m(tag, {}, [node, sub, sup].filter(Boolean)), glyph: "", dots: false });
  }

  // -------------------------------------------------------------------------- commands with arguments

  const bracket = (d, side) => (d ? mo(d, { stretchy: "true", form: side }) : null);
  const fenced = (a, nodes, b) => atom("open", m("mrow", {}, [bracket(a, "prefix"), ...nodes, bracket(b, "postfix")].filter(Boolean)), { after: "close" });
  const styled = (node, own, st) => (own === st ? node : m("mstyle", { displaystyle: String(own === 0), scriptlevel: "0" }, [node]));
  const formula = (src, st, face) => { const r = new Reader(src); return space(r.row(st, face), st); };

  function fraction(r, st, face, name) {
    const own = /^[dc]/.test(name) ? 0 : /^t/.test(name) ? 1 : st, inner = Math.min(own + 1, 3), choose = /binom/.test(name);
    const node = m("mfrac", choose ? { linethickness: "0" } : {}, [r.arg(inner, face), r.arg(inner, face)]);
    if (!choose) return ord(styled(node, own, st));
    return Object.assign(fenced("(", [node], ")"), { node: styled(fenced("(", [node], ")").node, own, st) });
  }

  // The marks are drawn in a text face. With a maths font WebKit swaps ˆ and ˇ for wide ones. stretchy="true" makes it
  // measure the mark by its ink. Without that the mark floats half an em too high.
  const mark = (c) => mo(c, { stretchy: "true", class: "tex-mark" });
  const accent = (c, wide) => (r, st, face) => {
    const node = r.arg(st, face), one = /^(mi|mn)$/.test(node.tag) && Array.from(node.kids[0]).length === 1;
    return ord(m("mover", { accent: "true" }, [node, wide && !one ? mo(wide, { stretchy: "true" }) : mark(c)]));
  };
  const ruled = (cls) => (r, st, face) => ord(m("mrow", { class: cls }, space(r.several(st, face), st)));
  const braced = (tag, c) => (r, st, face) =>
    ord(m(tag, { [tag === "munder" ? "accentunder" : "accent"]: "true" }, [r.arg(st, face), mo(c, { stretchy: "true" })]), { limits: "always" });
  const faced = (face) => (r, st) => ord(pack(space(joined(r.several(st, face)), st)));
  const classed = (cls) => (r, st, face) => atom(cls, r.arg(st, face));
  const plain = (r, st, face) => ord(r.arg(st, face));

  // \big, \Big, \bigg, \Bigg. Chrome takes the size from minsize. WebKit grows a bracket upwards from there, so the empty
  // <mspace> gives it a row that is already as tall, half above the axis and half below.
  const SIZE = { big: 1.2, Big: 1.8, bigg: 2.4, Bigg: 3 };
  function big(r, st, face, name) {
    const size = SIZE[name.replace(/[lrm]$/, "")], side = /[^g]$/.test(name) ? name.slice(-1) : "", d = r.delimiter();
    if (!d) return null;
    const natural = (TYPED[d] || {}).cls, cls = { l: "open", r: "close", m: "rel" }[side] || (/^(open|close)$/.test(natural) ? natural : "ord");
    const half = (n) => +(size / 2 + n).toFixed(2) + "em";
    return atom(cls, m("mrow", {}, [m("mspace", { width: "0", height: half(0.25), depth: half(-0.25) }),
      mo(d, { stretchy: "true", form: cls === "close" ? "postfix" : "prefix", minsize: size + "em", maxsize: size + "em" })]), { bar: /[|‖]/.test(d) && !side });
  }

  // Chrome does not stretch a plain arrow, so a long one is built from pieces, by a rough count of what is written on it.
  const ARROW = { xrightarrow: ["", "−", "⟶"], xleftarrow: ["⟵", "−", ""], xRightarrow: ["", "=", "⟹"], xLeftarrow: ["⟸", "=", ""],
    xleftrightarrow: ["⟵", "−", "⟶", "⟷"], xLeftrightarrow: ["⟸", "=", "⟹", "⟺"], xmapsto: ["", "−", "⟼"], xlongequal: ["", "=", "="] };
  const breadth = (n) => typeof n === "string" ? n.length / 2 : n.tag === "mspace" ? parseFloat(n.attrs.width) || 0 :
    n.tag === "mfrac" ? Math.max(...n.kids.map(breadth)) : n.kids.reduce((sum, k) => sum + breadth(k), n.tag === "mo" ? 0.3 : 0);
  function arrow(r, st, face, name) {
    const [head, line, tail, short] = ARROW[name], below = r.option(), over = r.arg(script(st), face);
    const under = below === null ? null : pack(formula(below, script(st), face));
    const extra = Math.min(40, Math.max(0, Math.ceil((0.7 * Math.max(breadth(over), under ? breadth(under) : 0) - 1) / 0.5)));
    const parts = short && !extra ? [short] : [head, ...Array(short ? Math.max(0, extra - 3) : extra).fill(line), tail].filter(Boolean);
    const base = pack(parts.reduce((out, c) => out.concat(out.length ? gap(-3.6) : [], still(c)), []));
    return atom("rel", under ? m("munderover", {}, [base, under, over]) : m("mover", {}, [base, over]));
  }

  // The inside of \text{...}: words as they stand, with maths between dollars.
  function prose(src, st, look) {
    const r = new Reader(src), out = [];
    let text = "";
    const flush = () => {
      const s = text.replace(/``/g, "“").replace(/''/g, "”").replace(/`/g, "‘").replace(/'/g, "’").replace(/---/g, "—").replace(/--/g, "–");
      if (s) out.push(m("mtext", look ? { class: look } : {}, [s.replace(/\s/g, "\u00a0")]));       // the browser drops a plain space at the edge
      text = "";
    };
    src = r.src = src.replace(/\s+/g, " ");
    while (r.at < src.length) {
      const c = src[r.at];
      if (c === "$") {
        const end = closing(src, r.at + 1, src.length, "$");
        if (end > r.at + 1) { flush(); out.push(...formula(src.slice(r.at + 1, end), Math.max(st, 1))); r.at = end + 1; }
        else { text += c; r.at++; }
      } else if (c === "\\") {
        const name = r.next().slice(1);
        if (/^[A-Za-z]/.test(name) && src[r.at] === " ") r.at++;
        if (name === "\\") text += " ";
        else if (/^[^A-Za-z,;:!> ]$/.test(name)) text += name;
        else if (name in SPACE) text += SPACE[name] > 0 ? " ".repeat(Math.ceil(SPACE[name] / 9)) : "";
        else if (LOOK[name] !== undefined) { flush(); out.push(...prose(r.raw(), st, LOOK[name] || look)); }
        else if (SYMBOL[name]) text += SYMBOL[name].text;
        else if (!IGNORED.has(name)) { flush(); out.push(unknown("\\" + name).node); }
      } else if (c === "{" || c === "}") r.at++;
      else { text += c === "~" ? " " : c; r.at++; }
    }
    flush();
    return out;
  }
  const LOOK = { text: "", textrm: "", textnormal: "", textup: "", mbox: "", hbox: "", mathrm: "", textsf: "", textmd: "",
    textbf: "tex-bold", textit: "tex-italic", emph: "tex-italic", textsl: "tex-italic", texttt: "tex-mono" };

  function length(text) {                                              // a TeX length in eighteenths of an em
    const hit = /(-?[\d.]+)\s*(em|ex|pt|mm|cm|in|mu|pc|px)/.exec(text);
    return hit ? parseFloat(hit[1]) * { em: 18, ex: 8, pt: 1.8, mm: 5.1, cm: 51, in: 130, mu: 1, pc: 21.6, px: 1.35 }[hit[2]] : 0;
  }

  const MAKE = Object.assign(Object.create(null), {
    frac: fraction, dfrac: fraction, tfrac: fraction, cfrac: fraction, binom: fraction, dbinom: fraction, tbinom: fraction,
    sqrt(r, st, face) {
      const index = r.option(), kids = space(r.several(st, face), st);
      return ord(index === null ? m("msqrt", {}, kids) : m("mroot", {}, [pack(kids), pack(formula(index, 3, face))]));
    },
    left(r, st, face) {
      const a = r.delimiter(), kids = space(r.inside("\\right", () => r.row(st, face)), st);
      return fenced(a, kids, r.shut ? r.delimiter(a === "{") : "");
    },
    middle(r) { const d = r.delimiter(); return d ? atom("open", mo(d, { stretchy: "true", form: "infix" })) : null; },
    abs: (r, st, face) => fenced("|", space(r.several(st, face), st), "|"),
    norm: (r, st, face) => fenced("‖", space(r.several(st, face), st), "‖"),

    hat: accent("ˆ"), widehat: accent("ˆ", "\u0302"), check: accent("ˇ"), widecheck: accent("ˇ"), tilde: accent("˜"), widetilde: accent("˜", "~"),
    bar: accent("¯"), dot: accent("˙"), ddot: accent("¨"), dddot: accent("⃛"), acute: accent("´"), grave: accent("`"), breve: accent("˘"), mathring: accent("˚"),
    vec: (r, st, face) => ord(m("mover", { accent: "true" }, [r.arg(st, face), mo("→", { stretchy: "false", class: "tex-vec" })])),
    overrightarrow: accent("\u20D7", "\u20D7"), overleftarrow: accent("\u20D6", "\u20D6"),
    overline: ruled("tex-over"), underline: ruled("tex-under"), boxed: ruled("tex-box"), cancel: ruled("tex-cancel"), bcancel: ruled("tex-bcancel"),
    xcancel: ruled("tex-cancel tex-bcancel"), sout: ruled("tex-strike"),
    underbrace: braced("munder", "⏟"), overbrace: braced("mover", "⏞"), underbracket: braced("munder", "⎵"), overbracket: braced("mover", "⎴"),

    underset(r, st, face) { const low = r.arg(script(st), face), a = r.piece(st, face); return Object.assign(a, { node: m("munder", {}, [a.node, low]) }); },
    overset(r, st, face) { const top = r.arg(script(st), face), a = r.piece(st, face); return Object.assign(a, { node: m("mover", {}, [a.node, top]) }); },
    stackrel(r, st, face) { const top = r.arg(script(st), face); return atom("rel", m("mover", {}, [r.arg(st, face), top])); },
    substack: (r, st, face) => (r.take("{") ? table(r, "substack", st, face, "}") : r.piece(st, face)),

    mathbf: faced("bf"), boldsymbol: faced("bi"), bm: faced("bi"), pmb: faced("bi"), bold: faced("bf"), mathbb: faced("bb"), mathbbm: faced("bb"),
    mathcal: faced("cal"), mathscr: faced("cal"), mathfrak: faced("frak"), mathsf: faced("sf"), mathtt: faced("tt"), mathrm: faced("rm"),
    mathup: faced("rm"), mathnormal: faced("it"), mathit: faced("it"),
    operatorname(r, st) { const limits = r.take("*"); return atom("op", pack(space(joined(r.several(st, "rm")), st)), { limits, named: true }); },
    mathop: (r, st, face) => atom("op", r.arg(st, face), { limits: true, named: true }),
    mathbin: classed("bin"), mathrel: classed("rel"), mathord: classed("ord"), mathopen: classed("open"), mathclose: classed("close"),
    mathpunct: classed("punct"), mathinner: classed("inner"),

    phantom: (r, st, face) => ord(m("mphantom", {}, [r.arg(st, face)])),
    hphantom: (r, st, face) => ord(m("mpadded", { height: "0", depth: "0" }, [m("mphantom", {}, [r.arg(st, face)])])),
    vphantom: (r, st, face) => ord(m("mpadded", { width: "0" }, [m("mphantom", {}, [r.arg(st, face)])])),
    mathclap: plain, mathllap: plain, mathrlap: plain, clap: plain, llap: plain, rlap: plain, smash: (r, st, face) => (r.option(), plain(r, st, face)),
    ensuremath: plain, textcolor: (r, st, face) => (r.option(), r.raw(), plain(r, st, face)), hspace: (r) => (r.take("*"), atom("space", gap(length(r.raw())))),
    mspace: (r) => atom("space", gap(length(r.raw()))), kern: skipLength, mkern: skipLength, hskip: skipLength, mskip: skipLength,

    not(r, st, face) {                                                 // = and a stroke become ≠. A letter gets a line through it
      const a = r.piece(st, face);
      if (bare(a)) a.node.kids = [(a.node.kids[0] + "\u0338").normalize("NFC")];
      else a.node = m("mrow", { class: "tex-cancel" }, [a.node]);
      return a;
    },
    dots: () => atom("inner", mo("…"), { dots: true }),
    pmod: (r, st, face) => ord(m("mrow", {}, [gap(st ? 8 : 18), still("("), mi("mod"), gap(6), r.arg(st, face), still(")")])),
    bmod: () => atom("bin", mi("mod")),
    mod: () => ord(m("mrow", {}, [gap(12), mi("mod"), gap(6)])),
    tag(r) { const star = r.take("*"), text = r.raw(); return ord(m("mrow", {}, [gap(36), ...prose(star ? text : "(" + text + ")", 1)])); },
    fbox: (r, st) => ord(m("mrow", { class: "tex-box" }, prose(r.raw(), st))),
    begin(r, st, face) {
      const name = r.raw().trim(), plain_ = name.replace("*", "");
      if (TABLE[plain_]) return table(r, plain_, st, face, "\\end");
      return ord(m("mrow", {}, [unknown("\\begin{" + name + "}").node, table(r, "matrix", st, face, "\\end").node]));
    },
  });
  for (const name of Object.keys(LOOK)) if (name !== "mathrm") MAKE[name] = (r, st) => ord(pack(prose(r.raw(), st, LOOK[name])));
  for (const name of Object.keys(ARROW)) MAKE[name] = arrow;
  for (const name of Object.keys(SIZE)) for (const side of ["", "l", "r", "m"]) MAKE[name + side] = big;

  function skipLength(r) {                                             // \kern3pt has no braces
    r.peek();
    const hit = /^-?[\d.]+\s*[a-z]{2}/.exec(r.src.slice(r.at, r.at + 20));
    if (hit) r.at += hit[0].length;
    return hit ? atom("space", gap(length(hit[0]))) : null;
  }

  // {a \over b} and the like: everything before it in the group, then everything after it.
  const INFIX = Object.assign(Object.create(null), {
    "\\over": (a, b) => ord(m("mfrac", {}, [a, b])),
    "\\atop": (a, b) => ord(m("mfrac", { linethickness: "0" }, [a, b])),
    "\\choose": (a, b) => fenced("(", [m("mfrac", { linethickness: "0" }, [a, b])], ")"),
  });
  const SWITCH = Object.assign(Object.create(null), { "\\bf": "bf", "\\rm": "rm", "\\it": "it", "\\sf": "sf", "\\tt": "tt", "\\cal": "cal", "\\bfseries": "bf" });

  // -------------------------------------------------------------------------- environments

  // The brackets around it, how its columns line up (the letters repeat), the style of its cells, and its class in the css.
  const TABLE = Object.create(null);
  for (const [names, a, b, repeat, own, look] of [
    ["matrix array tabular math", "", "", "c", 1, "matrix"],
    ["pmatrix", "(", ")", "c", 1, "matrix"], ["bmatrix", "[", "]", "c", 1, "matrix"], ["Bmatrix", "{", "}", "c", 1, "matrix"],
    ["vmatrix", "|", "|", "c", 1, "matrix"], ["Vmatrix", "‖", "‖", "c", 1, "matrix"],
    ["smallmatrix", "", "", "c", 2, "small"], ["substack subarray", "", "", "c", 2, "stack"],
    ["cases", "{", "", "l", 1, "cases"], ["dcases", "{", "", "l", 0, "cases"], ["rcases", "", "}", "l", 1, "cases"],
    ["aligned align alignat alignedat split flalign", "", "", "rl", 0, "aligned"], ["eqnarray", "", "", "rcl", 0, "aligned"],
    ["gathered gather multline equation displaymath", "", "", "c", 0, "gathered"],
  ]) for (const name of names.split(" ")) TABLE[name] = [a, b, repeat, own, look];

  // The column letters of an array, as in {c|cc}. bars[k] is true for a rule on the left of column k.
  function columns(spec) {
    const bars = [];
    let cols = "", s = spec.replace(/\*\s*\{(\d+)\}\s*\{([^{}]*)\}/g, (_, n, part) => part.repeat(Math.min(+n, 40)));
    s = s.replace(/[@!<>]\s*\{[^{}]*\}/g, "").replace(/[pmb]\s*\{[^{}]*\}/g, "l");
    for (const c of s) if (c === "|") bars[cols.length] = true; else if (/[lcr]/.test(c)) cols += c;
    return { cols: cols || "c", bars };
  }

  // An environment, up to its \end, or the lines of a \substack, up to its brace.
  function table(r, name, st, face, end) {
    const [a, b, repeat, own, look] = TABLE[name], pairs = repeat === "rl", cell = st > 1 ? Math.max(own, st) : own;
    let cols = repeat, bars = [];
    if (/^(array|tabular|subarray|alignat|alignedat)$/.test(name)) {
      r.option();
      if (r.peek() === "{") { const spec = r.raw(); if (!pairs) ({ cols, bars } = columns(spec)); }
    }

    const rows = [[]], lines = [], waits = end === "}" ? ["}", "\\end"] : ["\\end"];
    r.open.push(...waits);
    for (let more = true; more;) {
      const row = rows[rows.length - 1];
      while (r.take("\\hline")) lines[rows.length - 1] = true;
      const atoms = r.row(cell, face), t = r.peek(), second = pairs && row.length % 2 === 1;
      // In a = b with the & before the sign, the sign still has something on its left.
      row.push({ atoms, before: second ? "ord" : "", after: pairs && !second && t === "&" ? "ord" : "" });
      more = t === "&" || (ENDS[t] === "\\end" && t !== "\\end");
      if (more) r.next();
      if (more && t !== "&") { r.dimension(); rows.push([]); }
    }
    r.open.length -= waits.length;
    if (r.take(end) && end !== "}") r.raw();

    const last = rows[rows.length - 1], tail = rows.length > 1 && last.length === 1 && !last[0].atoms.length;       // a \\ after the last row
    if (tail) rows.pop();
    const side = { l: "tex-l", r: "tex-r" };
    const body = rows.map((row, i) => m("mtr", {}, row.map((c, k) => {
      const cls = [
        side[repeat.length > 1 ? repeat[k % repeat.length] : cols[Math.min(k, cols.length - 1)]],
        pairs && k > 1 && k % 2 === 0 && "tex-gap",
        bars[k] && "tex-bar", bars[k + 1] && k === row.length - 1 && "tex-endbar",
        lines[i] && "tex-line", tail && lines[rows.length] && i === rows.length - 1 && "tex-endline",
      ].filter(Boolean).join(" ");
      return m("mtd", cls ? { class: cls } : {}, space(c.atoms, cell, c.before, c.after));
    })));
    if (rows.length === 1 && rows[0].length === 1 && !a && !b && !bars.length && own < 2) return ord(pack(body[0].kids[0].kids));
    const attrs = { class: "tex-table tex-" + look };
    if (cell === 0) attrs.displaystyle = "true";
    const grid = m("mtable", attrs, body), sized = own === 2 && st < 2 ? m("mstyle", { scriptlevel: "1" }, [grid]) : grid;
    return a || b ? atom("inner", fenced(a, [sized], b).node) : ord(sized);
  }

  // One formula, as a <math> element. `display` is "block", "inline", or "big" for a display that has to stay in its line.
  function maths(src, display) {
    const st = display === "inline" ? 1 : 0;
    let r = new Reader(src), atoms = r.row(st, null);
    if (r.loose) {                                                     // & or \\ with no environment: read it as an aligned one
      r = new Reader("\\begin{" + r.loose + "}" + src + "\n\\end{" + r.loose + "}");
      atoms = r.row(st, null);
    }
    return m("math", display === "block" ? { display: "block" } : display === "big" ? { displaystyle: "true" } : {}, space(atoms, st));
  }

  // -------------------------------------------------------------------------- markdown: formulas and code come out first

  const HOLD = "\uE000", DONE = "\uE001";                             // around the number of something that was taken out
  const HELD = /\uE000(\d+)\uE001/;

  // Where `mark` closes, from `from` and before `to`: the first one outside braces, or else the first one. -1 if there is none.
  function closing(text, from, to, mark) {
    let first = -1;
    for (let k = from, depth = 0; k < to; k++) {
      const c = text[k];
      if (c === "\\" && !text.startsWith(mark, k)) k++;
      else if (text.startsWith(mark, k)) { if (depth <= 0) return k; if (first < 0) first = k; }
      else if (c === "{") depth++;
      else if (c === "}") depth--;
    }
    return first;
  }

  // Are the words between two dollars a formula, or is it "$5 and $10"?
  function isFormula(s, next) {
    if (!s.trim() || s.includes("`")) return false;
    if (/^\d/.test(s) && /\d/.test(next)) return false;
    const head = /^\s/.test(s), tail = /\s$/.test(s);
    if (!head && !tail) return true;
    if (/[\\^_]/.test(s)) return true;
    return head && tail && !/[A-Za-z]{2}/.test(s);
  }

  function lift(text) {
    const held = [];
    const hold = (kind, body) => HOLD + (held.push({ kind, body }) - 1) + DONE;
    let out = "", at = 0, edge = -1;
    // Nothing but a display runs past the end of its paragraph.
    const bound = (k) => {
      if (k >= edge) { const hit = /\n[ \t>]*\n/g; hit.lastIndex = k; const found = hit.exec(text); edge = found ? found.index : text.length; }
      return edge;
    };
    const lineStart = (k) => text.lastIndexOf("\n", k - 1) + 1;
    const unquote = (k, s) => (/^\s*>/.test(text.slice(lineStart(k), k)) ? s.replace(/\n[ \t]*(?:>[ \t]?)+/g, "\n") : s);
    // Does a formula that starts at k and holds s leave its table row, heading or list item?
    const leaves = (k, s) => {
      if (!s.includes("\n")) return false;
      const line = /^([ \t>]*)(\||#{1,6}\s|(?:[-*+]|\d{1,9}[.)])\s)?/.exec(text.slice(lineStart(k), k + 1));
      if (!line[2]) return false;
      if (/^[|#]/.test(line[2])) return true;
      return s.split("\n").slice(1).some((l) => { const it = /^([ \t>]*)(?:[-*+]|\d{1,9}[.)])\s/.exec(l); return it && it[1].length <= line[1].length; });
    };
    const special = /[\\`$~]/g;

    while (at < text.length) {
      special.lastIndex = at;
      const hit = special.exec(text);
      if (!hit) { out += text.slice(at); break; }
      out += text.slice(at, hit.index);
      at = hit.index;
      const c = text[at], begins = /^[ \t>]*$/.test(text.slice(lineStart(at), at));

      if (c === "`" || c === "~") {
        const run = /^(`+|~+)/.exec(text.slice(at, at + 80))[0];
        const rest = text.indexOf("\n", at) < 0 ? text.length : text.indexOf("\n", at);
        if (begins && run.length > 2 && !text.slice(at + run.length, rest).includes("`")) {
          // A block of code: to the line that closes it, or to the end.
          const indent = at - lineStart(at), close = new RegExp("\\n[ \\t>]*" + c + "{" + run.length + ",}[ \\t]*(?=\\n|$)", "g");
          close.lastIndex = rest;
          const end = close.exec(text);
          const body = unquote(at, text.slice(rest, end ? end.index : text.length)).replace(new RegExp("\\n[ \\t]{0," + indent + "}", "g"), "\n");
          out += hold("pre", body.replace(/^\n/, ""));
          at = end ? end.index + end[0].length : text.length;
          continue;
        }
        let close = -1;
        if (c === "`") {
          const same = /`+/g;
          same.lastIndex = at + run.length;
          for (let q; (q = same.exec(text)) && q.index < bound(at);) if (q[0].length === run.length) { close = q.index; break; }
        }
        if (close < 0) { out += run; at += run.length; continue; }
        out += hold("code", text.slice(at + run.length, close).replace(/\s+/g, " ").replace(/^ (.*[^ ].*) $/, "$1"));
        at = close + run.length;
        continue;
      }

      const two = text.slice(at, at + 2);
      if (two === "$$" || (two === "\\[" && begins)) {
        const mark = two === "$$" ? "$$" : "\\]";
        const own = /^\s*\n/.test(text.slice(at + 2, at + 40));        // on a line of its own: blank lines are allowed inside
        const end = closing(text, at + 2, own ? text.length : bound(at), mark);
        if (end >= 0 && text.slice(at + 2, end).trim()) { out += hold("display", unquote(at, text.slice(at + 2, end))); at = end + 2; continue; }
        out += two;
        at += 2;
        continue;
      }
      if (c === "$" || two === "\\(") {
        const mark = c === "$" ? "$" : "\\)", from = at + mark.length, end = closing(text, from, bound(at), mark);
        const body = end < 0 ? "" : text.slice(from, end);
        if (end >= 0 && !leaves(at, body) && (c === "$" ? isFormula(body, text[end + 1] || "") : body.trim())) {
          out += hold("maths", unquote(at, body));
          at = end + mark.length;
          continue;
        }
        out += c === "$" ? c : two;
        at += c === "$" ? 1 : 2;
        continue;
      }
      out += two;                                                      // a backslash and the character it protects
      at += 2;
    }
    return { text: out, held };
  }

  // -------------------------------------------------------------------------- markdown: inside a line

  const SPAN = /\uE000(\d+)\uE001|\\([!-/:-@[-`{-~])|(\*+)|!?\[((?:[^[\]\\]|\\[^])*)\]\(([^()\s]*(?:\([^()\s]*\)[^()\s]*)*)(?:\s+"[^"]*")?\)|( {2,}|\\)?\n[ \t]*/g;

  function spans(text, held, cell) {
    const bits = [];
    const say = (s) => { if (s) { if (typeof bits[bits.length - 1] === "string") bits[bits.length - 1] += s; else bits.push(s); } };
    const re = new RegExp(SPAN.source, "g");
    let at = 0;
    for (let hit; (hit = re.exec(text));) {
      const [all, index, plain, stars, label, target] = hit;
      if (label !== undefined && !(/[/.:#]/.test(target) && !/^[\d.,+-]+$/.test(target) && !/[\p{L}\p{N}]/u.test(text[hit.index - 1] || ""))) {
        say(text.slice(at, hit.index + 1));                            // x[n](t) is not a link
        at = re.lastIndex = hit.index + 1;
        continue;
      }
      say(text.slice(at, hit.index));
      at = re.lastIndex;
      if (index !== undefined) {
        const item = held[index], body = cell && item ? item.body.replace(/\\\|/g, "|") : item && item.body;
        if (!item) say(all);
        else if (item.kind === "code" || item.kind === "pre") bits.push(el("code", {}, [body]));
        else bits.push(maths(body, item.kind === "display" ? "big" : "inline"));
      } else if (plain !== undefined) say(plain);
      else if (stars && stars.length > 3) say(stars);
      else if (stars) {
        const b = text[hit.index - 1] || " ", a = text[at] || " ";
        const blank = (c) => /\s/.test(c), sign = (c) => /[\p{P}\p{S}]/u.test(c), word = (c) => /[\p{L}\p{N}]/u.test(c);
        // One star is also a sign: x*(t) and 2*3 stay as they are. Two stars are always meant.
        const strict = stars.length === 1;
        bits.push({ run: stars.length, opens: !blank(a) && !(strict && (word(b) && (word(a) || sign(a)))),
          closes: !blank(b) && !(strict && sign(b) && word(a)) });
      } else if (label !== undefined) bits.push(...spans(label, held, cell));
      else if (hit[6]) bits.push(el("br"));
      else say(" ");
    }
    say(text.slice(at));
    return emphasis(bits);
  }

  // Pair the runs of stars: ** is strong, * is em. A run with no partner is stars again.
  function emphasis(bits) {
    for (let c = 0; c < bits.length && bits.length < 2000; c++) {
      const b = bits[c];
      if (!b.run || !b.closes) continue;
      let o = c - 1;
      for (; o >= 0; o--) {
        const a = bits[o];
        if (a.run && a.opens && !((a.closes || b.opens) && (a.run + b.run) % 3 === 0 && (a.run % 3 || b.run % 3))) break;
      }
      if (o < 0) continue;
      const a = bits[o], n = a.run > 1 && b.run > 1 ? 2 : 1;
      const node = el(n === 2 ? "strong" : "em", {}, settle(bits.slice(o + 1, c)));
      a.run -= n; b.run -= n;
      bits.splice(o + 1, c - o - 1, node);
      c = o + 1;                                                       // look at what is left of the closing run again
    }
    return settle(bits);
  }
  function settle(bits) {
    const out = [];
    for (const b of bits) {
      const x = typeof b === "string" || b.tag ? b : "*".repeat(b.run);
      if (typeof x === "string" && typeof out[out.length - 1] === "string") out[out.length - 1] += x;
      else if (x) out.push(x);
    }
    return out;
  }

  // -------------------------------------------------------------------------- markdown: blocks

  const HEAD = /^ {0,3}(#{1,6})\s+(.*?)(?:\s+#+)?\s*$/;
  const RULE = /^ {0,3}(?:(?:-[ \t]*){3,}|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,})$/;
  const QUOTE = /^ {0,3}> ?/;
  const ITEM = /^( *)([-*+]|\d{1,9}[.)])( +|$)/;
  const DIVIDER = /^ *\|?(?: *:?-+:? *\|)*(?: *:?-+:? *)?$/;
  const indentOf = (line) => /^ */.exec(line)[0].length;

  function row(line) {
    const cells = line.trim().replace(/^\|/, "").replace(/(^|[^\\])\|$/, "$1").split(/(?<!\\)\|/);
    return cells.map((c) => c.trim());
  }
  const isTable = (lines, i) => i + 1 < lines.length && lines[i].includes("|") && lines[i + 1].includes("|") && lines[i + 1].includes("-") && DIVIDER.test(lines[i + 1]);

  // Does this line end the paragraph above it?
  function starts(lines, i) {
    const line = lines[i], item = ITEM.exec(line);
    if (item && line.length > item[0].length) return !/\d/.test(item[2]) || /^1[.)]$/.test(item[2]);
    return HEAD.test(line) || RULE.test(line) || QUOTE.test(line) || isTable(lines, i);
  }

  function blocks(lines, held, deep) {
    const out = [];
    let i = 0;
    while (i < lines.length) {
      const line = lines[i], head = HEAD.exec(line);
      if (!line.trim()) { i++; continue; }
      if (deep > 20) {                                                 // quotes in quotes in quotes: no one wrote this by hand
        out.push(...paragraph(lines.slice(i).join("\n"), held));
        break;
      }
      if (head) {                                                      // the page has its own h1 and h2
        out.push(el(head[1].length < 4 ? "h3" : "h4", {}, spans(head[2], held)));
        i++;
      } else if (RULE.test(line)) {
        out.push(el("hr"));
        i++;
      } else if (QUOTE.test(line)) {
        const body = [];
        for (; i < lines.length && lines[i].trim(); i++) {
          if (QUOTE.test(lines[i])) body.push(lines[i].replace(QUOTE, ""));
          else if (body[body.length - 1].trim() && !starts(lines, i)) body.push(lines[i]);
          else break;
        }
        out.push(el("blockquote", {}, blocks(body, held, deep + 1)));
      } else if (ITEM.test(line)) {
        const got = list(lines, i, held, deep);
        out.push(got.node);
        i = got.next;
      } else if (isTable(lines, i)) {
        const sides = row(lines[i + 1]).map((c) => (/^:.*:$/.test(c) ? "center" : /:$/.test(c) ? "right" : ""));
        const make = (tag, text) => {
          let cells = row(text);
          const n = sides.length;
          if (cells.length > n) cells = cells.slice(0, n - 1).concat(cells.slice(n - 1).join("|"));      // a bar too many: keep the words
          while (cells.length < n) cells.push("");
          return el("tr", {}, cells.map((c, k) => el(tag, sides[k] ? { style: "text-align:" + sides[k] } : {}, spans(c.replace(/\\\|/g, "|"), held, true))));
        };
        const top = make("th", line), body = [];
        for (i += 2; i < lines.length && lines[i].includes("|"); i++) body.push(make("td", lines[i]));
        out.push(el("table", {}, [el("thead", {}, [top])].concat(body.length ? el("tbody", {}, body) : [])));
      } else {
        const text = [line];
        for (i++; i < lines.length && lines[i].trim() && !starts(lines, i); i++) text.push(lines[i]);
        out.push(...paragraph(text.map((l) => l.replace(/^ +/, "")).join("\n"), held));
      }
    }
    return out;
  }

  function list(lines, i, held, deep) {
    const first = ITEM.exec(lines[i]), numbered = /\d/.test(first[2]), kind = first[2].slice(-1);
    const same = (line) => { const it = ITEM.exec(line); return it && /\d/.test(it[2]) === numbered && it[2].slice(-1) === kind && !RULE.test(line) ? it : null; };
    const items = [];
    let loose = false, it;
    while (i < lines.length && (it = same(lines[i])) && it[1].length < first[1].length + 2) {
      const pad = it[3].length > 4 || !it[3] ? 1 : it[3].length, indent = it[1].length + it[2].length + pad;
      const body = [lines[i].slice(indent)];
      for (i++; i < lines.length;) {
        const line = lines[i];
        if (!line.trim()) {
          let k = i;
          while (k < lines.length && !lines[k].trim()) k++;
          if (k < lines.length && indentOf(lines[k]) >= indent) { body.push(""); i = k; loose = true; continue; }
          break;
        }
        const nested = ITEM.test(line) && indentOf(line) >= it[1].length + 2;       // two spaces are enough to nest under "1."
        if (indentOf(line) >= indent || nested) body.push(line.slice(Math.min(indentOf(line), indent)));
        else if (body[body.length - 1].trim() && !ITEM.test(line) && !starts(lines, i)) body.push(line);
        else break;
        i++;
      }
      items.push(body);
      let k = i;
      while (k < lines.length && !lines[k].trim()) k++;
      if (k > i && k < lines.length && same(lines[k]) && indentOf(lines[k]) < indent) { i = k; loose = true; }
    }
    const kids = items.map((body) => el("li", {}, blocks(body, held, deep + 1).reduce((all, b) => all.concat(b.tag === "p" && !loose ? b.kids : [b]), [])));
    const start = numbered ? parseInt(first[2], 10) : 1;
    return { node: el(numbered ? "ol" : "ul", start !== 1 ? { start: String(start) } : {}, kids), next: i };
  }

  // One paragraph. A display or a block of code stands on its own, so it cuts the paragraph in two.
  function paragraph(text, held) {
    const out = [], parts = text.split(HELD);                          // text, number, text, number, ... text
    let run = "";
    const flush = () => { const s = run.trim(); if (s) out.push(el("p", {}, spans(s, held))); run = ""; };
    for (let k = 0; k < parts.length; k++) {
      const item = k % 2 ? held[parts[k]] : null;
      if (item && item.kind === "display") {
        flush();
        let body = item.body;
        const stop = /^\s*([.,;:])(?=\s|$)/.exec(parts[k + 1] || "");  // a full stop after the formula belongs to it
        if (stop) { body += stop[1]; parts[k + 1] = parts[k + 1].slice(stop[0].length); }
        out.push(el("div", { class: "tex-display" }, [maths(body, "block")]));
      } else if (item && item.kind === "pre") {
        flush();
        out.push(el("pre", {}, [el("code", {}, [item.body])]));
      } else run += k % 2 ? HOLD + parts[k] + DONE : parts[k];
    }
    flush();
    return out;
  }

  // -------------------------------------------------------------------------- what the page uses

  const clean = (text) => String(text === null || text === undefined ? "" : text).replace(/\r\n?/g, "\n").replace(/\t/g, "    ").replace(/[\0\uE000\uE001]/g, "\uFFFD");

  function tree(markdown) {
    const { text, held } = lift(clean(markdown));
    return blocks(text.split("\n"), held, 0);
  }
  function inlineTree(text) {
    const lifted = lift(clean(text).trim());
    return spans(lifted.text, lifted.held);
  }

  const escape = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  function html(node) {
    if (Array.isArray(node)) return node.map(html).join("");
    if (typeof node === "string") return escape(node);
    const attrs = Object.keys(node.attrs).map((k) => " " + k + '="' + escape(node.attrs[k]) + '"').join("");
    return "<" + node.tag + attrs + ">" + (/^(br|hr)$/.test(node.tag) ? "" : html(node.kids) + "</" + node.tag + ">");
  }

  function build(nodes) {
    const box = document.createDocumentFragment();
    for (const node of nodes) box.appendChild(typeof node === "string" ? document.createTextNode(node) : element(node));
    return box;
  }
  function element(node) {
    const e = node.math ? document.createElementNS(MATHML, node.tag) : document.createElement(node.tag);
    for (const k of Object.keys(node.attrs)) e.setAttribute(k, node.attrs[k]);
    for (const kid of node.kids) e.appendChild(typeof kid === "string" ? document.createTextNode(kid) : element(kid));
    return e;
  }

  function unknownIn(markdown) {
    const found = new Set();
    (function walk(nodes) {
      for (const n of nodes) if (typeof n !== "string") { if (n.math && n.attrs.class === "unknown") found.add(n.kids[0]); walk(n.kids); }
    })(tree(markdown));
    return Array.from(found);
  }

  const css = `
  math { font-family: "STIX Two Math", "Cambria Math", "Latin Modern Math", math; font-size: 1.05em; }
  mtext { font-family: var(--serif, "Iowan Old Style", Palatino, Georgia, serif); font-size: 0.95em; }
  mtext.unknown { font-family: var(--mono, ui-monospace, Menlo, monospace); font-size: 0.8em; color: var(--accent, #c2410c); }
  .tex-display { margin: 0.9em 0; padding: 0.1em 0; overflow-x: auto; overflow-y: hidden; }
  .tex-mark { font-family: "STIX Two Text", "Iowan Old Style", Palatino, Georgia, serif; }
  .tex-vec { font-size: 0.6em; }
  .tex-prime { font-size: 1.3em; }
  .tex-over { border-top: 0.065em solid; padding-top: 0.12em; }
  .tex-under { border-bottom: 0.065em solid; padding-bottom: 0.14em; }
  .tex-box { border: 0.06em solid; padding: 0.3em 0.4em; }
  .tex-cancel { background: linear-gradient(to bottom right, transparent calc(50% - 0.05em), currentColor calc(50% - 0.03em), currentColor calc(50% + 0.03em), transparent calc(50% + 0.05em)); }
  .tex-bcancel { background: linear-gradient(to top right, transparent calc(50% - 0.05em), currentColor calc(50% - 0.03em), currentColor calc(50% + 0.03em), transparent calc(50% + 0.05em)); }
  .tex-strike { background: linear-gradient(transparent calc(55% - 0.03em), currentColor calc(55% - 0.03em), currentColor calc(55% + 0.03em), transparent calc(55% + 0.03em)); }
  .tex-bold { font-weight: 700; }
  .tex-italic { font-style: italic; }
  .tex-mono { font-family: var(--mono, ui-monospace, Menlo, monospace); }
  .tex-table mtd { padding: 0.2em 0.5em; }
  .tex-table mtd:first-child { padding-left: 0.1em; }
  .tex-table mtd:last-child { padding-right: 0.1em; }
  .tex-aligned mtd, .tex-gathered mtd, .tex-stack mtd { padding: 0.3em 0; }
  .tex-stack mtd { padding: 0.05em 0; }
  .tex-small mtd { padding: 0.1em 0.35em; }
  .tex-cases mtd + mtd { padding-left: 0.8em; }
  mtd.tex-gap { padding-left: 2em; }
  mtd.tex-bar { border-left: 0.06em solid; }
  mtd.tex-endbar { border-right: 0.06em solid; }
  mtd.tex-line { border-top: 0.06em solid; }
  mtd.tex-endline { border-bottom: 0.06em solid; }
  mtd.tex-l { text-align: left; }
  mtd.tex-r { text-align: right; }
  `;

  return { tree, inlineTree, html, css, unknown: unknownIn, render: (markdown) => build(tree(markdown)), inline: (text) => build(inlineTree(text)) };
})();
if (typeof module !== "undefined" && module.exports) module.exports = Maths;

# Plan: A linear program and its shadow prices

```json plan
{
  "id": "linear-program",
  "title": "A linear program and its shadow prices",
  "status": "built",
  "kind": "tool",
  "courses": ["EECS 127"],
  "topics": ["linear-program", "polyhedron-vertex", "shadow-price", "complementary-slackness"],
  "prerequisites": ["level-sets", "hyperplane-halfspace", "dot-product"],
  "size": "M",
  "tool": "maths/optimization/linear-program.html",
  "checks": "plans/checks/linear-program.py"
}
```

## Concept

A linear program has a best plan in a corner of its region, which has flat walls. The walls that meet there are the limits that hold it back, and the shadow price of each says what one more unit of that limit
would be worth. A wall that is not touched has the price zero.

## Picture

A workshop makes x₁ amplifiers and x₂ power supplies a day, for short "supplies". Three machines limit it. An amplifier takes 1 h of winding, 1 h of soldering and 2 h of testing. A supply takes 2 h, 1 h and 1 h. The machines have b = [b₁, b₂, b₃] hours
a day, in the order winding, soldering, testing, which are the machines 0, 1 and 2 in the code. An amplifier earns c₁ dollars and a supply c₂, written c = [c₁, c₂]. A plan is x = [x₁, x₂], and it need not be whole: half an amplifier is finished tomorrow.

Layout, from top to bottom inside `main`: the title, the lede, a `.pair` with figure 1 (`floor`) on the left and figure 2 (`rays`) on the right, one `.controls` row with the reset button, a `.bench` with figure 3 (`gain`) on the left and the three cards, one above the other, on the right,
then the `.notes` section. The tool's own CSS sets `margin-top: 0` on that `.pair` and `margin-top: 28px` on that `.bench`, and puts the `.bench` in one column on screens up to 1000 px wide.

**Common to all figures.** A label is 16 px italic serif with a 4 px `--surface` outline behind the letters. The place given for a text is the start, the middle or the end of its baseline, as the text says. Labels are drawn after everything else except the transparent handles. Axis numbers and axis titles are 10 px `--mono` in `--ink-3`. What falls outside a viewBox is cut off. On a screen up to 560 px wide,
labels are 21 px in figures 1 and 2 and 22 px in figure 3, and axis numbers and titles are 14 px in figures 1 and 2 and 18 px in figure 3. "An arrow from P to Q" is a line from P that stops 0.8h before Q, and a filled triangle with its tip at Q, the length h and the half width 0.45h, with h = 10 px or the length of the arrow
if that is less. An arrow shorter than 2 px is not drawn. One machine is the picked one: `pick`, 0, 1 or 2. Its handles are filled with its color. The handles of the other two are filled with `--surface`. Every machine handle is a circle of radius 7 px, outlined 2.4 px in the machine's color. The transparent circles over the handles have the template's class `handle`. On a screen up to 560 px wide their radius is 21 px in figures 1 and 2 and 26 px in figure 3, in place of 17 px, so that a finger finds them.

**Figure 1, `floor`, viewBox 520 by 420.** The plans. The point [x₁, x₂] is at (44 + 56x₁, 384 − 56x₂). Things marked "clipped" are cut off outside x = 44 to 508, y = 20 to 384. With found = `best(c, b)` and m = `middle(found.points)`, in this order:
- Upright lines at x₁ = 0 to 8 from x₂ = 0 to 6.5, and lines across at x₂ = 0 to 6 from x₁ = 0 to 8.3, 1 px, in `--grid`, and in `--ink-3` for the two axes.
- The region: the polygon through `corners(b)`, filled with `--ink` at opacity 0.06.
- Clipped: for each machine i, its wall: with [p, q] = `ends(MATHS.USE[i], b[i])`, a line from [0, q] to [p, 0] in its color, 1.4 px, opacity 0.55. Over it, 3 px at full opacity, the piece between the first and the last of the corners whose `left(b, corner)[i]` is 0, when there are at least two of them.
- Clipped: lines of equal profit in `--c4`. For k = 1 to 4, with [p, q] = `ends(c, found.profit·k/4)`, a line from [0, q] to [p, 0]. The fourth goes through the best plan: 1.8 px, dashed (7 4). The other three: 1 px, opacity 0.45.
- When found.points has two points: a line of 6 px between them in `--c4`, opacity 0.45, round ends.
- The way to more profit: an arrow of 2 px in `--c4` from m, 46 px long, in the direction of c: on the screen (c₁, −c₂) divided by its length.
- The three machine handles, at `grip(i, b[i])`.
- The best plans: a dot of radius 6 px in `--c4` at each of found.points. It comes after the handles, so that it still shows inside the ring when a handle stands in the best corner.
- Last of all, after the labels: over each machine handle a transparent circle of radius 17 px, which takes the focus.
- Numbers for x₁ at y = 398: 0 to 8, centered. Numbers for x₂ ending at x = 36, 3 px under their line: 1 to 6. "x₁, amplifiers a day" ends at x = 508, y = 415. "x₂, supplies a day" starts at x = 12, y = 12.
- Labels: "winding" in `--c1`, starting 11 px right of its handle and 10 px above it. "soldering" in `--c2`, 13 px right and 8 px above. "testing" in `--c3`, 14 px right and 3 px under.

**Figure 2, `rays`, viewBox 520 by 420.** What a product earns, and what its hours are worth. Across: dollars per amplifier, at x = 44 + 6 × dollars. Up: dollars per supply, at y = 384 − 6 × dollars. Things marked "clipped" are cut off outside x = 44 to 512, y = 20 to 384. In this order:
- Upright lines at $0 to $70 from y = 20 to 384, and lines across at $0 to $60 from x = 44 to 512, every $10, 1 px, in `--grid`, and in `--ink-3` at $0.
- Clipped: the wedge. When `wedge(c, b)` is not `null`, with [u, v] = `wedge(c, b)`: the triangle with the corners [0, 0], 300u and 300v, filled with `--c4` at opacity 0.09.
- Clipped: for each machine i a ray from [0, 0] to 200 times `MATHS.USE[i]`, in its color, 1.4 px. Its opacity is 0.55 when at least one of `corners(b)` has `left(b, corner)[i]` equal to 0. Otherwise it is 0.2 and the ray is dashed (3 5): that wall does not touch the region.
- Clipped: the prices. With w = `split(c, b)`, start at P = [0, 0]. For i = 0, 1, 2, when w[i] is above 0: an arrow of 6 px in the machine's color from P to P + w[i] times `MATHS.USE[i]`, which becomes the new P. When P is then further than 10⁻⁶ from c: an arrow of 2 px in `--ink-2` from P to c.
- The profit: an arrow of 2 px in `--c4` from [0, 0] to c, a dot of radius 7 px in `--c4` at c, and over it a transparent circle of radius 17 px: the handle.
- Numbers for the amplifier at y = 398: "$0" to "$70", every $10, centered. Numbers for the supply ending at x = 36, 3 px under their line: "$10" to "$50", which is as far as the handle goes. "$ per amplifier" ends at x = 512, y = 415. "$ per supply" starts at x = 12, y = 12.
- Labels: "winding" in `--c1`, ending at [27, 56]. "soldering" in `--c2`, ending at [54, 56]. "testing" in `--c3`, starting at [63, 28]. "profit" in `--c4`, starting 14 px right of the dot and 8 px above it.

**Figure 3, `gain`, viewBox 640 by 326.** The best profit against the hours of one machine, with the other two held. Across: hours a day from 0 to 14, at x = 56 + 40h. Up: dollars a day from 0 to 450, at y = 276 − 0.56 × dollars. In this order:
- Lines across from x = 56 to 616 at $0, $100, $200, $300 and $400, 1 px, in `--grid`, and in `--ink-3` at $0. Their numbers "$0" to "$400" end at x = 48, 3 px under the line.
- A line across at found.profit from x = 56 to 616 in `--c4`, 1 px, dotted (2 4).
- For each machine a line through the points of `curve(c, b, i, 14)` in its color, the picked one last. The picked one: 2.6 px. The others: 1.8 px, opacity 0.6.
- The price line of the picked machine, 1.4 px, dashed (4 4), in its color: with p = `prices(c, b, 14)[pick]`, from its dot to h = 14 with the slope p.more, and from its dot back to h = 0 with the slope p.less.
- The three machine handles at (b[i], found.profit), the picked one last, and over each a transparent circle of radius 17 px. A press takes the machine whose dot is nearest to the pointer. When two are equally near, to within half a px, it takes the picked one, and when neither is picked the later one.
- Numbers for the hours at y = 294: 0 to 14, every 2 h, centered. "hours a day" ends at x = 616, y = 317. "best profit a day" starts at x = 12, y = 18.
- Label: the name of the picked machine in its color. It starts 12 px right of its dot and 24 px under it, or 14 px above it when found.profit is $70 or less.

**How numbers are written.** Dollars have two decimals: "$22.50". An exact 0 is "$0". c₁ and c₂ are whole and have none: "$30". The hours a machine has: one decimal, "10.0 h". The hours up to which a price holds: two decimals, "7.00 h". Hours left over: two decimals, an exact 0 is "0 h". Amounts made: two decimals, an exact 0 is "0". A price from `prices` or `split` below 10⁻⁷ counts as an exact 0. In the second decimal an exact half goes up: 1.325 h is "1.33 h".

**Live lines.** Each caption starts with its numbers, 12.5 px `--mono`, above the caption's text.
- Figure 1, in `--c4`: "best plan: $220.00 a day".
- Figure 2, two lines: "amplifier: earns $30, its hours are worth $30.00" and "supply: earns $40, its hours are worth $40.00", from `worth(split(c, b))`, with "earns $30" and "earns $40" in `--c4`. When the hours are worth more than 10⁻⁷ above what the product earns, the line ends with ", so none is made". The two lines always take the height of their longest words, so that no figure moves under the pointer when one of them breaks.
- Figure 3, in the color of the picked machine, with p as above: "soldering, 6.0 h: $20.00 for each extra hour, up to 7.00 h". When p.until is `null` the end is ", as far as this figure goes". When p.more is 0 the line is "testing, 11.0 h: an extra hour is worth $0". When p.less is more than 10⁻⁷ above p.more, ", an hour less costs at least $20.00"
  is added at the end. It is "at least" because the curve only gets steeper on the way down.

**The three cards,** each with an `h2` and a rule above it. Big lines are 26 px `--serif`, lines of numbers 13 px `--mono`, sentences 15 px `--serif` in `--ink-2`.
- "the best day": the big line "$220.00 a day" in `--c4`. Then a line of numbers: "2.00 amplifiers, 4.00 supplies". When there are two best points it is "from 2.00 amplifiers, 4.00 supplies to 5.00 amplifiers, 1.00 supplies", the point with fewer amplifiers first. Then a sentence, with the names of the machines in `touching(b, m)`, in
  their order, the first with a capital letter:
  - Two best points: "A tie. Every plan on the edge of soldering earns this, both ends included."
  - x₁ is 0: "Winding is used up, and only supplies are made." x₂ is 0: "Testing is used up, and only amplifiers are made." With two names: "Winding and soldering are used up, and only supplies are made." With three: "Winding, soldering and testing are used up, and only supplies are made."
  - Otherwise: "Winding and soldering are used up. Their walls meet in this corner." With three names: "Winding, soldering and testing are used up. Their walls meet in this corner."
- "the hours and their prices": a table, 12 px `--mono`, the full width of the card, in a box that scrolls sideways if the table does not fit, all columns but the first aligned right. Head, 10 px in `--ink-3`: nothing, "per amplifier", "per supply", "has", "left over", "price per h". A head of more than one word breaks after its first word, and a number never breaks. On a screen up to 560 px wide the table is 11 px and its head 9 px. One row for each machine, in its color: "winding", "1 h", "2 h", "10.0 h", "0 h", "$10.00".
  The hours left over are `left(b, m)`. The price is p.more. When p.less is more than 10⁻⁷ above it, a second line in the same cell says "or $16.67". Under the table one sentence:
  - When some p.less is more than 10⁻⁷ above its p.more: "More walls meet here than it takes to make a corner, so a price depends on the direction. The first number is for a little more time, the second for a little less."
  - When there are two best points: "The hours left over are for the plan in the middle of the edge. In every row, the hours left over or the price is zero."
  - Otherwise: "In every row, the hours left over or the price is zero."
- "all hours at their prices": a line of numbers "10.0 h × $10.00/h + 6.0 h × $20.00/h + 11.0 h × $0/h = $220.00", which may break before a "+" or the "=", with w = `split(c, b)` and the sum `value(b, w)`, each product in the color of its machine and the sum in `--c4`. Then a sentence: "At these prices, all the hours of the day are worth exactly the best profit." When some p.less is more than 10⁻⁷ above its p.more it is "Several lists of prices fit this corner. This is one of them. With each of them, all the hours of the day are worth exactly the best profit." When a price is not a whole number of cents, this is added: "The prices are shown to the cent, and the sum uses them unrounded."

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| winding: its hours, its wall, its price | b₁ | `--c1` |
| soldering: its hours, its wall, its price | b₂ | `--c2` |
| testing: its hours, its wall, its price | b₃ | `--c3` |
| profit: per product, and of the day | c, $ | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| winding, soldering, testing | three draggable handles in figure 1, and the same three in figure 3 | the hours a day of each machine, in h | 2 to 12 each | 0.1 | 10, 6, 11 | right and up: 0.1 more; left and down: 0.1 less; Page Up and Page Down: 1 more and 1 less; Home: 2; End: 12 |
| profit | draggable handle in figure 2 | what an amplifier and a supply earn, in $ | 5 to 50 each | 1 | 30 and 40 | right and left: the amplifier by 1; up and down: the supply by 1 |
| reset | button | | | | | Enter |

- Dragging a handle in figure 1 moves its wall so that it goes through the pointer: b[i] becomes `hours(p)[i]` with p the pointer's place in the plane. The handle itself stays on its line from the origin. In figure 3 b[i] becomes the pointer's hours, (X − 56)/40. In figure 2 c becomes the pointer's place. Every value is rounded to its step when it is set, hours as `Math.round(10 * v) / 10`, and held in its range.
- Pressing a handle without moving the pointer changes no value, so that a click can give it the focus. Only the first button drags. A drag ends when the button is up, also when the page never saw it go up.
- On a touch screen a finger on a handle drags it, and a finger anywhere else on a figure scrolls the page. For this the tool's CSS sets `touch-action: manipulation` on the figures, and each handle prevents the default of `touchstart`, with a listener that is not passive.
- A machine becomes the picked one as soon as one of its handles gets the focus, by pointer or by keyboard. At the start soldering is picked. Nothing has the focus then.
- Each handle has `role="slider"` and `tabindex="0"`. A machine handle has `aria-label` "Winding, hours a day", and the same with "Soldering" and "Testing", `aria-valuemin` 2, `aria-valuemax` 12, `aria-valuenow`, and `aria-valuetext` such as "10.0 hours". The profit handle has `aria-label` "Profit per amplifier and per supply", `aria-valuemin` 5, `aria-valuemax` 50, `aria-valuenow` c₁, and
  `aria-valuetext` such as "$30 per amplifier, $40 per supply".
- What moves when each control changes: the hours of a machine move its wall, the region, the best plan, its own dot along its own curve in figure 3, the curves of the other two, and the prices. Its own curve stays. The profit turns the lines of figure 1, moves the arrows of figure 2 and changes all three curves, and moves the best plan only when its arrow leaves the
  wedge. Picking a machine changes the filled handles, and in figure 3 the price line, the thick curve, the label, the dot that lies on top and the live line.
- Reset: b = [10, 6, 11], c = [30, 40], soldering picked. When that is the state already, nothing is redrawn.
- Motion: nothing animates, so `prefers-reduced-motion` changes nothing. The page redraws at once when the state changes, and only then, with no `requestAnimationFrame`.
- From the console: `window.TOOL.state` is the object `{ c, b, pick }`, and `window.TOOL.set({ … })` changes the fields it is given and redraws.
- The one thing that should click: in figure 3, drag the dot of soldering to the right. It climbs its curve at $20 for each hour, and in figure 1 the best corner moves with the wall. At 7 h the curve goes flat, because now testing is what stops the plan, and the price of soldering is zero.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. b is a list of three hours a day, 0 or more, c a list of two profits in dollars per unit, above 0, x a plan [x₁, x₂] in units a day, w a list of three prices in dollars per hour, and i a machine, 0, 1 or 2. `MATHS` also carries the table
`USE = [[1, 2], [1, 1], [2, 1]]`: `USE[i]` is what machine i spends on an amplifier and on a supply, in h. Two hours, or two dollars, count as equal when they differ by less than 10⁻⁷. That margin is the constant `EPS` in the block, and it is the only approximation in it.

### `hours(x)`

- Returns: the hours that plan x takes on each machine, in h: [x₁ + 2x₂, x₁ + x₂, 2x₁ + x₂].
- Valid for: any x.
- Approximation: none.

### `left(b, x)`

- Returns: for each machine b[i] − `hours(x)`[i], in h, and an exact 0 when that is less than EPS in size.
- Sign convention: above zero is room left, below zero means that the plan is not allowed.
- Valid for: any x.
- Approximation: the margin EPS.

### `touching(b, x)`

- Returns: the list of the machines, in rising order, whose `left(b, x)` is 0.
- Valid for: any allowed x.
- Approximation: the margin EPS.

### `profit(c, x)`

- Returns: c₁x₁ + c₂x₂, in dollars a day.
- Valid for: any x.
- Approximation: none.

### `ends(a, h)`

- Returns: [h/a₁, h/a₂], where the line a₁x₁ + a₂x₂ = h meets the x₁ axis and the x₂ axis. For a = `USE[i]` and h in hours it is a wall, for a = c and h in dollars it is a line of equal profit.
- Valid for: a₁ and a₂ above 0.
- Approximation: none.

### `grip(i, h)`

- Returns: the point of the wall of machine i with h hours where its handle stands. It lies straight out from the origin in the direction (1, 6) for winding, (1, 1) for soldering and (6, 1) for testing: [h/13, 6h/13], [h/2, h/2] and [6h/13, h/13].
- Valid for: h of 0 or more.
- Approximation: none.

### `corners(b)`

- Returns: the corners of the region of allowed plans, a list of points: the origin first, then the others in the order of growing x₂ − x₁. That is once round the region.
- How: take the five lines `USE[i]` · x = b[i], x₁ = 0 and x₂ = 0. Cross every pair that is not parallel. Keep a crossing when x₁, x₂ and every number of b − `hours(x)` are at least −EPS. Replace a coordinate that is less than EPS in size by 0. Of points that agree within EPS in both coordinates keep one.
- Valid for: any b. With no hours at some machine the region is the origin alone.
- Approximation: the margin EPS.

### `best(c, b)`

- Returns: `{ profit, points }`: the largest `profit(c, x)` over `corners(b)`, in dollars a day, and the corners that reach it within EPS, in the order of `corners(b)`. There are one or two. When there are two, every plan on the edge between them is as good.
- Why corners are enough: a plan inside an edge is an average of the two ends, and so is its profit.
- Valid for: c₁ and c₂ above 0.
- Approximation: the margin EPS.

### `middle(points)`

- Returns: the average of the points, a plan [x₁, x₂] in units a day. For the two best points it is the plan in the middle of the best edge, and one point is its own middle.
- Valid for: one or two points.
- Approximation: none.

### `curve(c, b, i, top)`

- Returns: the best profit against the hours h of machine i, from 0 to top, with the hours of the other two held: a list of points [h, dollars a day], the first at h = 0 and the last at h = top, with one point at every bend and none between bends. Between the points the curve is straight.
- How: the curve can bend only where the wall of machine i passes through a corner of the region that the other two machines leave. So take 0, top, and `hours(v)`[i] for each v of `corners` with b[i] replaced by 1000. Drop what is not between 0 and top, sort, and of values closer than EPS keep the first. At each h the profit is `best` with b[i] = h. Then drop
  each point between two others where the slopes on its two sides differ by less than EPS.
- Valid for: top above 0.
- Approximation: the margin EPS.

### `prices(c, b, top)`

- Returns: for each machine `{ more, less, until }`. more is the slope of its `curve` just right of b[i], in dollars per hour: what an extra hour is worth. less is the slope just left of b[i]: the price on the way down. An hour less costs at least this much, since the curve only gets steeper there. until is the h of the first bend that is more than EPS to the right of b[i], or `null` when there is none before top.
- Which piece of the curve: for more, the piece from h₁ to h₂ with h₁ ≤ b[i] + EPS and h₂ > b[i] + EPS. For less, the piece with h₁ < b[i] − EPS and h₂ ≥ b[i] − EPS. A slope below EPS in size is an exact 0. The two are the same unless b[i] stands at a bend.
- In a problem this small the slope comes straight from the curve. When b[i] is larger than top, as in one of the check cases, take top = b[i] + 1 for that machine's curve, and until is then `null`.
- Sign convention: a price is never below zero, since more hours never hurt.
- Valid for: b[i] above 0.
- Approximation: the margin EPS.

### `split(c, b)`

- Returns: the prices [w₁, w₂, w₃] in dollars per hour that build the profit arrow in figure 2. Away from bends they are the numbers more of `prices`.
- How: take x = `middle(best(c, b).points)` and T = `touching(b, x)`, and start with three zeros. The rays of winding, soldering and testing have the slopes 2, 1 and ½. Let s = c₂/c₁, and let f and l be the first and the last machine in T.
  - s is at least the slope of f, less EPS: w[f] = c₂/`USE[f]`₂, and the others are 0.
  - Otherwise, s is at most the slope of l, plus EPS: w[l] = c₁/`USE[l]`₁, and the others are 0.
  - Otherwise: take the two neighbors i and j in the list T with s at most the slope of i and at least the slope of j, the first such pair, and solve w[i]·`USE[i]` + w[j]·`USE[j]` = c.
- Why it works: the profit of the plan is then exactly what its hours are worth, and no product earns more than its hours are worth. Two such sides that meet prove that the plan is best.
- Valid for: c₁ and c₂ above 0, and b above 0.
- Approximation: the margin EPS.

### `value(b, w)`

- Returns: b₁w₁ + b₂w₂ + b₃w₃, in dollars a day: all the hours at their prices.
- Valid for: any b and w.
- Approximation: none.

### `worth(w)`

- Returns: [w₁ + w₂ + 2w₃, 2w₁ + w₂ + w₃]: what the hours in one amplifier and in one supply are worth, in dollars per unit.
- Valid for: any w.
- Approximation: none.

### `wedge(c, b)`

- Returns: `[u, v]`, the two directions of the profit arrow between which the best corner stays best, the steeper one first, or `null` when `best(c, b)` has two points.
- Formula, with x the best corner and T = `touching(b, x)`: u = [0, 1] when x₁ is 0, and `USE` of the first machine in T otherwise. v = [1, 0] when x₂ is 0, and `USE` of the last machine in T otherwise.
- Valid for: c₁ and c₂ above 0, and b above 0.
- Approximation: the margin EPS.

## Check cases

Computed by `plans/checks/linear-program.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "ends", "args": [[1, 2], 10], "expect": [10, 5], "tol": 1e-09, "units": "units a day", "tag": "typical", "note": "winding, 10 h: enough for 10 amplifiers or for 5 supplies"},
  {"fn": "hours", "args": [[2, 4]], "expect": [10, 6, 8], "tol": 1e-09, "units": "h", "tag": "typical", "note": "2 amplifiers and 4 supplies take 10 h of winding, 6 h of soldering and 8 h of testing"},
  {"fn": "left", "args": [[10, 6, 11], [2, 4]], "expect": [0, 0, 3], "tol": 1e-09, "units": "h", "tag": "typical", "note": "at the best plan winding and soldering are used up, and testing has 3 h left over"},
  {"fn": "touching", "args": [[10, 6, 11], [2, 4]], "expect": [0, 1], "tol": 1e-09, "units": "machine numbers", "tag": "typical", "note": "winding (0) and soldering (1) are used up"},
  {"fn": "touching", "args": [[10, 7, 11], [4, 3]], "expect": [0, 1, 2], "tol": 1e-09, "units": "machine numbers", "tag": "other", "note": "three walls through one corner: all three machines are used up"},
  {"fn": "grip", "args": [0, 10], "expect": [0.7692307692307693, 4.615384615384615], "tol": 1e-09, "units": "units a day", "tag": "typical", "note": "where the handle of winding stands on its wall at 10 h"},
  {"fn": "grip", "args": [1, 6], "expect": [3.0, 3.0], "tol": 1e-09, "units": "units a day", "tag": "typical", "note": "the handle of soldering at 6 h: 3 amplifiers and 3 supplies"},
  {"fn": "grip", "args": [2, 11], "expect": [5.076923076923077, 0.8461538461538461], "tol": 1e-09, "units": "units a day", "tag": "other", "note": "the handle of testing at 11 h"},
  {"fn": "value", "args": [[10, 6, 11], [10, 20, 0]], "expect": 220, "tol": 1e-09, "units": "$ a day", "tag": "typical", "note": "all the hours at their prices: $220, the best profit"},
  {"fn": "profit", "args": [[30, 40], [2, 4]], "expect": 220, "tol": 1e-09, "units": "$ a day", "tag": "typical", "note": "2 amplifiers at $30 and 4 supplies at $40"},
  {"fn": "corners", "args": [[10, 6, 11]], "expect": [[0, 0], [5.5, 0], [5, 1], [2, 4], [0, 5]], "tol": 1e-09, "units": "units a day", "tag": "typical", "note": "the starting region: the origin, then round it with x₂ − x₁ growing"},
  {"fn": "corners", "args": [[12, 12, 12]], "expect": [[0, 0], [6, 0], [4, 4], [0, 6]], "tol": 1e-09, "units": "units a day", "tag": "other", "note": "so much soldering that it is no wall of the region at all"},
  {"fn": "corners", "args": [[10, 7, 11]], "expect": [[0, 0], [5.5, 0], [4, 3], [0, 5]], "tol": 1e-09, "units": "units a day", "tag": "other", "note": "soldering passes exactly through the corner of the other two, which is listed once"},
  {"fn": "corners", "args": [[0, 6, 11]], "expect": [[0, 0]], "tol": 1e-09, "units": "units a day", "tag": "limit-zero", "note": "no winding: nothing can be made, and the region is one point"},
  {"fn": "best", "args": [[30, 40], [10, 6, 11]], "expect": {"profit": 220, "points": [[2, 4]]}, "tol": 1e-09, "units": "$ a day", "tag": "typical", "note": "the starting plan: 2 amplifiers and 4 supplies, $220 a day"},
  {"fn": "best", "args": [[40, 40], [10, 6, 11]], "expect": {"profit": 240, "points": [[5, 1], [2, 4]]}, "tol": 1e-09, "units": "$ a day", "tag": "other", "note": "the profit line is parallel to the soldering wall: both ends of that edge are best"},
  {"fn": "best", "args": [[10, 45], [10, 6, 11]], "expect": {"profit": 225, "points": [[0, 5]]}, "tol": 1e-09, "units": "$ a day", "tag": "other", "note": "amplifiers earn too little: only supplies are made"},
  {"fn": "best", "args": [[30, 40], [10, 8, 11]], "expect": {"profit": 240, "points": [[4, 3]]}, "tol": 1e-09, "units": "$ a day", "tag": "breaks", "note": "2 h more soldering at $20 per h would be $260, but the price holds only up to 7 h: it is $240"},
  {"fn": "best", "args": [[30, 40], [10, 6, 1000]], "expect": {"profit": 220, "points": [[2, 4]]}, "tol": 1e-09, "units": "$ a day", "tag": "limit-infinity", "note": "any amount of testing: the plan does not change"},
  {"fn": "middle", "args": [[[5, 1], [2, 4]]], "expect": [3.5, 2.5], "tol": 1e-09, "units": "units a day", "tag": "typical", "note": "a tie: the plan in the middle of the best edge"},
  {"fn": "middle", "args": [[[2, 4]]], "expect": [2, 4], "tol": 1e-09, "units": "units a day", "tag": "other", "note": "one best corner is its own middle"},
  {"fn": "curve", "args": [[30, 40], [10, 6, 11], 1, 14], "expect": [[0, 0], [5, 200], [7, 240], [14, 240]], "tol": 1e-07, "units": "h and $ a day", "tag": "typical", "note": "best profit against the hours of soldering: $40 per h, then $20 per h from 5 h, then flat from 7 h"},
  {"fn": "curve", "args": [[30, 40], [10, 6, 11], 0, 14], "expect": [[0, 0], [5.5, 165], [7, 190], [12, 240], [14, 240]], "tol": 1e-07, "units": "h and $ a day", "tag": "other", "note": "the same for winding: it bends at 5.5, 7 and 12 h"},
  {"fn": "prices", "args": [[30, 40], [10, 6, 11], 14], "expect": [{"more": 10, "less": 10, "until": 12}, {"more": 20, "less": 20, "until": 7}, {"more": 0, "less": 0, "until": null}], "tol": 1e-07, "units": "$ per h", "tag": "typical", "note": "winding $10, soldering $20, testing nothing, and the hours up to which each price holds"},
  {"fn": "prices", "args": [[30, 40], [10, 7, 11], 14], "expect": [{"more": 10, "less": 16.666666666666668, "until": null}, {"more": 0, "less": 20, "until": null}, {"more": 0, "less": 6.666666666666667, "until": null}], "tol": 1e-07, "units": "$ per h", "tag": "breaks", "note": "three walls in one corner: one more hour of soldering is worth $0, one hour less costs $20"},
  {"fn": "prices", "args": [[10, 45], [10, 6, 11], 14], "expect": [{"more": 22.5, "less": 22.5, "until": 12}, {"more": 0, "less": 0, "until": null}, {"more": 0, "less": 0, "until": null}], "tol": 1e-07, "units": "$ per h", "tag": "other", "note": "only supplies are made, and only winding has a price"},
  {"fn": "prices", "args": [[30, 40], [10, 6, 1000], 14], "expect": [{"more": 10, "less": 10, "until": 12}, {"more": 20, "less": 20, "until": 10}, {"more": 0, "less": 0, "until": null}], "tol": 1e-07, "units": "$ per h", "tag": "limit-infinity", "note": "testing without end: its price is 0"},
  {"fn": "split", "args": [[30, 40], [10, 6, 11]], "expect": [10, 20, 0], "tol": 1e-09, "units": "$ per h", "tag": "typical", "note": "10 (1, 2) and 20 (1, 1) add up to the profit arrow (30, 40)"},
  {"fn": "split", "args": [[30, 40], [10, 7, 11]], "expect": [10, 20, 0], "tol": 1e-09, "units": "$ per h", "tag": "other", "note": "three walls in one corner: the two rays next to the arrow are used"},
  {"fn": "split", "args": [[10, 45], [10, 6, 11]], "expect": [22.5, 0, 0], "tol": 1e-09, "units": "$ per h", "tag": "other", "note": "above every ray: winding alone, priced so that a supply just pays for its hours"},
  {"fn": "split", "args": [[45, 10], [10, 6, 11]], "expect": [0, 0, 22.5], "tol": 1e-09, "units": "$ per h", "tag": "other", "note": "below every ray: testing alone, priced so that an amplifier just pays for its hours"},
  {"fn": "worth", "args": [[10, 20, 0]], "expect": [30, 40], "tol": 1e-09, "units": "$ per unit", "tag": "typical", "note": "what the hours in an amplifier and in a supply are worth: exactly what they earn"},
  {"fn": "worth", "args": [[22.5, 0, 0]], "expect": [22.5, 45], "tol": 1e-09, "units": "$ per unit", "tag": "sign", "note": "the hours in an amplifier are worth $22.50, more than the $10 it earns, so none is made"},
  {"fn": "wedge", "args": [[30, 40], [10, 6, 11]], "expect": [[1, 2], [1, 1]], "tol": 1e-09, "units": "h per unit", "tag": "typical", "note": "the corner stays best while the arrow is between the rays of winding and soldering"},
  {"fn": "wedge", "args": [[10, 45], [10, 6, 11]], "expect": [[0, 1], [1, 2]], "tol": 1e-09, "units": "h per unit", "tag": "other", "note": "only supplies: from straight up to the ray of winding"},
  {"fn": "wedge", "args": [[30, 40], [10, 7, 11]], "expect": [[1, 2], [2, 1]], "tol": 1e-09, "units": "h per unit", "tag": "other", "note": "three walls in one corner: from winding to testing"},
  {"fn": "wedge", "args": [[40, 40], [10, 6, 11]], "expect": null, "tol": 1e-09, "units": "", "tag": "other", "note": "a tie: there is no single best corner"}
]
```

## Misconceptions

- "Make as much as possible of what earns the most." What the tool shows instead: a supply earns $40 and an amplifier $30. Only supplies would be 5 a day, for $200. The best plan makes 2 amplifiers and 4 supplies, for $220.
- "A price tells what any number of extra hours is worth." What the tool shows instead: an hour of soldering is worth $20 up to 7 h. With 8 h the price line promises $260, and the curve stays at $240.
- "More of anything helps a little." What the tool shows instead: testing has 3 h left over. Drag its wall outwards and nothing changes. Its curve is flat there, and its price is $0.
- "A price of zero means that the machine does not matter." What the tool shows instead: drag testing down below 8 h, and it gets a price. The price is about the next hour, not about the machine.
- "A machine that is used up always has a price above zero." What the tool shows instead: with soldering at exactly 7 h all three machines are used up, and an extra hour of soldering is worth $0. An hour less costs $20.
- "When a profit changes, the plan changes." What the tool shows instead: with a supply at $40, the amplifier can earn anything between $20 and $40 and the plan stays at 2 and 4. The prices change all the time.
- "Only a corner can be best." What the tool shows instead: with both profits at $40 the whole edge of soldering is best. Its two ends are corners, so a corner is still among the best.

## Quiz hooks

The same content is in `rubrics/maths/optimization.json`.

### `linear-program`

- L2 looks like: draws the region of a two-variable problem from its limits, slides a level line of the objective as far as it goes, and computes the best point and the best value; rewrites a problem in standard form.
- L3 looks like: predicts from the picture what turning the objective or moving one wall does to the best point; says when there are many best points, none at all, or no limit to how good it gets.
- L4 looks like: turns a problem in words into a linear program, also when it holds a largest value or an absolute value; says what the linear model leaves out, and what the answer is worth when the numbers are uncertain or must be whole.
- Missteps:
  - makes as much as possible of the product that earns the most per unit
  - draws the objective arrow along the level lines and not at right angles to them
  - keeps the wrong side of a wall, or forgets that the variables cannot be negative
  - slides the level line the wrong way after turning a maximum into a minimum
  - says that there is always exactly one best point
- Seeds, to be varied and never asked word for word:
  - predict: a limit that the best point does not touch is taken away altogether: can the best value of the linear program get better, and why?
  - explain: why the best point can stay exactly where it is while the objective changes a little.
  - limit: one wall of a bounded region is taken away altogether: when does the best value stay finite?
  - transfer: a house needs a known amount of energy in each hour, the price changes from hour to hour, and a battery has a largest charge in kWh and a largest power in kW: write down what you choose, what you want, and the limits.

### `polyhedron-vertex`

- L2 looks like: finds the corners of a region in the plane by crossing pairs of walls and throwing away the crossings that break another limit, and compares the objective on them.
- L3 looks like: explains why some corner is among the best points, both by sliding along an edge and by averages of corners; says what a tie looks like, and what it means when more walls than needed pass through one corner.
- L4 looks like: uses corners in more dimensions and in other settings, such as the best reply in a game or the largest value over a hull; says why listing them all is hopeless for a large problem, and what walking from corner to corner does about it.
- Missteps:
  - takes every crossing of two walls for a corner, also those outside the region
  - says that only corners can be best, although a whole edge can be
  - expects a corner to be best on a region that never ends, where there may be no best point
  - carries the rule over to a curved objective, whose best point may lie inside the region or in the middle of an edge
- Seeds, to be varied and never asked word for word:
  - predict: a new wall cuts one corner off a region in the plane and crosses both of its edges partway: how does the number of corners change, and what if the wall only touches that corner?
  - explain: why, for a linear objective, a point inside an edge can never be better than both ends of that edge.
  - limit: a region has 100 variables, each between 0 and 1: how many corners has it, and what does that say about trying them all?
  - transfer: you blend juices with 40, 80 and 120 g of sugar per liter, at 1, 2 and 4 dollars per liter: which blend that costs at most 2.50 dollars per liter has the most sugar, and how can you be sure that no other blend beats it?

### `shadow-price`

- L2 looks like: computes it in a small problem, by solving again with a slightly larger limit or from the multipliers, with the right sign and unit.
- L3 looks like: reads it as the slope of the best value against the limit; sketches that curve with its bends; says up to where a price holds, and why, for a largest profit, the curve never rises above the straight line drawn with the price.
- L4 looks like: uses prices to decide: what to buy, up to how much and at what cost, and whether a new product pays for what it uses; says what a price means at a bend, where it differs between more and less.
- Missteps:
  - uses the price for any amount, past the point where another limit takes over
  - gives a price above zero to a limit that is not touched
  - takes the price for the market price of the resource, or for the average profit per unit of it
  - loses the unit, or the sign when the problem is a minimum
  - expects a limit that is used up always to have a price above zero
- Seeds, to be varied and never asked word for word:
  - predict: all profits are doubled, for instance by counting in another currency: what happens to the best plan and to every shadow price?
  - explain: why the largest profit of a linear program, as a function of one limit, bends downward and never upward.
  - limit: a factory makes the most profit that its resources allow, and every product needs some of each resource. The supply of one resource goes from zero to very large: describe its price all the way.
  - transfer: a plan gives a tumor the largest dose while two organs stay below their limits in Gy, and the doctor may loosen one of the two limits by 1 Gy: which one, and how do you decide without planning again?

### `complementary-slackness`

- L2 looks like: uses it in both directions: from a best point finds which prices must be zero and solves for the others, and from the prices finds which limits hold with equality and solves for the point.
- L3 looks like: explains it with the worth of one more unit of something you do not use up; says what it means for a variable that is held at zero; tells the case where both the room and the price are zero.
- L4 looks like: uses it to prove that a guessed point is best, or to read off structure without solving, for instance which data points shape a fit; says that it needs a zero gap between the two problems.
- Missteps:
  - concludes from a price of zero that there must be room left
  - concludes from no room left that the price must be above zero
  - applies it to any allowed point, although it holds between a best point and the best prices
  - forgets the limits that keep the variables from being negative, which have prices too
- Seeds, to be varied and never asked word for word:
  - predict: in a linear program with two variables only two limits touch the best point, and both have a price above zero. One of them is moved a little outward: what happens to its room, to its price, and to the best point?
  - explain: why nobody would pay for more of something that is left over at the end of the day.
  - limit: a limit is loosened until it is just barely touched, and then a little more: follow its room and its price.
  - transfer: a circuit holds three ideal diodes. You guess which of them conduct, and solve the linear circuit that is left: which checks tell you that the guess was right, and where do the same checks turn up in an optimization problem?

## Where this shows up

- `active-constraints`: the walls that meet in the best corner. The others could be taken away without any change.
- `lp-duality`: finding the cheapest prices at which every product's hours are worth at least what it earns is a linear program too. At the start its best value is the same $220.
- `strong-duality`: all hours at their prices are worth exactly the best profit. There is no gap.
- `kkt-conditions`: one of them says that the profit arrow is built from the arrows of the walls that are touched, with weights that are not negative. A gray arrow, when there is one, comes from an axis, which is a wall too.
- `lagrangian`: with the right prices you could sell hours in place of enforcing limits, and the workshop would do no better.
- `penalty-constraint-equivalence`: a price in place of a budget, here with three budgets at once.
- `quadratic-program`: keep the walls and let the profit curve. Then the best point can also be inside an edge, or inside the region.
- `matrix-game`: two players' best mixes are two linear programs, and each player's mix is the other one's prices.
- `support-vector-machine`: each point is a limit. Only the points that are touched get a price, and only they shape the answer.
- Later: CS 170: linear programs with thousands of variables, and the largest flow through a network, whose dual is the tightest cut.

## Page text

- Header `Concept:` A linear program has a best plan in a corner of its region, and the walls that meet there have shadow prices: what one more unit of each limit is worth
- Header `Course:` EECS 127 (linear programs, corners, shadow prices, complementary slackness)
- Header `Play with:` Drag the three walls, turn the profit, slide a machine along its own curve
- Header `Should click:` A shadow price is the slope of the best value against a limit: zero while there is room left, and good only until another wall takes over
- Title: A linear program and its shadow prices
- Lede: A workshop makes amplifiers and power supplies. Three machines limit it: **winding**, **soldering** and **testing**. Every plan that fits into the day is a point of a region with flat walls. Push the line of equal **profit** outwards as far as it goes, and it leaves the region at a corner. The walls that meet there are what the workshop is short of.
  Their prices say how short. ("winding" in `--c1`, "soldering" in `--c2`, "testing" in `--c3`, "profit" in `--c4`.)
- Caption of `floor`: The plans that fit into a day. A plan need not be whole: half an amplifier is finished tomorrow. Every plan on the dashed line earns the same, and the arrow points to more. An amplifier takes 1 h, 1 h and 2 h on the three machines, a supply 2 h, 1 h and 1 h. The two axes are walls too, since nobody makes fewer than zero. Drag a wall by its handle, or focus the handle and use the arrow keys.
- Caption of `rays`: The profit arrow again, built from prices. A price on a machine's hours adds to the worth of both products, along that machine's ray. Each ray is at right angles to its wall. While the arrow stays inside the shaded wedge, the best corner stays the same. Drag its tip. A gray arrow goes back from what a product's hours are worth to what it earns.
- Caption of `gain`: The best profit against the hours of one machine, with the other two held. The slope at the dot is the price. The dashed line is what you would get if that price held for ever. The curve is never above it. Drag a dot along its curve.
- What should click:
  - **Why a corner.** Stand anywhere inside the region: a step along the arrow earns more. Stand on a wall: unless the wall runs along the profit line, one way along it earns more. In a corner both ways can cost. That is where you stop. With two products you could compare all the corners. With a hundred there are far too many, and a computer can walk from corner to corner instead.
  - **What holds you there.** At the start the plan is 2 amplifiers and 4 supplies. Winding and soldering are used up. Testing has 3 h left over. So an extra hour of testing is worth nothing, and an extra hour of soldering is worth $20: the corner moves, and the plan becomes 4 amplifiers and 3 supplies, for $240 a day.
  - **Room left, or a price.** Look at the table. In every row one of the two is zero. Nobody pays for more of what is left over, and what has a price is used to the last minute. This is complementary slackness. Now and then both are zero, when a wall only just touches the corner.
  - **A price is a slope.** The price of a machine is how steeply its curve of best profit climbs at the dot. The curve bends downwards wherever another machine takes over as the one in short supply. So a price that is right for the next hour can be too high for the next ten.
  - **How prices build the profit.** At the start an hour of winding is worth $10. That adds $10 to the worth of an amplifier and $20 to that of a supply, since a supply takes 2 h. Soldering at $20 an hour adds $20 to both. Together that is $30 and $40: exactly what the two products earn. If an amplifier earned only $10, its hours would be worth more than that in supplies, and none would be made.
  - **Turn the arrow.** While the arrow stays inside the shaded wedge the plan does not move at all. Only the prices can change. Turn the arrow onto a ray at the side of the wedge: one wall alone now carries the profit, and the whole edge along that wall is best. Past it, the best plan jumps to the next corner.
  - **The two sides meet.** At the start all the hours of the day at their prices are worth $220, the same as the best profit. The two always agree, and that is no accident. Prices that leave no product earning more than its hours are worth give a ceiling on every plan. A plan that reaches the ceiling is best, and you can check that without trying any other.
  - **Mind the sign.** A course may write every linear program as a minimum. Then this one makes minus the profit as small as possible. The plan and the prices are the same, and no price is below zero: loosening a limit lets the minimum go down, at the rate of its price.

## Acceptance checklist

- [x] One `.html` file at the plan's `tool` path, started from `templates/tool-template.html`, with no dependencies, no `fetch` and no modules.
- [x] The house-style block is unchanged, and the tool's own CSS comes after its end marker.
- [x] The header comment has `Concept`, `Course`, `Play with`, `Should click` and `Plan`. `Checked` is written last, and only for what was checked.
- [x] `MATHS` has every function in the Maths section, with those names and arguments, and nothing in the maths block touches the page.
- [x] The check-cases block is the plan's, unchanged, and `node scripts/test-tools.js` passes for this tool.
- [x] Every control in the Interaction table exists, with its range, step and start value, and works from the keyboard.
- [x] Each quantity has its color from the table, the same in the figure, the numbers and the prose. Controls are neutral.
- [x] Every number on the page has its unit. `j` is the imaginary unit.
- [x] The page has a `← map` link to its topic, a light/dark button, "What should click" and "Where this shows up" with links to the map, and no practice questions.
- [x] It respects `prefers-reduced-motion` and does not redraw when nothing is moving.
- [x] The tool's path is in the `tools` of each of the plan's topics in `map/`, and the plan's status is `built`.
- [x] `python3 scripts/build.py` and `python3 scripts/check.py` pass, and the page was looked at in a browser in light and dark.

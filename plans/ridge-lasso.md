# Plan: Ridge against LASSO

```json plan
{
  "id": "ridge-lasso",
  "title": "Ridge against LASSO",
  "status": "built",
  "kind": "tool",
  "courses": ["EECS 127"],
  "topics": ["ridge-regression", "lasso", "l1-sparsity", "soft-thresholding"],
  "prerequisites": ["least-squares", "norm", "level-sets"],
  "size": "M",
  "tool": "maths/regression/ridge-lasso.html",
  "checks": "plans/checks/ridge-lasso.py"
}
```

## Concept

Both put a price on the size of a least-squares answer. Ridge's pull toward zero fades as a coefficient gets small, so it only shrinks. LASSO's pull stays the same all the way down, so weak coefficients
stop at exactly zero.

## Picture

There are two unknowns, x₁ and x₂. A has two columns of length 1, and ρ = a₁ · a₂ is their overlap. The misfit is ½|Ax − y|². Least squares alone would answer x̂. The tool holds x̂ and ρ, and the data y are
whatever gives that x̂. A point is written x = [x₁, x₂]. Ridge adds ½λ|x|², and LASSO adds λ(|x₁| + |x₂|), with the same λ, the price. Everything is a plain number with no unit.

Layout, from top to bottom inside `main`: the title, the lede, a `.pair` with figure 1 (`disk`) on the left and figure 2 (`diamond`) on the right, one row of controls across the full width, a second `.pair` with
figure 3 (`prices`) on the left and figure 4 (`gate`) on the right, a row of three cards, then the `.notes` section. The tool's own CSS sets `margin-top: 0` on the first `.pair`. The row of cards is a `.trio`, a class of
the tool's own CSS: three equal columns, 28 px apart, `margin-top: 28px`, and one column on a screen up to 860 px wide.

**Common to all figures.** A label is 16 px italic serif with a 4 px `--surface` outline behind the letters. "A label at a point" means centered on it: `text-anchor` middle, baseline 5 px under it. Labels are drawn after
everything else except the transparent handles. Axis numbers and axis titles are 10 px `--mono` in `--ink-3`, with a real minus sign. What falls outside a viewBox is cut off. On a screen up to 560 px wide, labels are 21 px and
axis numbers and titles 15 px. x₁ and x₂ are told apart by the stroke, never by a color: x₁ is a solid line and a filled dot, x₂ a dashed line (6 4) and a hollow dot, filled with `--surface`.

**Figure 1, `disk`, viewBox 520 by 360.** The plane of the two unknowns. The point [x₁, x₂] is at (260 + 50x₁, 180 − 50x₂). r = `ridge(xh, rho, lam)`. In this order, the later over the earlier:
- A line across and an upright line at every whole number, 1 px, in `--grid`, and in `--line` for the two axes. Numbers for x₁ at y = 352: −4, −2, 0, 2, 4, centered. Numbers for x₂ starting at x = 8, 3 px under their line: −2, 0, 2.
- The budget: a disk centered at the origin with the radius 50 times `sizes(r)[0]`, filled with `--c1` at opacity 0.14, outlined in `--c1`, 1.6 px.
- Where the answer goes as the price rises: a line of 1.6 px in `--c1` at opacity 0.55 through `ridge(xh, rho, c)` at the prices c = 2k/(100 − k), k = 0 to 99, and then the origin.
- The rings of equal misfit, in `--c3`, no fill. With E = `excess(xh, rho, r)`: for k = 1 to 4, [p, q] = `ring(rho, E·k²/16)`, an ellipse centered at x̂ with rx = 50p and ry = 50q, turned by `rotate(-45)` about its center. The
  fourth goes through the answer: 1.6 px. The other three: 1 px, opacity 0.4. When E is 0 there are none.
- x̂: a dot of radius 6 px in `--c3`. The answer r: a dot of radius 6 px in `--c1`.
- Labels: "x₁" in `--ink-2`, ending at x = 508, y = 172. "x₂" in `--ink-2`, starting at x = 276, y = 18. "x̂" in `--c3` at the point 18 px from x̂, straight away from the origin, or straight above x̂ when x̂ is the origin. "ridge" in `--c1`: at the point (X − 34v₁, Y − 18v₂), with
  (X, Y) the answer in the figure's own coordinates, where Y counts downwards, and (v₁, v₂) the unit arrow from the answer to x̂ in the same coordinates. So it stands on the far side from x̂. When the answer is within 12 px of x̂ this label is not drawn.
- Over x̂, a transparent circle of radius 17 px: the handle.

**Figure 2, `diamond`, viewBox 520 by 360.** The same as figure 1, in the same order, with l = `lasso(xh, rho, lam)` in place of r, `--c2` in place of `--c1` and "LASSO" in place of "ridge", and with two other differences:
- The budget is the diamond with its corners on the axes at the distance 50 times `sizes(l)[1]` from the origin.
- The line where the answer goes has three points: x̂, `lasso(xh, rho, first)` and the origin, with first from `zeros(xh, rho)`.

**Figure 3, `prices`, viewBox 520 by 320.** Across: the price λ from 0 to 4, at x = 70 + 105λ. Up: a coefficient from −3 to 3, at y = 150 − 45 × coefficient. In this order:
- Lines across from x = 70 to 490 at every whole number, 1 px, in `--grid`, and in `--ink-3` at 0. The numbers −3 to 3 end at x = 34, 3 px under their line.
- Ridge: for x₁ and for x₂ a line of 2 px in `--c1` through `ridge(xh, rho, c)` at the prices c = 0, 0.02, 0.04, up to 4.
- LASSO: for x₁ and for x₂ a line of 2 px in `--c2` through `lasso(xh, rho, c)` at the four prices c = 0, first, both and 4, with first and both from `zeros(xh, rho)`, each held to at most 4.
- Where LASSO's coefficients reach zero: at first and at both, each only when it is at most 4, an upright line of 2 px in `--c2` from y = 143 to 157.
- The current price: an upright line at λ from y = 14 to 292 in `--c4`, 1.4 px.
- Dots of radius 4.5 px on it, outlined 1.8 px: x₁ and x₂ of ridge in `--c1`, then those of LASSO in `--c2`. At λ = 0 on the axis, dots of radius 4 px in `--c3` at the two coefficients of x̂.
- Numbers for λ at y = 308: 0, 1, 2, 3, centered. "price λ" ends at x = 490, y = 308. "coefficient" ends at x = 490, y = 12.
- Labels: "λ" in `--c4`, starting 8 px right of its line, y = 288, or ending 8 px left of it when λ is above 3.7. "x̂₁" and "x̂₂" in `--c3`, centered at x = 54, baseline 5 px under the height of their dots. When those two heights are less than 17 px apart, they are
  moved to 8.5 px above and 8.5 px under the middle between them, the larger coefficient above, and x₁ above when they are equal.

**Figure 4, `gate`, viewBox 520 by 320.** What each price does to one coefficient. Across: in, what the data asks of the coefficient, z, from −6 to 6, at x = 270 + 36z. Up: out, what the coefficient becomes, at y = 150 − 36 × out. Things marked "clipped" are cut off
outside x = 54 to 486, y = 20 to 280. In this order:
- Clipped: the band from z = −λ to z = λ over the full height, filled with `--c4` at opacity 0.1. Asks inside it are what LASSO turns into zero.
- The axis across at out = 0 from x = 54 to 486 in `--ink-3`, and the upright axis at z = 0 from y = 20 to 280 in `--line`, 1 px.
- Clipped: no price, out = z, from z = −6 to 6, in `--ink-3`, 1.2 px, dotted (3 4).
- Clipped: ridge, a line of 2 px in `--c1` from `shrink(-6, lam)` at z = −6 to `shrink(6, lam)` at z = 6. LASSO, a line of 2 px in `--c2` through `soft(z, lam)` at z = −6, −λ, λ and 6.
- Clipped: for ridge and then for LASSO, with x the answer and [z₁, z₂] = `inputs(xh, rho, x)`, two dots of radius 4.5 px, outlined 1.8 px, at (z₁, x₁) and (z₂, x₂). From each, an upright dotted line (2 3), 1.4 px, in the same color, to the line "no price" at the same z: that is
  how far the price has pulled it. These dotted lines are drawn 2 px to the right for ridge and 2 px to the left for LASSO, so that both can be seen, and they are drawn before the dots.
- Numbers for z at y = 296: −6, −4, −2, 2, 4, centered. "in" ends at x = 486, y = 296. Numbers for out ending at x = 264, 3 px under their height: −3, −2, −1, 1, 2, 3. "out: the coefficient" starts at x = 276, y = 14.
- A key in the empty corner at the top left: three labels starting at x = 98 with their baselines at y = 44, 70 and 96: "ridge" in `--c1`, "LASSO" in `--c2`, "no price" in `--ink-2`. Before each, a piece of its line from x = 66 to 90, 5 px above the baseline.

**How numbers are written.** Coefficients have two decimals and a real minus sign. An exact 0 is written "0", and a coefficient that rounds to zero without being zero is written "0.00", never "−0.00". Prices and sizes have two decimals, and an exact 0 is written "0" there too. ρ has one
decimal. Percentages have none.

**Live lines.** Each caption starts with its numbers, 12.5 px `--mono`, above the caption's text.
- Figure 1, in `--c1`: "length of x 1.31, extra misfit 0.86", from `sizes(r)[0]` and `excess(xh, rho, r)`.
- Figure 2, in `--c2`: "|x₁| + |x₂| = 1.50, extra misfit 0.82", from `sizes(l)[1]` and `excess(xh, rho, l)`.
- Figure 3, in `--c4`: "λ = 1.00".
- Figure 4, two lines: "x₁: ridge 2.50 → 1.25, LASSO 2.50 → 1.50" and "x₂: ridge 0.80 → 0.40, LASSO 0.80 → 0", each from `inputs` to the coefficient, with "ridge" and its numbers in `--c1` and "LASSO" and its numbers in `--c2`.

**The three cards,** each with an `h2` and a rule above it. Big lines are 26 px `--serif`, lines of numbers 13 px `--mono`, sentences 15 px `--serif` in `--ink-2`.
- "ridge": the big line "(1.25, 0.40)" in `--c1`, the answer. Then the first of these sentences that holds, with [p, q] = `shares(rho, lam)`:
  - λ is 0: "No price, so this is the least-squares answer."
  - ρ is 0: "Both numbers are divided by 1 + λ = 2.00."
  - ρ is above 0: "It keeps 66% of x̂ along (1, 1), which the data sees better, and 9% along (1, −1)." The numbers are 100p and 100q.
  - ρ is below 0: "It keeps 66% of x̂ along (1, −1), which the data sees better, and 9% along (1, 1)." The numbers are 100q and 100p.
- "LASSO": the big line "(1.50, 0)" in `--c2`. Then the first of these sentences that holds, with the sizes of the two numbers of `pulls(xh, rho, l)`:
  - λ is 0: "No price, so this is the least-squares answer."
  - Both are 0: "Both are exactly 0. The data pulls on them with 2.50 and 0.80, and neither is more than the price, 3.00."
  - One is 0: "x₂ is exactly 0. The data pulls on it with 0.80, which is not more than the price, 1.00."
  - Otherwise: "Both are in use. The data pulls on each with exactly the price, 0.50."
- "when LASSO reaches zero", from `zeros(xh, rho)`. The big line in `--c4`: "x₂ at λ = 0.80", for the coefficient named by which. Then a line of numbers for the other one: "x₁ at λ = 2.50". When which is 0 the big line is "both at λ = 1.40", and there is no line
  of numbers. Then the first of these sentences that holds:
  - Both numbers of x̂ are 0: "Both are 0 before there is a price."
  - One number of x̂ is 0: "x₂ is 0 before there is a price."
  - Otherwise: "With ridge a number can pass through zero, but it does not stop there."

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| ridge: its answer, its budget, its curves | | `--c1` |
| LASSO: its answer, its budget, its curves | | `--c2` |
| the data: the least-squares answer and the rings of equal misfit | x̂ | `--c3` |
| the price | λ | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| x̂ | a draggable handle in figure 1 and the same one in figure 2 | the least-squares answer, no unit | x₁ and x₂ each −3 to 3 | 0.1 | (2.5, 0.8) | right and left: x₁ by 0.1; up and down: x₂ by 0.1 |
| price | slider, and drag anywhere in figure 3 | λ, no unit | 0 to 4 | 0.05 | 1 | arrow keys on the slider |
| overlap | slider | ρ, no unit | −0.9 to 0.9 | 0.1 | 0 | arrow keys |
| reset | button | | | | | Enter |

- The controls stand in one row: "price λ" with its slider and its value "1.00", "overlap ρ" with its slider and its value "0.0", then "reset". Each slider is an `input type="range"` in a `label`, with the name before it and the value after it in an `output`. "λ" and its value are in `--c4`. "ρ" and
  its value are in `--ink-2`, since ρ is no colored quantity. The sliders themselves are neutral.
- Dragging a handle puts x̂ at the pointer, each number rounded to 0.1 and held between −3 and 3. Both figures move together. Pressing a handle without moving the pointer changes nothing, so that a click can give it the focus.
- Pressing or dragging anywhere in figure 3 sets λ to the pointer's price, rounded to 0.05 and held between 0 and 4, and gives the price slider the focus without scrolling the page: `focus({ preventScroll: true })`.
- Each value is rounded once, when it is set, so that 0.8 is the number 0.8: λ is `Math.round(20 * v) / 20`, and ρ and the numbers of x̂ are `Math.round(10 * v) / 10`.
- x̂ stays where it is when ρ changes. The data y change with it, so the overlap alone turns and stretches the rings.
- Each handle has `role="slider"`, `tabindex="0"`, `aria-label` "Least-squares answer x̂" and `aria-valuetext` such as "x₁ 2.5, x₂ 0.8".
- What moves when each control changes: x̂ moves both answers, both budgets, the rings, the curves of figure 3 and the dots of figure 4. λ moves the answers, the budgets, the rings, the upright line of figure 3 and the curves, the band and the dots of figure 4; the curves of
  figure 3 stay. ρ changes everything except x̂, λ and the three curves and the band of figure 4. The numbers always follow.
- Reset: x̂ = (2.5, 0.8), λ = 1, ρ = 0.
- Motion: nothing animates, so `prefers-reduced-motion` changes nothing. The page redraws at once when the state changes, and only then, with no `requestAnimationFrame`.
- From the console: `window.TOOL.state` is the object `{ xh, rho, lam }`, with xh as [x₁, x₂], and `window.TOOL.set({ … })` changes the fields it is given and redraws.
- The one thing that should click: raise the price from zero. Ridge's curves bend and flatten out before they get to zero. LASSO's come down in straight lines, run into zero one after the other, and stay there. At that moment the answer in figure 2 has slid into a corner of the diamond.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. xh is x̂ as [x̂₁, x̂₂], x is any point [x₁, x₂], rho is the overlap ρ, above −1 and below 1, and lam is the price λ, 0 or more. Nothing has a unit.

What everything rests on: with d = x̂ − x, the misfit ½|Ax − y|² is its least possible value plus ½(d₁² + 2ρd₁d₂ + d₂²), because the columns have length 1 and overlap ρ.

### `soft(z, lam)`

- Returns: z − lam when z is above lam, z + lam when z is below −lam, and 0 otherwise. It is the u with the smallest ½(u − z)² + lam·|u|.
- Sign convention: the number moves toward zero, whatever its sign, and never past it.
- Valid for: any z.
- Approximation: none.

### `shrink(z, lam)`

- Returns: z/(1 + lam), the u with the smallest ½(u − z)² + ½·lam·u².
- Valid for: any z.
- Approximation: none.

### `pulls(xh, rho, x)`

- Returns: [d₁ + rho·d₂, rho·d₁ + d₂] with d = x̂ − x. This is Aᵀ(y − Ax): how hard the data pulls on each coefficient at the point x.
- Sign convention: above zero means that the data wants the coefficient to be larger.
- Valid for: any x.
- Approximation: none.

### `inputs(xh, rho, x)`

- Returns: [x₁ + p₁, x₂ + p₂] with [p₁, p₂] = `pulls(xh, rho, x)`: what least squares would make of each coefficient if the other one were held where it is.
- Why it is needed: at the ridge answer each coefficient is `shrink` of its input, and at the LASSO answer it is `soft` of its input. With no overlap the inputs are x̂.
- Valid for: any x.
- Approximation: none.

### `shares(rho, lam)`

- Returns: [(1 + rho)/(1 + rho + lam), (1 − rho)/(1 − rho + lam)], the part of x̂ that ridge keeps along (1, 1) and along (1, −1).
- Why it works: those are the two singular directions of A, and 1 + ρ and 1 − ρ are its squared singular values. Ridge keeps σ²/(σ² + λ) along each.
- Valid for: the ranges above.
- Approximation: none.

### `ridge(xh, rho, lam)`

- Returns: the ridge answer [m + h, m − h], with [p, q] = `shares(rho, lam)`, m = p(x̂₁ + x̂₂)/2 and h = q(x̂₁ − x̂₂)/2.
- Valid for: the ranges above. At lam = 0 it is exactly x̂.
- Approximation: none.

### `zeros(xh, rho)`

- Returns: `{ first, which, both }`. first is the price from which LASSO has at least one zero, which says which coefficient that is, 1 or 2, or 0 when both get there together, and both is the price from which both are zero.
- Formula: first = (1 + rho·s)·(the smaller of |x̂₁| and |x̂₂|), with s = −1 when x̂₁·x̂₂ is below 0 and s = 1 otherwise. which is the coefficient whose |x̂| is smaller, and 0 when |x̂₁| = |x̂₂|. both is the larger size of the two numbers of `pulls(xh, rho, [0, 0])`. When which is 0, both is set equal to first.
- Why it works: while both are in use, the data must pull on each with exactly the price. That makes both move toward zero by λ/(1 + ρs), at the same speed, so the smaller one arrives first. Everything is zero when no pull at the origin is larger than the price.
- Valid for: the ranges above. A coefficient that has reached zero stays there at every higher price. This holds for two unknowns, and not always for more.
- Approximation: none.

### `lasso(xh, rho, lam)`

- Returns: the LASSO answer [x₁, x₂], with an exact 0 for a coefficient that is not used.
- Formula, with first, which and both from `zeros(xh, rho)`, s as above and [b₁, b₂] = `pulls(xh, rho, [0, 0])`:
  - lam is below first − 10⁻¹²: [`soft`(x̂₁, t), `soft`(x̂₂, t)] with t = lam/(1 + rho·s).
  - Otherwise, lam is both − 10⁻¹² or more: [0, 0].
  - Otherwise, which is 2: [`soft`(b₁, lam), 0], and which is 1: [0, `soft`(b₂, lam)].
- Valid for: the ranges above. At lam = 0 it is exactly x̂.
- Approximation: none, apart from the margin of 10⁻¹², which stands in for "equal" in floating point, so that a coefficient is an exact 0 at the very price where it gets there.

### `excess(xh, rho, x)`

- Returns: ½(d₁² + 2·rho·d₁·d₂ + d₂²) with d = x̂ − x: how much larger the misfit is at x than the least possible.
- Valid for: any x.
- Approximation: none.

### `ring(rho, h)`

- Arguments: h is an extra misfit, 0 or more.
- Returns: [√(2h/(1 + rho)), √(2h/(1 − rho))], how far the ring with that extra misfit reaches from x̂ along (1, 1) and along (1, −1).
- Valid for: the ranges above.
- Approximation: none.

### `sizes(x)`

- Returns: [√(x₁² + x₂²), |x₁| + |x₂|], the 2-norm and the 1-norm of x.
- Valid for: any x.
- Approximation: none.

## Check cases

Computed by `plans/checks/ridge-lasso.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "soft", "args": [2.5, 1], "expect": 1.5, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "slid toward zero by the price, 1"},
  {"fn": "soft", "args": [-3, 2], "expect": -1, "tol": 1e-09, "units": "no unit", "tag": "sign", "note": "a negative number slides up, toward zero"},
  {"fn": "soft", "args": [0.8, 1], "expect": 0.0, "tol": 1e-09, "units": "no unit", "tag": "breaks", "note": "smaller than the price: it stops at zero and does not come out as −0.2"},
  {"fn": "soft", "args": [0.8, 0], "expect": 0.8, "tol": 1e-09, "units": "no unit", "tag": "limit-zero", "note": "no price: nothing happens"},
  {"fn": "shrink", "args": [2.5, 1], "expect": 1.25, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "ridge with a price of 1 halves the number"},
  {"fn": "shrink", "args": [-3, 0], "expect": -3.0, "tol": 1e-09, "units": "no unit", "tag": "sign", "note": "no price: nothing happens, and the sign stays"},
  {"fn": "ridge", "args": [[2.5, 0.8], 0, 1], "expect": [1.25, 0.4], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting picture: no overlap, so both numbers are halved"},
  {"fn": "ridge", "args": [[2.4, 0.6], 0.9, 1], "expect": [1.064576802507837, 0.9009404388714732], "tol": 1e-09, "units": "no unit", "tag": "other", "note": "two near copies: ridge makes 2.4 and 0.6 almost equal, 1.06 and 0.90"},
  {"fn": "ridge", "args": [[2.5, 0.8], -0.9, 1], "expect": [0.7068965517241379, -0.40689655172413797], "tol": 1e-09, "units": "no unit", "tag": "sign", "note": "negative overlap: x₂ has passed zero and is now below it"},
  {"fn": "ridge", "args": [[2.5, 0.8], 0.5, 0], "expect": [2.4999999999999996, 0.7999999999999999], "tol": 1e-09, "units": "no unit", "tag": "limit-zero", "note": "no price: the least-squares answer"},
  {"fn": "ridge", "args": [[2.5, 0.8], 0, 1000000], "expect": [2.4999975000025e-06, 7.999992000008e-07], "tol": 1e-12, "units": "no unit", "tag": "limit-infinity", "note": "a huge price: tiny, but still not zero"},
  {"fn": "lasso", "args": [[2.5, 0.8], 0, 1], "expect": [1.5, 0.0], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting picture: 2.5 slides to 1.5, and 0.8 is less than the price, so it is exactly 0"},
  {"fn": "lasso", "args": [[2.4, 0.6], 0.9, 1], "expect": [1.8736842105263145, 0.07368421052631702], "tol": 1e-09, "units": "no unit", "tag": "breaks", "note": "with overlap the answer is not x̂ slid by λ: 1.87 and 0.07, not 1.4 and 0"},
  {"fn": "lasso", "args": [[2.4, 0.6], 0.9, 1.2], "expect": [1.7399999999999995, 0.0], "tol": 1e-09, "units": "no unit", "tag": "other", "note": "a little more, and one of the near copies is dropped"},
  {"fn": "lasso", "args": [[-3, 3], 0.3, 0.4], "expect": [-2.428571428571429, 2.428571428571429], "tol": 1e-09, "units": "no unit", "tag": "sign", "note": "one coefficient below zero and one above: both move toward zero"},
  {"fn": "lasso", "args": [[0.4, -3], -0.9, 2], "expect": [0.0, -1.36], "tol": 1e-09, "units": "no unit", "tag": "other", "note": "here x₁ is the one at zero"},
  {"fn": "lasso", "args": [[2.7, 2], 0.6, 3.9], "expect": [0.0, 0.0], "tol": 0, "units": "no unit", "tag": "other", "note": "exactly the price at which the last one reaches zero: both are exactly 0, with no rounding left over"},
  {"fn": "lasso", "args": [[2.5, 0.8], 0.5, 0], "expect": [2.5, 0.8], "tol": 1e-09, "units": "no unit", "tag": "limit-zero", "note": "no price: the least-squares answer"},
  {"fn": "lasso", "args": [[2.5, 0.8], 0, 1000000], "expect": [0.0, 0.0], "tol": 1e-09, "units": "no unit", "tag": "limit-infinity", "note": "a huge price: exactly zero, both of them"},
  {"fn": "excess", "args": [[2.5, 0.8], 0, [1.25, 0.4]], "expect": 0.86125, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the misfit that ridge accepts at the start, above the least possible: 0.86"},
  {"fn": "excess", "args": [[2.5, 0.8], 0.5, [2.5, 0.8]], "expect": 0.0, "tol": 1e-09, "units": "no unit", "tag": "limit-zero", "note": "at the least-squares answer there is none"},
  {"fn": "pulls", "args": [[2.5, 0.8], 0, [1.5, 0]], "expect": [1.0, 0.8], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "at LASSO's answer the data pulls with the full price, 1, on x₁, and with only 0.8 on x₂, which is held at zero"},
  {"fn": "pulls", "args": [[2.4, 0.6], 0.9, [1.8, 0]], "expect": [1.14, 1.14], "tol": 1e-09, "units": "no unit", "tag": "other", "note": "with overlap: the pulls on x₁ and x₂ when only x₁ is used"},
  {"fn": "inputs", "args": [[2.5, 0.8], 0, [1.25, 0.4]], "expect": [2.5, 0.8], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "with no overlap the data asks each coefficient for its least-squares number"},
  {"fn": "inputs", "args": [[2.4, 0.6], 0.9, [1.8, 0]], "expect": [2.94, 1.14], "tol": 1e-09, "units": "no unit", "tag": "other", "note": "with overlap, x₁ is asked to cover for the missing x₂: 2.94 and not 2.4"},
  {"fn": "sizes", "args": [[1.5, -2]], "expect": [2.5, 3.5], "tol": 1e-09, "units": "no unit", "tag": "sign", "note": "the length is 2.5, and the sizes add up to 3.5 whatever the signs"},
  {"fn": "shares", "args": [0, 1], "expect": [0.5, 0.5], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "no overlap: ridge keeps half in every direction"},
  {"fn": "shares", "args": [0.9, 1], "expect": [0.6551724137931034, 0.09090909090909088], "tol": 1e-09, "units": "no unit", "tag": "other", "note": "large overlap: it keeps 66% along (1, 1) and 9% along (1, −1), which the data hardly sees"},
  {"fn": "ring", "args": [0.5, 0.75], "expect": [1.0, 1.7320508075688776], "tol": 1e-06, "units": "no unit", "tag": "typical", "note": "the ring where the misfit has grown by 0.75: 1 along (1, 1) and 1.73 along (1, −1)"},
  {"fn": "ring", "args": [0, 0.5], "expect": [1.0, 1.0], "tol": 1e-06, "units": "no unit", "tag": "other", "note": "no overlap: the rings are circles"},
  {"fn": "zeros", "args": [[2.5, 0.8], 0], "expect": {"first": 0.8000000000001251, "which": 2, "both": 2.499999985098782}, "tol": 1e-06, "units": "no unit", "tag": "typical", "note": "x₂ reaches zero at a price of 0.8, and x₁ at 2.5"},
  {"fn": "zeros", "args": [[2.4, 0.6], 0.9], "expect": {"first": 1.1399999876786637, "which": 2, "both": 2.939999970862175}, "tol": 1e-06, "units": "no unit", "tag": "other", "note": "near copies: x₂ goes at 1.14, and x₁ at 2.94"},
  {"fn": "zeros", "args": [[0.4, -3], -0.9], "expect": {"first": 0.7599999917695754, "which": 1, "both": 3.359999977100472}, "tol": 1e-06, "units": "no unit", "tag": "sign", "note": "opposite signs and a negative overlap: x₁ goes first, at 0.76"},
  {"fn": "zeros", "args": [[-2, 2], 0.3], "expect": {"first": 1.3999999877378855, "which": 0, "both": 1.3999999877378855}, "tol": 1e-06, "units": "no unit", "tag": "breaks", "note": "equal sizes: both reach zero at the same price, so neither is first"},
  {"fn": "zeros", "args": [[0, 0], 0.3], "expect": {"first": 0.0, "which": 0, "both": 0.0}, "tol": 1e-06, "units": "no unit", "tag": "limit-zero", "note": "least squares is already at zero"}
]
```

## Misconceptions

- "LASSO removes the small coefficients and leaves the others alone." What the tool shows instead: at the start x₂ is 0, and x₁ has slid as well, from 2.50 to 1.50. In figure 4 LASSO's arms run beside the line "no price", λ away from it.
- "A large enough price makes a ridge coefficient zero." What the tool shows instead: at λ = 4 LASSO has been at (0, 0) since 2.50, and ridge is at (0.50, 0.16). Its curves flatten out above zero. With the overlap at −0.9, x₂ does pass zero, and goes on to the other side.
- "LASSO always gives zeros." What the tool shows instead: at λ = 0.5 it is at (2.00, 0.30), on a flat side of the diamond.
- "The answer is the point of the region nearest to x̂." What the tool shows instead: that is so only while the rings are circles. With the overlap at 0.9, ridge goes to (1.16, 1.00), far from the straight line between x̂ and zero.
- "LASSO zeroes every coefficient of x̂ that is smaller than λ." What the tool shows instead: with the overlap at 0.9 and λ = 1, x₂ is 0.80 in x̂ and still in use, at 0.27. The rule holds only with no overlap.
- "A higher price makes every coefficient smaller." What the tool shows instead: with the overlap at 0.9, ridge raises x₂ from 0.80 to 1.21 at λ = 0.3. What gets smaller is the length of x.
- "A coefficient of zero means that the feature has nothing to do with the data." What the tool shows instead: with the overlap at 0.9 and λ = 2, x₂ is 0 while the data pulls on it with 1.95. That is almost the price. x₁, its near copy, does the work for both.

## Quiz hooks

The same content is in `rubrics/maths/regression.json`.

### `ridge-regression`

- L2 looks like: gets the answer from a zero gradient, computes it for a small A, and gives the factor σ²/(σ² + λ) that each singular direction keeps of its least-squares value.
- L3 looks like: explains which directions shrink first and why; sketches the coefficients against λ from least squares toward zero; says why the answer always exists and is unique, and why its coefficients do not settle at exactly zero.
- L4 looks like: reaches for it when the columns are nearly dependent or there are too few equations, sets λ against the squares of the singular values, moves between the readings (a price, a budget, extra rows, a belief about x), and says what the lower sensitivity to noise costs.
- Missteps:
  - adds λ to A, or √λ to AᵀA, where λ belongs on the diagonal of AᵀA and √λ in the extra rows below A
  - says that every direction shrinks by the same share, which holds only when the singular values are equal
  - says that a large enough λ makes a coefficient exactly zero and keeps it there
  - expects each single coefficient to shrink steadily, although overlapping columns can make one grow at first
  - drops the 2 or the ½ in one of the two terms only, which changes λ
- Seeds, to be varied and never asked word for word:
  - predict: two sensors with almost the same response get the weights 9 and −7 from least squares: what do small and then larger prices do to the two weights?
  - explain: why the ridge problem has exactly one answer even when A has more columns than rows.
  - limit: A has the singular values 10 and 0.1, and λ rises from zero to very large: which direction is given up first, at about which λ, and why?
  - transfer: a deconvolution divides a measured spectrum by a frequency response that is almost zero at some frequencies: how do you repair the division so that noise does not blow up there, and what comes out at those frequencies?

### `lasso`

- L2 looks like: solves it by cases for one unknown or for columns at right angles, with the right threshold for the version with or without the ½, and rewrites it as a quadratic program with one lid per coefficient.
- L3 looks like: explains the zeros from a pull that does not fade; sketches the coefficients against λ as straight pieces that end at zero; says what must be true of the pull on a coefficient that is zero and on one that is not.
- L4 looks like: chooses between LASSO, ridge and plain least squares for a problem that names none of them; says how to find the price from which everything is zero; explains what LASSO does with near copies and why a zero is no proof that a feature does not matter.
- Missteps:
  - sets the gradient to zero although |x| has no slope at zero
  - keeps the threshold λ after dropping the ½ in front of the squared misfit, where it becomes λ/2
  - says that LASSO removes the small coefficients and leaves the others as they were
  - applies the threshold to the least-squares coefficients when the columns overlap
  - reads a zero coefficient as proof that the feature has nothing to do with y
- Seeds, to be varied and never asked word for word:
  - predict: two columns are near copies of each other and both help to explain y: what do ridge and LASSO do with the pair as the price goes up?
  - explain: why a coefficient that has reached zero stays there while the price rises a little, instead of changing sign.
  - limit: in ½|Ax − y|² + λ|x|₁ the price λ comes down from a very large value: at which λ does the first coefficient appear, and which one is it?
  - transfer: a signal is flat apart from a few sudden jumps, and it is measured with noise: say what you would put the price on so that the estimate has few jumps.

### `l1-sparsity`

- L2 looks like: draws both balls and the level ellipses of a given least-squares problem, finds the touching points, and reads off which coefficients are zero.
- L3 looks like: explains why a corner is met for a whole range of ellipses while any one point of a disk is met for hardly any; predicts what tilting or stretching the ellipses does; says when the touching point lies on a flat side.
- L4 looks like: uses the picture on another norm or in more dimensions, says when a price on the 1-norm gives no zeros, and connects the corner with the range of slopes that |x| has at zero.
- Missteps:
  - says that the diamond always gives a zero
  - takes the point of the region nearest to the least-squares answer, although the ellipses are not circles
  - draws the ellipses around the origin and not around the least-squares answer
  - gives as the reason that the diamond is smaller than the disk, and not that it has corners
- Seeds, to be varied and never asked word for word:
  - predict: the region is a square with its sides parallel to the axes, the ball of the ∞-norm: which of its points do growing ellipses touch most often, and what do those points have in common?
  - explain: why turning the ellipses a little moves the touching point on a disk but often not on a diamond.
  - limit: the budget for the 1-norm grows from zero until it no longer matters: follow the touching point, and say when each coefficient is zero.
  - transfer: hundreds of current sources must together satisfy twenty linear equations, with as few of them switched on as possible: what would you compute, and why should it switch most of them off?

### `soft-thresholding`

- L2 looks like: applies it to numbers of either sign, and derives it by cases from ½(u − z)² + λ|u|.
- L3 looks like: sketches output against input, with the flat part and the two arms of slope 1; compares it with ridge's line through zero and with cutting off the small values; says how the sketch changes with the threshold.
- L4 looks like: recognizes it inside other problems, such as one step of coordinate descent or the clean-up of a noisy transform; gives the right threshold after a change of scale or a missing ½; says what the constant shift costs the large values.
- Missteps:
  - lets a number smaller than the threshold come out with the other sign
  - leaves the large numbers unchanged, which is hard thresholding
  - subtracts the threshold from a negative number, and so moves it away from zero
  - uses the threshold λ when the column does not have length 1: for ½|ax − y|² + λ|x|, x is soft(aᵀy, λ)/|a|²
- Seeds, to be varied and never asked word for word:
  - predict: the same list of numbers goes through soft thresholding twice, with the thresholds 1 and 2: which single threshold does the same?
  - explain: why the output has no jump at the threshold, and what would jump if the large values were left alone.
  - limit: the threshold goes to zero, and then beyond the size of every number in the list: what comes out?
  - transfer: a noisy sound is a few strong frequencies plus weak noise at every frequency: how would you clean it, and what does your way do to the loudness of the strong ones?

## Where this shows up

- `least-squares`: the answer with no price, and the center of the rings.
- `svd`: along each singular direction ridge keeps σ²/(σ² + λ) of the least-squares answer. Here the directions are (1, 1) and (1, −1).
- `condition-number`: near copies make the rings long and thin. Ridge adds λ to both curvatures, which makes them rounder.
- `tikhonov-regularization`: ridge with its own price for each coordinate and its own rest point.
- `pc-regression`: ridge turns the weak direction down. This shuts it off.
- `penalty-constraint-equivalence`: why a price on the size of x may be drawn as a region that x has to stay in.
- `mle-map-regression`: ridge is the best guess when you believe that x is near zero, with a Gaussian spread.
- `norm`: the disk and the diamond are the balls of the 2-norm and the 1-norm.
- `quadratic-program`: with one lid for each |x|, LASSO is a bowl over a region with flat walls.
- `coordinate-descent`: solve for one coefficient at a time, each time with the same slide and stop.
- Later: CS 189: choosing which features a model may use, and keeping its weights small.
- Later: EE 123: cleaning a noisy signal by sliding its transform coefficients toward zero.

## Page text

- Header `Concept:` Ridge's pull toward zero fades as a coefficient gets small, and LASSO's does not, so ridge only shrinks while LASSO makes some coefficients exactly zero
- Header `Course:` EECS 127 (ridge regression, LASSO, why the 1-norm gives zeros)
- Header `Play with:` Drag the least-squares answer, raise the price, make the two columns overlap
- Header `Should click:` A disk is met at an ordinary point and a diamond often at a corner, and a corner is where a coefficient is exactly zero
- Title: Ridge against LASSO
- Lede: Least squares alone would answer **x̂**. Now charge for the size of the answer, at the price **λ**, and it moves toward zero. **Ridge** charges for the squared length of x. **LASSO** charges for |x₁| + |x₂|. The bills look alike, but ridge makes the numbers smaller, and LASSO
  makes some of them exactly zero. (x̂ in `--c3`, λ in `--c4`, "Ridge" in `--c1`, "LASSO" in `--c2`.)
- Caption of `disk`: Ridge. Around x̂ the misfit grows ring by ring. The answer is where a ring first touches the disk. Drag x̂, or focus it and use the arrow keys. (x̂ in `--c3`.)
- Caption of `diamond`: LASSO. The same rings, and a diamond in place of the disk. Its corners are on the axes, where one of the numbers is zero.
- Caption of `prices`: The two coefficients at every price: x₁ solid, x₂ dashed. The short upright marks are where LASSO reaches zero. Drag to set λ. (λ in `--c4`.)
- Caption of `gate`: What each price does to one coefficient: x₁ filled, x₂ hollow. The dotted lines show how far it has been pulled. Inside the shaded band LASSO gives exactly zero.
- What should click:
  - **One pull fades, the other does not.** Ridge charges ½λx² for a number x, so it pulls back with λx. The smaller the number, the weaker the pull. LASSO charges λ|x| and pulls back with λ, however small the number is. That is why only LASSO can finish the job.
  - **Slide and stop.** With no overlap each number is on its own. At a price of 1, ridge divides both by 2: 2.5 becomes 1.25 and 0.8 becomes 0.40. LASSO slides both by 1: 2.5 becomes 1.5, and 0.8 gets to zero on the way. There it stops, because on the other side of zero the pull would turn round.
  - **The corner.** Charging a price gives the same answers as setting a budget. So let the rings grow until one touches the region that the budget allows. A disk has no corners, and the touching point is nearly always one where both numbers are in use. A diamond has corners that stick out, and they are on the axes. Drag
    x̂ about: with no overlap and a price of 1, LASSO has a zero for more than half of the places it can be.
  - **Near copies: ridge shares.** Set the overlap to 0.9. The two columns now say almost the same thing. The data knows x₁ + x₂ well and hardly knows x₁ − x₂, so the rings are long and thin. At a price of 1, ridge keeps 66% of the sum and 9% of the difference. The two numbers end up nearly equal, at 1.16 and 1.00.
  - **Near copies: LASSO chooses.** With the same overlap, LASSO keeps both until the price is 1.52. Then it drops x₂, and x₁ carries the load for both. At a price of 2 the data still pulls on x₂ with 1.95. So a zero does not say that x₂ is useless. It says that x₂ is not worth its price beside x₁.
  - **The two ends.** At a price of zero both answers are x̂. As the price grows, ridge comes closer and closer to zero and does not stop there at any price. LASSO is at zero from a finite price on: the strongest pull that the data has when x is zero, which is 2.50 at the start.
  - **Mind the ½.** Here the misfit is ½|Ax − y|². Many books leave the ½ out and still charge λ(|x₁| + |x₂|). Then LASSO slides by λ/2, and every price in this tool has to be doubled. For ridge nothing changes, as long as both terms lose their ½.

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

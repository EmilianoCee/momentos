# Plan: Gradient descent on a bowl

```json plan
{
  "id": "gradient-descent",
  "title": "Gradient descent on a bowl",
  "status": "built",
  "kind": "tool",
  "courses": ["EECS 127"],
  "topics": ["gradient-descent", "gd-convergence"],
  "prerequisites": ["gradient", "hessian", "eigenvectors"],
  "size": "M",
  "tool": "maths/optimization/gradient-descent.html",
  "checks": "plans/checks/gradient-descent.py"
}
```

## Concept

On a bowl, gradient descent multiplies the error along each axis by a fixed number at every step: 1 − ηλ, with λ the curvature along that axis.
The steep axis sets the largest step that works, and the flat axis sets how long it takes.

## Picture

The bowl is f = ½(λ₁s² + λ₂t²). s is the error along its steep axis and t the error along its flat axis, both measured from the middle of the bowl.
λ₁ and λ₂ are the curvatures, with λ₁ never below λ₂. The path starts at x₀, and one step takes away η times the gradient. A point is written e = [s, t], the steep
error first. Everything is a plain number with no unit, except n, which counts steps.

Layout, from top to bottom inside `main`: the title, the lede, a `.pair` with figure 1 (`bowl`) on the left and figure 2 (`factors`) on the right, two rows of
controls across the full width, a `.bench` with figure 3 (`errors`) on the left and the three cards, one above the other, on the right, then the `.notes`
section. The tool's own CSS sets `margin-top: 0` on that `.pair` and `margin-top: 28px` on that `.bench`.

**Common to all figures.** A label is 16 px italic serif with a 4 px `--surface` outline behind the letters. "A label at a point" means centered on it: `text-anchor` middle,
baseline 5 px under it. "A label from a point" starts there: `text-anchor` start, with the baseline at the Y given. Labels are drawn after everything else except the transparent
handles. Axis numbers and axis titles are 10 px `--mono` in `--ink-3`. What falls outside a viewBox is cut off. On a screen up to 560 px wide, labels are 21 px, axis numbers and
titles are 15 px in figures 1 and 2 and 17 px in figure 3.

**Figure 1, `bowl`, viewBox 520 by 360.** The bowl from above. The point (X, Y) of the plane is at (260 + 75X, 180 − 75Y), and e is at the point `toPlane(e)`, which
tilts the flat axis 16.3° from the horizontal. In this order, the later over the earlier:
- Contour lines at the heights 0.2k² for k = 1 to 12, in `--line`, 1 px, no fill. For each, [a, b] = `contour(l1, l2, height)`: an SVG ellipse with
  its center at (260, 180), rx = 75b and ry = 75a, turned by `rotate(-16.26)` about its center. When b is `null` it is two straight lines, from [a, −6] to [a, 6] and from [−a, −6] to [−a, 6].
- The contour line through x₀, drawn the same way at the height `bowl(l1, l2, e)`, in `--ink-3`, 1.2 px, dashed (5 4). At height 0 it is not drawn.
- The steep axis from [−4, 0] to [4, 0] in `--c1`, 1.4 px, and the flat axis from [0, −6] to [0, 6] in `--c2`, 1.4 px, or 3 px when λ₂ is 0. Both at opacity 0.75.
- The path in `--c3`: a line of 1.8 px through the points of `path(l1, l2, eta, e, n)`, with a dot of radius 3 px at each point after the first. Stop after the first point whose s or t is
  beyond 100 in size.
- When n is at least 1 and the first step is longer than 14 px on the screen: the right-angle mark at x₀ between the first step and the contour line. With m the unit arrow of the first step on the screen and
  q = (−m₂, m₁): the open line x₀ + 14m, x₀ + 14(m + q), x₀ + 14q, in `--ink-2`, 1 px.
- x*, the lowest point: a circle of radius 4.5 px filled with `--surface`, outlined in `--ink`, 1.6 px, at [0, 0]. When λ₂ is 0 it stands at [0, t of x₀], the lowest point nearest to x₀.
- x₀: a dot of radius 7 px in `--c3`.
- Labels: "steep axis" in `--c1` from the point 10 px right of [1.9, 0] and 5 px under it. "flat axis" in `--c2`, centered at X = 56 with its baseline at Y = 264. "x*" in `--ink`, centered 14 px right of x*, baseline 20 px
  under it. "x₀" in `--c3` at the point 18 px from x₀, straight opposite to the first step of the path. When n is 0 or the first step has no length, that is straight above x₀.
- Over x₀, a transparent circle of radius 17 px: the handle.

**Figure 2, `factors`, viewBox 520 by 360.** Across: the step size η from 0 to 2.2, at x = 50 + 200η. Up: the factor r per step, at y = 125 − 95r. Things marked "clipped" are cut off outside
x = 50 to 490, y = 14 to 326. In this order:
- The band where errors shrink: a rectangle from r = 1 to r = −1 over the full width, filled with `--grid`.
- Lines across at r = 1, −1 and −2 in `--line` and at r = 0 in `--ink-3`, 1 px. Their numbers "1", "0", "−1", "−2" end at x = 42, 3 px under the line.
- Clipped: the line from r = 1 at η = 0 to r = 1 − 2.2λ₁ at η = 2.2, in `--c1`, 1.8 px, and the same with λ₂ in `--c2`.
- Clipped: the best step. With b = `choices(l1, l2).best`, the points at η = b on the two lines, or only the one on the steep line when λ₂ is 0: circles of radius 4.5 px filled with `--surface`, outlined in `--ink-2`, 1.4 px.
  A line dotted (2 4) joins them, 1 px, `--ink-2`. It is drawn under the next item, and the circles over it.
- Clipped: the current step: an upright line at η in `--c4`, 1.4 px, and two bars of 5 px from r = 0 to the factors: the steep one in `--c1`, 3 px left of the line, and the flat one in `--c2`, 3 px right of it.
- Clipped: the limit: a dot of radius 4.5 px in `--c1` at η = 2/λ₁ and r = −1.
- The handle of η: a dot of radius 7 px in `--c4` at (50 + 200η, 326), with a transparent circle of radius 17 px over it that takes the keyboard focus.
- Numbers for η at y = 350: "0.0", "0.5", "1.0", "1.5", centered. "step size η" ends at x = 490, y = 350. "factor per step, 1 − ηλ" starts at x = 56, y = 16.
- Labels: "limit" in `--c1` from 10 px right of its dot and 8 px above it. "best" in `--ink-2` from 10 px right of the upper circle, 20 px under it, or 8 px above it when that circle is at r below 0.3. "flat axis" in `--c2` from
  x = 370, 8 px above the flat line there. "steep axis" in `--c1`, ending 10 px left of the point where the steep line is at r = −0.5, baseline 5 px under it. "η" in `--c4` from 12 px right of the handle, y = 331,
  or ending 12 px left of it when η is above 2.05.

**Figure 3, `errors`, viewBox 640 by 260.** Across: the step n from 0 to 40, at x = 44 + 14.4n. Up: the error along an axis, at y = 122 − 46 × error. In this order:
- Lines across from x = 36 to 632 at the errors −2, −1, 1, 2 in `--grid` and at 0 in `--ink-3`, 1 px. The numbers "−2", "−1", "1", "2" end at x = 30, 3 px under the line.
- For every step from 0 to n, two stems from error 0: the steep error in `--c1`, 2.5 px left of the step's x, and the flat one in `--c2`, 2.5 px right of it. Both 1.8 px, with a dot of radius 2.8 px at the end. A stem stops at y = 6 or y = 238 when the
  error goes further, and then has no dot. When λ₂ is 0 the flat stems and their dots have opacity 0.35.
- Numbers for n at y = 254: 0, 5, 10, 15, 20, 25, 30, 35, centered. "step n" ends at x = 632, y = 254. "error along each axis" ends at x = 632, y = 16.

**Live lines.** Each caption starts with one line of numbers, 12.5 px `--mono`, above the caption's text. Here "after 1 step" replaces "after 1 steps", and a size of 1000 or more is written "more than 1000", or "less than −1000" below zero.
- Figure 1, in `--c3`: "after 20 steps: 0.06 from x*". The number is `distance(l2, last point of the path)`. When it is above 0 and below 0.005 it is written "less than 0.01".
- Figure 2, in `--c4`: "η = 0.80, the limit is 1.00".
- Figure 3: "after 20 steps: steep 0.00, flat 0.06", with "steep 0.00" in `--c1` and "flat 0.06" in `--c2`.

**The three cards,** each with an `h2` and a rule above it. Big lines are 26 px `--serif`, lines of numbers 13 px `--mono`, sentences 15 px `--serif` in `--ink-2`. Numbers have two decimals and a real minus sign, "−0.00" is never shown, and
percentages have no decimals. One exception keeps a factor from being rounded onto a special value: when |r| or the distance of |r| from 1 is below 0.01 but above 10⁻⁹, the factor has four decimals and its percentage two.
- "steep axis": the big line "1 − ηλ₁ = −0.60" in `--c1`, then one sentence chosen by `kind(r)`, with the percentage 100|r|:
  - `stays`: "The step is zero, so nothing moves."
  - `creeps`: "Each step leaves 84% of the error, on the same side."
  - `lands`: "One step takes away all of the error."
  - `jumps`: "Each step crosses to the other side and leaves 60% of the error."
  - `sticks`: "Each step crosses to the other side, just as far out."
  - `grows`: "Each step crosses to the other side and lands further out, at 108% of the distance."
- "flat axis": the big line "1 − ηλ₂ = 0.84" in `--c2`, and the same sentences. When λ₂ is 0 and η is not, the sentence is "The floor is level along this axis. Nothing pulls, so this number never changes."
- "both together": with N = `stepsTo(worst(l1, l2, eta), 0.01)`, the big line "27 steps to 1%" in `--ink`, "1 step to 1%" when N is 1, and "never gets to 1%" when N is `null`. Then one sentence, the first of these that holds:
  - `distance(l2, e)` is 0: "This start is already at a lowest point, so nothing moves."
  - η is 0: "The step is zero, so nothing moves."
  - N is `null`, s of x₀ is 0 and |1 − ηλ₂| is below 1 by more than 10⁻⁹: "Not from every start. This one has no error along the steep axis, so it still arrives. The smallest push to the side would never die out."
  - `kind` of the steep factor is `sticks`: "Exactly at the limit. The steep error never shrinks."
  - `kind` of the steep factor is `grows`: "Past the limit. Every step makes the steep error larger."
  - λ₂ is 0: "From any start, the steep error is then at most 1% of what it was."
  - Otherwise: "From any start, each error is then at most 1% of what it was."

  Then three lines of numbers: "best step 0.91: 23 steps", from `choices(l1, l2)` and `stepsTo(bestFactor, 0.01)`, with "1 step" for one; "limit 2/λ₁ = 1.00"; and "λ₁/λ₂ = 10.0" with one decimal, or "λ₁/λ₂: not finite" when `ratio` is `null`.

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| the steep axis: its curvature, its factor, its error, and the limit it sets | λ₁, 1 − ηλ₁, s | `--c1` |
| the flat axis: its curvature, its factor, its error | λ₂, 1 − ηλ₂, t | `--c2` |
| the path and its start | x₀ | `--c3` |
| the step size | η | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| x₀ | draggable handle in figure 1 | the starting errors s and t, no unit | s −1.4 to 1.4, t −2.4 to 2.4 | 0.1 | s = 1, t = 2 | up and down: s by 0.1; right and left: t by 0.1 |
| η | drag anywhere in figure 2; the handle takes the focus | the step size, no unit | 0 to 2.2 | 0.01 | 0.8 | right and up: the next whole hundredth up; left and down: the next one down; Page Up and Page Down: 0.1 up and down; Home: 0; End: 2.2 |
| steep curvature | slider | λ₁, no unit | 1 to 4 | 0.1 | 2 | arrow keys |
| flat curvature | slider | λ₂, no unit | 0 to 1 | 0.05 | 0.2 | arrow keys |
| steps | slider | n, in steps | 0 to 40 | 1 | 20 | arrow keys |
| step size | three buttons: "1/λ₁", "best", "limit 2/λ₁" | η | | | none pressed | Tab and Enter |
| reset | button | | | | | Enter |

- The controls stand in two rows. Row 1: the three sliders, each a `label` with its name before it and its value after it in an `output`: "steep curvature λ₁" "2.0", "flat curvature λ₂" "0.20", "steps n" "20". "λ₁" and its value are in `--c1`, "λ₂" and its value in
  `--c2`. The sliders themselves are neutral. Row 2: the text "step size:", the three buttons, "reset".
- Dragging x₀ puts it at the pointer: `toAxes` of the pointer's place in the plane, each error rounded to 0.1 and held in its range. Pressing the handle without moving the pointer changes nothing, so that a click can give it the focus.
- Pressing or dragging anywhere in figure 2 sets η to the pointer's η, rounded to 0.01 and held between 0 and 2.2, and gives the handle the focus.
- The three buttons set η exactly: to 1/λ₁, to `choices(l1, l2).best` and to `choices(l1, l2).limit`. Each carries `aria-pressed`, true when η is within 10⁻⁹ of its value. η keeps its value when a curvature changes, so a step that was safe can become too long.
- "The next whole hundredth" counts from the exact value: from 0.9091, up goes to 0.91 and down to 0.90. Page Up and Page Down add or take away 0.1 and then round to 0.01. Every key stops at 0 and at 2.2.
- The two handles have `role="slider"` and `tabindex="0"`. x₀ has `aria-label` "Start x₀: errors along the steep and the flat axis" and `aria-valuetext` such as "steep 1.0, flat 2.0". η has `aria-label` "Step size η", `aria-valuemin` 0, `aria-valuemax` 2.2, `aria-valuenow`, and
  `aria-valuetext` such as "η = 0.80".
- What moves when each control changes: x₀ moves the path, its contour line, the stems, and the last error in the live lines. η moves the path, the bars, the stems, and the numbers. λ₁ and λ₂ move the contour lines, the two lines of figure 2 with "best" and
  "limit", the path, the stems, and the numbers. n makes the path and the stems longer or shorter.
- Reset: λ₁ = 2, λ₂ = 0.2, η = 0.8, x₀ at s = 1 and t = 2, n = 20.
- Motion: nothing animates, so `prefers-reduced-motion` changes nothing. The page redraws at once when the state changes, and only then, with no `requestAnimationFrame`.
- From the console: `window.TOOL.state` is the object `{ l1, l2, eta, e, n }`, with e as [s, t], and `window.TOOL.set({ … })` changes the fields it is given and redraws.
- The one thing that should click: drag η to the right. The steep bar goes through zero, and the zigzag begins. It reaches −1, and the path runs away. The flat bar has hardly moved.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. l1 and l2 are the curvatures λ₁ and λ₂, with l1 above 0, l2 from 0 to l1, and eta is the step size η, 0 or more. e is a list [s, t] of the errors along the steep and the flat axis. Nothing has a unit except
numbers of steps.

### `factors(l1, l2, eta)`

- Returns: [1 − eta·l1, 1 − eta·l2], what one step multiplies the steep and the flat error by.
- Why it works: the slope along an axis is λ times the error there, and a step takes away η times the slope.
- Sign convention: below zero means that the step crosses to the other side.
- Valid for: a bowl, whose curvature is the same everywhere.
- Approximation: none on a bowl. For another function it holds only near its lowest point, with the curvatures found there.

### `path(l1, l2, eta, e, n)`

- Arguments: n is the number of steps, a whole number, 0 or more.
- Returns: a list of n + 1 points, the start first. Each next one is [s − eta·l1·s, t − eta·l2·t].
- Sign convention: s and t keep the signs of the figure: s is positive above the flat axis, t to the right of the steep one.
- Valid for: any e. Errors can grow very large.
- Approximation: none.

### `bowl(l1, l2, e)`

- Returns: the height (l1·s² + l2·t²)/2 above the lowest point.
- Valid for: any e.
- Approximation: none.

### `contour(l1, l2, h)`

- Arguments: h is a height, 0 or more.
- Returns: [√(2h/l1), √(2h/l2)], how far the contour line at that height reaches along the steep and the flat axis. The second is `null` when l2 is 0.
- Valid for: l1 above 0.
- Approximation: none.

### `choices(l1, l2)`

- Returns: `{ limit, best, bestFactor, ratio }`. limit = 2/l1 is the step size at which the steep factor is −1. best is the step size that makes the slower of the two errors shrink as fast as it can, bestFactor is what that step leaves of it, and ratio = l1/l2.
- Formula: best = 2/(l1 + l2), where the two factors are the same size with opposite signs, and bestFactor = (l1 − l2)/(l1 + l2).
- When l2 is 0 the flat axis has nothing to lose, so best = 1/l1, bestFactor = 0 and ratio is `null`.
- Valid for: l1 above 0, l2 from 0 to l1.
- Approximation: none.

### `worst(l1, l2, eta)`

- Returns: the larger of |1 − eta·l1| and |1 − eta·l2|: what is left, after one step, of the error that shrinks the least. When l2 is 0 only the steep one counts.
- Valid for: any step size, 0 or more.
- Approximation: none.

### `stepsTo(rho, part)`

- Arguments: rho is a factor per step, 0 or more; part is the share of the error that may be left, between 0 and 1.
- Returns: the smallest whole number of steps n with rhoⁿ at most part. `null` when rho is 1 − 10⁻⁹ or more: it never gets there.
- Formula: 1 when rho is below 10⁻⁹. Otherwise the larger of 1 and ln(part)/ln(rho) − 10⁻⁹ rounded up.
- Valid for: the ranges above.
- Approximation: none, apart from the 10⁻⁹ margins, which stand in for "exactly equal" in floating point.

### `kind(r)`

- Arguments: r is a factor, 1 or less.
- Returns: a word. With margins of 10⁻⁹ for "equal": "stays" for 1, "creeps" between 0 and 1, "lands" for 0, "jumps" between −1 and 0, "sticks" for −1, "grows" below −1.
- Valid for: any r up to 1.
- Approximation: none.

### `toPlane(e)` and `toAxes(p)`

- `toPlane(e)` returns the point [X, Y] = [0.96t − 0.28s, 0.28t + 0.96s] of figure 1's plane. `toAxes(p)` goes back: [s, t] = [0.96Y − 0.28X, 0.96X + 0.28Y].
- Sign convention: X to the right and Y up. The flat axis points to the right and a little up, the steep one up and a little to the left.
- Valid for: any numbers.
- Approximation: none. 0.28² + 0.96² is exactly 1.

### `distance(l2, e)`

- Returns: how far e is from the nearest lowest point: √(s² + t²), or |s| when l2 is 0, because then every point of the flat axis is a lowest point.
- Valid for: any e.
- Approximation: none.

## Check cases

Computed by `plans/checks/gradient-descent.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "factors", "args": [2, 0.2, 0.8], "expect": [-0.6, 0.84], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting bowl and step: the steep error is multiplied by −0.60 each step, the flat one by 0.84"},
  {"fn": "factors", "args": [2, 0.2, 0.1], "expect": [0.8, 0.98], "tol": 1e-09, "units": "no unit", "tag": "sign", "note": "a small step: both factors are above 0, so the path crosses neither axis"},
  {"fn": "factors", "args": [2, 0.2, 0], "expect": [1.0, 1.0], "tol": 1e-09, "units": "no unit", "tag": "limit-zero", "note": "a step of zero: both factors are 1 and nothing moves"},
  {"fn": "path", "args": [2, 0.2, 0.8, [1, 2], 3], "expect": [[1.0, 2.0], [-0.6, 1.68], [0.36, 1.4112], [-0.216, 1.185408]], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the start (1, 2), first the steep error and then the flat one, and three steps: the steep error changes sign every time"},
  {"fn": "path", "args": [2, 0.2, 0.5, [1, 2], 2], "expect": [[1.0, 2.0], [0.0, 1.8], [0.0, 1.62]], "tol": 1e-09, "units": "no unit", "tag": "other", "note": "a step of 1/λ₁: one step puts the path on the flat axis, and it stays there"},
  {"fn": "path", "args": [2, 0.2, 1, [1, 2], 2], "expect": [[1.0, 2.0], [-1.0, 1.6], [1.0, 1.28]], "tol": 1e-09, "units": "no unit", "tag": "breaks", "note": "exactly at the limit 2/λ₁: the steep error jumps between 1 and −1 for ever"},
  {"fn": "path", "args": [2, 0.2, 1.2, [0, 2], 3], "expect": [[0.0, 2.0], [0.0, 1.52], [0.0, 1.1552], [0.0, 0.877952]], "tol": 1e-09, "units": "no unit", "tag": "breaks", "note": "past the limit, but with no steep error at the start: the path still goes in along the flat axis"},
  {"fn": "path", "args": [2, 0, 0.8, [1, 2], 3], "expect": [[1.0, 2.0], [-0.6, 2.0], [0.36, 2.0], [-0.216, 2.0]], "tol": 1e-09, "units": "no unit", "tag": "limit-zero", "note": "a valley with a level floor: the flat number stays 2, and the path ends at the lowest point nearest to the start"},
  {"fn": "path", "args": [4, 0.05, 2.2, [1, 2], 0], "expect": [[1.0, 2.0]], "tol": 1e-09, "units": "no unit", "tag": "other", "note": "no steps: only the start"},
  {"fn": "bowl", "args": [2, 0.2, [1, 2]], "expect": 1.4, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the height of the starting point: half of 2 × 1² + 0.2 × 2²"},
  {"fn": "contour", "args": [2, 0.2, 1.4], "expect": [1.183215956619923, 3.741657386773941], "tol": 1e-06, "units": "no unit", "tag": "typical", "note": "the contour line through the starting point reaches 1.18 along the steep axis and 3.74 along the flat one"},
  {"fn": "contour", "args": [2, 0, 1.4], "expect": [1.183215956619923, null], "tol": 1e-06, "units": "no unit", "tag": "limit-zero", "note": "a level floor: the contour line is a pair of straight lines, with no end along the flat axis"},
  {"fn": "choices", "args": [2, 0.2], "expect": {"limit": 1.0, "best": 0.9090909090909091, "bestFactor": 0.8181818181818182, "ratio": 10.0}, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting bowl: the limit is 1, the best step is 0.909, and there each error keeps 9/11 of its size per step"},
  {"fn": "choices", "args": [1, 1], "expect": {"limit": 2.0, "best": 1.0, "bestFactor": 0.0, "ratio": 1.0}, "tol": 1e-09, "units": "no unit", "tag": "other", "note": "a round bowl: the best step of 1 lands on the lowest point in one go"},
  {"fn": "choices", "args": [2, 0], "expect": {"limit": 1.0, "best": 0.5, "bestFactor": 0.0, "ratio": null}, "tol": 1e-09, "units": "no unit", "tag": "breaks", "note": "a level floor: only the steep axis counts, so the best step is 1/λ₁ and not 2/(λ₁ + λ₂)"},
  {"fn": "choices", "args": [4, 0.05], "expect": {"limit": 0.5, "best": 0.49382716049382713, "bestFactor": 0.9753086419753086, "ratio": 80.0}, "tol": 1e-09, "units": "no unit", "tag": "limit-infinity", "note": "the longest valley on the page, 80 to 1: the best step is just short of the limit and still keeps 97.5% of the error"},
  {"fn": "worst", "args": [2, 0.2, 0.8], "expect": 0.84, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the flat axis is the slower one"},
  {"fn": "worst", "args": [2, 0.2, 0.99], "expect": 0.98, "tol": 1e-09, "units": "no unit", "tag": "other", "note": "just under the limit the steep axis is the slower one: 0.98"},
  {"fn": "worst", "args": [2, 0, 0.8], "expect": 0.6, "tol": 1e-09, "units": "no unit", "tag": "limit-zero", "note": "a level floor: the flat axis does not count, so the steep one sets the pace"},
  {"fn": "stepsTo", "args": [0.84, 0.01], "expect": 27, "tol": 1e-09, "units": "steps", "tag": "typical", "note": "0.84 per step: 1% is left after 27 steps"},
  {"fn": "stepsTo", "args": [0.1, 0.01], "expect": 2, "tol": 1e-09, "units": "steps", "tag": "other", "note": "0.1 per step: exactly 1% after 2 steps, which counts"},
  {"fn": "stepsTo", "args": [0, 0.01], "expect": 1, "tol": 1e-09, "units": "steps", "tag": "limit-zero", "note": "a factor of 0: one step"},
  {"fn": "stepsTo", "args": [0.9995, 0.01], "expect": 9209, "tol": 1e-09, "units": "steps", "tag": "limit-infinity", "note": "the flattest floor and the smallest step on the page: 9209 steps"},
  {"fn": "stepsTo", "args": [1, 0.01], "expect": null, "tol": 1e-09, "units": "steps", "tag": "breaks", "note": "a factor of 1: never"},
  {"fn": "kind", "args": [0.84], "expect": "creeps", "tol": 1e-09, "units": "a word", "tag": "typical", "note": "between 0 and 1: closer, on the same side"},
  {"fn": "kind", "args": [-0.6], "expect": "jumps", "tol": 1e-09, "units": "a word", "tag": "sign", "note": "between −1 and 0: across to the other side, and closer"},
  {"fn": "kind", "args": [0], "expect": "lands", "tol": 1e-09, "units": "a word", "tag": "limit-zero", "note": "0: there in one step"},
  {"fn": "kind", "args": [1], "expect": "stays", "tol": 1e-09, "units": "a word", "tag": "other", "note": "1: nothing changes"},
  {"fn": "kind", "args": [-1], "expect": "sticks", "tol": 1e-09, "units": "a word", "tag": "other", "note": "−1: across to the same distance"},
  {"fn": "kind", "args": [-1.08], "expect": "grows", "tol": 1e-09, "units": "a word", "tag": "other", "note": "below −1: across, and further out"},
  {"fn": "toPlane", "args": [[1, 2]], "expect": [1.64, 1.52], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the start in the plane of the figure: steep 1 and flat 2 is the point (1.64, 1.52)"},
  {"fn": "toAxes", "args": [[1.64, 1.52]], "expect": [1.0, 2.0], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "and back again"},
  {"fn": "distance", "args": [0.2, [1, 2]], "expect": 2.23606797749979, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the start is √5 from the lowest point"},
  {"fn": "distance", "args": [0, [1, 2]], "expect": 1.0, "tol": 1e-09, "units": "no unit", "tag": "limit-zero", "note": "a level floor: the nearest lowest point is only 1 away"}
]
```

## Misconceptions

- "The negative gradient points at the lowest point." What the tool shows instead: at the start the first step goes almost straight down across the valley, at right angles to the dashed contour line, while x* lies down and to the left.
- "A bigger step gets there faster." What the tool shows instead: at η = 0.99 the page counts 228 steps to 1%, as many as at η = 0.1. The best step, 0.91, takes 23.
- "A zigzag means the step is past the limit." What the tool shows instead: at the best step the path zigzags the whole way in. The steep factor is −0.82: across, and closer.
- "Each step is at right angles to the one before." What the tool shows instead: with a fixed step size the corners are sharper than that. Only the first step and the contour line it leaves are at right angles.
- "The flat direction limits the step size." What the tool shows instead: move the flat curvature and "limit" stays where it is. Move the steep one and it moves.
- "It came in from this start, so it comes in from every start." What the tool shows instead: with η = 1.2 and x₀ exactly on the flat axis the path arrives. Move x₀ by 0.1 to one side and it runs away.
- "A level floor is the worst long valley of all." What the tool shows instead: with η at "best", the flat curvature 0.05 needs 93 steps. At 0 it needs one, because there is nowhere to go along the floor.

## Quiz hooks

The same content is in `rubrics/maths/optimization.json`.

### `gradient-descent`

- L2 looks like: computes a few steps by hand for a given function, start and step size, with the right gradient, including the 2 from a squared length.
- L3 looks like: sketches the path on the contour lines: each step at right angles to the line it starts from, shorter as the ground levels out; says why it does not head for the bottom of a long valley; predicts what a smaller or a larger step does to the picture.
- L4 looks like: sets it up for a problem that is not presented as one, chooses the step from the curvature, and says what it will find when the function has several lowest points or none; says when another method is the better tool.
- Missteps:
  - takes the negative gradient to point at the lowest point
  - adds the gradient instead of taking it away
  - loses the 2 when differentiating a squared length, or the transpose of A in the gradient of |Ax − y|²
  - evaluates the gradient at the old start in every step instead of at the current point
  - expects each step to be at right angles to the one before, which holds only when every step goes to the lowest point on its line
- Seeds, to be varied and never asked word for word:
  - predict: two bowls share a bottom, one with circles and one with long ellipses as contour lines, and you start at the same point, off the axes of the ellipses: how do the first steps differ in direction?
  - explain: why the steps get shorter near the bottom although the step size is never changed.
  - limit: the step size goes toward zero while the number of steps grows: what curve does the path follow, and at what angle does it cross the contour lines?
  - transfer: a quantity you can only measure at the point where you stand, together with its slope: find the setting that makes it smallest, and say what could make the method stop in the wrong place.

### `gd-convergence`

- L2 looks like: writes the error after a step as (I − ηQ) times the error before, finds the factor 1 − ηλ for each eigenvalue, and gives the range of η that converges from every start.
- L3 looks like: explains the path from the factors: which axis zigzags and why, which one is slow; sketches the factors against η with the limit and the best step; predicts the effect of making one curvature larger.
- L4 looks like: uses the factors without being told to: chooses η and estimates the number of steps, handles zero curvature and special starts, moves the result to least squares or ridge regression with the right factor of 2, and says what changes when the function is not a quadratic.
- Missteps:
  - asks only for 1 − ηλ to be below 1, and forgets that it must also be above −1
  - uses the smallest curvature for the limit on the step size
  - gives 2 over the largest eigenvalue of AᵀA as the limit for |Ax − y|², whose curvatures are twice those eigenvalues
  - takes a zigzag as a sign that the step is past the limit
  - concludes from one start that converges that every start does
- Seeds, to be varied and never asked word for word:
  - predict: the function is multiplied by 10 and the step size is left as it was: what happens to the factor that multiplies each error at every step, to the largest step size that still works, and to the path?
  - explain: why one step size cannot be good for a steep and a flat direction at the same time.
  - limit: the bowl is x² + c·y², you start off both axes, and you use one fixed step size that works: what happens to the number of steps that bring you within a small distance of the bottom as c shrinks to zero, and where does the method end at c = 0?
  - transfer: a discrete-time controller corrects a fixed share of the remaining error at every sample: find the shares for which it settles, overshoots and settles, or runs away.

## Where this shows up

- `difference-equations`: along each axis the error obeys e[n+1] = (1 − ηλ)e[n], a first-order recursion.
- `stability-from-poles`: 1 − ηλ is a pole in the z-plane. Inside the unit circle the error dies out, and a pole on the negative side makes it alternate.
- `hessian`: the two curvatures are its eigenvalues, and the two axes are its eigenvectors.
- `condition-number`: λ₁/λ₂ is the condition number of the bowl. It sets the number of steps.
- `least-squares`: |Ax − y|² is such a bowl, with curvatures 2σ₁² and 2σ₂². So the limit is 1/σ₁², and the ratio is the condition number of A squared.
- `minimum-norm-solution`: when the floor is level, descent from zero ends at the shortest of the lowest points.
- `newtons-method`: give each axis its own step, 1/λ. Then both factors are zero and one step is enough.
- `strong-convexity-and-smoothness`: for a function that is not a bowl, the smallest and the largest curvature take the places of λ₂ and λ₁.
- `stochastic-gradient-descent`: the same steps with a noisy gradient.
- Later: CS 189: training a model is this walk with many axes. Putting the inputs on one scale makes the bowl rounder.
- Later: EE 221A: a discrete-time system settles when every eigenvalue is inside the unit circle. Here they are the factors 1 − ηλ.

## Page text

- Header `Concept:` On a bowl, gradient descent multiplies the error along each axis by 1 − ηλ at every step, so the steep axis sets the largest step and the flat axis sets the wait
- Header `Course:` EECS 127 (gradient descent on a quadratic, step size and speed)
- Header `Play with:` Drag the start, drag the step size, change the steep and the flat curvature
- Header `Should click:` One step size has to serve both axes: too long for the steep one and the path runs away, too short for the flat one and it crawls
- Title: Gradient descent on a bowl
- Lede: Start at **x₀** and step downhill, again and again. The step size **η** is the same everywhere, but the bowl is not: it is **steep** one way and **flat** the other. Each axis multiplies its own error by its own number at every step. Those two numbers are the whole
  story of the path. (x₀ in `--c3`, η in `--c4`, "steep" in `--c1`, "flat" in `--c2`.)
- Caption of `bowl`: The bowl from above. Contour lines are at fixed heights, so they crowd where it is steep. The dashed one goes through x₀, and the first step leaves it at right angles. Drag x₀, or focus it and use the arrow keys. (x₀ in `--c3`.)
- Caption of `factors`: What one step multiplies each error by, for every step size. Inside the shaded band the error shrinks. Below zero it changes sides. Drag to set η, or focus its handle and use the arrow keys. (η in `--c4`.)
- Caption of `errors`: The same path, one axis at a time. A stem that changes sides is the zigzag. A stem that hardly gets shorter is the wait.
- What should click:
  - **Two axes, two numbers.** The slope along an axis is its curvature times the error there. A step takes away η times the slope. So the error is multiplied by 1 − ηλ, the same number every time. The steep axis has 1 − ηλ₁, the flat one 1 − ηλ₂, and neither knows about the other.
  - **Downhill is not toward the bottom.** The first step leaves the contour line at right angles. That points at x* only when the bowl is round or when x₀ is on one of the axes. In a long valley it points across the valley, because that is where the slope is.
  - **Where the zigzag comes from.** Drag η up from 0.1. The steep factor falls, and at 1/λ₁ it is zero: one step lands on the floor of the valley. Beyond that it is negative. Each step crosses the floor to the other side. That is no fault yet, since the error still shrinks as long as the factor is above −1.
  - **The steep axis sets the limit.** Its factor is the first to leave the shaded band, at η = 2/λ₁. Beyond it every step lands further out. The flat axis would have allowed a step of 2/λ₂, at the start ten times as long.
  - **The flat axis sets the wait.** A step that is safe for the steep axis is far too short for the flat one. The best step makes the two factors the same size, one on each side of zero, at 2/(λ₁ + λ₂). Even then, getting to 1% takes about 2.3 times λ₁/λ₂ steps when the valley is long.
  - **A lucky start.** Press "limit 2/λ₁", move η a little further, and drag x₀ onto the flat axis. The steep error is zero, and zero times any number is zero, so the path still arrives. On a computer the rounding of the numbers is push enough to end that, sooner or later. "Converges" should mean: from every start.
  - **When the floor is level.** Lower the flat curvature and the wait grows and grows. At exactly zero it is gone. Nothing pulls along the floor, but every point of it is equally low, so there is nothing to wait for. The path ends at the lowest point nearest to where it began.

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

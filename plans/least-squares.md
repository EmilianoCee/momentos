# Plan: Least squares

```json plan
{
  "id": "least-squares",
  "title": "Least squares",
  "status": "built",
  "kind": "tool",
  "courses": ["EECS 127"],
  "topics": ["least-squares", "projection", "orthogonal-complement"],
  "prerequisites": ["dot-product", "norm", "linear-systems"],
  "size": "M",
  "tool": "maths/linear-algebra/least-squares.html",
  "checks": "plans/checks/least-squares.py"
}
```

## Concept

Three readings that no straight line goes through are one arrow y in three dimensions, and every line you could draw is
a point Ax in a flat plane. The best line is the point of the plane right under y: there the leftover e = y − Ax is at
right angles to every column of A, and nowhere else is it shorter.

## Picture

A sensor gives three readings y₁, y₂, y₃ in volts at three times t₁, t₂, t₃ in seconds. A line has an intercept x₁ in
volts and a slope x₂ in volts per second. The matrix A has the columns a₁ = (1, 1, 1) and a₂ = (t₁, t₂, t₃), so
Ax = x₁a₁ + x₂a₂ is the line's height at the three times. The page shows the same situation three times.

Layout, from top to bottom inside `main`: the title, the lede, a `.pair` with figure 1 (`data`) on the left and figure 2
(`space`) on the right, the controls across the full width, a `.bench` with figure 3 (`cut`) on the left and the readouts
in the `aside` on the right, then the `.notes` section. The tool's own CSS sets `margin-top: 0` on that `.pair` and
`margin-top: 28px` on that `.bench`.

**Figure 1, `data`, viewBox 520 by 420.** The readings and the line. A time t is at X = 56 + 106t and a voltage v is at
Y = 320 − 60v. The plot area runs from X = 56 to 480 (0 to 4 s) and from Y = 20 to 380 (5 V down to −1 V). In this order:
- Grid lines in `--grid` at 0, 1, 2, 3, 4 s and at −1, 0, 1, 2, 3, 4, 5 V. The lines t = 0 and v = 0 are in `--line`. The
  numbers, in `--ink-3`, 10 px `--mono`: volts to the left of the plot (right-aligned at X = 48), seconds under it (Y = 394).
- Axis names in `--ink-3`: "reading y (V)" at (56, 13) and "time t (s)", right-aligned, at (500, 410).
- The line x₁ + x₂t from t = 0 to 4 s in `--c2`, 2.4 px. The line, the misses and the fitted points are clipped to
  Y = 20 to 380, and to X = 40 to 520 so that a bar at 0 s or 4 s keeps its full width and its label. The readings are not clipped.
- For each reading i, its miss: an upright segment in `--c3`, 4 px, from the line's height (Ax)ᵢ to yᵢ. Beside its middle,
  8 px to the right, the label e₁, e₂ or e₃ in `--c3`, italic, 13 px. The label is hidden when |eᵢ| is below 0.35 V.
- The fitted point (tᵢ, (Ax)ᵢ): a dot of radius 3.5 px in `--c2`.
- The reading (tᵢ, yᵢ): a dot of radius 7 px in `--c1`, with its number 1, 2 or 3 in `--c1`, 11 px, 9 px above
  the dot's center: ending 12 px to its left, or starting 12 px to its right for a reading at 0 s. Over each reading, a transparent circle of radius 17 px is the drag handle.
- When all three times are 2 s, the three readings with their misses and fitted points are drawn side by side, at X = 232,
  268 and 304, and the note "all three at 2 s, drawn side by side" stands at (268, 372), centered, in `--ink-3`, 10 px.

**Figure 2, `space`, viewBox 520 by 420.** The same thing with one axis per reading. A point p = (p₁, p₂, p₃) in volts is
drawn at (260 + 56·right, 210 − 56·up), with right and up from `view(p, yaw, pitch, [2, 2, 2])`. The reading-2 axis is
upright. The view starts at yaw −30° and pitch 22°. In this order, the later over the earlier:
- The box from 0 to 4 V on every axis: its 12 edges in `--line`, 1 px. In `--ink-3`, 10 px italic: "0", 8 px left of and
  12 px under the corner (0, 0, 0); "reading 1 = 4 V" centered 16 px under the corner (4, 0, 0); "reading 2 = 4 V" centered 8 px
  above (0, 4, 0); "reading 3 = 4 V" centered 16 px under (0, 0, 4).
- The plane of every Ax, inside the box: the polygon with the corners from `reach(t, 4)`, filled in `--c4` at opacity 0.10
  and outlined in `--c4` at opacity 0.5, 1 px. When `reach` returns two corners it is a line between them, `--c4`, 1.6 px.
- The path to Ax: a dotted (3 4) `--c4` line, 1.2 px, from the origin to x₁a₁ and on to x₁a₁ + x₂a₂.
- The columns, as arrows from the origin in `--c4`, 2.4 px: a₁ drawn for 1 V, with its tip at (1, 1, 1) V, and a₂ drawn for
  1 V/s, with its tip at (t₁, t₂, t₃) V. Labels "a₁" 18 px and "a₂" 20 px under their tips.
- The perpendicular from y to the plane: a dashed (5 4) `--ink-3` line, 1.2 px, from y to the best point `bestFit(…).fit`, with a
  hollow circle there, radius 4.5 px, stroke `--c2`, 1.6 px, fill `--surface`.
- The right-angle mark at the best point, only when `split(…).height` is 0.4 V or more: three points joined by an `--ink-2`
  line, 1 px, at best + 0.3w, best + 0.3w + 0.3n and best + 0.3n, in volts. Here n is the best leftover divided by its
  length, and w is Ax − best divided by its length, or a₁/√3 when that length is below 0.05 V.
- Ax: an arrow from the origin in `--c2`, 2.4 px, label "Ax" 16 px right of and 14 px under its tip.
- e: an arrow from Ax to y in `--c3`, 3 px, label "e" 14 px right of its middle, hidden when |e| is below 0.4 V.
- y: an arrow from the origin in `--c1`, 2.4 px, label "y" 10 px above its tip.
- Arrow heads are 11 px long and 9.2 px wide. An arrow shorter than 1 px on the screen is not drawn. Labels are 16 px
  italic serif with a 4 px `--surface` outline behind the letters, and all of them are drawn last, over the arrows. What falls outside the viewBox is cut off.

**Figure 3, `cut`, viewBox 640 by 300.** A straight cut through figure 2 that holds y, the best point and Ax, at true
length. Lengths come from `split(t, y, x)`. The scale is s = 60 px per volt, or 460/along px per volt when along is above
460/60 V, the same across and up, so the right angle is a true right angle. The best point is at (120, 236).
- The plane seen edge-on: a line in `--c4`, 1.6 px, from (30, 236) to (620, 236). Under it, right-aligned at (620, 276), in
  `--c4`, 11 px: "every line you could draw: the plane, seen edge-on". When `bestFit(…).unique` is false the text is
  "every line you could draw: now a line, not a plane".
- The shortest leftover: a dashed (5 4) `--c3` line, 1.6 px, from the best point up to y at (120, 236 − s·height). To its
  left, right-aligned at X = 110 and at its middle, "2.45 V" in `--c3`. This label is hidden when height is below 0.4 V.
- The leftover e: a solid `--c3` line, 3 px, from Ax at (120 + s·along, 236) to y, with "|e| = 3.02 V" in `--c3` 12 px right of its
  middle and 12 px above it.
- The distance along the plane: "1.77 V" in `--c2`, centered under the segment from the best point to Ax, at Y = 254.
- The right-angle mark at the best point, 12 px, `--ink-2`, only when s·height is above 20 px.
- Dots: y in `--c1`, radius 6 px; the best point hollow as in figure 2; Ax in `--c2`, radius 5 px, drawn last.
- A scale bar in `--ink-3` from (30, 282) to (30 + s, 282) with "1 V" 6 px to its right.

On a screen up to 560 px wide the figures' small text is 15 px, the labels e₁ to e₃ 18 px and the arrow labels 21 px, so
that they can still be read when the figures shrink.

**Readouts, in the aside,** in `.read`, numbers with two decimals, a real minus sign, and no "−0.00":
- Three rows: "y (0.50, 4.00, 1.50) V" in `--c1`; "Ax (2.25, 3.00, 3.75) V" in `--c2`; "e = y − Ax (−1.75, 1.00, −2.25) V" in `--c3`.
- A card named "leftover |e|" with the big number "3.02 V" in `--c3`. Under it three lines: "|e|² = e₁² + e₂² + e₃² = 9.13 V²",
  "shortest possible: 2.45 V", and "angle between e and the plane: 54.2°" (one decimal). The first is the sum
  of the three squared misses, not the square of a rounded length. When `split(…).angle` is null the third line is
  "e is zero: the line goes through all three readings".
- A card named "e against a₁, the ones" with "a₁·e = −3.00 V" in `--c3`, and one sentence. Below −0.005: "The misses add up to
  less than zero: lower the line." Above 0.005: "The misses add up to more than zero: raise the line." Otherwise:
  "The misses add up to zero: raising or lowering the line does not help."
- A card named "e against a₂, the times" with "a₂·e = −6.50 V·s" in `--c3`, and one sentence. Below −0.005: "Weighted by time, the
  misses add up to less than zero: turn the line down." Above 0.005: "Weighted by time, the misses add up to more than
  zero: turn the line up." Otherwise: "Weighted by time, the misses add up to zero: turning the line does not help."
- When both are within 0.005 of zero, a last line in `--ink`: "e is at right angles to both columns. No line does better." When
  `bestFit(…).unique` is also false, the line is instead: "e is at right angles to both columns, but they point the same way: every line
  through 2.00 V at 2 s does equally well." The 2.00 is the first entry of `bestFit(…).fit`.

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| the readings | y | `--c1` |
| the line's heights at the three times | Ax | `--c2` |
| the leftover, and its three misses | e = y − Ax | `--c3` |
| the columns, and the plane they reach | a₁, a₂ | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| reading 1 | draggable handle in figure 1, upright only | y₁ in V | 0 to 4 | 0.1 | 0.5 | up and down: 0.1; Page Up and Page Down: 0.5; Home: 0; End: 4 |
| reading 2 | the same | y₂ in V | 0 to 4 | 0.1 | 4 | the same |
| reading 3 | the same | y₃ in V | 0 to 4 | 0.1 | 1.5 | the same |
| times | three buttons, "1, 2, 3 s", "0, 1, 4 s", "all at 2 s" | t in s | (1, 2, 3), (0, 1, 4), (2, 2, 2) | | (1, 2, 3) | Tab and Enter |
| intercept | slider | x₁ in V | −4 to 8 | 0.05 | 1.5 | arrows: one step |
| slope | slider | x₂ in V/s | −2 to 2 | 0.05 | 0.75 | arrows: one step |
| best line | button, "go to the best line" | | | | | Enter |
| keep | checkbox, "keep the best line" | | off, on | | off | Space |
| view | drag anywhere in figure 2 | yaw and pitch in degrees | yaw free, pitch −30 to 85 | 0.5° per px | −30, 22 | with figure 2 focused, arrows: 5° |
| view back | button, "turn the view back" | | | | | Enter |
| reset | button | | | | | Enter |

- The controls stand in three rows: the three times buttons after the word "times"; the two sliders, each with its value
  beside it, "x₁ = 1.50 V" and "x₂ = 0.75 V/s"; the buttons "go to the best line", "turn the view back" and "reset", then the checkbox.
- The times buttons carry `aria-pressed`. Each reading handle has `role="slider"`, `tabindex="0"`, `aria-valuemin` 0, `aria-valuemax` 4,
  `aria-valuenow`, and `aria-valuetext` such as "reading 1: 0.5 V at 1 s". Figure 2 has `tabindex="0"` and the label "The readings
  as one arrow in three dimensions. Arrow keys turn the view."
- Dragging a reading follows the pointer's height only, held between 0 and 4 V and rounded to 0.1 V.
- Dragging in figure 2 by dx px to the right and dy px down changes yaw by −0.5·dx and pitch by +0.5·dy degrees. The right arrow
  does what a 10 px drag to the right does, and the other three arrows likewise.
- What moves when each control changes: a reading moves its dot, its miss, y in figure 2, figure 3 and the readouts. The
  times move the dots sideways, tilt the plane and move a₂. Intercept and slope move the line, Ax, e, figure 3 and the
  readouts. The view controls redraw figure 2 only.
- "go to the best line" moves x from where it is to `bestFit(t, y, x₂).x` in a straight line. The state holds the exact values; the
  slider thumbs stand at the nearest step.
- With "keep the best line" on, turning it on runs that same move, and after it every change of a reading or of the times sets x
  to `bestFit(t, y, x₂).x` at once. Moving either slider turns the checkbox off. Pressing any of the three times buttons with the
  checkbox off leaves x as it is.
- Reset: readings 0.5, 4 and 1.5 V, times 1, 2, 3 s, x₁ = 1.5 V, x₂ = 0.75 V/s, "keep the best line" off, yaw −30°, pitch 22°.
- Motion: only the move to the best line animates. It takes 600 ms, and at the fraction u of that time x has gone
  u²(3 − 2u) of the way. Touching any control during it stops it where it is and then applies the control. Under
  `prefers-reduced-motion` the move is immediate. The page redraws only when the state changes, at most once per frame.
- From the console: `window.TOOL.state` is the object `{ t, y, x, keep, yaw, pitch }`, and `window.TOOL.set({ … })` changes the fields it is given and redraws.
- The one thing that should click: while the leftover leans toward a column, moving that way shortens it. It is
  shortest when it leans toward none of them, which is at right angles to the whole plane.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. t is a list of three times in s, y a list of three
readings in V, x the list [x₁ in V, x₂ in V/s], and e a list of three misses in V.

### `fitted(t, x)`

- Returns: the list of the line's heights at the three times, Ax, in V.
- Formula: (Ax)ᵢ = x₁ + x₂tᵢ.
- Sign convention: x₂ is positive when the line rises with time.
- Valid for: any numbers.
- Approximation: none.

### `leftover(t, y, x)`

- Returns: the list e = y − Ax in V.
- Formula: eᵢ = yᵢ − (x₁ + x₂tᵢ).
- Sign convention: positive when the reading is above the line.
- Valid for: any numbers.
- Approximation: none.

### `norm(v)`

- Arguments: v, a list of three numbers in V.
- Returns: its length √(v₁² + v₂² + v₃²) in V.
- Valid for: any numbers.
- Approximation: none.

### `columnDots(t, e)`

- Returns: the list [a₁·e in V, a₂·e in V·s].
- Formula: a₁·e = e₁ + e₂ + e₃ and a₂·e = t₁e₁ + t₂e₂ + t₃e₃. These are the two entries of Aᵀe.
- Sign convention: |e|² changes at the rate −2a₁·e per volt of x₁ and −2a₂·e per V/s of x₂. So a positive a₁·e says raise the
  line, and a positive a₂·e says turn it up.
- Valid for: any numbers.
- Approximation: none.

### `bestFit(t, y, slope)`

- Arguments: t and y as above; slope in V/s, used only when the three times are equal.
- Returns: `{ x, unique, fit, leftover }`: the best [x₁, x₂], whether it is the only one, the best Ax in V, and y − Ax in V.
- Formula: with t̄ and ȳ the means of t and y, S = Σ(tᵢ − t̄)², x₂ = Σ(tᵢ − t̄)(yᵢ − ȳ)/S and x₁ = ȳ − x₂t̄. This solves
  AᵀAx = Aᵀy. When S is below 10⁻⁹ s², x₂ = slope, x₁ = ȳ − slope·t̄ and unique is false; otherwise unique is true. `fit` is `fitted(t, x)` and
  `leftover` is `leftover(t, y, x)`.
- Sign convention: as in `fitted` and `leftover`.
- Valid for: any numbers.
- Approximation: none. The textbook form x = (AᵀA)⁻¹Aᵀy needs S > 0, which means that the columns point in different directions.

### `split(t, y, x)`

- Returns: `{ e, height, along, angle }`: the length of y − Ax in V; the length of the best leftover in V; the length of Ax − (best Ax) in
  V; and the angle between e and the plane in degrees, or `null` when e is below 10⁻⁹ V.
- Formula: height = norm(bestFit(t, y, x₂).leftover), along = norm(fitted(t, x) − bestFit(t, y, x₂).fit), angle = atan2(height, along) in degrees.
  They satisfy e² = height² + along².
- Sign convention: all lengths are zero or positive; the angle is between 0° and 90°, and is 90° for the best line.
- Valid for: any numbers.
- Approximation: none.

### `reach(t, size)`

- Arguments: t as above, with no negative time; size of the box in V.
- Returns: the corners, in order round the edge, of the part of the plane of a₁ and a₂ that is inside the box from 0 to size on every
  axis, each a list of three numbers in V.
- Formula: with lo and hi the smallest and the largest time, the corners are (0, 0, 0), q, (size, size, size) and (size, size, size) − q, where
  qᵢ = size·(tᵢ − lo)/(hi − lo). When hi − lo is below 10⁻⁹ s it returns only (0, 0, 0) and (size, size, size).
- Valid for: any times and size > 0. The plane always holds the box's diagonal, because a₁ lies along it.
- Approximation: none.

### `view(p, yaw, pitch, center)`

- Arguments: p and center, points as lists of three numbers in V; yaw and pitch in degrees.
- Returns: `{ right, up }` in V: where p is drawn, measured from where the center is drawn.
- Formula: with d = p − center and front = d₁ sin(yaw) + d₃ cos(yaw), right = d₁ cos(yaw) − d₃ sin(yaw) and
  up = d₂ cos(pitch) − front·sin(pitch).
- Sign convention: right and up are positive to the right and up the screen; a positive pitch looks down on the box.
- Valid for: any angles.
- Approximation: no perspective. Lengths along the line of sight are drawn shorter than they are, so figure 3 is the one to
  read lengths from.

## Check cases

Computed by `plans/checks/least-squares.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "fitted", "args": [[1, 2, 3], [1.5, 0.75]], "expect": [2.25, 3, 3.75], "tol": 1e-09, "units": "V", "tag": "typical", "note": "the starting line, 1.5 V + 0.75 V/s · t, at 1, 2 and 3 s"},
  {"fn": "leftover", "args": [[1, 2, 3], [0.5, 4, 1.5], [1.5, 0.75]], "expect": [-1.75, 1, -2.25], "tol": 1e-09, "units": "V", "tag": "sign", "note": "readings 0.5, 4 and 1.5 V against the starting line: a reading above the line leaves a positive miss, one below it a negative miss"},
  {"fn": "norm", "args": [[-1.75, 1, -2.25]], "expect": 3.020761493398643, "tol": 1e-09, "units": "V", "tag": "typical", "note": "the length of the starting leftover: √9.125 V = 3.02 V"},
  {"fn": "columnDots", "args": [[1, 2, 3], [-1.75, 1, -2.25]], "expect": [-3, -6.5], "tol": 1e-09, "units": "V, V·s", "tag": "sign", "note": "the starting leftover against the two columns: −3 V says lower the line, −6.5 V·s says turn it down"},
  {"fn": "bestFit", "args": [[1, 2, 3], [0.5, 4, 1.5], 0.75], "expect": {"x": [1, 0.5], "unique": true, "fit": [1.5, 2, 2.5], "leftover": [-1, 2, -1]}, "tol": 1e-09, "units": "V, V/s", "tag": "typical", "note": "readings 0.5, 4 and 1.5 V at 1, 2 and 3 s: the best line is 1 V + 0.5 V/s · t, with misses −1, 2 and −1 V. It goes through none of the readings"},
  {"fn": "columnDots", "args": [[1, 2, 3], [-1, 2, -1]], "expect": [0, 0], "tol": 1e-09, "units": "V, V·s", "tag": "typical", "note": "the best line's leftover: zero against both columns, so it stands at right angles to the plane"},
  {"fn": "columnDots", "args": [[1, 2, 3], [-1.5, 2, -0.5]], "expect": [0, 1], "tol": 1e-09, "units": "V, V·s", "tag": "other", "note": "a flat line at the mean, 2 V: the misses add up to zero, but 1 V·s against the times says it still has to turn up"},
  {"fn": "split", "args": [[1, 2, 3], [0.5, 4, 1.5], [1.5, 0.75]], "expect": {"e": 3.020761493398643, "height": 2.449489742783178, "along": 1.7677669529663689, "angle": 54.18247435555642}, "tol": 1e-09, "units": "V, degrees", "tag": "typical", "note": "the starting line: |e| = 3.02 V is the long side of a right triangle with sides 2.45 V (up from the plane) and 1.77 V (along it), and meets the plane at 54.2°"},
  {"fn": "split", "args": [[1, 2, 3], [0.5, 4, 1.5], [1, 0.5]], "expect": {"e": 2.449489742783178, "height": 2.449489742783178, "along": 0.0, "angle": 90.0}, "tol": 1e-09, "units": "V, degrees", "tag": "typical", "note": "the best line: nothing along the plane, |e| = √6 V = 2.45 V, at 90° to it"},
  {"fn": "bestFit", "args": [[1, 2, 3], [1, 2, 3], 0], "expect": {"x": [0, 1], "unique": true, "fit": [1, 2, 3], "leftover": [0, 0, 0]}, "tol": 1e-09, "units": "V, V/s", "tag": "limit-zero", "note": "readings that already lie on a line: y is in the plane and nothing is left over"},
  {"fn": "split", "args": [[1, 2, 3], [1, 2, 3], [0, 1]], "expect": {"e": 0.0, "height": 0.0, "along": 0.0, "angle": null}, "tol": 1e-09, "units": "V, degrees", "tag": "limit-zero", "note": "the line through all three readings: e has no length, so it has no angle"},
  {"fn": "bestFit", "args": [[0, 1, 4], [0.5, 4, 1.5], 0.75], "expect": {"x": [2, 0], "unique": true, "fit": [2, 2, 2], "leftover": [-1.5, 2, -0.5]}, "tol": 1e-09, "units": "V, V/s", "tag": "typical", "note": "the same readings at 0, 1 and 4 s: the plane has tilted, and the best line is flat at 2 V"},
  {"fn": "bestFit", "args": [[0, 1, 1000000], [0.5, 4, 1.5], 0], "expect": {"x": [2.24999949999825, -7.49997749997e-07], "unique": true, "fit": [2.24999949999825, 2.2499987500005, 1.50000175000125], "leftover": [-1.74999949999825, 1.7500012499995, -1.7500012499995e-06]}, "tol": 1e-06, "units": "V, V/s", "tag": "limit-infinity", "note": "the third reading taken a million seconds later: the line is pinned to it (its miss is about −2×10⁻⁶ V) and the first two share a miss of 1.75 V each"},
  {"fn": "bestFit", "args": [[2, 2, 2], [0.5, 4, 1.5], 0.75], "expect": {"x": [0.5, 0.75], "unique": false, "fit": [2, 2, 2], "leftover": [-1.5, 2, -0.5]}, "tol": 1e-09, "units": "V, V/s", "tag": "breaks", "note": "all three readings at 2 s: the columns point the same way and AᵀA cannot be inverted. The best Ax is still (2, 2, 2) V, but any slope reaches it; this keeps 0.75 V/s"},
  {"fn": "bestFit", "args": [[2, 2, 2], [0.5, 4, 1.5], 0], "expect": {"x": [2, 0], "unique": false, "fit": [2, 2, 2], "leftover": [-1.5, 2, -0.5]}, "tol": 1e-09, "units": "V, V/s", "tag": "breaks", "note": "the same readings with the slope kept at 0 V/s: a different x, the same Ax and the same leftover"},
  {"fn": "bestFit", "args": [[1, 2, 3], [1, 2, 0], 0], "expect": {"x": [2, -0.5], "unique": true, "fit": [1.5, 1, 0.5], "leftover": [-0.5, 1, -0.5]}, "tol": 1e-09, "units": "V, V/s", "tag": "other", "note": "readings 1, 2, 3 V with the last one wrongly noted as 0 V: the slope turns from +1 to −0.5 V/s. One bad reading moves the whole line"},
  {"fn": "reach", "args": [[1, 2, 3], 4], "expect": [[0, 0, 0], [0, 2, 4], [4, 4, 4], [4, 2, 0]], "tol": 1e-09, "units": "V", "tag": "typical", "note": "where the plane for 1, 2 and 3 s cuts the box from 0 to 4 V: four corners, in order round the edge"},
  {"fn": "reach", "args": [[2, 2, 2], 4], "expect": [[0, 0, 0], [4, 4, 4]], "tol": 1e-09, "units": "V", "tag": "breaks", "note": "all times equal: the plane has shrunk to the box's diagonal, a line"},
  {"fn": "view", "args": [[2, 4, 2], -30, 22, [2, 2, 2]], "expect": {"right": 0.0, "up": 1.8543677091335748}, "tol": 1e-09, "units": "V", "tag": "sign", "note": "2 V up the reading-2 axis from the center is drawn straight up, foreshortened to 1.85 V"},
  {"fn": "view", "args": [[4, 2, 2], -30, 22, [2, 2, 2]], "expect": {"right": 1.7320508075688774, "up": 0.37460659341591196}, "tol": 1e-09, "units": "V", "tag": "sign", "note": "2 V along the reading-1 axis is drawn to the right and slightly up: that axis points away from the viewer"}
]
```

## Misconceptions

- "The best line goes through as many readings as it can." What the tool shows instead: the best line for the starting
  readings goes through none of them. It misses by −1, 2 and −1 V.
- "The best line is at right angles to the misses in the data plot." What the tool shows instead: in figure 1 the misses
  are upright and meet even the best line at a slant. The right angle is in figure 2, between e and the plane.
- "e is at right angles to y." What the tool shows instead: in figure 2 the right-angle mark is at the foot of e, on the
  plane, and not at the tip of y. y is the long side of the triangle made by y, the best Ax and e.
- "If the misses add up to zero, the line is the best one." What the tool shows instead: x₁ = 2 V and x₂ = 0 V/s gives
  a₁·e = 0.00 V but a₂·e = 1.00 V·s, and |e| still falls when the line turns.
- "When AᵀA cannot be inverted there is no best fit." What the tool shows instead: with all three readings at 2 s the
  shortest leftover and the best Ax are still there. What is lost is a single x that gives them.
- "The slanted arrow in figure 2 looks shorter, so it is." What the tool shows instead: turn the view and the lengths on
  the screen change. Figure 3 has them at true length, and there the slanted side is always the longer one.

## Quiz hooks

### `least-squares`

- L2 looks like: writes A and y for a line fit, forms AᵀAx = Aᵀy and solves it correctly for x and the residual.
- L3 looks like: explains the normal equations as "the leftover is at right angles to every column", sketches y above the
  plane, and predicts what an extra column or a moved reading does to the leftover.
- L4 looks like: sets up a least-squares problem that is not presented as one, says when x is not unique and what is still
  unique, and says when squared error is the wrong measure.
- Missteps:
  - says the residual is at right angles to y or to x
  - inverts AᵀA without checking that the columns are independent
  - leaves out the column of ones when the line has an intercept
  - swaps the shapes of A and x, with one row for each unknown
- Seeds, to be varied and never asked word for word:
  - predict: a fit gets one more column, which happens to be a mix of the columns it has; what happens to the residual, and to x?
  - explain: why solving AᵀAx = Aᵀy gives the smallest residual, using a picture and no derivatives.
  - limit: two columns turn toward each other in the plane that they span, and y carries a little noise: what happens to the best Ax, and what happens to x?
  - transfer: a decay v = V₀·e^(−t/τ) is measured, with v in volts and t in seconds: how do you find V₀ and τ by linear least squares (give A, x and y), and what does the fit no longer minimize?

### `projection`

- L2 looks like: computes the projection of a vector on a line, and on a plane from two given columns.
- L3 looks like: explains why the closest point is the one with a perpendicular leftover, using the right triangle with any
  other point; says that projecting twice changes nothing.
- L4 looks like: projects on a space of signals or functions, chooses perpendicular axes to make the work easy, and knows that adding the
  shadows on two columns fails when the columns are not perpendicular.
- Missteps:
  - adds the shadows on two columns that are not at right angles
  - forgets to divide by the squared length of the column
  - gives the leftover when asked for the projection
- Seeds, to be varied and never asked word for word:
  - predict: a vector is projected on a plane, and the result on a second plane that stands at right angles to the first: where does it end up, and what changes when the two planes are not at right angles?
  - explain: why no other point of the plane can be closer than the foot of the perpendicular.
  - limit: a vector slowly turned until it is at right angles to the plane; what happens to its projection and to its leftover?
  - transfer: one number has to stand for a list of readings in volts, with the smallest sum of squared errors: which one is it, and how would you show that with a picture of vectors?

### `orthogonal-complement`

- L2 looks like: finds a basis for the complement of a given span by solving Aᵀz = 0, and gives its dimension.
- L3 looks like: sketches the plane with its normal line, splits a vector into one part in each, and explains why the
  dimensions add up to the whole.
- L4 looks like: uses the split to prove a claim, such as that AᵀA and A have the same null space, and moves between "the null space of Aᵀ" and "the complement of the range"
  without being told to.
- Missteps:
  - takes the complement to be everything outside the subspace, not only what is at right angles to it
  - checks one column instead of all of them
  - mixes up the null space of A with that of Aᵀ, which lives in the space of y
- Seeds, to be varied and never asked word for word:
  - predict: a plane in three dimensions gets a third independent column; what is left of its complement?
  - explain: why a vector that is at right angles to each column is at right angles to everything the columns can reach.
  - limit: a subspace that grows one dimension at a time until it is the whole space; what happens to its complement?
  - transfer: you fit y by least squares, and then fit what is left over with the same columns: what comes out, and why?

## Where this shows up

- `projection`: with one column, this is the shadow of y on a line. With two, the shadow falls on a plane.
- `orthogonal-complement`: e lives on the line at right angles to the plane, the part of y that no column can reach.
- `gram-schmidt-qr`: replace a₁ and a₂ by perpendicular arrows in the same plane, and the two checks no longer affect each other.
- `condition-number`: when the columns are nearly parallel, a small change in y moves x a long way.
- `ridge-regression`: the same picture with a price on the length of x, for when the columns are nearly parallel.
- `error-norms`: squaring the misses is a choice, and it is why one bad reading pulls so hard.
- `fourier-series`: a signal in place of y and harmonics in place of the columns. The harmonics are already at right angles.
- Later: EECS 126: the best linear estimate of one random variable from another is this picture, with the average of a product as the dot product.
- Later: CS 189: linear regression is this picture with one column for each feature and one axis for each data point.

## Page text

- Header `Concept:` Every line you could fit is a point in a plane, and the best one is right under y, where the leftover is at right angles to the plane
- Header `Course:` EECS 127 (least squares and projection, weeks 1 and 2)
- Header `Play with:` Drag the three readings, set the intercept and the slope, change the times, turn the three-dimensional view
- Header `Should click:` If the leftover leans toward a column, moving that way shortens it, so the shortest one is at right angles to every column
- Title: Least squares
- Lede: Three readings, and a straight line that cannot go through all of them. Stack the three readings into one arrow, **y**.
  Every line you could draw is a point in a flat plane, and the best line is the point right under **y**. What is left over, **e**, stands
  square to that plane. (y in `--c1`, "a flat plane" in `--c4`, e in `--c3`.)
- Caption of `data`: Drag a reading up or down, or focus it and use the arrow keys. The upright bars are the three misses, e₁, e₂ and e₃.
- Caption of `space`: The same readings and the same line, with one axis for each reading. The shaded plane is every line you could draw. Drag to
  turn it, or use the arrow keys. Lengths look shorter when they point toward you.
- Caption of `cut`: A cut through the picture above, at true length. The slanted side is your leftover and the dashed side is the
  shortest one. They are the same only when your line is the best line.
- What should click:
  - **Three misses are one arrow.** In the data plot e is three upright bars. Give each reading its own axis and the three bars become
    one arrow, from Ax to y. Making the sum of the squared bars small is making that arrow short: |e|² = e₁² + e₂² + e₃².
  - **Every line is a point in a plane.** Ax is x₁ steps along a₁ and x₂ steps along a₂. All the lines there are fill a flat plane
    through the origin, and nothing else. If y is off the plane, no line goes through the three readings.
  - **Shortest means at right angles.** Go to any point of the plane other than the one right under y, and e is the long side of a right triangle whose
    upright side is the shortest leftover. The long side is always longer. So the best leftover is the one that meets the plane at 90°.
  - **Two checks, one for each column.** To be at right angles to the plane, e only has to be at right angles to a₁ and to a₂. a₁·e = 0 says the
    misses add up to zero. a₂·e = 0 says they still do when each is weighted by its time. Written together that is Aᵀ(y − Ax) = 0, or AᵀAx = Aᵀy.
    The two columns lean toward each other, so putting one check right disturbs the other. That is why the two equations are solved together.
  - **What is left cannot be explained.** y splits into two parts at right angles: Ax, which the columns can make, and e, which none of them can help
    with. To do better you need a new column that leans toward e.
  - **When the columns agree.** Put all three readings at 2 s and a₂ points the same way as a₁. The plane shrinks to a line. There is still a closest
    point, but many pairs of intercept and slope reach it, and AᵀA cannot be inverted.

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

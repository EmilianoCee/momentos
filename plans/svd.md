# Plan: Singular value decomposition

```json plan
{
  "id": "svd",
  "title": "Singular value decomposition",
  "status": "built",
  "kind": "tool",
  "courses": ["EECS 127"],
  "topics": ["svd", "matrix-norm", "condition-number"],
  "prerequisites": ["norm", "orthonormal-matrix", "eigenvectors"],
  "size": "M",
  "tool": "maths/linear-algebra/svd.html",
  "checks": "plans/checks/svd.py"
}
```

## Concept

A 2 × 2 matrix sends the unit circle to an ellipse. One pair of directions at right angles comes out still at right angles:
those are the longest and the shortest stretch, σ₁ and σ₂. σ₁ is the size of the matrix, and σ₁/σ₂ is how much worse an error can get when
the matrix is undone.

## Picture

The matrix A has the columns a₁ and a₂, and y = Ax. x is an arrow of length 1, and p is the same arrow a quarter turn further on.
All entries and lengths are plain numbers with no unit. Angles are in degrees, counterclockwise from the first axis.

Layout, from top to bottom inside `main`: the title, the lede, a `.pair` with figure 1 (`input`) on the left and figure 2 (`output`) on
the right, two rows of controls across the full width, the three cards in a row, the heading "the same matrix in three steps" (an `h2`), the
four step figures in a row, then the `.notes` section. The tool's own CSS sets `margin-top: 0` on that `.pair`; a class `.three` with
`display: grid`, three equal columns, a gap of 28 px and `margin-top: 28px` for the cards; and a class `.steps` with `display: grid`, four equal
columns and a gap of 14 px. Up to 860 px wide, `.three` has one column and `.steps` has two. The `h2` above the steps has a
top margin of 28 px and a bottom margin of 12 px.

**Common to all figures.** An arrow has a head 11 px long and 9.2 px wide. An arrow shorter than 11 px is only a head, as long as the
arrow. An arrow shorter than 1 px is not drawn. A label is 16 px italic serif with a 4 px `--surface` outline behind the letters. "A label at a
point" means centered on it: `text-anchor` middle, baseline 5 px under it. Labels are drawn after everything else except the handles. What falls
outside a viewBox is cut off. On a screen up to 560 px wide the axis numbers are 15 px and the labels 21 px.

**Figure 1, `input`, viewBox 520 by 420.** The plane of x. The point (x₁, x₂) is at (260 + 120x₁, 210 − 120x₂). In this order, the later
over the earlier:
- Grid lines in `--grid` at x₁ = −2, −1, 1, 2 and x₂ = −1, 1, and the two axes in `--line`. The numbers −2 to 2 stand at Y = 412, centered under
  their lines, and −1 to 1 at X = 8, 3 px under their lines, in `--ink-3`, 10 px `--mono`.
- With the checkbox on, the error region: the polygon from `errorRegion(A, deg, 0.1, 120)`, filled in `--c1` at opacity 0.18, outlined in
  `--c1`, 1 px. When the function returns `null` nothing is drawn.
- The unit circle in `--c1`, 1.6 px, no fill.
- Two lines through the center in `--c3`, 1.6 px: from −v₁ to v₁ and from −v₂ to v₂.
- The points (1, 0) and (0, 1): dots of radius 4 px in `--c4`.
- p: a dashed (6 4) arrow from the origin in `--c1`, 2 px. x: an arrow from the origin in `--c1`, 2.6 px.
- The right-angle mark at the origin between x and p, 13 px, `--ink-2`, 1 px.
- Labels: "e₁" and "e₂" in `--c4`, 18 px from their dots toward the origin; "v₁" in `--c3`, 13 px to the clockwise side of the point 0.62v₁; "v₂" in
  `--c3`, 13 px to the counterclockwise side of the point 0.62v₂; "x" and "p" in `--c1`, 16 px beyond their tips.
- Over the tip of x, a transparent circle of radius 17 px: the handle that takes the keyboard focus.

**Figure 2, `output`, viewBox 520 by 420.** The plane of y = Ax. The point (y₁, y₂) is at (260 + 54y₁, 210 − 54y₂). In this order:
- Grid lines in `--grid` at y₁ = −4 to 4 and y₂ = −3 to 3, and the two axes in `--line`. The numbers, without 0, stand by the axes in `--ink-3`,
  10 px `--mono`: for y₁, 4 px right of the line and 12 px under the axis; for y₂, 4 px right of the axis and 4 px above the line.
- With the checkbox on, the error in y: a circle round Ax with the radius from `errorBack(A, deg, 0.1).radius`, filled in `--c2` at opacity 0.18,
  outlined in `--c2`, 1 px.
- The unit circle again, for comparison: `--c1`, 1.2 px, dashed (3 4).
- The ellipse: the closed polygon through `apply(A, unit(3i))` for i = 0 to 119, `--c2`, 1.6 px, no fill.
- Its two axes in `--c3`, 1.6 px: lines from −σ₁u₁ to σ₁u₁ and from −σ₂u₂ to σ₂u₂.
- The columns a₁ and a₂: arrows from the origin in `--c4`, 1.6 px, each with a dot of radius 5.5 px at its tip.
- Ap: a dashed (6 4) arrow from the origin in `--c2`, 2 px. Ax: an arrow from the origin in `--c2`, 2.6 px.
- The right-angle mark at the origin between Ax and Ap, 13 px, `--ink-2`, 1 px, only when `stretch(A, deg).angle` is within 0.05° of 90°.
- Labels, placed one after the other in this order, so that each keeps clear of those before it. "a₁" and "a₂" in `--c4`, 18 px beyond their
  tips; for a column shorter than 0.05, 18 px straight above the origin. Then "Ax" and "Ap" in `--c2`, each 17 px to one side of its tip,
  at right angles to its arrow. Then "σ₁" and "σ₂" in `--c3`, each 15 px to one side of the point −0.6σ₁u₁ or −0.6σ₂u₂, at right angles to that axis.
  For these last four, take the side where the label is further from the nearest point in a list, and the counterclockwise side
  when the two are equal. The list holds the tips and the label positions of a₁ and a₂, and after each of the four is placed, its tip (or the point
  on the axis) and its label position. "Ax" and "Ap" are hidden when their arrow is shorter than 0.05, "σ₁" and "σ₂" when that stretch is below 0.35.
  A hidden label adds nothing to the list.
- Over each column's tip, a transparent circle of radius 17 px: the two drag handles. a₂'s lies over a₁'s.

**The four step figures, `step0` to `step3`, each with viewBox 260 by 230.** The same circle after 0, 1, 2 and 3 of the steps. All four use the
scale s = 88/max(σ₁, 2) px per unit, with the origin at (130, 115). In figure k, in this order:
- The two axes in `--line`: from (8, 115) to (252, 115) and from (130, 8) to (130, 222). No numbers.
- The closed polygon through `step(A, unit(3i), k)` for i = 0 to 119, 1.6 px, no fill, in `--c1` for k = 0 and 1 and in `--c2` for k = 2 and 3.
- Two arrows from the origin in `--c3`, 2 px, to `step(A, v₁, k)` and `step(A, v₂, k)`.
- A dot of radius 5 px at `step(A, x, k)`, in `--c1` for k = 0 and 1 and in `--c2` for k = 2 and 3.
- A label 15 px beyond each arrow's tip, in `--c3`: "v₁" and "v₂" for k = 0, none for k = 1, "σ₁" and "σ₂" for k = 2, "σ₁u₁" and "σ₂u₂" for k = 3. A label
  is hidden when its arrow is shorter than 14 px.

**Live lines.** The captions of figures 1 and 2 start with one line of numbers, 12.5 px `--mono`, above the caption's text:
- Figure 1, in `--c1`: "x at 20.0°, p at 110.0°", each between 0° and 360°.
- Figure 2, in `--c2`: "|Ax| = 2.28, |Ap| = 2.19, 36.9° apart". When `stretch(…).angle` is `null` the last part is "no angle: one of them is zero".

**The three cards,** each with an `h2` and a rule above it. Lengths and stretches have two decimals, angles one decimal, percentages none. The
minus sign is a real one, and "−0.00" is never shown. The big lines are 26 px `--serif`, the lines of numbers 13 px `--mono`, and the full sentences 15 px `--serif` in `--ink-2`.
- "the stretches": the big line "σ₁ = 3.00, σ₂ = 1.00" in `--c3`. Under it "v₁ at 63.4° comes out along u₁ at 26.6°, 3.00 times as long" and "v₂ at
  153.4° comes out along u₂ at 116.6°, 1.00 times as long". The angle of v₂ is v + 90°. The angle of u₂ is u + 90°, or u − 90° when `flip` is true, brought
  between −180° and 180°. When a stretch is zero its line is "v₂ at 153.4° comes out as zero" (or v₁). Then one sentence, the first of these that holds:
  - σ₁ is zero: "A sends everything to zero."
  - `unique` is false: "Every direction is stretched the same, so any two directions at right angles will do for v₁ and v₂."
  - σ₂ is zero: "σ₂ is zero: A flattens the whole plane onto the line along u₁."
  - `stretch(A, deg).angle` is within 0.05° of 90°: "Ax and Ap are at right angles: x and p are along v₁ and v₂, in one order or the other."
  - Otherwise: "Ax and Ap are not at right angles, so x is not along v₁ or v₂."
- "how big A is": "longest stretch, the spectral norm: 3.00" with the number in `--c3`; "root of the sum of the squared entries, the Frobenius norm: 3.16"; and
  "|Ax|² + |Ap|² = 5.22 + 4.78 = 10.00" in `--c2`, followed by "This sum is the same for every x. It is σ₁² + σ₂², the Frobenius norm squared."
- "how hard A is to undo": the big line "σ₁/σ₂ = 3.00" in `--c3`, then "the condition number". Under it "worst x, along v₁: 10% in y can become 30% in x" and
  "this x: 10% in y can become 23% in x". The first number is 10 times `norms(A).condition`, the second is 100 times `errorBack(A, deg, 0.1).long`. When
  `norms(A).condition` is `null` the big line is "σ₁/σ₂: not finite", and the two lines are replaced by "σ₂ is zero. Every step along v₂ gives the same y, so y cannot
  tell you x." or, when σ₁ is zero too, "Every x gives y = 0, so y tells you nothing about x."

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| the input arrow, its partner, the unit circle, and the error in x | x, p | `--c1` |
| what A makes of them: the output arrows, the ellipse, and the error in y | y = Ax, Ap | `--c2` |
| the singular directions and the stretches | v₁, v₂, u₁, u₂, σ₁, σ₂ | `--c3` |
| the columns of A, and the two axis points they come from | a₁, a₂, e₁, e₂ | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| x | drag anywhere in figure 1; the handle on x's tip takes the focus | the angle of x in degrees | 0 to 360, going round | 1 | 20 | right and up: the next whole degree counterclockwise; left and down: the next one clockwise; Page Up and Page Down: 15° on and back; Home: 0° |
| column 1 | draggable handle in figure 2 | a₁, two entries, no unit | −2.5 to 2.5 each | 0.1 | (1.6, −0.2) | left and right: first entry by 0.1; up and down: second entry by 0.1 |
| column 2 | the same | a₂ | −2.5 to 2.5 each | 0.1 | (2.2, 1.6) | the same |
| matrix | seven buttons | A | see below | | tilted | Tab and Enter |
| longest | button, "go to the longest stretch" | | | | | Enter |
| error | checkbox, "let y be off by 10%" | | off, on | | off | Space |
| reset | button | | | | | Enter |

- The controls stand in two rows. Row 1: the matrix itself, "A =" and its four entries with one decimal in two rows and two columns between square brackets drawn with borders,
  in `--c4`; then the seven buttons. Row 2: "go to the longest stretch", "reset", then the checkbox.
- The seven buttons set A, written here row by row, and leave x where it is. Each carries `aria-pressed`, true when A has exactly these entries:
  "tilted" (1.6, 2.2; −0.2, 1.6), "thinner" (1.4, 2.3; 0.2, 1.4), "flat" (1.2, 2.4; 0.6, 1.2), "only a turn" (0.8, −0.6; 0.6, 0.8), "shear" (1, 1; 0, 1), "symmetric" (2, 1; 1, 2),
  "mirror" (1, 2; 2, 1). The first three have the same v₁, u₁ and σ₁ = 3, with σ₂ = 1, 0.5 and 0.
- Dragging in figure 1 turns x to point at the pointer from the center of the circle, wherever the drag starts. The angle is rounded to 1°, and then goes through `snap(A, deg, 1.5)`, so
  that x can rest exactly on ±v₁ or ±v₂. A pointer less than 6 px from the center changes nothing. The keys do not snap. Every angle is kept from 0° up to, but not including, 360°.
- Dragging a column's handle puts the tip at the pointer, each entry rounded to 0.1 and held between −2.5 and 2.5. Pressing the
  handle without moving the pointer changes nothing, so that a click can give it the focus.
- The three handles have `role="slider"` and `tabindex="0"`. x has `aria-label` "Direction of x, in degrees", `aria-valuemin` 0, `aria-valuemax` 360, `aria-valuenow`, and `aria-valuetext` such as
  "x at 20.0 degrees". The columns have `aria-label` "Column 1 of A" and "Column 2 of A" and `aria-valuetext` such as "a₁ = (1.6, −0.2)". The matrix in row 1 has `role="img"` and the label "A, row by row: 1.6, 2.2; −0.2, 1.6".
- What moves when each control changes: x moves x, p, Ax, Ap, the dot in the four step figures, both error shapes, and the numbers. A column or a matrix button moves everything in figure 2, v₁ and v₂
  in figure 1, the step figures with their captions, and the numbers. The checkbox shows or hides the two error shapes.
- "go to the longest stretch" turns x to `nearestLongest(A, deg)`. When `unique` is false that is where x already is, and nothing moves.
- Reset: the matrix "tilted", x at 20°, the checkbox off.
- Motion: only the turn to the longest stretch animates. It takes 600 ms, and at the fraction u of that time x has gone u²(3 − 2u) of the way. Touching any control during it stops it where it
  is and then applies the control. Under `prefers-reduced-motion` the turn is immediate. The page redraws only when the state changes, at most once per frame.
- From the console: `window.TOOL.state` is the object `{ A, deg, error }`, with A as two rows, and `window.TOOL.set({ … })` changes the fields it is given and redraws.
- The one thing that should click: turn x until Ax and Ap are at right angles. At that moment one of them is the longest arrow on the ellipse and the other the shortest.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. A is a list of two rows, [[A₁₁, A₁₂], [A₂₁, A₂₂]]. A point is a list of two numbers. Entries and lengths have no
unit. Every angle goes in and comes out in degrees, counterclockwise from the first axis.

### `unit(deg)`

- Returns: the point [cos(deg), sin(deg)] on the unit circle.
- Sign convention: counterclockwise is positive.
- Valid for: any angle.
- Approximation: none.

### `apply(A, x)`

- Returns: the point Ax = [A₁₁x₁ + A₁₂x₂, A₂₁x₁ + A₂₂x₂].
- Valid for: any numbers.
- Approximation: none.

### `svd(A)`

- Returns: `{ s1, s2, v, u, flip, unique, v1, v2, u1, u2 }`: the two singular values; the angles of v₁ and u₁ in degrees; whether A turns the plane over; whether v₁ is settled up to its sign; and the
  four unit arrows as points.
- Formula: E = (A₁₁ + A₂₂)/2, F = (A₁₁ − A₂₂)/2, G = (A₂₁ + A₁₂)/2, H = (A₂₁ − A₁₂)/2, Q = √(E² + H²), R = √(F² + G²). Then s1 = Q + R and s2 = |Q − R|, with s2 set to 0 when it is below 10⁻⁹·s1.
  - `unique` is true when s1 is above 0 and the smaller of Q and R is at least 10⁻⁹·s1.
  - `flip` is true when s2 is above 0 and R is above Q.
  - With α = atan2(G, F) and β = atan2(H, E): v = (α − β)/2 and u = (α + β)/2, turned into degrees. When `unique` is false, v = 0 and u is β if Q is at least R, or α if not. When s1 is 0, v = u = 0.
  - If v is −90° or less, add 180° to both v and u; if v is above 90°, take 180° from both. Compare with a margin of 10⁻⁹ degrees, so that −90° becomes 90° and 90° stays. Then bring u between −180° and 180° by whole turns, −180° becoming 180°.
  - v1 = unit(v), v2 = unit(v + 90), u1 = unit(u), and u2 = unit(u + 90), or unit(u − 90) when `flip` is true.
- Why it works: a matrix [[E, −H], [H, E]] is a turn times Q, and [[F, G], [G, −F]] is a mirror times R. A is their sum. The two act together along v₁, which gives Q + R, and against each other along v₂.
- Sign convention: v₁ is taken from the right half of the plane, or straight up. v₂ is always a quarter turn counterclockwise from v₁, so V is a pure turn, and U takes the flip when there is one. A·v₁ = s1·u₁ and A·v₂ = s2·u₂.
- Valid for: any numbers.
- Approximation: none, apart from the 10⁻⁹ margins, which stand in for "exactly equal" in floating point.

### `stretch(A, deg)`

- Arguments: A, and the angle of x in degrees.
- Returns: `{ x, p, Ax, Ap, lenAx, lenAp, angle, sum }`: the points x = unit(deg) and p = unit(deg + 90); what A makes of them; the two lengths; the angle between Ax and Ap in degrees; and lenAx² + lenAp².
- Formula: angle = atan2(|Ax₁Ap₂ − Ax₂Ap₁|, Ax₁Ap₁ + Ax₂Ap₂), in degrees. It is `null` when either length is below 10⁻⁹.
- Sign convention: the angle has no sign and is between 0° and 180°.
- Valid for: any numbers.
- Approximation: none.

### `norms(A)`

- Returns: `{ spectral, frobenius, condition }`, no units.
- Formula: spectral = s1. frobenius = √(A₁₁² + A₁₂² + A₂₁² + A₂₂²), from the entries and not from the stretches. condition = s1/s2, or `null` when s2 is 0.
- Valid for: any numbers.
- Approximation: none.

### `step(A, q, k)`

- Arguments: A; a point q; k, a whole number from 0 to 3.
- Returns: the point q after the first k of the three steps of UΣVᵀ.
- Formula: k = 0 gives q. k = 1 gives Vᵀq = [v₁·q, v₂·q]. k = 2 gives [s1·(v₁·q), s2·(v₂·q)]. k = 3 gives s1·(v₁·q)·u₁ + s2·(v₂·q)·u₂, which equals apply(A, q).
- Valid for: any numbers.
- Approximation: none.

### `errorBack(A, deg, share)`

- Arguments: A; the angle of x in degrees; share, the size of the error in y as a fraction of |y| (0.1 is 10%).
- Returns: `{ radius, short, long }`: the radius of the error circle round y = Ax, and the half-axes along v₁ and v₂ of the region of every x′ whose Ax′ lies in that circle.
- Formula: radius = share·|Ax|, short = radius/s1, long = radius/s2. short is `null` when s1 is 0, and long is `null` when s2 is 0. Since |x| = 1, long is also the largest error in x as a fraction of |x|.
- Sign convention: all are zero or positive.
- Valid for: any A, share zero or more.
- Approximation: none. Only y is taken to be uncertain, not A.

### `errorRegion(A, deg, share, n)`

- Arguments: as for `errorBack`; n, the number of points.
- Returns: a list of points that outlines the region in the plane of x, or `null` when s1 is 0.
- Formula: for i = 0 to n − 1, x + short·cos(φ)·v₁ + long·sin(φ)·v₂ with φ = 360°·i/n. When long is `null` the region is an endless strip along v₂, and the list has four corners instead: x + short·v₁ + 10v₂, x + short·v₁ − 10v₂,
  x − short·v₁ − 10v₂, x − short·v₁ + 10v₂.
- Valid for: n at least 3.
- Approximation: the strip is cut off 10 away from x, which is outside the figure.

### `snap(A, deg, within)`

- Arguments: A; an angle in degrees; within, in degrees.
- Returns: an angle from 0° up to 360°: the first of v, v + 90°, v + 180°, v + 270° that is no more than `within` away from deg, going round, or deg itself. When `unique` is false, always deg itself.
- Formula: the distance from deg to a direction t is |((deg − t + 180) mod 360) − 180|, with a mod that never gives a negative number. The same mod brings the answer between 0° and 360°.
- Valid for: any angle.
- Approximation: none.

### `nearestLongest(A, deg)`

- Returns: the angle v + 180°·m, with the whole number m that makes it closest to deg. It is not brought between 0° and 360°, so that a turn from deg to it goes the short way. When `unique` is false it returns deg.
- Formula: m = round((deg − v)/180).
- Valid for: any angle.
- Approximation: none.

## Check cases

Computed by `plans/checks/svd.py`, which finds the singular values from the eigenvalues of AᵀA and not from the formula above. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "unit", "args": [20], "expect": [0.9396926207859084, 0.3420201433256687], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting x, 20° up from the first axis, on the unit circle"},
  {"fn": "apply", "args": [[[1.6, 2.2], [-0.2, 1.6]], [1, 2]], "expect": [6.0, 3.0], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting matrix sends (1, 2) to (6, 3), three times as long: (1, 2) is along v₁ and (2, 1) is along u₁"},
  {"fn": "apply", "args": [[[1.6, 2.2], [-0.2, 1.6]], [-2, 1]], "expect": [-1.0, 2.0], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "and (−2, 1) to (−1, 2), just as long as before: that is the direction of v₂, with a stretch of 1"},
  {"fn": "svd", "args": [[[1.6, 2.2], [-0.2, 1.6]]], "expect": {"s1": 3.0, "s2": 1.0, "v": 63.43494882292201, "u": 26.565051177077986, "flip": false, "unique": true, "v1": [0.44721359549995804, 0.8944271909999159], "v2": [-0.894427190999916, 0.4472135954999577], "u1": [0.8944271909999159, 0.44721359549995787], "u2": [-0.4472135954999579, 0.8944271909999159]}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "typical", "note": "the starting matrix: stretches 3 and 1, v₁ at 63.4° and u₁ at 26.6°"},
  {"fn": "svd", "args": [[[1, 1], [0, 1]]], "expect": {"s1": 1.618033988749895, "s2": 0.6180339887498948, "v": 58.282525588538995, "u": 31.71747441146101, "flip": false, "unique": true, "v1": [0.5257311121191336, 0.8506508083520399], "v2": [-0.8506508083520399, 0.5257311121191337], "u1": [0.8506508083520399, 0.5257311121191337], "u2": [-0.5257311121191335, 0.85065080835204]}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "other", "note": "a shear: both eigenvalues are 1, but the stretches are 1.618 and 0.618"},
  {"fn": "svd", "args": [[[1, 2], [2, 1]]], "expect": {"s1": 3.0, "s2": 1.0, "v": 45.0, "u": 45.00000000000001, "flip": true, "unique": true, "v1": [0.7071067811865476, 0.7071067811865475], "v2": [-0.7071067811865475, 0.7071067811865476], "u1": [0.7071067811865475, 0.7071067811865476], "u2": [0.7071067811865477, -0.7071067811865475]}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "sign", "note": "symmetric with eigenvalues 3 and −1: the stretches are 3 and 1, and u₂ points against v₂, so there is a flip"},
  {"fn": "svd", "args": [[[0.8, -0.6], [0.6, 0.8]]], "expect": {"s1": 1.0, "s2": 1.0, "v": 0.0, "u": 36.86989764584402, "flip": false, "unique": false, "v1": [1.0, 0.0], "v2": [6.123233995736766e-17, 1.0], "u1": [0.8, 0.6], "u2": [-0.5999999999999999, 0.8000000000000002]}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "breaks", "note": "a turn by 36.9°: both stretches are 1, so v₁ is not unique. This takes v₁ along the first axis and says unique is false"},
  {"fn": "svd", "args": [[[1.2, 2.4], [0.6, 1.2]]], "expect": {"s1": 3.0, "s2": 0.0, "v": 63.43494882292201, "u": 26.56505117707799, "flip": false, "unique": true, "v1": [0.44721359549995804, 0.8944271909999159], "v2": [-0.894427190999916, 0.4472135954999577], "u1": [0.8944271909999159, 0.4472135954999579], "u2": [-0.4472135954999579, 0.8944271909999159]}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "breaks", "note": "columns along one line: the second stretch is exactly 0, and A cannot be undone"},
  {"fn": "svd", "args": [[[0, 0], [0, 0]]], "expect": {"s1": 0.0, "s2": 0.0, "v": 0.0, "u": 0.0, "flip": false, "unique": false, "v1": [1.0, 0.0], "v2": [6.123233995736766e-17, 1.0], "u1": [1.0, 0.0], "u2": [6.123233995736766e-17, 1.0]}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "limit-zero", "note": "the zero matrix: no stretch in any direction"},
  {"fn": "svd", "args": [[[1, 0], [0, 2]]], "expect": {"s1": 2.0, "s2": 1.0, "v": 90.0, "u": 90.0, "flip": false, "unique": true, "v1": [6.123233995736766e-17, 1.0], "v2": [-1.0, 1.2246467991473532e-16], "u1": [6.123233995736766e-17, 1.0], "u2": [-1.0, 1.2246467991473532e-16]}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "other", "note": "the longer stretch is along the second axis: v₁ is at 90°, and u₁ too"},
  {"fn": "stretch", "args": [[[1.6, 2.2], [-0.2, 1.6]], 20], "expect": {"x": [0.9396926207859084, 0.3420201433256687], "p": [-0.3420201433256687, 0.9396926207859084], "Ax": [2.255952508573925, 0.35929370516388826], "Ap": [1.520091536407929, 1.5719122219225874], "lenAx": 2.28438475032368, "lenAp": 2.1866838620359883, "angle": 36.910966488244505, "sum": 10.000000000000007}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "typical", "note": "x at 20°: Ax and Ap are 2.28 and 2.19 long and only 36.9° apart. Their squares add up to 10"},
  {"fn": "stretch", "args": [[[1.6, 2.2], [-0.2, 1.6]], 63.43494882292201], "expect": {"x": [0.44721359549995804, 0.8944271909999159], "p": [-0.894427190999916, 0.4472135954999577], "Ax": [2.683281572999748, 1.3416407864998738], "Ap": [-0.44721359549995865, 0.8944271909999155], "lenAx": 3.0000000000000004, "lenAp": 1.0, "angle": 90.00000000000006, "sum": 10.000000000000004}, "tol": 1e-06, "units": "lengths without a unit, angles in degrees", "tag": "typical", "note": "x along v₁: 3 and 1 long, and at right angles. The squares still add up to 10"},
  {"fn": "stretch", "args": [[[1, 2], [2, 1]], 20], "expect": {"x": [0.9396926207859084, 0.3420201433256687], "p": [-0.3420201433256687, 0.9396926207859084], "Ax": [1.6237329074372457, 2.2214053848974857], "Ap": [1.5373650982461482, 0.255652334134571], "lenAx": 2.7515723575341715, "lenAp": 1.5584766797273044, "angle": 44.3936559304026, "sum": 10.000000000000002}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "sign", "note": "a matrix that flips: the angle is counted without a sign, so it is 44.4° and not −44.4°"},
  {"fn": "stretch", "args": [[[1.2, 2.4], [0.6, 1.2]], 63.43494882292201], "expect": {"x": [0.44721359549995804, 0.8944271909999159], "p": [-0.894427190999916, 0.4472135954999577], "Ax": [2.6832815729997472, 1.3416407864998736], "Ap": [-6.661338147750939e-16, -3.3306690738754696e-16], "lenAx": 2.9999999999999996, "lenAp": 7.447602459741819e-16, "angle": null, "sum": 8.999999999999998}, "tol": 1e-09, "units": "lengths without a unit, angles in degrees", "tag": "breaks", "note": "x along v₁ of the flat matrix: Ap is zero, so there is no angle"},
  {"fn": "norms", "args": [[[1.6, 2.2], [-0.2, 1.6]]], "expect": {"spectral": 3.0, "frobenius": 3.1622776601683795, "condition": 3.0}, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting matrix: longest stretch 3, Frobenius norm √10, condition number 3"},
  {"fn": "norms", "args": [[[1.2, 2.4], [0.6, 1.2]]], "expect": {"spectral": 3.0, "frobenius": 3.0, "condition": null}, "tol": 1e-09, "units": "no unit", "tag": "breaks", "note": "one stretch is zero: both norms are 3, and the condition number is not finite"},
  {"fn": "norms", "args": [[[1000, 0], [0, 0.001]]], "expect": {"spectral": 1000.0, "frobenius": 1000.0000000005, "condition": 1000000.0}, "tol": 0.001, "units": "no unit", "tag": "limit-infinity", "note": "stretches 1000 and 0.001: the condition number is a million"},
  {"fn": "step", "args": [[[1.6, 2.2], [-0.2, 1.6]], [0.9396926207859084, 0.3420201433256687], 1], "expect": [0.7261554316666112, -0.6875305731828062], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting x after the first turn: the same length, now seen from v₁ and v₂"},
  {"fn": "step", "args": [[[1.6, 2.2], [-0.2, 1.6]], [0.9396926207859084, 0.3420201433256687], 2], "expect": [2.1784662949998337, -0.6875305731828062], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting x after the stretch: 3 times the first number, 1 times the second"},
  {"fn": "step", "args": [[[1.6, 2.2], [-0.2, 1.6]], [0.9396926207859084, 0.3420201433256687], 3], "expect": [2.255952508573925, 0.35929370516388814], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "the starting x after the second turn: this is Ax"},
  {"fn": "errorBack", "args": [[[1.6, 2.2], [-0.2, 1.6]], 20, 0.1], "expect": {"radius": 0.228438475032368, "short": 0.07614615834412267, "long": 0.228438475032368}, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "y known to 10% at x = 20°: the error circle has radius 0.228, and x can be off by up to 0.228, which is 23% of its length"},
  {"fn": "errorBack", "args": [[[1.6, 2.2], [-0.2, 1.6]], 63.43494882292201, 0.1], "expect": {"radius": 0.30000000000000004, "short": 0.10000000000000002, "long": 0.30000000000000004}, "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "at x = v₁ the same 10% can become 30%: the condition number, 3, times as much"},
  {"fn": "errorBack", "args": [[[1.2, 2.4], [0.6, 1.2]], 20, 0.1], "expect": {"radius": 0.21784662949998335, "short": 0.07261554316666112, "long": null}, "tol": 1e-09, "units": "no unit", "tag": "breaks", "note": "the flat matrix: there is no limit along v₂"},
  {"fn": "errorRegion", "args": [[[1.6, 2.2], [-0.2, 1.6]], 20, 0.1, 4], "expect": [[0.9737462180424926, 0.41012733783883715], [0.7353710372464031, 0.44418093509542134], [0.9056390235293242, 0.2739129488125003], [1.1440142043254138, 0.2398593515559161]], "tol": 1e-09, "units": "no unit", "tag": "typical", "note": "four points of the region round x: 0.076 either way along v₁ and 0.228 either way along v₂"},
  {"fn": "errorRegion", "args": [[[1.2, 2.4], [0.6, 1.2]], 20, 0.1, 4], "expect": [[-7.972104631064505, 4.879105414622735], [9.916439188933813, -4.065166495376419], [9.851489872636323, -4.195065127971398], [-8.037053947361995, 4.7492067820277555]], "tol": 1e-09, "units": "no unit", "tag": "breaks", "note": "the flat matrix: a strip along v₂, cut off 10 away from x on both sides"},
  {"fn": "errorRegion", "args": [[[0, 0], [0, 0]], 20, 0.1, 4], "expect": null, "tol": 1e-09, "units": "no unit", "tag": "limit-zero", "note": "the zero matrix: any x gives the same y, so there is no region to draw"},
  {"fn": "snap", "args": [[[1.6, 2.2], [-0.2, 1.6]], 62.4, 1.5], "expect": 63.43494882292201, "tol": 1e-09, "units": "degrees", "tag": "typical", "note": "1° short of v₁ snaps to v₁"},
  {"fn": "snap", "args": [[[1.6, 2.2], [-0.2, 1.6]], 334.5, 1.5], "expect": 333.434948822922, "tol": 1e-09, "units": "degrees", "tag": "sign", "note": "1.1° past −v₂, which is at 333.4°, snaps to it"},
  {"fn": "snap", "args": [[[1.6, 2.2], [-0.2, 1.6]], -40, 1.5], "expect": 320, "tol": 1e-09, "units": "degrees", "tag": "other", "note": "far from all four: only brought into the range 0° to 360°"},
  {"fn": "nearestLongest", "args": [[[1.6, 2.2], [-0.2, 1.6]], 20], "expect": 63.43494882292201, "tol": 1e-09, "units": "degrees", "tag": "typical", "note": "from 20° the nearest end of the long direction is v₁"},
  {"fn": "nearestLongest", "args": [[[1.6, 2.2], [-0.2, 1.6]], 350], "expect": 423.434948822922, "tol": 1e-09, "units": "degrees", "tag": "sign", "note": "from 350° it is v₁ again, one turn on, at 423.4°, so the move goes the short way"}
]
```

## Misconceptions

- "The singular values are the eigenvalues, or their sizes." What the tool shows instead: press "shear". Both eigenvalues are 1, and x along the first axis comes out exactly where it was. The stretches are 1.62 and 0.62, in other directions.
- "A keeps right angles." What the tool shows instead: x and p are always at right angles, and at the start Ax and Ap are 36.9° apart. Only one pair of directions comes out square.
- "The columns of A are the axes of the ellipse." What the tool shows instead: a₁ and a₂ lie on the ellipse, because e₁ and e₂ lie on the circle, but its axes are σ₁u₁ and σ₂u₂. They agree only when a₁ and a₂ are at right angles.
- "The spectral norm and the Frobenius norm are two names for the same size." What the tool shows instead: 3.00 and 3.16 at the start. They agree only when the matrix is flat, with σ₂ = 0.
- "A small determinant means the matrix is hard to undo." What the tool shows instead: drag the columns to (0.1, 0) and (0, 0.1). The determinant is 0.01 and the condition number is 1. What counts is how thin the ellipse is, not how small.
- "A 10% error in y is a 10% error in x." What the tool shows instead: with "thinner" and x along v₁, the 10% circle round y comes back as a region that reaches 60% of the length of x.

## Quiz hooks

The same content is in `rubrics/maths/linear-algebra.json`.

### `svd`

- L2 looks like: computes the SVD of a small matrix: the eigenvalues and eigenvectors of AᵀA, then σᵢ, vᵢ and uᵢ = Avᵢ/σᵢ, in the right order and with matching signs.
- L3 looks like: sketches the image of the unit circle with its half-axes σᵢuᵢ, and marks the vᵢ that they come from; explains why the longest and the shortest stretch are at right angles; predicts what changes when one singular value goes to zero.
- L4 looks like: uses the SVD without being told to: reads rank, range and null space from it, finds the singular values of a matrix built from blocks, or turns a problem in A into separate problems along each vᵢ; says when the vᵢ are not unique.
- Missteps:
  - takes the singular values to be the eigenvalues of A, or their sizes
  - forgets the square root, and gives the eigenvalues of AᵀA
  - applies the factors in the wrong order, with U acting first
  - chooses the signs of uᵢ and vᵢ separately, so that UΣVᵀ is no longer A
  - uses uᵢ = Avᵢ/σᵢ for a singular value that is zero
- Seeds, to be varied and never asked word for word:
  - predict: a matrix is multiplied on the left by a turn: which of U, Σ and V change, and what happens to the ellipse?
  - explain: why the directions of the longest and the shortest stretch are at right angles, before and after the matrix acts.
  - limit: the smaller singular value of a 2 × 2 matrix goes to zero: what happens to the ellipse, to the rank and to the null space?
  - transfer: a matrix that should be a pure turn has small errors in its entries: find the turn for which the squared differences of the entries add up to the least, and say how far off the matrix was.

### `matrix-norm`

- L2 looks like: computes both norms of a small matrix, from the entries, from tr(AᵀA) or from the singular values.
- L3 looks like: explains both from the ellipse: the longest half-axis, and the root of the sum of the squares of all half-axes; explains why turning the input or the output changes neither; predicts when the two are equal.
- L4 looks like: bounds a result with |Ax| ≤ σ₁|x| without being told to, and says for which x the bound is reached; chooses the norm that fits the question, one worst direction or all directions together.
- Missteps:
  - takes the spectral norm to be the root of the sum of the squared entries
  - takes the largest entry, or the largest column, to be the largest stretch
  - takes the spectral norm to be the largest eigenvalue for a matrix that is not symmetric
  - adds the singular values instead of their squares for the Frobenius norm
- Seeds, to be varied and never asked word for word:
  - predict: every entry of a matrix is doubled, and then the output is turned by 30°: what happens to its spectral norm and to its Frobenius norm?
  - explain: why the Frobenius norm, defined from the entries, depends only on the singular values.
  - limit: a 3 × 3 matrix has one singular value that is 100 times as large as each of the other two: how far apart are its spectral and its Frobenius norm, and how far when all three are equal?
  - transfer: a vector of length 2 goes through two matrices, one after the other, known only to stretch a vector at most 3 and 5 times: what can you promise about the length of the output, and when is that limit reached?

### `condition-number`

- L2 looks like: computes it from the singular values, and bounds the relative error in x from the relative error in y.
- L3 looks like: explains the bound with the ellipse: the worst case has y along the long axis and the error along the short one; sketches the region of x that an error circle round y comes from; predicts what a flatter ellipse does to it.
- L4 looks like: spots an ill-conditioned problem that is not presented as one, says which direction of x cannot be trusted, and says what would help and what it costs; knows that the normal equations square the condition number.
- Missteps:
  - judges by the size of the determinant instead of the ratio of the stretches
  - takes the bound for the error that will happen, not for the worst one
  - puts the large error along v₁, where the stretch is largest
  - uses the ratio of the eigenvalues for a matrix that is not symmetric
- Seeds, to be varied and never asked word for word:
  - predict: a 2 × 2 matrix in Ax = y is multiplied by 0.01, while the relative error in y stays the same: what happens to its determinant, to its condition number, and to the worst relative error in x?
  - explain: why an error in y does most harm to x when it points along the short axis of the ellipse of outputs.
  - limit: two columns turned toward each other until they are parallel: what happens to the condition number, and to what y can tell you about x?
  - transfer: two sensors that measure almost the same mix of two unknowns: which mix of the unknowns is known well, and which is not?

## Where this shows up

- `spectral-theorem`: AᵀA is symmetric, so it has eigenvectors at right angles. They are v₁ and v₂, and its eigenvalues are σ₁² and σ₂².
- `orthonormal-matrix`: the two turns, U and V. They keep every length and every angle, so all the stretching is in Σ.
- `determinant`: its size is σ₁σ₂, the area of the ellipse over the area of the circle. Its sign says whether A flips the plane.
- `range-nullspace`: when σ₂ is zero, the outputs lie along u₁ and the inputs along v₂ are lost.
- `pseudo-inverse`: undo each stretch that is not zero, and leave the others at zero.
- `low-rank-approximation`: A is σ₁u₁v₁ᵀ plus σ₂u₂v₂ᵀ. Drop the second and the ellipse goes flat, with an error of σ₂.
- `pca`: the same picture for a cloud of data. v₁ is the direction in which it spreads most.
- `ridge-regression`: a cure for a thin ellipse. It keeps the smallest stretch from being divided by on its own.
- `gd-convergence`: the same ratio sets the pace. A long thin bowl is slow to walk down.
- Later: EECS C106A: a robot arm turns a circle of joint speeds into an ellipse of hand speeds. When the ellipse goes flat, the hand cannot move in one direction.
- Later: EE 221A: a system with several inputs has no single gain. Its largest singular value is the largest gain over all directions of the input.
- Later: CS 189: principal components, and why near copies among the features make the weights unstable.

## Page text

- Header `Concept:` A matrix sends the unit circle to an ellipse, and the one pair of directions that stays at right angles gets the longest and the shortest stretch
- Header `Course:` EECS 127 (the SVD, matrix norms and the condition number)
- Header `Play with:` Turn x round the circle, drag the two columns of the matrix, let y be off by 10%
- Header `Should click:` When Ax and Ap are at right angles, one is the longest arrow on the ellipse and the other the shortest, and their ratio is how much worse an error in y can get in x
- Title: Singular value decomposition
- Lede: A 2 × 2 matrix sends the unit circle to an ellipse. Turn **x** and its partner **p**, a quarter turn on, and watch what comes out: **Ax** and **Ap** are almost never at right angles. For one pair of directions they are, and
  there one gets the longest stretch, **σ₁**, and the other the shortest, **σ₂**. (x and p in `--c1`, Ax and Ap in `--c2`, σ₁ and σ₂ in `--c3`.)
- Caption of `input`: Drag to turn x, or focus its tip and use the arrow keys. p is always a quarter turn further on. The two lines are v₁ and v₂, the pair that stays square. (x and p in `--c1`, v₁ and v₂ in `--c3`.)
- Caption of `output`: The same arrows after A, on a smaller scale. The dashed circle is the unit circle from the left. Drag the tips of a₁ and a₂, the columns of A, or focus one and use the arrow keys. (a₁ and a₂ in `--c4`.)
- Captions of the step figures, each a bold name and a line under it. `step0`: "x", "the unit circle". `step1`: "Vᵀx", "1. turn 63.4° clockwise". `step2`: "ΣVᵀx", "2. stretch 3.00 across, 1.00 up". `step3`: "UΣVᵀx = Ax", "3. turn 26.6° counterclockwise".
  The first turn is by −v and the second by u. A positive turn is "counterclockwise", a negative one "clockwise", the number is shown without its sign, and a turn that rounds to 0.0° is "turn 0.0°" with no direction. When `flip` is true the last line is "3. flip top to
  bottom, then turn 45.0° counterclockwise".
- What should click:
  - **One pair stays square.** Turn x a little and Ax moves a little, along Ap. If that step leans along Ax, it makes Ax longer or shorter. At the longest stretch no small turn can make Ax longer, so the step does not lean along Ax at all: Ap is at right angles to Ax.
    That is why the longest and the shortest stretch come as a square pair, v₁ and v₂, and come out as a square pair, σ₁u₁ and σ₂u₂.
  - **Turn, stretch, turn.** Line up v₁ and v₂ with the axes. Stretch the axes by σ₁ and σ₂. Turn the axes to u₁ and u₂. That is A = UΣVᵀ, read from right to left, and every matrix is one. Only the middle step changes a length. When the determinant is negative, one of the turns also flips the plane.
  - **Not the eigenvalues.** An eigenvector comes out along itself. A singular direction only has to get the longest or the shortest stretch, and may come out pointing somewhere else. Press "shear": both eigenvalues are 1, and still one direction is stretched by 1.62. For a symmetric matrix the two agree up to a sign: "mirror" has
    eigenvalues 3 and −1 and stretches 3 and 1.
  - **Two ways to say how big.** The spectral norm is the longest stretch, σ₁. The Frobenius norm adds up all of them: √(σ₁² + σ₂²). It is also the root of the sum of the squared entries, because |Ax|² + |Ap|² is the same for every square pair, and for the pair e₁ and e₂ it is |a₁|² + |a₂|².
  - **Undoing divides by the stretch.** Tick "let y be off by 10%". The circle round Ax holds every y you might have read. The region round x holds every x that gives one of them. It is long along v₂, because A shrinks that direction most, so undoing it magnifies most. It is worst with x along v₁: y is long, so 10% of it is a lot, and all of it can lie along u₂.
    Then 10% becomes 10% times σ₁/σ₂. That ratio is the condition number.
  - **When the ellipse is flat.** Press "thinner", then "flat". σ₂ goes from 1 to 0.5 to 0, and the region round x grows into an endless strip. A step along v₂ no longer changes y, so nothing you read in y can tell you how far along v₂ you were.
  - **The signs are a choice.** Turn v₁ round to −v₁ and u₁ turns with it, and A is the same. This page takes the v₁ that points to the right.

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

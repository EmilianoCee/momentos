# Plan: A symmetric matrix as a bowl

```json plan
{
  "id": "quadratic-form",
  "title": "A symmetric matrix as a bowl",
  "status": "built",
  "kind": "tool",
  "courses": ["EECS 127", "EE 128"],
  "topics": ["positive-semidefinite", "spectral-theorem", "rayleigh-quotient", "unconstrained-quadratic"],
  "prerequisites": ["dot-product", "eigenvectors"],
  "size": "L",
  "tool": "maths/linear-algebra/quadratic-form.html",
  "checks": "plans/checks/quadratic-form.py"
}
```

## Concept

A symmetric matrix A gives every direction x a height, xᵀAx. Along two directions at right angles, the eigenvectors, that height is as steep and as shallow as it gets, and the signs of the two eigenvalues say whether the surface is a bowl, a trough or a saddle.

## Picture

A = [[a, b], [b, c]] holds plain numbers, so heights, eigenvalues, the trace and the determinant are plain numbers too, without a unit. Angles are in degrees, counterclockwise from the x₁ axis. x is a point of the unit circle. λ₁ is the larger eigenvalue, λ₂ the smaller one.

Order on the page: title, lede, a row of two columns (figure 1 on the left; figure 2 with the word for the shape under it on the right), the matrix with its three sliders, a row of buttons, figure 3 over the whole width, a row of three cards, the notes.

**Figure 1, `plan`, viewBox 440 by 440.** The plane from above, both axes from −2.2 to 2.2, 100 px per unit, the origin at (220, 220). In this order:
- Grid lines at −2 to 2 in `--grid`, the two through the origin in `--ink-3`.
- The directions of height zero (`zeroLines`): a band 8 px wide through the origin, `--c1` at opacity 0.22.
- The level curves for every whole height except zero (`levels`, `levelCurve`, reach 3.2, 72 points), 1 px, `--c1`: solid above zero, dashed (5 4) below.
- Numbers −2 to 2 along the lower edge, −1 to 2 along the left edge. "x₁" at the right end of its line, "x₂" at the top of its line. "x₁" goes under the line when the name of an axis comes near.
- The unit circle, `--ink-2`. The two eigenvector axes across the whole figure, λ₁ in `--c3`, λ₂ in `--c4`, each named "λ₁ = 2.44" at 1.7 from the origin, at the end that Ax does not point to.
- The arrow Ax at a third of its length, 5 px, `--c2`. Its length is at most 6, so it always fits. When Ax is zero, a dot at the origin in its place. The arrow x, 2.2 px, `--ink`, over it, so that both show when they lie on each other. Their names stand on opposite sides.
- The handle of x: a ring in `--ink`.

**Figure 2, `side`, viewBox 440 by 330.** The surface over the unit disk, from the side: across 240 + 150 x₁, up 165 − 55 x₂ − k · height, with k = 100 / `span`. In this order:
- At the left edge the word "height" and a scale: every whole height, or every third one when the span is above 3.
- The unit circle at height zero, `--ink-2`.
- The wire mesh: 5 circles and 24 spokes, `--c1` at opacity 0.3, each cell filled at opacity 0.05.
- The surface along the two eigenvector axes, in `--c3` and `--c4`.
- The path of the unit circle on the surface, 2.6 px, `--c1`. A dot on it at x, a dashed line from there to the ring, and a small dot in `--ink` on the ring.

**Figure 3, `wave`, viewBox 900 by 262.** The height against the angle of x, 0° to 360° from x = 56 to 756, heights from −`span` to `span` from y = 204 to 36. In this order: upright lines every 45° with their numbers, "angle of x" and "height", the same scale of heights as in figure 2, a line at λ₁ in `--c3` and at λ₂ in `--c4` with their names at the right end (kept 24 px apart), the curve in `--c1`, dots at the four angles of the eigenvector axes in the axis color, a dashed line down from the moving point, and the moving point in `--c1`.

**The word for the shape** (34 px), its formal name, and how many lowest points there are:

| `shape` | Formal name | Sentence |
|---|---|---|
| bowl | positive definite | One lowest point, at the origin. |
| trough | positive semidefinite | A whole line of lowest points, along the λ₂ axis. |
| saddle | indefinite | No lowest point. Along the λ₂ axis the surface falls without end. |
| ridge | negative semidefinite | No lowest point. Level along the λ₁ axis, it falls away on both sides. |
| dome | negative definite | No lowest point. From the origin it falls in every direction. |
| flat | the zero matrix | Every point is a lowest point. |

**The cards.**
- "the two axes": "λ₁ = 2.44 at 29°" and "λ₂ = 0.56 at 119°". Under them "The two axes stand at right angles, whatever the entries are.", or, when the two are equal, "The two are equal, so every direction is an eigenvector. The axes drawn are one choice."
- "from the entries": the trace a + c = λ₁ + λ₂, and the determinant ac − b² = λ₁ · λ₂ with both parts written out. Under them, by shape: "b² is below ac, so both eigenvalues have the same sign." (bowl, dome), "b² is exactly ac, so one eigenvalue is zero." (trough, ridge), "b² is above ac, so one eigenvalue is above zero and one below." (saddle), "Nothing is left, so both eigenvalues are zero." (flat).
- "at the point x": xᵀAx, the angle of x, and the angle between x and Ax, or "none, Ax is 0". Under them, the first that holds: "Ax has shrunk to zero. The surface is level along this line." (Ax is zero), "Ax lies along x, wherever x is." (equal eigenvalues), "On the λ₁ axis: Ax = 2.44 x. This is the top of the curve.", "On the λ₂ axis: Ax = 0.56 x. This is the bottom of the curve.", "The height is the part of Ax that lies along x."

Numbers have at most two decimals. A height or an eigenvalue under 0.05 has up to four, so that a small one does not read as zero. The parts of the determinant have up to four. Angles have at most one.

Below 1000 px and below 780 px the letters in the figures grow, so that they stay at 11 px or more on the screen. The two columns stay side by side down to 561 px.

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| the height | xᵀAx | `--c1` |
| the arrow Ax | Ax | `--c2` |
| the larger eigenvalue and its axis | λ₁ | `--c3` |
| the smaller eigenvalue and its axis | λ₂ | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| a | slider | a | −3 to 3 | 0.05 | 2 | the arrow keys 0.05, Home and End to the ends |
| b | slider | b | −3 to 3 | 0.05 | 0.8 | the same |
| c | slider | c | −3 to 3 | 0.05 | 1 | the same |
| x | draggable handle in figure 1 | the angle of x, in degrees | 0° to 360°, round and round | 1° when dragged | 70° | right and up: on to the next multiple of 5°; left and down: back to the one before. An eigenvector axis on the way is a stop too |
| round bowl, long bowl, trough, saddle | buttons | A | [[1, 0], [0, 1]], [[2, 0.8], [0.8, 1]], [[1, 1], [1, 1]], [[1, 2], [2, 1]] | | long bowl | Enter, Space |
| reset | button | A and x | | | | Enter, Space |

- A drag lands on an eigenvector axis when it comes within 1.5° of one. Without this and the extra stop of the keys, x could not be put exactly on an axis: that of the long bowl is at 28.997°.
- What moves when each control changes: a slider or a matrix button changes the surface in all three figures and leaves x at its angle. The handle moves x, Ax and the two dots, and leaves the surface.
- The button of the current matrix has `aria-pressed="true"`.
- Pressing the handle without moving the pointer changes nothing.
- Reset: the long bowl, and x at 70°.
- Motion: nothing animates, so `prefers-reduced-motion` changes nothing. The page redraws only when the state changes.
- From the console: `window.TOOL.state` is `{ a, b, c, deg }`, and `window.TOOL.set({ … })` changes the fields it is given.
- The one thing that should click: raise b and nothing on the diagonal changes, yet one direction gets steeper and the other one flatter. At b² = ac the flat direction is level and the bowl has become a trough. Beyond that it is a saddle, although every entry of A is still positive. And x lines up with Ax exactly at the top and at the bottom of the curve in figure 3.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. a, b, c are the entries of A, plain numbers. `deg` is the angle of the unit vector x in degrees. All angles are counterclockwise from the x₁ axis. Any real arguments are valid unless a line says otherwise.

### `eigen(a, b, c)`

- Returns: `{ l1, l2, deg1, deg2 }`: the larger and the smaller eigenvalue, and the angles of their axes from 0° up to 180°.
- Formula: (a + c)/2 ± √(((a − c)/2)² + b²), and deg1 = ½ · atan2(2b, a − c). deg2 is a quarter turn on.
- When a = c and b = 0 every direction is an eigenvector. Then deg1 = 0° and deg2 = 90°.
- Approximation: an eigenvalue closer to zero than 10⁻⁹ is returned as 0. This is wrong for a matrix with a real eigenvalue that small. On the page the smallest eigenvalue other than zero is about 0.0004, so it never matters there.

### `trace(a, b, c)`, `products(a, b, c)`, `det(a, b, c)`

- Return: a + c; `{ ac: a·c, bb: b² }`; ac − b².
- Approximation: none.

### `shape(a, b, c)` and `lowest(a, b, c)`

- Return: one of "bowl", "trough", "saddle", "ridge", "dome", "flat", from the signs of l1 and l2; and the number of lowest points as "one" (bowl), "line" (trough), "all" (flat) or "none".
- Approximation: that of `eigen`.

### `unit(deg)`, `surface(a, b, c, x1, x2)`, `times(a, b, c, deg)`, `height(a, b, c, deg)`

- Return: [cos, sin] of the angle; a·x1² + 2b·x1·x2 + c·x2²; the vector Ax as a list of two; the surface at x.
- Approximation: none.

### `turn(a, b, c, deg)`

- Returns: the angle between x and Ax, 0° to 180°, or null when Ax is shorter than 10⁻⁹.
- Formula: atan2(|x₁(Ax)₂ − x₂(Ax)₁|, x · Ax). It keeps its accuracy near 0° and 180°, where the inverse cosine loses it.

### `onAxis(a, b, c, deg)`

- Returns: "first" or "second" when x is within 10⁻⁶ degrees of that eigenvector axis, "all" when the eigenvalues are equal, else "".

### `zeroLines(a, b, c)`

- Returns: the directions from 0° up to 180° along which the surface stays at height zero, in rising order: two for a saddle, one for a trough or a ridge, none for a bowl or a dome. For the zero matrix, where every direction is one, the list is empty.
- Formula: deg1 ± atan2(√l1, √(−l2)).

### `levels(a, b, c, reach)`

- Returns: the whole heights, zero left out, that the surface reaches within `reach` of the origin, in rising order.
- Formula: from min(0, l2 · reach²) to max(0, l1 · reach²).

### `levelCurve(a, b, c, h, reach, n)`

- Returns: the points of height h, as a list of branches, each a list of n + 1 points [x1, x2]. One closed ellipse when both eigenvalues have the sign of h. Two branches, one on each side of the origin, when only one has. None when neither has.
- Formula: in the axes of the eigenvectors, with p along the first and q along the second, l1·p² + l2·q² = h. An ellipse starts on the first axis. A branch opens along the axis whose eigenvalue has the sign of h, and is listed from −reach to reach along the other one.
- Valid for: h other than zero.

### `span(a, b, c)`

- Returns: the largest height the figures show, up and down: the larger of |l1| and |l2|, and at least 3.

### `angle(x1, x2)`, `snap(a, b, c, deg)`, `step(a, b, c, deg, way)`

- `angle` returns the angle of a point, 0° up to 360°.
- `snap` returns where a drag lands: on an eigenvector axis within 1.5°, else on the nearest whole degree.
- `step` returns where a key press goes, `way` 1 or −1: to the next multiple of 5°, or to an eigenvector axis that comes first. When the eigenvalues are equal no axis is a stop.

## Check cases

Computed by `plans/checks/quadratic-form.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "eigen", "args": [2, 0.8, 1], "expect": {"l1": 2.4433981132056606, "l2": 0.5566018867943396, "deg1": 28.997308395958246, "deg2": 118.99730839595824}, "tol": 1e-09, "units": "l1 and l2 plain numbers, deg1 and deg2 in degrees", "tag": "typical", "note": "the long bowl: 2.44 along 29 degrees and 0.56 along 119 degrees"},
  {"fn": "eigen", "args": [1, 2, 1], "expect": {"l1": 3.0, "l2": -1.0, "deg1": 45.0, "deg2": 135.0}, "tol": 1e-09, "units": "l1 and l2 plain numbers, deg1 and deg2 in degrees", "tag": "typical", "note": "every entry above zero, and still one eigenvalue is -1"},
  {"fn": "eigen", "args": [1, 1, 1], "expect": {"l1": 2.0, "l2": 0.0, "deg1": 45.0, "deg2": 135.0}, "tol": 1e-09, "units": "l1 and l2 plain numbers, deg1 and deg2 in degrees", "tag": "typical", "note": "the trough: 2 and exactly 0"},
  {"fn": "eigen", "args": [2, -0.8, 1], "expect": {"l1": 2.4433981132056606, "l2": 0.5566018867943395, "deg1": 151.00269160404173, "deg2": 61.002691604041736}, "tol": 1e-09, "units": "l1 and l2 plain numbers, deg1 and deg2 in degrees", "tag": "sign", "note": "b below zero: the same eigenvalues, and the axes are the mirror image"},
  {"fn": "eigen", "args": [-3, 3, 3], "expect": {"l1": 4.242640687119285, "l2": -4.242640687119285, "deg1": 67.5, "deg2": 157.5}, "tol": 1e-09, "units": "l1 and l2 plain numbers, deg1 and deg2 in degrees", "tag": "typical", "note": "the axis of the larger eigenvalue is past 45 degrees"},
  {"fn": "eigen", "args": [1, 0, 2], "expect": {"l1": 2, "l2": 1, "deg1": 90.0, "deg2": 0.0}, "tol": 1e-09, "units": "l1 and l2 plain numbers, deg1 and deg2 in degrees", "tag": "limit-zero", "note": "b = 0: the eigenvalues are the diagonal, and the axes are x1 and x2"},
  {"fn": "eigen", "args": [1, 0, 1], "expect": {"l1": 1, "l2": 1, "deg1": 0.0, "deg2": 90.0}, "tol": 1e-09, "units": "l1 and l2 plain numbers, deg1 and deg2 in degrees", "tag": "limit-zero", "note": "a = c and b = 0: every direction is an eigenvector, and the tool draws x1 and x2"},
  {"fn": "eigen", "args": [1, 1000000, 1], "expect": {"l1": 1000001.0, "l2": -999999.0, "deg1": 45.0, "deg2": 135.0}, "tol": 1e-09, "units": "l1 and l2 plain numbers, deg1 and deg2 in degrees", "tag": "limit-infinity", "note": "b far above a and c: the eigenvalues go to +b and -b, at 45 and 135 degrees"},
  {"fn": "shape", "args": [2, 0.8, 1], "expect": "bowl", "tol": 1e-09, "units": "", "tag": "sign", "note": "ac = 2 is above b^2 = 0.64"},
  {"fn": "lowest", "args": [2, 0.8, 1], "expect": "one", "tol": 1e-09, "units": "", "tag": "typical", "note": "how many lowest points the bowl has"},
  {"fn": "shape", "args": [1, 1, 1], "expect": "trough", "tol": 1e-09, "units": "", "tag": "sign", "note": "ac = b^2"},
  {"fn": "lowest", "args": [1, 1, 1], "expect": "line", "tol": 1e-09, "units": "", "tag": "typical", "note": "how many lowest points the trough has"},
  {"fn": "shape", "args": [1, 2, 1], "expect": "saddle", "tol": 1e-09, "units": "", "tag": "sign", "note": "ac = 1 is below b^2 = 4"},
  {"fn": "lowest", "args": [1, 2, 1], "expect": "none", "tol": 1e-09, "units": "", "tag": "typical", "note": "how many lowest points the saddle has"},
  {"fn": "shape", "args": [-1, 1, -1], "expect": "ridge", "tol": 1e-09, "units": "", "tag": "sign", "note": "one eigenvalue zero, the other below it"},
  {"fn": "lowest", "args": [-1, 1, -1], "expect": "none", "tol": 1e-09, "units": "", "tag": "typical", "note": "how many lowest points the ridge has"},
  {"fn": "shape", "args": [-2, 0.5, -1], "expect": "dome", "tol": 1e-09, "units": "", "tag": "sign", "note": "both eigenvalues below zero"},
  {"fn": "lowest", "args": [-2, 0.5, -1], "expect": "none", "tol": 1e-09, "units": "", "tag": "typical", "note": "how many lowest points the dome has"},
  {"fn": "shape", "args": [0, 0, 0], "expect": "flat", "tol": 1e-09, "units": "", "tag": "sign", "note": "the zero matrix"},
  {"fn": "lowest", "args": [0, 0, 0], "expect": "all", "tol": 1e-09, "units": "", "tag": "typical", "note": "how many lowest points the flat has"},
  {"fn": "shape", "args": [3, 0.05, 0.05], "expect": "bowl", "tol": 1e-09, "units": "", "tag": "typical", "note": "one small eigenvalue, 0.049: still a bowl"},
  {"fn": "shape", "args": [1, 1, 1.000000001], "expect": "trough", "tol": 1e-09, "units": "", "tag": "breaks", "note": "the smaller eigenvalue is 5e-10, so this is a bowl. The tool takes anything under 1e-9 for zero and says trough. The sliders cannot come nearer to zero than 0.0004 without reaching it"},
  {"fn": "times", "args": [2, 0.8, 1, 0], "expect": [2.0, 0.8], "tol": 1e-09, "units": "", "tag": "typical", "note": "x along x1: Ax is the first column"},
  {"fn": "height", "args": [2, 0.8, 1, 0], "expect": 2.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "x along x1: the height is a"},
  {"fn": "height", "args": [2, 0.8, 1, 90], "expect": 1.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "x along x2: the height is c"},
  {"fn": "height", "args": [1, 2, 1, 135], "expect": -1.0, "tol": 1e-09, "units": "", "tag": "sign", "note": "the saddle at 135 degrees: below zero"},
  {"fn": "height", "args": [1, 2, 1, 315], "expect": -1.0, "tol": 1e-09, "units": "", "tag": "sign", "note": "the opposite x has the same height"},
  {"fn": "surface", "args": [1, 2, 1, 1.5, -0.5], "expect": -0.5, "tol": 1e-09, "units": "", "tag": "typical", "note": "a point off the unit circle"},
  {"fn": "turn", "args": [2, 0.8, 1, 0], "expect": 21.801409486351798, "tol": 1e-09, "units": "degrees", "tag": "typical", "note": "x along x1: Ax is turned by 21.8 degrees"},
  {"fn": "turn", "args": [1, 2, 1, 45], "expect": 0.0, "tol": 1e-06, "units": "degrees", "tag": "typical", "note": "x on the first axis: Ax points the same way"},
  {"fn": "turn", "args": [1, 2, 1, 135], "expect": 180.0, "tol": 1e-06, "units": "degrees", "tag": "sign", "note": "x on the axis with -1: Ax points the opposite way"},
  {"fn": "turn", "args": [1, 1, 1, 135], "expect": null, "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "x along the flat line of the trough: Ax is zero and has no direction"},
  {"fn": "trace", "args": [2, 0.8, 1], "expect": 3.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "a + c is the sum of the eigenvalues"},
  {"fn": "det", "args": [2, 0.8, 1], "expect": 1.36, "tol": 1e-09, "units": "", "tag": "typical", "note": "ac - b^2 is the product of the eigenvalues"},
  {"fn": "products", "args": [2, 0.8, 1], "expect": {"ac": 2.0, "bb": 0.64}, "tol": 1e-09, "units": "", "tag": "typical", "note": "the two parts of the determinant"},
  {"fn": "onAxis", "args": [1, 2, 1, 225], "expect": "first", "tol": 1e-09, "units": "", "tag": "typical", "note": "the saddle at 225 degrees: on the first axis, on its far side"},
  {"fn": "onAxis", "args": [1, 2, 1, 315], "expect": "second", "tol": 1e-09, "units": "", "tag": "typical", "note": "on the second axis"},
  {"fn": "onAxis", "args": [1, 2, 1, 50], "expect": "", "tol": 1e-09, "units": "", "tag": "typical", "note": "5 degrees beside an axis is not on it"},
  {"fn": "onAxis", "args": [1, 0, 1, 50], "expect": "all", "tol": 1e-09, "units": "", "tag": "typical", "note": "round bowl: every direction is an axis"},
  {"fn": "zeroLines", "args": [1, 2, 1], "expect": [104.99999999999999, 165.0], "tol": 1e-09, "units": "degrees", "tag": "typical", "note": "the saddle is level along two directions"},
  {"fn": "zeroLines", "args": [1, 1, 1], "expect": [135.0], "tol": 1e-06, "units": "degrees", "tag": "typical", "note": "the trough is level along one"},
  {"fn": "zeroLines", "args": [2, 0.8, 1], "expect": [], "tol": 1e-09, "units": "", "tag": "typical", "note": "a bowl is level along none"},
  {"fn": "levels", "args": [1, 2, 1, 1.5], "expect": [-2, -1, 1, 2, 3, 4, 5, 6], "tol": 1e-09, "units": "", "tag": "typical", "note": "the whole heights that a saddle with 3 and -1 reaches within 1.5 of the origin"},
  {"fn": "levels", "args": [2, 0.8, 1, 1.5], "expect": [1, 2, 3, 4, 5], "tol": 1e-09, "units": "", "tag": "typical", "note": "the long bowl: from the first whole height above the origin"},
  {"fn": "levelCurve", "args": [2, 0, 0.5, 2, 3, 4], "expect": [[[1.0, 0.0], [6.123233995736766e-17, 2.0], [-1.0, 2.4492935982947064e-16], [-1.8369701987210297e-16, -2.0], [1.0, -4.898587196589413e-16]]], "tol": 1e-09, "units": "", "tag": "typical", "note": "height 2 on a bowl: an ellipse that reaches 1 along x1 and 2 along x2"},
  {"fn": "levelCurve", "args": [1, 1, 1, 2, 3, 2], "expect": [[[2.82842712474619, -1.4142135623730954], [0.7071067811865476, 0.7071067811865475], [-1.414213562373095, 2.8284271247461903]], [[1.414213562373095, -2.8284271247461903], [-0.7071067811865476, -0.7071067811865475], [-2.82842712474619, 1.4142135623730954]]], "tol": 1e-09, "units": "", "tag": "typical", "note": "height 2 on the trough: two straight lines 1 from the origin"},
  {"fn": "levelCurve", "args": [1, 2, 1, -1, 3, 2], "expect": [[[-5.862977730333585, 1.6203370432142994], [-0.7071067811865475, 0.7071067811865476], [-1.6203370432142985, 5.862977730333585]], [[1.6203370432142985, -5.862977730333585], [0.7071067811865475, -0.7071067811865476], [5.862977730333585, -1.6203370432142994]]], "tol": 1e-09, "units": "", "tag": "sign", "note": "height -1 on the saddle: two branches along the second axis"},
  {"fn": "levelCurve", "args": [1, 0, 1, -1, 3, 2], "expect": [], "tol": 1e-09, "units": "", "tag": "typical", "note": "a bowl never comes below zero"},
  {"fn": "span", "args": [2, 0.8, 1], "expect": 3, "tol": 1e-09, "units": "", "tag": "typical", "note": "the figures show heights up to 3"},
  {"fn": "span", "args": [3, 3, 3], "expect": 6.0, "tol": 1e-09, "units": "", "tag": "limit-infinity", "note": "all sliders at their end: the largest height is 6"},
  {"fn": "angle", "args": [-1, -1], "expect": 225.0, "tol": 1e-09, "units": "degrees", "tag": "sign", "note": "down and to the left is 225 degrees, not -135"},
  {"fn": "snap", "args": [2, 0.8, 1, 30.2], "expect": 28.997308395958246, "tol": 1e-09, "units": "degrees", "tag": "typical", "note": "a drag within 1.5 degrees of an axis lands on it"},
  {"fn": "snap", "args": [2, 0.8, 1, 40.4], "expect": 40, "tol": 1e-09, "units": "degrees", "tag": "typical", "note": "elsewhere a drag lands on a whole degree"},
  {"fn": "snap", "args": [1, 0, 1, 359.7], "expect": 0, "tol": 1e-09, "units": "degrees", "tag": "typical", "note": "round bowl: no axis is special, and 360 degrees is 0"},
  {"fn": "step", "args": [2, 0.8, 1, 25, 1], "expect": 28.997308395958246, "tol": 1e-09, "units": "degrees", "tag": "typical", "note": "a key press stops at an axis on its way"},
  {"fn": "step", "args": [2, 0.8, 1, 20, -1], "expect": 15.0, "tol": 1e-09, "units": "degrees", "tag": "typical", "note": "otherwise it goes to the next multiple of 5 degrees"},
  {"fn": "step", "args": [2, 0.8, 1, 0, -1], "expect": 355.0, "tol": 1e-09, "units": "degrees", "tag": "sign", "note": "down from 0 degrees comes 355 degrees"}
]
```

## Misconceptions

- “A matrix with only positive entries is positive definite.” What the tool shows instead: the saddle button gives [[1, 2], [2, 1]], every entry above zero, with the eigenvalues 3 and −1 and a surface that dips below the ring.
- “Positive numbers on the diagonal are enough.” What the tool shows instead: they are needed and not enough. With a = c = 1, raise b past 1 and the word changes from bowl to trough to saddle. b has to stay between −√(ac) and √(ac).
- “The steepest direction is one of the axes x₁ or x₂.” What the tool shows instead: the green line turns away from x₁ as soon as b is not zero, unless a = c, where it jumps to 45° or 135°.

## Quiz hooks

The same content is in `rubrics/maths/linear-algebra.json`, and for `unconstrained-quadratic` in `rubrics/maths/optimization.json`.

### `positive-semidefinite`

- L2 looks like: tests a given symmetric matrix, by its eigenvalues or for a 2 × 2 by the diagonal and ac − b², and names it definite, semidefinite or indefinite.
- L3 looks like: sketches the surface for each case and says where it is level; explains why positive entries are not enough; predicts what a growing entry off the diagonal does to the bowl.
- L4 looks like: uses it without being told to: shows that a matrix of the form BᵀB is positive semidefinite and when it is definite, finds a direction that proves a matrix is not, and says what a computed eigenvalue near zero can and cannot tell.
- Missteps:
  - takes positive entries, or a positive diagonal, to be enough
  - takes a positive determinant to be enough, although two negative eigenvalues give one too
  - calls a matrix with a zero eigenvalue definite
  - tests a few directions, finds no negative height, and calls it proven
- Seeds, to be varied and never asked word for word:
  - predict: A symmetric 2 × 2 matrix has a fixed positive diagonal, and the entry off the diagonal is pushed from zero to a large negative number: which shapes does the surface go through?
  - explain: Why a symmetric matrix can have only positive entries and still give a negative xᵀAx. Say in which kind of direction to look.
  - limit: One eigenvalue of a bowl goes down to zero: what happens to its level curves and to the number of lowest points, and what one step beyond zero?
  - transfer: The energy stored in two coupled coils is a quadratic form in the two currents: what does it demand of the mutual inductance, and why?

### `spectral-theorem`

- L2 looks like: finds the eigenvalues and unit eigenvectors of a small symmetric matrix and writes Q and Λ with the columns in matching order.
- L3 looks like: explains A as a turn to the axes, a stretch along each and a turn back; explains with the height on the unit circle why the direction of the largest height is an eigenvector; says what is free when two eigenvalues are equal.
- L4 looks like: uses the axes to take a problem apart into separate one-dimensional ones, such as powers of A or a coupled system; says which parts fail for a matrix that is not symmetric.
- Missteps:
  - writes QΛQ⁻¹ with eigenvectors that are not of length 1 and then replaces the inverse by the transpose
  - puts the eigenvalues in Λ in another order than the eigenvectors in Q
  - claims eigenvectors at right angles for a matrix that is not symmetric
  - thinks that equal eigenvalues leave too few eigenvectors for a symmetric matrix
- Seeds, to be varied and never asked word for word:
  - predict: The same number is added to both diagonal entries of a symmetric matrix: what happens to its eigenvalues and to its axes?
  - explain: Why Ax has no sideways part at the point of the unit circle where xᵀAx is largest.
  - limit: The two eigenvalues of a symmetric matrix move toward each other until they are equal: what happens to the level curves, and to the directions of the axes?
  - transfer: Two equal masses joined by springs, with a symmetric stiffness matrix: find the motions that do not mix, and say why they are at right angles.

### `rayleigh-quotient`

- L2 looks like: computes it for a given vector, and gives its largest and smallest value and where they are reached from the eigenvalues and eigenvectors.
- L3 looks like: sketches it against the angle of x as a cosine that goes round twice per turn; explains it as an average of the eigenvalues with weights that add up to 1; predicts how the curve moves when an entry changes.
- L4 looks like: recognizes a largest-spread or largest-gain problem as this one and solves it without derivatives; bounds an eigenvalue from a trial vector; says why the bounds fail when A is not symmetric.
- Missteps:
  - forgets to divide by the squared length when x is not a unit vector
  - takes the largest diagonal entry for the largest value
  - gives the eigenvector when asked for the value, or the other way round
  - expects one top per turn, and misses that x and −x have the same value
- Seeds, to be varied and never asked word for word:
  - predict: x is made three times as long: what happens to xᵀAx, and what to the Rayleigh quotient?
  - explain: Why no unit vector can give more than the largest eigenvalue, using the two axes and no derivatives.
  - limit: A guess at the top eigenvector is off by a small angle that goes to zero: how fast does the error of the quotient vanish compared with the angle?
  - transfer: Two noisy sensors with a known covariance matrix are mixed with weights of total squared length 1: which mix has the least variance, and how large is it?

### `unconstrained-quadratic`

- L2 looks like: finds the lowest point and the lowest value of xᵀAx − 2bᵀx for a given positive definite A, and spots a negative eigenvalue as the sign that there is none.
- L3 looks like: sketches the bowl, the trough with a level floor, the trough with a sloping floor and the saddle; explains why b moves the bottom of a bowl but can tip a trough; predicts the number of lowest points from A and b.
- L4 looks like: sorts a problem that is not presented as a quadratic into one of the cases, finds all the lowest points when there is a line of them, and says what a very small eigenvalue does to the answer in practice.
- Missteps:
  - solves Ax = b and calls the answer a minimum without looking at the signs of the eigenvalues
  - says that a zero eigenvalue always gives a line of lowest points, whatever b is
  - loses the 2 and sets Ax equal to 2b or to b/2
  - thinks that b changes the shape of the surface, and not only where it sits
- Seeds, to be varied and never asked word for word:
  - predict: A bowl gets a straight slope added: what happens to its lowest point, to its lowest value, and to its axes?
  - explain: Why a trough with a slope across it still has lowest points, and a trough with a slope along it has none.
  - limit: The smaller eigenvalue of a bowl goes to zero while b stays the same, with a part along that axis: where does the lowest point go, and how low does it get?
  - transfer: The power lost in a circuit is R(i₁ + i₂)², and each ampere of i₁ and of i₂ has a fixed price of its own: for which prices is there a setting with the least total, and how many such settings are there?

## Where this shows up

- `spectral-theorem`: every symmetric matrix has such axes at right angles to each other, one for each dimension.
- `rayleigh-quotient`: the curve of the third figure, for a vector of any length.
- `unconstrained-quadratic`: this surface with a straight slope added. The eigenvalues decide whether it has a floor.
- `second-order-convexity`: the second derivatives of a function form a symmetric matrix. If it makes a bowl or a trough at every point, the function is convex.
- `gd-convergence`: a long bowl is slow to walk down, because one step size has to serve a steep and a flat direction.
- `pca`: the spread of data along a unit direction is such a height, with the covariance matrix as A. The top of the curve is the first principal direction.
- `svd`: the squared length of Mx is the height for the matrix MᵀM, which never goes below zero.
- `lyapunov-equation`: a bowl over the state of a system. If the state always runs downhill on it, the system is stable.
- `lqr`: the costs on state and input are such surfaces, and they must not dip below zero.
- Later: EE 128: a Lyapunov function and the costs of LQR are bowls over the state of a system.

## Page text

The `<title>` is "a symmetric matrix as a bowl · momentos". On the page the word "height" and xᵀAx are in `--c1`, Ax in `--c2`, λ₁ in `--c3`, λ₂ in `--c4`.

- Header `Concept:` A symmetric matrix gives every direction a height. Along two axes at right angles the height is as steep and as shallow as it gets, and the signs there say bowl, trough or saddle
- Header `Course:` EECS 127 (positive semidefinite matrices, spectral theorem, quadratics), EE 128 (Lyapunov functions, LQR costs)
- Header `Play with:` Change the three entries of the matrix, and drag x round the unit circle
- Header `Should click:` Raising b makes one direction steeper and the other one flatter until the bowl is a trough and then a saddle. Ax lines up with x exactly where the height is largest and smallest
- Title: A symmetric matrix as a bowl
- Lede: A symmetric matrix A gives every point x of the plane a height. Together the heights make a surface: a bowl, a trough or a saddle. Walk x round a circle and the height goes up and down. Where is it highest, where is it lowest, and where does the arrow Ax point just then?
- Caption of `plan`: From above. Each thin line joins points of one height, one apart: solid above zero, dashed below. Close lines mean steep ground. A pale band, where there is one, is height zero. The arrow Ax is drawn at a third of its length. Drag x round the circle, or focus it and use the arrow keys.
- Caption of `side`: From the side. The gray ring is the unit circle at height zero. The heavy line is the surface above or below it.
- Caption of `wave`: The height on one walk round the circle. It swings between λ₁ and λ₂, twice per turn, because x and −x have the same height. The dots mark the two axes. The scale of the heights here and in the side view shrinks once an eigenvalue passes 3 or −3.
- What should click:
  - **A matrix that gives heights.** Ax is an arrow. The part of it that lies along x, times the length of x, is the height xᵀAx. On the unit circle the length is 1, so the height is just that part. When Ax leans back against x by more than 90°, the height is below zero. Twice as far from the origin the surface is four times as high, so the unit circle tells all of it.
  - **Two axes at right angles.** Stand on the circle and take a small step sideways. The height changes by twice the sideways part of Ax for each unit of the step. At the top and at the bottom of the curve it does not change, so Ax has no sideways part there: it lies along x, or points straight back. That is what an eigenvector is. The top has the height λ₁, the bottom λ₂, and they are a quarter turn apart. This is the spectral theorem in two dimensions.
  - **Between the two, always.** With φ the angle from the first axis to x, the height on the circle is λ₁ cos² φ + λ₂ sin² φ. The two weights add up to 1, so it is an average and can never leave the range from λ₂ to λ₁. For any other length, divide by it squared: xᵀAx / xᵀx is the Rayleigh quotient.
  - **What b does.** Press “round bowl” and raise b. The diagonal stays, so λ₁ + λ₂ stays at 2. But one direction gets steeper and the other one flatter: the eigenvalues are 1 + b and 1 − b. At b = 1 the flat direction is level and the bowl is a trough. Beyond that it is a saddle.
  - **Positive entries are not enough.** Every entry of the saddle [[1, 2], [2, 1]] is above zero, and its eigenvalues are 3 and −1. At 135° one part of x is above zero and the other below, so the two b terms pull the height down. A bowl needs a and c above zero, and b² below ac.
  - **The steepest way is seldom x₁ or x₂.** The entry a is the height at 0° and c the height at 90°. Those are two points of the curve, not its top and bottom. They are the top and the bottom only when b = 0.
  - **How many lowest points.** A bowl has one, a trough a whole line of them, a saddle none. Now add a straight slope to the surface. A bowl only moves its lowest point. A trough keeps a line of them if the slope runs across it. If the slope has any part along the flat line, the floor falls without end and no lowest point is left. So a zero eigenvalue is the case to look at twice.
  - **Near zero, take care.** With computed numbers an eigenvalue is hardly ever exactly zero. This page takes one closer to zero than 0.000000001 for zero. With [[1, 1], [1, 1.000000001]] it would say trough, and the truth is a very flat bowl. The sliders never come that close: their smallest eigenvalue that is not zero is about 0.0004.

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

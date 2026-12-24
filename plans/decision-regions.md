# Plan: Nearest point wins: decisions in noise

```json plan
{
  "id": "decision-regions",
  "title": "Nearest point wins: decisions in noise",
  "status": "built",
  "kind": "tool",
  "courses": ["EE 121"],
  "topics": ["ml-decision", "error-probability", "q-function", "constellation"],
  "prerequisites": ["gaussian-random-variable", "norm"],
  "size": "L",
  "tool": "maths/probability/decision-regions.html",
  "checks": "plans/checks/decision-regions.py"
}
```

## Concept

A receiver sees the sent point plus Gaussian noise. With equal noise in every direction the best guess is the nearest point, so the plane falls into regions, and how often a guess is wrong depends only on the distances between the points, counted in σ.

## Picture

A row of controls stands above the figures. Below it a grid of two columns, 1.25 to 1: on the left figure 1, on the right figure 2 above figure 3. Below them seven readouts, four in a row. At a width of 1060 px or less there is one column, each figure at most 620 px wide, and two readouts in a row.

**Figure 1, `plane`, viewBox 520 by 520.** The received plane. Across: "in phase (I), V" from −3 to 3. Up: "quadrature, V" from −3 to 3. One volt is 76 px both ways: X = 272 + 76·x, Y = 246 − 76·y. The frame goes from (44, 18) to (500, 474). The second axis is not called Q, because Q is the function. Drawn, from back to front:

- grid lines at every volt, the two axes a little stronger, and fainter than the borders, which often lie on an axis
- the region of the sent point, tinted with `--c1`, and the borders of all regions in `--ink`. They are the polygons of `region(points, i, 4)`, cut off at the frame, so that the frame is no border
- the dashed circle about the origin with the radius `radius(points)`, and the label "energy … V²" in the first free place of: above, below, the four diagonals, right, left, the four corners of the frame
- 400 received samples: a dot in `--c2` when the sent point is decided, a cross in `--c3` when another is
- circles with the radius σ and 2σ about the sent point, with the labels σ and 2σ on the side away from the label d. A label is left out when its circle is smaller than 22 px (σ) or 44 px (2σ), or when it would leave the frame
- a line from the sent point to its nearest neighbor, with the label d at its middle, on the side of the middle of all points
- the points s₁ to s₄ as circles of radius 7: filled for the sent one, hollow for the others, each with its name 22 px away from it

**Figure 2, `cut`, viewBox 420 by 220.** The cut from the sent point toward its nearest neighbor. Across: "distance from the sent point, V" from −2 to 4, X = 145 + 65·x. Up: the bell curve of the noise as a share of its top, from 0 (Y = 176) to 1 (Y = 36). It has no numbers. Drawn: the curve in `--c2`; the tail beyond the border filled in `--c3`; the border at d/2 in `--ink`; an arrow from 0 to the border, labeled d/2, in `--c1`; an arrow from 0 to −σ at the height of the curve there, labeled σ, in `--c2`; the sent point at 0, filled, and the neighbor at d, hollow. When d is more than 4 V the neighbor is outside the figure and is not drawn. The border is never more than 3.96 V away, so it is always inside.

**Figure 3, `odds`, viewBox 420 by 250.** Across: "d/2σ, the way to the border counted in σ" from 0 to 5, X = 52 + 70·t. Up: the chance on a logarithmic axis from 1 (Y = 14) to 10⁻⁷ (Y = 210), 28 px for each factor of ten. Drawn in `--c3`: the curve Q, and a dot at the present value with dotted lines to both axes and its number beside it. When d/2σ is more than 5 the dot waits, hollow, at the right end of the curve.

**Readouts.** d in V. σ in V. d/2σ. The mean energy in V². Q(d/2σ). The sum of Q over all other points. The number of the 400 samples that went wrong, and its share. Under Q and under the sum one line says what they are: with two points Q is the chance of an error; with four it is at least Q and at most the sum. From 1 on, the line under the sum says that it says nothing.

Chances are plain numbers with three digits that count, below 0.001 as a power of ten, and below 10⁻¹² just that. d/2σ has up to three decimals, everything else up to two.

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| the points and the distance to the nearest neighbor | s₁ to s₄, d | `--c1` |
| the noise and its size | σ | `--c2` |
| the errors: crosses, tail, chance | Q | `--c3` |
| the mean energy of the points | E | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| each point | draggable handle in figure 1 | its place, in V | −2.8 to 2.8 both ways, and at least 0.1 V from every other point | 0.05 | (−1, 0) and (1, 0) | arrow keys: 0.05 V; Enter or Space: send this point |
| noise σ | slider | σ, in V | 0.05 to 1.5 | 0.01 | 0.5 | the slider's own keys |
| ±1, on-off, four on a line, four in a square | four buttons, at most one pressed | the points | `set(name)` | | ±1 | Enter, Space |
| turn by 15° | button | the points | | 15° against the clock about their middle | | Enter, Space |
| shift all | button | the points | | 0.5 V right and 0.5 V up | | Enter, Space |
| reset | button | | | | | Enter, Space |

- Dragging a point moves it to the place under the pointer, rounded to 0.05 V. The arrow keys add 0.05 V to where it is, without rounding. A place outside the range is brought back to its edge. A place too close to another point is refused, and the point stays.
- A press that moves less than 3 px on the screen is a click, and sends that point.
- What moves when each control changes: a point moves its borders, the distance d and the energy. σ scales the same 400 draws, so the cloud grows and shrinks and never flickers. Another sent point moves the cloud and the tint. A turn and a shift move the points and the borders, and leave d, Q and the sum. A shift changes the energy, a turn does not.
- A set button puts the points in place, sends s₁ and keeps σ. Its button stays pressed after a turn or a shift, and is released when a point is moved.
- "turn by 15°" and "shift all" are disabled when a point would go out of its range.
- Reset: the points ±1 V, s₁ sent, σ = 0.5 V. When that is the state already, nothing is redrawn.
- Motion: nothing animates, so `prefers-reduced-motion` changes nothing. The page redraws at once when the state changes, and only then.
- From the console: `window.TOOL.state` is the object `{ set, points, sent, sigma }`, and `window.TOOL.set({ … })` changes the fields it is given and redraws.
- The one thing that should click: turn the points or shift them all, and the chance of an error does not change. Only the distances do that, counted in σ, and the noise has to cover just half of the nearest one.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. `points` is a list of 2 or 4 places [x, y] in V. `i` is the number of a point, from 0. `sigma` is the standard deviation of the noise in each direction, in V, above 0.

### `set(name)`

- Arguments: `name`: "antipodal", "onoff", "line" or "square".
- Returns: the points, in V: ±1 on the I axis; 0 and √2; ±1/√5 and ±3/√5 in order from the left; the corners (±1/√2, ±1/√2) against the clock from the lower left.
- Formula: each has the mean energy 1 V².
- Approximation: none.

### `q(x)`

- Returns: the part of a bell curve that lies more than x standard deviations to one side of its middle, a pure number.
- Formula: below 3, with φ(x) = exp(−x²/2)/√(2π), Q = 1/2 − φ(x)·(x + x³/3 + x⁵/(3·5) + x⁷/(3·5·7) + …). From 3 on, Q = φ(x)/(x + 1/(x + 2/(x + 3/(x + …)))) with 100 levels, from the inside out.
- Sign convention: Q(−x) = 1 − Q(x).
- Valid for: any x. Beyond 38 the result is 0 or loses digits, because the number is too small for the computer.
- Approximation: the series stops when a term is below 10⁻¹⁸, and the fraction after 100 levels.

### `steps(d, sigma)`

- Arguments: d in V.
- Returns: d/(2σ), a pure number: how many σ the noise must cover to reach the border.
- Approximation: none.

### `bell(x, sigma)`

- Arguments: x in V.
- Returns: exp(−x²/(2σ²)), the height of the bell curve as a share of its top.
- Approximation: none.

### `nearest(points, i)`

- Returns: `{ index, d, half }`: the number of the other point nearest to point i, its distance and half of it, in V. Of points that are equally near within 10⁻⁹ V, the first.
- Approximation: none.

### `decide(points, r)`

- Arguments: r is the received place [x, y] in V.
- Returns: the number of the point nearest to r. This is the maximum likelihood decision, because the density of r under point k is a falling function of its distance to k.
- Valid for: noise with the same σ in every direction.
- Approximation: none.

### `region(points, i, half)`

- Arguments: half in V.
- Returns: the corners [x, y], in V, of the region of point i inside the square from −half to half, against the clock, from the lowest, and of equally low ones the leftmost.
- How: start with the square, and for each other point cut off the side beyond the line halfway to it.
- Valid for: a point i inside the square, and no two points in one place.
- Approximation: corners closer than 10⁻⁷ V count as one.

### `noise(n)`

- Returns: n pairs [a, b], in units of σ, always the same ones.
- How: start with s = 81. Each step makes s = 16807·s mod 2147483647 and gives u = s/2147483647. Two steps u, v give a = √(−2 ln u)·cos(2πv) and b = √(−2 ln u)·sin(2πv).
- Why 81: of the seeds 1 to 200 its counts lie closest to the true chances, over the four sets at 0.5 V and 0.8 V and three turns. So the figure shows a typical set of 400 draws.
- Approximation: the draws are made by a rule, not by chance.

### `samples(points, i, sigma, n)`

- Returns: `{ list, wrong }`: for each of the n draws [x, y, k], the received place in V and the number of the point decided, and how many are not i.
- Formula: received = point i + σ·draw.
- Approximation: none.

### `ceiling(points, i, sigma)`

- Returns: the sum of Q(distance/(2σ)) from point i over all other points, a pure number.
- Approximation: it is the chance of an error only for two points. For more it is an upper bound, close when σ is small against d, and it can pass 1.

### `energy(points)` and `radius(points)`

- Returns: the mean of x² + y² in V², and the root of that in V. All points are sent equally often.
- Approximation: none.

### `shifted(points, dx, dy)`

- Arguments: dx and dy in V, positive to the right and up.
- Returns: the shifted points, in V.
- Approximation: none.

### `turned(points, degrees)`

- Returns: the points, in V, turned about their middle.
- Sign convention: positive is against the clock.
- Approximation: none.

### `fits(points, half)`

- Returns: true when no point is more than `half` V from an axis and no two are closer than 0.1 V.
- Approximation: a margin of 10⁻⁹ V.

## Check cases

Computed by `plans/checks/decision-regions.py`. Copy this block into the tool unchanged. The script takes the most likely point where the tool takes the nearest one, and finds the regions from the crossings of the border lines. It also checks on random sets of points that the true chance of an error, an integral over all directions, lies between Q(d/2σ) and the sum.

```json check-cases
[
  {"fn": "set", "args": ["antipodal"], "expect": [[-1, 0], [1, 0]], "tol": 1e-09, "units": "V", "tag": "typical", "note": "two points at -1 V and 1 V, mean energy 1 V²"},
  {"fn": "energy", "args": [[[-1, 0], [1, 0]]], "expect": 1.0, "tol": 1e-09, "units": "V²", "tag": "typical", "note": "two points at -1 V and 1 V: the mean energy is 1 V²"},
  {"fn": "set", "args": ["onoff"], "expect": [[0, 0], [1.4142135623730951, 0]], "tol": 1e-09, "units": "V", "tag": "typical", "note": "0 V and 1.414 V, mean energy 1 V²"},
  {"fn": "energy", "args": [[[0, 0], [1.4142135623730951, 0]]], "expect": 1.0000000000000002, "tol": 1e-09, "units": "V²", "tag": "typical", "note": "0 V and 1.414 V: the mean energy is 1 V²"},
  {"fn": "set", "args": ["line"], "expect": [[-1.3416407864998738, 0], [-0.4472135954999579, 0], [0.4472135954999579, 0], [1.3416407864998738, 0]], "tol": 1e-09, "units": "V", "tag": "typical", "note": "four on a line, equally spaced, mean energy 1 V²"},
  {"fn": "energy", "args": [[[-1.3416407864998738, 0], [-0.4472135954999579, 0], [0.4472135954999579, 0], [1.3416407864998738, 0]]], "expect": 1.0, "tol": 1e-09, "units": "V²", "tag": "typical", "note": "four on a line, equally spaced: the mean energy is 1 V²"},
  {"fn": "set", "args": ["square"], "expect": [[-0.7071067811865475, -0.7071067811865475], [0.7071067811865475, -0.7071067811865475], [0.7071067811865475, 0.7071067811865475], [-0.7071067811865475, 0.7071067811865475]], "tol": 1e-09, "units": "V", "tag": "typical", "note": "four corners of a square, mean energy 1 V²"},
  {"fn": "energy", "args": [[[-0.7071067811865475, -0.7071067811865475], [0.7071067811865475, -0.7071067811865475], [0.7071067811865475, 0.7071067811865475], [-0.7071067811865475, 0.7071067811865475]]], "expect": 0.9999999999999998, "tol": 1e-09, "units": "V²", "tag": "typical", "note": "four corners of a square: the mean energy is 1 V²"},
  {"fn": "energy", "args": [[[-0.5, 0.5], [1.5, 0.5]]], "expect": 1.5000000000000002, "tol": 1e-09, "units": "V²", "tag": "other", "note": "the two points at ±1 V, shifted by 0.5 V right and 0.5 V up: 0.5 V² more"},
  {"fn": "energy", "args": [[[0, 0], [2, 0]]], "expect": 2, "tol": 1e-09, "units": "V²", "tag": "other", "note": "on-off with the distance 2 V of ±1 V takes 2 V², twice the energy"},
  {"fn": "radius", "args": [[[-0.5, 0.5], [1.5, 0.5]]], "expect": 1.2247448713915892, "tol": 1e-09, "units": "V", "tag": "other", "note": "the root of the mean energy 1.5 V²"},
  {"fn": "q", "args": [1], "expect": 0.15865525393145705, "tol": 1e-09, "units": "", "tag": "typical", "note": "the chance that Gaussian noise goes more than 1 σ one way"},
  {"fn": "q", "args": [2], "expect": 0.022750131948179216, "tol": 1e-09, "units": "", "tag": "typical", "note": "the chance that Gaussian noise goes more than 2 σ one way"},
  {"fn": "q", "args": [3], "expect": 0.0013498980316300957, "tol": 1e-14, "units": "", "tag": "typical", "note": "the chance that Gaussian noise goes more than 3 σ one way"},
  {"fn": "q", "args": [4], "expect": 3.167124183311996e-05, "tol": 1e-14, "units": "", "tag": "typical", "note": "the chance that Gaussian noise goes more than 4 σ one way"},
  {"fn": "q", "args": [5], "expect": 2.866515718791945e-07, "tol": 1e-14, "units": "", "tag": "typical", "note": "the chance that Gaussian noise goes more than 5 σ one way"},
  {"fn": "q", "args": [2.999], "expect": 0.0013543365337271062, "tol": 1e-13, "units": "", "tag": "other", "note": "just below the place where the tool changes its method"},
  {"fn": "q", "args": [0], "expect": 0.5, "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "no distance at all: half of the noise goes the wrong way"},
  {"fn": "q", "args": [-1], "expect": 0.8413447460685429, "tol": 1e-09, "units": "", "tag": "sign", "note": "a line 1 σ on the near side is crossed by all but Q(1)"},
  {"fn": "q", "args": [40], "expect": 0, "tol": 1e-300, "units": "", "tag": "limit-infinity", "note": "40 σ away: no error that anyone will ever see"},
  {"fn": "steps", "args": [2, 0.5], "expect": 2, "tol": 1e-09, "units": "", "tag": "typical", "note": "d = 2 V and σ = 0.5 V: the noise must cover 1 V, which is 2 σ"},
  {"fn": "steps", "args": [2, 1.5], "expect": 0.6666666666666666, "tol": 1e-09, "units": "", "tag": "other", "note": "d = 2 V and σ = 1.5 V: two thirds of a σ"},
  {"fn": "steps", "args": [2, 0.05], "expect": 20, "tol": 1e-09, "units": "", "tag": "limit-infinity", "note": "d = 2 V and σ = 0.05 V: 20 σ to the line"},
  {"fn": "nearest", "args": [[[-1, 0], [1, 0]], 0], "expect": {"index": 1, "d": 2.0, "half": 1.0}, "tol": 1e-09, "units": "V", "tag": "typical", "note": "±1 V: the other point is 2 V away"},
  {"fn": "nearest", "args": [[[0, 0], [1.4142135623730951, 0]], 0], "expect": {"index": 1, "d": 1.4142135623730951, "half": 0.7071067811865476}, "tol": 1e-09, "units": "V", "tag": "typical", "note": "on-off with 1 V²: only 1.414 V away"},
  {"fn": "nearest", "args": [[[-1.3416407864998738, 0], [-0.4472135954999579, 0], [0.4472135954999579, 0], [1.3416407864998738, 0]], 1], "expect": {"index": 0, "d": 0.8944271909999159, "half": 0.4472135954999579}, "tol": 1e-09, "units": "V", "tag": "typical", "note": "second of four on a line: neighbors 0.894 V away on both sides, the first one is named"},
  {"fn": "nearest", "args": [[[-0.7071067811865475, -0.7071067811865475], [0.7071067811865475, -0.7071067811865475], [0.7071067811865475, 0.7071067811865475], [-0.7071067811865475, 0.7071067811865475]], 0], "expect": {"index": 1, "d": 1.414213562373095, "half": 0.7071067811865475}, "tol": 1e-09, "units": "V", "tag": "typical", "note": "corner of the square: 1.414 V along each side, the first one is named"},
  {"fn": "nearest", "args": [[[-0.5, -0.8660254037844386], [0.8660254037844386, -0.5], [0.5, 0.8660254037844386], [-0.8660254037844386, 0.5]], 0], "expect": {"index": 1, "d": 1.414213562373095, "half": 0.7071067811865475}, "tol": 1e-09, "units": "V", "tag": "other", "note": "the same square turned by 15°: the same neighbor at the same distance"},
  {"fn": "decide", "args": [[[-1, 0], [1, 0]], [-0.1, 2]], "expect": 0, "tol": 1e-09, "units": "", "tag": "typical", "note": "received at −0.1 V, 2 V: on the left of the line, so the first point"},
  {"fn": "decide", "args": [[[-1, 0], [1, 0]], [0.1, 2]], "expect": 1, "tol": 1e-09, "units": "", "tag": "sign", "note": "received at 0.1 V, 2 V: just across the line, so the second point, although it is far away"},
  {"fn": "decide", "args": [[[-0.7071067811865475, -0.7071067811865475], [0.7071067811865475, -0.7071067811865475], [0.7071067811865475, 0.7071067811865475], [-0.7071067811865475, 0.7071067811865475]], [0.3, 0.2]], "expect": 2, "tol": 1e-09, "units": "", "tag": "typical", "note": "received in the upper right quarter: the third point"},
  {"fn": "region", "args": [[[-1, 0], [1, 0]], 0, 3], "expect": [[-3.0, -3.0], [0.0, -3.0], [0.0, 3.0], [-3.0, 3.0]], "tol": 1e-09, "units": "V", "tag": "typical", "note": "±1 V: the left half of a square of 6 V"},
  {"fn": "region", "args": [[[-0.7071067811865475, -0.7071067811865475], [0.7071067811865475, -0.7071067811865475], [0.7071067811865475, 0.7071067811865475], [-0.7071067811865475, 0.7071067811865475]], 0, 3], "expect": [[-3.0, -3.0], [0.0, -3.0], [0.0, 0.0], [-3.0, 0.0]], "tol": 1e-09, "units": "V", "tag": "typical", "note": "the square: the lower left quarter"},
  {"fn": "region", "args": [[[-1, -0.5], [1.2, 0.1], [0.3, 1.4], [-0.6, 0.7]], 0, 3], "expect": [[-3.0, -3.0], [0.8636363636363635, -3.0], [0.09999999999999998, -0.20000000000000004], [-3.0, 0.8333333333333334]], "tol": 1e-09, "units": "V", "tag": "other", "note": "four uneven points: the corners of region 1, against the clock from the lowest"},
  {"fn": "region", "args": [[[-1, -0.5], [1.2, 0.1], [0.3, 1.4], [-0.6, 0.7]], 1, 3], "expect": [[0.8636363636363635, -3.0], [3.0, -3.0], [3.0, 2.3076923076923075], [0.31666666666666676, 0.45000000000000007], [0.1, -0.2000000000000001]], "tol": 1e-09, "units": "V", "tag": "other", "note": "four uneven points: the corners of region 2, against the clock from the lowest"},
  {"fn": "region", "args": [[[-1, -0.5], [1.2, 0.1], [0.3, 1.4], [-0.6, 0.7]], 2, 3], "expect": [[0.3166666666666666, 0.44999999999999996], [3.0, 2.3076923076923075], [3.0, 3.0], [-1.6666666666666665, 3.0]], "tol": 1e-09, "units": "V", "tag": "other", "note": "four uneven points: the corners of region 3, against the clock from the lowest"},
  {"fn": "region", "args": [[[-1, -0.5], [1.2, 0.1], [0.3, 1.4], [-0.6, 0.7]], 3, 3], "expect": [[0.09999999999999998, -0.20000000000000007], [0.31666666666666665, 0.45], [-1.6666666666666663, 3.0], [-3.0, 3.0], [-3.0, 0.8333333333333336]], "tol": 1e-09, "units": "V", "tag": "other", "note": "four uneven points: the corners of region 4, against the clock from the lowest"},
  {"fn": "shifted", "args": [[[-1, 0], [1, 0]], 0.5, 0.5], "expect": [[-0.5, 0.5], [1.5, 0.5]], "tol": 1e-09, "units": "V", "tag": "typical", "note": "both points 0.5 V right and 0.5 V up"},
  {"fn": "turned", "args": [[[-1, 0], [1, 0]], 90], "expect": [[-6.123233995736766e-17, -1.0], [6.123233995736766e-17, 1.0]], "tol": 1e-09, "units": "V", "tag": "sign", "note": "a quarter turn against the clock: −1 V on the I axis goes to −1 V on the other axis"},
  {"fn": "turned", "args": [[[0, 0], [1.4142135623730951, 0]], 15], "expect": [[0.024094079294328163, -0.18301270189221933], [1.390119483078767, 0.18301270189221933]], "tol": 1e-09, "units": "V", "tag": "typical", "note": "on-off turned by 15° about the middle of its points"},
  {"fn": "energy", "args": [[[0.024094079294328163, -0.18301270189221933], [1.390119483078767, 0.18301270189221933]]], "expect": 1.0000000000000002, "tol": 1e-09, "units": "V²", "tag": "other", "note": "the turn keeps the mean energy"},
  {"fn": "noise", "args": [3], "expect": [[-2.165797505086958, -3.168035126201473], [1.0420038585900109, 1.4467873623395715], [-0.17359175627368426, -1.9260251972504223]], "tol": 1e-09, "units": "σ", "tag": "other", "note": "the first three draws of the unit Gaussian, always the same"},
  {"fn": "samples", "args": [[[-1, 0], [1, 0]], 0, 0.5, 2], "expect": [[-2.0828987525434792, -1.5840175631007365, 0], [-0.47899807070499456, 0.7233936811697858, 0]], "tol": 1e-09, "units": "V", "tag": "other", "note": "two received samples at σ = 0.5 V, each with the number of the point that is decided", "pick": "list"},
  {"fn": "samples", "args": [[[-1, 0], [1, 0]], 0, 0.5, 400], "expect": 9, "tol": 1e-09, "units": "samples", "tag": "typical", "note": "±1 V at σ = 0.5 V: how many of 400 go wrong", "pick": "wrong"},
  {"fn": "samples", "args": [[[0, 0], [1.4142135623730951, 0]], 0, 0.5, 400], "expect": 33, "tol": 1e-09, "units": "samples", "tag": "typical", "note": "on-off with 1 V² at σ = 0.5 V: how many of 400 go wrong", "pick": "wrong"},
  {"fn": "samples", "args": [[[-0.7071067811865475, -0.7071067811865475], [0.7071067811865475, -0.7071067811865475], [0.7071067811865475, 0.7071067811865475], [-0.7071067811865475, 0.7071067811865475]], 0, 0.5, 400], "expect": 64, "tol": 1e-09, "units": "samples", "tag": "typical", "note": "the square at σ = 0.5 V: how many of 400 go wrong", "pick": "wrong"},
  {"fn": "samples", "args": [[[-1.3416407864998738, 0], [-0.4472135954999579, 0], [0.4472135954999579, 0], [1.3416407864998738, 0]], 1, 0.5, 400], "expect": 152, "tol": 1e-09, "units": "samples", "tag": "typical", "note": "second of four on a line at σ = 0.5 V: how many of 400 go wrong", "pick": "wrong"},
  {"fn": "samples", "args": [[[0.5, 1.5], [2.5, 1.5]], 0, 0.5, 400], "expect": 9, "tol": 1e-09, "units": "samples", "tag": "other", "note": "±1 V shifted by 1.5 V both ways: the same number", "pick": "wrong"},
  {"fn": "samples", "args": [[[-1, 0], [1, 0]], 0, 0.05, 400], "expect": 0, "tol": 1e-09, "units": "samples", "tag": "limit-zero", "note": "±1 V at σ = 0.05 V: nothing goes wrong", "pick": "wrong"},
  {"fn": "ceiling", "args": [[[-1, 0], [1, 0]], 0, 0.5], "expect": 0.022750131948179216, "tol": 1e-09, "units": "", "tag": "typical", "note": "with two points the sum has one term, Q(2), and is exact"},
  {"fn": "ceiling", "args": [[[-0.7071067811865475, -0.7071067811865475], [0.7071067811865475, -0.7071067811865475], [0.7071067811865475, 0.7071067811865475], [-0.7071067811865475, 0.7071067811865475]], 0, 0.5], "expect": 0.1800493389984644, "tol": 1e-09, "units": "", "tag": "typical", "note": "the square at σ = 0.5 V: two sides and the diagonal"},
  {"fn": "ceiling", "args": [[[-1.3416407864998738, 0], [-0.4472135954999579, 0], [0.4472135954999579, 0], [1.3416407864998738, 0]], 1, 0.5], "expect": 0.40791250458284894, "tol": 1e-09, "units": "", "tag": "typical", "note": "second of four on a line at σ = 0.5 V"},
  {"fn": "ceiling", "args": [[[-0.7071067811865475, -0.7071067811865475], [0.7071067811865475, -0.7071067811865475], [0.7071067811865475, 0.7071067811865475], [-0.7071067811865475, 0.7071067811865475]], 0, 1.5], "expect": 0.8898444257808602, "tol": 1e-09, "units": "", "tag": "breaks", "note": "the square at σ = 1.5 V: the sum says 0.89, and the true chance is 0.54"},
  {"fn": "ceiling", "args": [[[0, 0], [0.1, 0], [0.1, 0.1], [0, 0.1]], 0, 1.5], "expect": 1.4546094158965708, "tol": 1e-09, "units": "", "tag": "breaks", "note": "four points 0.1 V apart at σ = 1.5 V: the sum passes 1 and says nothing. The true chance is 0.74"},
  {"fn": "bell", "args": [0, 0.5], "expect": 1, "tol": 1e-09, "units": "", "tag": "typical", "note": "the top of the bell curve, taken as 1"},
  {"fn": "bell", "args": [0.5, 0.5], "expect": 0.6065306597126334, "tol": 1e-09, "units": "", "tag": "typical", "note": "one σ from the middle: 0.607 of the top"},
  {"fn": "fits", "args": [[[0.5, 1.5], [2.5, 1.5]], 2.8], "expect": true, "tol": 1e-09, "units": "", "tag": "other", "note": "±1 V shifted 3 times by 0.5 V: the second point is at 2.5 V, and the edge is at 2.8 V"},
  {"fn": "fits", "args": [[[1.0, 2.0], [3.0, 2.0]], 2.8], "expect": false, "tol": 1e-09, "units": "", "tag": "other", "note": "±1 V shifted 4 times by 0.5 V: the second point is at 3 V, and the edge is at 2.8 V"},
  {"fn": "fits", "args": [[[0, 0], [0.05, 0]], 2.8], "expect": false, "tol": 1e-09, "units": "", "tag": "other", "note": "two points 0.05 V apart are too close"}
]
```

## Misconceptions

- "The error is Q(d/σ)." What the tool shows instead: with ±1 V and σ = 0.5 V, 9 of 400 samples go wrong, about Q(2) = 0.0228. Q(4) would be one in 31,600, and no cross would appear.
- "Stronger signals make fewer errors." What the tool shows instead: "shift all" raises the energy from 1 V² to 1.5, 3 and 5.5 V², and the count stays at 9 of 400.
- "The noise must land on another point to cause an error." What the tool shows instead: most crosses lie just across the border, far from the other point.
- "On-off is as good as ±1 when both have the same energy." What the tool shows instead: at 1 V² and σ = 0.5 V the distance falls from 2 V to 1.41 V, and 33 samples go wrong in place of 9.
- "The sum of the Q is the chance of an error." What the tool shows instead: four points on a line at σ = 1.5 V, with s₂ sent, have a sum over 1.

## Quiz hooks

The same content is in `rubrics/maths/probability.json` and `rubrics/signals/symbols.json`.

### `q-function`

- L2 looks like: Turns a question about a Gaussian with any mean and σ into Q of a distance counted in σ, uses Q(−x) = 1 − Q(x), and reads the value from a table.
- L3 looks like: Sketches the tail for a given distance and σ; predicts what happens to it when either one doubles; explains why equal steps in x cut the tail by larger and larger factors.
- L4 looks like: Finds the Q in a problem that never names it, turns a wanted error rate back into a needed distance or σ, and says when the tail of a real noise is not Gaussian and the number cannot be trusted.
- Missteps:
  - divides by the variance instead of by σ
  - takes the area of both tails for Q
  - loses the minus sign when the limit lies on the near side of the mean
  - expects half the distance to give twice the chance
- Seeds, to be varied and never asked word for word:
  - predict: A limit lies 3σ from the mean and the noise power doubles: about how much more often is the limit passed, ten percent, twice or ten times and more?
  - explain: Why one table of Q serves every Gaussian, whatever its mean and spread.
  - limit: σ goes to zero, and then grows without end, with the limit held on one side of the mean: where does the chance to pass it go at each end?
  - transfer: A resistor is made with a Gaussian spread around its nominal value, and parts above a limit are thrown away: how much smaller must the spread become to throw away a thousandth of the parts instead of a hundredth?

### `ml-decision`

- L2 looks like: Writes the density for each possibility, compares them and finds the threshold, halfway between two levels in Gaussian noise.
- L3 looks like: Draws the regions for a few points in the plane; explains from the bell curve why the largest density means the shortest distance; predicts how the borders move when one point is moved.
- L4 looks like: Applies the rule to noise that is not equal in all directions or not Gaussian, where nearest is no longer best, and says when unequal chances of sending call for the MAP rule instead.
- Missteps:
  - puts the threshold at zero although the levels are not balanced about zero
  - chooses the point that is most often sent, without looking at what was received
  - moves the threshold when σ changes, although σ is the same for all points
  - takes the density at the received value for the chance that the decision is right
- Seeds, to be varied and never asked word for word:
  - predict: Two levels share the same noise, and the noise grows by half: does the threshold move, and what does change?
  - explain: Why the border between two points is a straight line at a right angle to the line that joins them.
  - limit: Two points differ in both directions, and in one direction the noise gets much weaker than in the other: which way does the border between them turn, and what does it look like in the end?
  - transfer: A light sensor counts photons, and the spread of the count grows with its mean: is the best threshold between a dim and a bright lamp still halfway, and if not, which way does it move?

### `error-probability`

- L2 looks like: Computes Q(d/2σ) for two levels in Gaussian noise, and averages over the cases when they differ.
- L3 looks like: Sketches both densities and marks the parts on the wrong side; explains the factor one half in d/2σ; predicts what turning, shifting and scaling the points does to the errors.
- L4 looks like: Traps the chance for many points between the nearest neighbor's Q and the sum over all, says which end is close to the truth and when neither is, and designs for a wanted error rate.
- Missteps:
  - uses the whole distance in place of half of it
  - adds the two error chances instead of averaging them
  - takes the sum over all other points for the exact chance
  - counts only one neighbor when several are equally near
  - expects ten times fewer errors from a fixed step in signal power anywhere on the curve
- Seeds, to be varied and never asked word for word:
  - predict: The levels of a transmitter are balanced about zero. All of them get the same extra offset, and the receiver knows it: what happens to the error rate and to the power?
  - explain: Why a point between two neighbors goes wrong about twice as often as a point at the end of the row.
  - limit: Many points and very large noise: where does the true chance of an error go, and where does the sum of the Q go?
  - transfer: A memory cell stores one of four charge levels, and leakage brings the top two closer together: which errors grow first, and would you move the levels or the thresholds?

### `constellation`

- L2 looks like: Draws the points of a given modulation, and computes the least distance and the mean energy, in all and for each bit.
- L3 looks like: Sketches the noise cloud and the regions; explains why turning the points changes nothing and shifting them only costs energy; predicts which points go wrong most often.
- L4 looks like: Compares sets fairly, at the same energy per bit and with the bandwidth in mind, places points for an unusual limit such as a cap on the largest amplitude, and reads faults such as a phase offset from a measured cloud.
- Missteps:
  - compares two sets at the same least distance and forgets the energy, or the other way round
  - compares sets with different numbers of bits by the energy per symbol
  - gives every point the same number of nearest neighbors
  - takes the distance from the origin for the distance that matters
- Seeds, to be varied and never asked word for word:
  - predict: The four corner points of a square grid of sixteen are pulled halfway toward the center: what happens to the mean energy, to the largest amplitude and to the errors?
  - explain: Why the middle of a good set of points lies at the origin.
  - limit: More and more points are placed on one circle of fixed radius: how does the distance between neighbors shrink, and when is a second circle the better idea?
  - transfer: An amplifier bends every signal above a certain amplitude: how would you place eight points for it, and what do you give up?

## Where this shows up

- `map-decision`: when some points are sent more often, the borders move away from them.
- `log-likelihood-ratio`: how far a sample lies from the border says how sure the guess is.
- `matched-filter`: it turns a noisy pulse into one point of this plane, with d/2σ as large as it can be.
- `symbol-energy`: the dashed circle, shared out among the bits that a point carries.
- `qam`: a grid of points. An inner point has four nearest neighbors, so it goes wrong more often than a corner.
- `psk`: points on one circle. More of them on the same circle stand closer together.
- `orthogonal-signaling`: two points on two axes. Their distance is that of on-off with the same mean energy.
- `projection`: only the part of the noise along the line to the neighbor matters. That part is a projection.
- `hamming-distance`: codes use the same rule, nearest word wins, with the distance counted in bits.
- Later: EE 121: the matched filter, every constellation and every error curve rest on this picture. A code is judged by the least distance between its words in the same way.

## Page text

The `<title>` is "decisions in noise · momentos".

- Header `Concept:` With equal noise in every direction the best guess is the nearest point, and how often it is wrong depends only on the distances counted in σ
- Header `Course:` EE 121 (maximum likelihood decision, Q function, probability of error, constellations)
- Header `Play with:` Drag the points, send another one, change the noise, turn or shift them all
- Header `Should click:` The noise only has to cover half the distance to the nearest neighbor. Turning and shifting change no errors, and a shift costs energy
- Title: Nearest point wins: decisions in noise
- Lede: A sender picks one of a few **points**. **Noise** pushes it off its place, and the receiver has to guess which point it was. The best guess is the nearest one, so the plane falls into regions. A guess goes **wrong** when the noise crosses a border. Move the points, and watch what changes the number of errors and what does not.
- Caption of `plane`: What the receiver sees when the filled point is sent 400 times. A dot is guessed right, a cross is guessed wrong. The borders lie halfway between neighbors, and the region of the sent point is tinted. The circles have the radius σ and 2σ. The dashed circle shows the mean energy: its radius is the root of it. Samples outside the figure count too. Drag a point, or focus it and use the arrow keys. Click it or press Enter to send it.
- Caption of `cut`: A cut from the sent point toward its nearest neighbor. The noise along this line is a bell curve, drawn with its top always at the same height. The filled tail beyond the border is Q(d/2σ) of the whole area.
- Caption of `odds`: The chance to cross the nearest border. Each line down is ten times fewer errors. Beyond 5σ the mark waits, hollow, at the edge.
- Live line of `cut`: "d/2 = 1 V is 2 times σ = 0.5 V". Live line of `odds`: "Q(2) is 0.0228".
- What should click:
  - **Nearest point wins.** Short noise is more likely than long noise, and no direction is special. So the point that needs the shortest push explains best what came. That is the maximum likelihood decision. Two points are equally near on the line halfway between them, and those lines are the borders.
  - **The noise has to cover only half the distance.** It need not land on another point. It only has to cross the border. Take ±1 V and σ = 0.5 V. The distance d is 2 V, the border is 1 V away, and that is 2σ. The chance is Q(2) = 0.0228, about 9 of 400. With the whole distance you would get Q(4), one in 31,600, and the figure would show no cross at all.
  - **Count the way in σ.** Q(x) is the part of a bell curve that lies more than x times σ to one side of its middle. Noise along the border does no harm. Only the part that points at the neighbor counts, and that part is one bell curve with the same σ. So for two points one number, d/2σ, says everything about the errors.
  - **Turn them, shift them: nothing is lost.** Neither changes a distance, so neither changes Q or the sum. After a shift even the same samples go wrong. After a turn the count can go up or down, because the 400 draws stay as they are and the borders turn. That is the luck of 400 draws. The chance is the same.
  - **A shift costs energy and buys nothing.** The mean energy is the mean of the squared distances from zero. It is lowest when the middle of the points is at zero. On-off keying is ±1 with a shift. At the same 1 V² its points are 1.41 V apart in place of 2 V. To get the 2 V back it must send 0 and 2 V, and that takes 2 V²: twice the energy for the same errors. So a strong signal is not a safe one. Two points close together in a far corner have much energy and many errors.
  - **Every step to the right buys more.** From 1σ to 2σ the errors fall by a factor of 7, from 2σ to 3σ by 17, from 3σ to 4σ by 43, from 4σ to 5σ by 110. That is why the curve bends down even on an axis that counts factors of ten.
  - **With more than two points, trap the chance.** Crossing the nearest border is always an error, so the chance is at least Q(d/2σ). Add one Q for each other point and some places are counted twice, so the chance is at most the sum. For the square at σ = 0.5 V the two are 0.0786 and 0.18, and the true chance is 0.151. When σ is small against d only the nearest neighbors matter in the sum. When σ is large the sum can pass 1, and then it says nothing.
  - **Use the second direction.** Four points on a line with 1 V² are 0.89 V apart. In a square, with the same energy, they are 1.41 V apart. Four points carry two bits and two carry one, so compare them with care: per bit, the square needs no more energy than ±1.
  - **When nearest is not best.** The rule needs noise with the same σ in every direction, and points that are sent equally often. If one is sent more often, the border moves away from it. If the noise is wider in one direction, distances in that direction count for less.
  - **In the course's letters.** Write E for the mean energy and σ² = N₀/2 for the noise. For ±1 the chance is Q(√(2E/N₀)), for on-off it is Q(√(E/N₀)). The missing 2 is the price of the shift.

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

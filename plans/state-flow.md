# Plan: The flow of a state-space system

```json plan
{
  "id": "state-flow",
  "title": "The flow of a state-space system",
  "status": "built",
  "kind": "tool",
  "courses": ["EE 128", "EE 120"],
  "topics": ["state-modes", "internal-stability", "state-feedback", "pole-placement"],
  "prerequisites": ["eigenvectors", "state-space-model"],
  "size": "L",
  "tool": "systems/state-space/state-flow.html",
  "checks": "plans/checks/state-flow.py"
}
```

## Concept

ẋ = Ax gives every point of the plane a velocity. The eigenvalues of A say where the flow goes: into the origin, away from it, or around it. Feedback u = −Kx changes the matrix, and with it the flow.

## Picture

A plant with two states and one input: x₁ is a position in m and x₂ a velocity in m/s, with ẋ₁ = x₂ and ẋ₂ = −a₀x₁ − a₁x₂ + u. The number a₀ is its spring in 1/s², a₁ its friction in 1/s, and the input u is a push in m/s², a force for each kilogram. The feedback is u = −k₀x₁ − k₁x₂. With it the motion is that of a spring c₀ = a₀ + k₀ and a friction c₁ = a₁ + k₁.

Order on the page: title, lede, the controls with a line that says what kind of plant it is, the three figures side by side, a row of four cards, the notes. All three figures are in view at once, because one drag in the middle one changes the other two. In a window of up to 1100 px the two planes stand side by side, with the time figure and the cards beside each other under them. Up to 600 px everything stands in one column. The letters in the figures grow as the figures shrink, so that they stay 11 px or more on the screen.

**Figure 1, `plane`, viewBox 440 by 436.** The state plane: x₁ from −2 to 2 m, 95 px per m, x₂ from −4 to 4 m/s, 47.5 px per m/s, the origin at (223, 214).
- Light grid lines at every m and every 2 m/s, the axes in `--ink-3`. Numbers −2 to 1 and "2 m" along the lower edge, −4 to 4 along the left edge, and "m/s" over the upper left corner. The names x₁ and x₂ at the ends of the axes, outside the grid.
- The flow: 100 short arrows in `--ink-3`, at x₁ = −1.8 to 1.8 m in steps of 0.4 m and x₂ = −3.6 to 3.6 m/s in steps of 0.8 m/s. Each points along the velocity as it looks in the figure. It is 26 px · v/(v + 300 px/s) long, with v the speed in the figure, so faster places have longer arrows. They stay behind everything else.
- While the eigenvalues are real, the line of each eigenvector through the origin, with the slope λ, in the color of the eigenvalues that are in charge. A double eigenvalue has one line.
- The path from the start x(0) over 6 s, 2.8 px, in `--c1`, with a small dot at each whole second, and a ring at the start, which is dragged.

**Figure 2, `roots`, viewBox 440 by 436.** The complex plane of the eigenvalues in 1/s: the real part from −7 to 3.5, the imaginary part from −5.2 to 5.2, 36.5 px per 1/s, the origin at (295.5, 214).
- The left half is tinted. The words "stable" and "unstable" stand above the two halves.
- Even numbers from −6 to "2 1/s" along the lower edge, −4j to 4j along the left edge, and "1/s" over the upper left corner.
- The eigenvalues of A as open rings in `--c4`. Those of A − BK as filled marks in `--c3`, which are dragged. A filled mark fits into an open ring.

**Figure 3, `time`, viewBox 440 by 436.** Two panels over one time axis, 0 to 6 s, 61 px per s, 0 s at x = 52.
- Top, −2.1 to 2.1 m, 40 px per m, 0 m at y = 109: x₁ in `--c1`, with a small dot at each whole second. A dotted vertical line in `--c1` at the time from which x₁ stays under 2% of its start, while that is within the 6 s.
- Bottom, 0 at y = 315, 85 px to each side: u in `--c2`, with a dot at the largest |u|. The scale is ±15, ±60 or ±250 m/s², the smallest that holds the largest |u|. Its grid lines are 10, 10 and 50 m/s² apart, with a number at every 10, 20 and 100 m/s².

A curve that leaves its panel is cut off at the edge. A dot outside is not drawn.

**The cards.** Each has a large number or word, a line in small letters and a sentence.

| Card | Large | Small | Sentence |
|---|---|---|---|
| "the flow" | its name, in `--c3` with feedback and in `--c4` without | the eigenvalues in 1/s | see below |
| "the gains" | k₀ in 1/s² and k₁ in 1/s, `--c2` | k₀ and k₁ | The product of the eigenvalues minus a₀: 5 − (−2). Minus their sum, less a₁: 2 − 1. (with the numbers) |
| | 0 and 0 | there is no feedback | The plant is left to itself. |
| "the hardest push" | the largest \|u\| from 0 s to 6 s in m/s², `--c2` | largest \|u\| in 6 s, at 0 s (with the time, the first one if there are several) | That is 1.07 times the pull of gravity. (over 9.81 m/s²) |
| | over 1000 m/s² | the same | The state runs away, and the input with it. |
| | 0 m/s² | there is no feedback, or: the state is at the origin, both gains are 0, on this path u stays 0 | Nothing pushes. |
| "settled after" | the time in s, `--c1` | x₁ stays under 2% of its start | all eigenvalues on the left: Rule of thumb: ln 50 over the distance of the nearest eigenvalue from the axis, here 3.91 s. (with the number) |
| | | | largest real part above 0: Only a start on this line settles. The least push off it, and the state runs away. |
| | | | largest real part 0: Only a start on the sloping line or close to it settles. The others stop too far out. |
| | never | x₁ does not stay under 2% | c₀ = 0 and x₂(0) = 0: Without speed the state stays where it is. |
| | | | largest real part above 0: An eigenvalue on the right makes the state grow. |
| | | | largest real part 0: An eigenvalue on the axis itself does not die out. |
| | no answer | x₁ starts at 0 m | 2% of that is nothing to compare with. |

The name of the flow and its sentence:

| `name` | On the page | Sentence |
|---|---|---|
| stable node | stable node | Every path ends at the origin. |
| unstable node | unstable node | Every path runs away from the origin. |
| saddle | saddle, unstable | Paths come in along one line and run away along the other. |
| stable focus | stable focus | Every path turns around the origin and ends there. |
| unstable focus | unstable focus | Every path turns around the origin and runs away. |
| center | center | Every path goes around for ever, on the same closed loop. |
| rest line | line of rest | Every path stops somewhere on the flat axis, but not always at the origin. |
| unstable line | unstable | A state without speed stays where it is. Every other one runs away. |
| drift | drift | Nothing changes the speed. With one the state drifts away, without one it stays. |

The line under the controls has two halves:

| a₀ | Text | a₁ | Text |
|---|---|---|---|
| below 0 | The plant is pushed away from 0, like a pendulum that stands upright, | above 0 | and friction slows it down. |
| 0 | Nothing pulls the plant back to 0, as with a cart on a level track, | 0 | and there is no friction. |
| above 0 | The plant is pulled back to 0 as by a spring, | below 0 | and it is driven on, the harder the faster it moves. |

The first line under each figure changes with the state:

| Figure | When | Text |
|---|---|---|
| 1 | the start is the origin | The start is the origin, and nothing moves. |
| | the start is on the line of an eigenvector | Start: 1 m, −2 m/s, on the line of −2 1/s. |
| | else | Start: 1.5 m, 0 m/s. |
| 2 | with feedback | With feedback −1 ± 2j 1/s, without 1 and −2 1/s. |
| | without | Without feedback 1 and −2 1/s. |
| 3 | always | At 0 s: x₁ = 1.5 m and u = −10.5 m/s². |

A pair is written as −1 ± 2j 1/s, two real ones as 1 and −2 1/s, a double one as −2 1/s twice. Numbers have at most two decimals. One under 0.05 that is not zero has up to four, so that it does not read as zero.

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| the state and its path | x₁, x₂ | `--c1` |
| the input and its gains | u, k₀, k₁ | `--c2` |
| the eigenvalues with feedback, and their lines | | `--c3` |
| the eigenvalues without it, and their lines | | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| spring a₀ | slider | a₀ in 1/s² | −4 to 9 | 0.1 | −2 | the arrow keys |
| friction a₁ | slider | a₁ in 1/s | −2 to 6 | 0.1 | 1 | the arrow keys |
| feedback | checkbox | turns u = −Kx on and off | on, off | | on | Space |
| the start | draggable ring in figure 1 | x(0) | −2 to 2 m, −4 to 4 m/s | 0.1 m and 0.1 m/s by key, 0.05 m and 0.1 m/s by pointer | 1.5 m, 0 m/s | the arrow keys |
| the filled marks | two draggable marks in figure 2 | the eigenvalues of A − BK | real part −6 to 3, imaginary part −5 to 5 | 0.1 | −1 ± 2j | the arrow keys |
| reset | button | everything | | | | Enter, Space |

- K follows from the filled marks and the plant. When a₀ or a₁ changes, the filled marks stay, and K changes.
- Two eigenvalues off the real axis are always mirror images. A drag of one moves both. A pair meets where it reaches the axis, and there each is dragged alone. When one is pulled off the axis, the other one jumps to its mirror image. A drag ends on the axis when it comes within 0.25 1/s of it. The keys count every tenth.
- The start snaps to the line of an eigenvector when it is dragged to within 7 px of it. An arrow key takes it to the next tenth, or to a line that comes before that, so that the lines can be reached with the keys as well.
- Without feedback the filled marks are not drawn, u is 0, and the flow is that of the plant.
- A press picks the nearest of the two marks. Where they lie on top of each other it picks the one with the focus, or else the second.
- Reset: the start values.
- Motion: nothing animates, so `prefers-reduced-motion` changes nothing. The page redraws only when the state changes.
- From the console: `window.TOOL.state` is `{ a0, a1, feedback, poles, x0 }` with two poles [real part, imaginary part], and `window.TOOL.set({ … })` changes the fields it is given.
- The one thing that should click: the left half of figure 2 means that every path ends at the origin. A distance up from the real axis means that it turns on the way. With real eigenvalues, a start on an eigenvector stays on that line. And the farther left the eigenvalues are dragged, the quicker the state settles and the harder the input has to push in the first moment.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. Times are in s, x₁ in m, x₂ in m/s, u in m/s². `c0` and `c1` stand for the matrix [[0, 1], [−c₀, −c₁]] of the motion, which is the plant's own when they are a₀ and a₁. An eigenvalue is a list of its real and its imaginary part. Valid for all numbers that the controls reach.

The plant is linear, and the push has no limit. Both states are known at every moment.

### `eig(c0, c1)`, `lines(c0, c1)`, `name(c0, c1)`

- `eig` returns the two roots of s² + c₁s + c₀: a pair with the positive imaginary part first, two real ones with the larger first. With m = −c₁/2 and d = m² − c₀ they are m ± √d. The one that is farther from 0 comes from that formula and the other one from c₀ = λ₁λ₂, so that a small one keeps its digits. A d within 10⁻⁹ of 0 counts as 0.
- `lines` returns the slopes of the lines of the eigenvectors in m/s per m, the larger first. The eigenvector of λ is (1, λ), so the slope is λ itself. A double eigenvalue gives one, a pair none.
- `name` returns the kind of the flow by the signs of the real parts: "stable focus", "unstable focus", "center", "stable node", "unstable node", "saddle", and with an eigenvalue at 0 "rest line", "unstable line" or "drift" (the other one is negative, positive, or 0 too).

### `gains(a0, a1, p, q)` and `push(k, x)`

- `gains` returns [k₀, k₁] for the wanted eigenvalues p and q, by comparing coefficients: k₀ = pq − a₀ and k₁ = −(p + q) − a₁.
- `push` returns u = −k₀x₁ − k₁x₂.

### `state(c0, c1, x0, t)`

- Returns: [x₁, x₂] after t seconds from the start x0 without any other input: e^(At)x(0).
- Two real eigenvalues: x(t) = e^(λ₁t)v₁ + e^(λ₂t)v₂. The parts v₁ = a(1, λ₁) and v₂ = b(1, λ₂) lie on the two lines, with a = (x₂(0) − λ₂x₁(0))/(λ₁ − λ₂) and b = x₁(0) − a.
- A pair, with ω its imaginary part: x(t) = e^(mt)(cos ωt · x(0) + (sin ωt)/ω · (A − m)x(0)). A double eigenvalue: the same with 1 and t in place of the cosine and of (sin ωt)/ω.

### `peak(c0, c1, k, x0, end)` and `settle(c0, c1, x0)`

- `peak` returns the largest |u| from 0 s to `end` and the time at which it comes first. It is either at an end or where u stands still. Those places are found by a change of sign of u' between 600 steps, and then by halving.
- `settle` returns the last time at which |x₁| is 2% of |x₁(0)|, or null when x₁ does not stay below that, or starts at 0. x₁ turns back only where x₂ is 0, and these times are known in closed form. Between two of them x₁ goes one way, so the last stretch that begins outside the 2% holds the answer, and halving finds it. The last stretch ends where the parts that die out are surely small enough.
- A part v of the motion smaller than 10⁻⁹ of the start counts as absent. So a start on the line of an eigenvalue on the left settles although the other eigenvalue is on the right. A part on an eigenvalue of 0 stays as it is.

### `place(poles, i, z)`, `land(slopes, p)` and `press(slopes, p, d)`

What the handles are allowed to be.

- `place` returns the two filled marks after mark i was brought to z. z is rounded to tenths, with the real part kept from −6 to 3 and the imaginary part from −5 to 5. Off the axis the other mark is the mirror image. On the axis it comes along if it was off the axis, and else stays.
- `land` returns the start for a pointer at p in m and m/s. The distance of p from a line of slope s is 95|p₂ − s·p₁|/√(4 + s²) in px. When the nearest line is less than 7 px away, the foot of p on it is taken, rounded along the line: to 0.05 m when |s| is at most 2, else to 0.1 m/s. Without such a line p is rounded to 0.05 m and 0.1 m/s. Both keep inside the axes.
- `press` returns the start after an arrow key in the direction d, which is [1, 0], [−1, 0], [0, 1] or [0, −1]: the next multiple of 0.1 that way, or the crossing with a line if that comes first, and never beyond the axes.

## Check cases

Computed by `plans/checks/state-flow.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "eig", "args": [-2, 1], "expect": [[1.0, 0.0], [-2.0, 0.0]], "tol": 1e-07, "units": "1/s", "tag": "typical", "note": "the plant at the start: one eigenvalue on each side"},
  {"fn": "eig", "args": [5, 2], "expect": [[-1.0, 2.0], [-1.0, -2.0]], "tol": 1e-07, "units": "1/s", "tag": "typical", "note": "with the feedback of the start: a pair"},
  {"fn": "eig", "args": [9, 0], "expect": [[0.0, 3.0], [0.0, -3.0]], "tol": 1e-07, "units": "1/s", "tag": "typical", "note": "a spring without friction: on the imaginary axis"},
  {"fn": "eig", "args": [0, 3], "expect": [[0.0, 0.0], [-3.0, 0.0]], "tol": 1e-07, "units": "1/s", "tag": "limit-zero", "note": "no spring: one eigenvalue at 0"},
  {"fn": "eig", "args": [0, 0], "expect": [[0.0, 0.0], [0.0, 0.0]], "tol": 1e-07, "units": "1/s", "tag": "limit-zero", "note": "neither spring nor friction: both at 0"},
  {"fn": "eig", "args": [4, 4], "expect": [[-2.0, 0.0], [-2.0, 0.0]], "tol": 1e-06, "units": "1/s", "tag": "breaks", "note": "a double eigenvalue"},
  {"fn": "eig", "args": [-4, -2], "expect": [[3.2360679775, 0.0], [-1.2360679775, 0.0]], "tol": 1e-07, "units": "1/s", "tag": "sign", "note": "the largest one that the sliders reach"},
  {"fn": "eig", "args": [0.1, 6], "expect": [[-0.016713222, 0.0], [-5.983286778, 0.0]], "tol": 1e-07, "units": "1/s", "tag": "limit-infinity", "note": "much friction: one eigenvalue goes far out, the other comes close to 0"},
  {"fn": "lines", "args": [-2, 1], "expect": [1.0, -2.0], "tol": 1e-07, "units": "1/s", "tag": "typical", "note": "the slope of an eigenvector's line is its eigenvalue, in m/s for each m"},
  {"fn": "lines", "args": [4, 5], "expect": [-1.0, -4.0], "tol": 1e-07, "units": "1/s", "tag": "typical", "note": "two lines on the stable side"},
  {"fn": "lines", "args": [4, 4], "expect": [-2.0000000211], "tol": 0.0001, "units": "1/s", "tag": "breaks", "note": "a double eigenvalue has only one line"},
  {"fn": "lines", "args": [5, 2], "expect": [], "tol": 1e-07, "units": "1/s", "tag": "limit-zero", "note": "a pair has no line at all"},
  {"fn": "name", "args": [5, 2], "expect": "stable focus", "tol": 1e-07, "units": "", "tag": "typical", "note": "a pair on the left"},
  {"fn": "name", "args": [5, -2], "expect": "unstable focus", "tol": 1e-07, "units": "", "tag": "sign", "note": "a pair on the right"},
  {"fn": "name", "args": [9, 0], "expect": "center", "tol": 1e-07, "units": "", "tag": "breaks", "note": "a pair on the axis itself"},
  {"fn": "name", "args": [4, 5], "expect": "stable node", "tol": 1e-07, "units": "", "tag": "typical", "note": "two real ones on the left"},
  {"fn": "name", "args": [4, 4], "expect": "stable node", "tol": 1e-07, "units": "", "tag": "breaks", "note": "two equal ones on the left"},
  {"fn": "name", "args": [2, -3], "expect": "unstable node", "tol": 1e-07, "units": "", "tag": "sign", "note": "two real ones on the right"},
  {"fn": "name", "args": [-2, 1], "expect": "saddle", "tol": 1e-07, "units": "", "tag": "typical", "note": "one on each side"},
  {"fn": "name", "args": [0, 3], "expect": "rest line", "tol": 1e-07, "units": "", "tag": "breaks", "note": "one at 0, the other on the left"},
  {"fn": "name", "args": [0, -1], "expect": "unstable line", "tol": 1e-07, "units": "", "tag": "breaks", "note": "one at 0, the other on the right"},
  {"fn": "name", "args": [0, 0], "expect": "drift", "tol": 1e-07, "units": "", "tag": "limit-zero", "note": "both at 0"},
  {"fn": "gains", "args": [-2, 1, [-1, 2], [-1, -2]], "expect": [7.0, 1.0], "tol": 1e-07, "units": "1/s^2, 1/s", "tag": "typical", "note": "the gains of the start"},
  {"fn": "gains", "args": [-2, 1, [-4, 2], [-4, -2]], "expect": [22.0, 7.0], "tol": 1e-07, "units": "1/s^2, 1/s", "tag": "typical", "note": "the same pair three steps farther left"},
  {"fn": "gains", "args": [-2, 1, [-1, 0], [-4, 0]], "expect": [6.0, 4.0], "tol": 1e-07, "units": "1/s^2, 1/s", "tag": "typical", "note": "two real ones"},
  {"fn": "gains", "args": [-2, 1, [1, 0], [-2, 0]], "expect": [0.0, 0.0], "tol": 1e-07, "units": "1/s^2, 1/s", "tag": "limit-zero", "note": "asking for the eigenvalues that are there already takes no feedback"},
  {"fn": "gains", "args": [9, 6, [-1, 2], [-1, -2]], "expect": [-4.0, -4.0], "tol": 1e-07, "units": "1/s^2, 1/s", "tag": "sign", "note": "a stiff plant that is asked to be softer: negative gains"},
  {"fn": "gains", "args": [-4, -2, [-6, 5], [-6, -5]], "expect": [65.0, 14.0], "tol": 1e-07, "units": "1/s^2, 1/s", "tag": "limit-infinity", "note": "the farthest that can be asked for"},
  {"fn": "push", "args": [[7, 1], [1.5, 0]], "expect": -10.5, "tol": 1e-07, "units": "m/s^2", "tag": "typical", "note": "the first moment at the start"},
  {"fn": "push", "args": [[7, 1], [0, 0]], "expect": 0, "tol": 1e-07, "units": "m/s^2", "tag": "limit-zero", "note": "at the origin there is nothing to correct"},
  {"fn": "state", "args": [5, 2, [1.5, 0], 0], "expect": [1.5, 0.0], "tol": 1e-07, "units": "m, m/s", "tag": "limit-zero", "note": "at 0 s: the start"},
  {"fn": "state", "args": [5, 2, [1.5, 0], 1], "expect": [0.0212460734, -1.2544193596], "tol": 1e-07, "units": "m, m/s", "tag": "typical", "note": "after 1 s with the feedback of the start"},
  {"fn": "state", "args": [5, 2, [0, 4], 0.5535743589], "expect": [1.0283967601, 0.0], "tol": 1e-07, "units": "m, m/s", "tag": "typical", "note": "from x1 = 0 with 4 m/s: the farthest point out, where it turns back"},
  {"fn": "state", "args": [-2, 1, [1.5, 0], 2], "expect": [7.3982139184, 7.37074046], "tol": 1e-06, "units": "m, m/s", "tag": "typical", "note": "without feedback it runs away"},
  {"fn": "state", "args": [-2, 1, [1, -2], 1.5], "expect": [0.0497870684, -0.0995741367], "tol": 1e-07, "units": "m, m/s", "tag": "breaks", "note": "a start on the line of -2 comes in, although the plant is unstable"},
  {"fn": "state", "args": [4, 5, [1, -4], 1], "expect": [0.0183156389, -0.0732625556], "tol": 1e-07, "units": "m, m/s", "tag": "typical", "note": "a start on the line of -4: nearly over after 1 s"},
  {"fn": "state", "args": [4, 5, [1, -1], 1], "expect": [0.3678794412, -0.3678794412], "tol": 1e-07, "units": "m, m/s", "tag": "typical", "note": "a start on the line of -1"},
  {"fn": "state", "args": [4, 4, [1, 0], 1], "expect": [0.4060058497, -0.5413411329], "tol": 1e-07, "units": "m, m/s", "tag": "breaks", "note": "a double eigenvalue: (1 + 2t) e^(-2t)"},
  {"fn": "state", "args": [9, 0, [1, 0], 2.0943951024], "expect": [1.0, -1e-10], "tol": 1e-06, "units": "m, m/s", "tag": "typical", "note": "a spring without friction is back after one turn"},
  {"fn": "state", "args": [0, 0, [1, 0.5], 6], "expect": [4.0, 0.5], "tol": 1e-07, "units": "m, m/s", "tag": "breaks", "note": "neither spring nor friction: it drifts"},
  {"fn": "state", "args": [0, 2, [1, 1], 30], "expect": [1.5, 0.0], "tol": 1e-07, "units": "m, m/s", "tag": "limit-infinity", "note": "friction alone: it stops, but not at the origin"},
  {"fn": "peak", "args": [5, 2, [7, 1], [1.5, 0], 6], "expect": [10.5, 0.0], "tol": 1e-07, "units": "m/s^2, s", "tag": "typical", "note": "at the start the hardest push is the first one"},
  {"fn": "peak", "args": [20, 8, [22, 7], [1.5, 0], 6], "expect": [33.0, 0.0], "tol": 1e-07, "units": "m/s^2, s", "tag": "typical", "note": "with the pair at -4 +- 2j it is three times as hard"},
  {"fn": "peak", "args": [5, 2, [7, 1], [0, 4], 6], "expect": [7.6393769611, 0.3926990765], "tol": 1e-06, "units": "m/s^2, s", "tag": "typical", "note": "from x1 = 0 it comes later"},
  {"fn": "peak", "args": [-2, 1, [0, 0], [1.5, 0], 6], "expect": [0.0, 0.0], "tol": 1e-07, "units": "m/s^2, s", "tag": "limit-zero", "note": "no feedback, no push"},
  {"fn": "settle", "args": [5, 2, [1.5, 0]], "expect": 3.7351919037, "tol": 1e-06, "units": "s", "tag": "typical", "note": "the start"},
  {"fn": "settle", "args": [20, 8, [1.5, 0]], "expect": 1.0374233284, "tol": 1e-06, "units": "s", "tag": "typical", "note": "the pair at -4 +- 2j"},
  {"fn": "settle", "args": [4, 5, [1, -1]], "expect": 3.9120230054, "tol": 1e-06, "units": "s", "tag": "typical", "note": "on the line of -1"},
  {"fn": "settle", "args": [4, 5, [1, -4]], "expect": 0.9780057514, "tol": 1e-06, "units": "s", "tag": "typical", "note": "on the line of -4"},
  {"fn": "settle", "args": [4, 4, [1, 0]], "expect": 2.916960851, "tol": 1e-06, "units": "s", "tag": "breaks", "note": "a double eigenvalue at -2"},
  {"fn": "settle", "args": [-2, 1, [1.5, 0]], "expect": null, "tol": 1e-07, "units": "s", "tag": "breaks", "note": "an unstable plant never settles"},
  {"fn": "settle", "args": [-2, 1, [1, -2]], "expect": 1.9560115027, "tol": 1e-06, "units": "s", "tag": "breaks", "note": "from this one line it does"},
  {"fn": "settle", "args": [9, 0, [1, 0]], "expect": null, "tol": 1e-07, "units": "s", "tag": "breaks", "note": "a center goes around for ever"},
  {"fn": "settle", "args": [5, 2, [0, 4]], "expect": null, "tol": 1e-07, "units": "s", "tag": "limit-zero", "note": "x1 starts at 0, so 2% of it says nothing"},
  {"fn": "settle", "args": [0.1, 6, [1, 0]], "expect": 234.2349213196, "tol": 1e-05, "units": "s", "tag": "limit-infinity", "note": "an eigenvalue close to 0 takes minutes"},
  {"fn": "settle", "args": [0, 2, [1, 0.5]], "expect": null, "tol": 1e-07, "units": "s", "tag": "breaks", "note": "with an eigenvalue at 0 it stops, but not near 0"},
  {"fn": "settle", "args": [0, 2, [1, -2]], "expect": 1.9560115027, "tol": 1e-06, "units": "s", "tag": "breaks", "note": "on the line of -2 it stops at 0"},
  {"fn": "settle", "args": [0, 1.9, [1.7, -3.2]], "expect": 2.3826591614, "tol": 1e-06, "units": "s", "tag": "breaks", "note": "close to that line it stops within 2%, 0.016 m from 0"},
  {"fn": "place", "args": [[[-1, 2], [-1, -2]], 0, [-3.98, 2.04]], "expect": [[-4.0, 2.0], [-4.0, -2.0]], "tol": 1e-07, "units": "1/s", "tag": "typical", "note": "one mark is dragged, the other one is its mirror image"},
  {"fn": "place", "args": [[[-1, 2], [-1, -2]], 1, [-3, 0]], "expect": [[-3.0, 0], [-3.0, 0.0]], "tol": 1e-07, "units": "1/s", "tag": "typical", "note": "a pair meets where it reaches the axis"},
  {"fn": "place", "args": [[[-3, 0], [-3, 0]], 0, [-1, 0]], "expect": [[-1.0, 0.0], [-3, 0]], "tol": 1e-07, "units": "1/s", "tag": "typical", "note": "on the axis each mark moves alone"},
  {"fn": "place", "args": [[[-1, 0], [-4, 0]], 1, [-4, 0.5]], "expect": [[-4.0, -0.5], [-4.0, 0.5]], "tol": 1e-07, "units": "1/s", "tag": "breaks", "note": "off the axis the other one jumps to the mirror image"},
  {"fn": "place", "args": [[[-1, 2], [-1, -2]], 0, [-9, 7]], "expect": [[-6.0, 5.0], [-6.0, -5.0]], "tol": 1e-07, "units": "1/s", "tag": "limit-infinity", "note": "the marks stop at the edge of their range"},
  {"fn": "land", "args": [[], [1.52, -0.04]], "expect": [1.5, 0.0], "tol": 1e-07, "units": "m, m/s", "tag": "limit-zero", "note": "without lines: the nearest place on the grid"},
  {"fn": "land", "args": [[1, -2], [1.02, -1.97]], "expect": [1.0, -2.0], "tol": 1e-07, "units": "m, m/s", "tag": "typical", "note": "close to the line of -2"},
  {"fn": "land", "args": [[-1.5], [1.03, -1.6]], "expect": [1.05, -1.575], "tol": 1e-07, "units": "m, m/s", "tag": "typical", "note": "close to the line of -1.5"},
  {"fn": "land", "args": [[1, -2], [1, -1.6]], "expect": [1.0, -1.6], "tol": 1e-07, "units": "m, m/s", "tag": "typical", "note": "too far from a line"},
  {"fn": "land", "args": [[-6], [2.4, -9]], "expect": [2.0, -4.0], "tol": 1e-07, "units": "m, m/s", "tag": "limit-infinity", "note": "far outside, near no line"},
  {"fn": "press", "args": [[], [1.5, 0], [0, -1]], "expect": [1.5, -0.1], "tol": 1e-07, "units": "m, m/s", "tag": "typical", "note": "one key press is one tenth"},
  {"fn": "press", "args": [[-1.25], [1.5, -1.8], [0, -1]], "expect": [1.5, -1.875], "tol": 1e-07, "units": "m, m/s", "tag": "breaks", "note": "a line comes before the next tenth"},
  {"fn": "press", "args": [[-1.25], [1.5, -1.875], [0, -1]], "expect": [1.5, -1.9], "tol": 1e-07, "units": "m, m/s", "tag": "typical", "note": "from the line on to the next tenth"},
  {"fn": "press", "args": [[-1.25], [2, 4], [1, 0]], "expect": [2, 4], "tol": 1e-07, "units": "m, m/s", "tag": "limit-infinity", "note": "the edge"}
]
```

## Misconceptions

- “Stable means that the state shrinks from the first moment on.” What the tool shows instead: from x₁ = 0 m with 4 m/s the position first runs out to 1.03 m, although both eigenvalues are on the left. Only the end is certain.
- “Place the poles as far to the left as you like.” What the tool shows instead: from −1 ± 2j to −4 ± 2j the first push grows from 10.5 m/s² to 33 m/s². k₀ grows with the square of the distance from the origin.
- “The output looks fine, so the system is stable.” What the tool shows instead: without feedback, the start at 1 m and −2 m/s settles after 1.96 s, on the one line that points in. Every start beside it runs away.

## Quiz hooks

The same content is in `rubrics/systems/state-space.json`.

### `state-modes`

- L2 looks like: finds the eigenvalues and eigenvectors of a given matrix, and writes the free response from a given start as a sum of modes.
- L3 looks like: sketches the paths in the plane from the eigenvalues and the lines of the eigenvectors; predicts which mode is left after a while, and along which line a path comes in.
- L4 looks like: chooses a start that excites only one mode; reads the eigenvalues off a measured response; says what a double eigenvalue does to the response.
- Missteps:
  - takes the line of an eigenvector for the path of every start, and not only of those on it
  - reads the imaginary part as a rate of decay
  - expects the fast mode to be the one that is left at the end
- Seeds, to be varied and never asked word for word:
  - predict: The eigenvalues are −1 and −8 per second, and the start is on neither line: along which line does the path come into the origin?
  - sketch: Draw the lines of the eigenvectors and four paths for a system with one eigenvalue at −2 and one at 1 per second.
  - explain: A system has the eigenvalues −1 and −4 per second. Why does a start on the line of an eigenvector never leave it, while a start between the two lines bends?
  - limit: A mass hangs on a spring with friction, and its two real eigenvalues move closer together until they are the same: what happens to the two lines in the plane of position and velocity, and to the response?

### `internal-stability`

- L2 looks like: decides from the eigenvalues, or from the two coefficients of a second-order polynomial, whether every free response dies out.
- L3 looks like: explains why one growing mode spoils almost every start; describes a case in which the output looks fine and the state does not.
- L4 looks like: finds the hidden mode of a connected system from a cancellation, says which start or disturbance brings it out, and what has to be changed.
- Missteps:
  - calls a system stable because one response died out
  - trusts the transfer function after a pole was canceled
  - takes stable to mean that the state shrinks from the first moment on
- Seeds, to be varied and never asked word for word:
  - predict: A stable system starts at position 0 with a large velocity: what does the position do first, and what in the end?
  - explain: Why is a growing mode dangerous even when the start has no part of it?
  - limit: One eigenvalue moves from −1 toward 0 and reaches it: when does the answer to “does every state die out?” change?
  - transfer: A controller cancels a slowly growing mode of an oven out of the measured temperature: what does the display show, and what happens inside?

### `state-feedback`

- L2 looks like: writes the matrix A − BK for given gains, and finds its eigenvalues.
- L3 looks like: explains each gain as a spring or a friction that is added to the plant; predicts how the flow changes when one gain goes up.
- L4 looks like: chooses gains for a plant with a limited input and a noisy measurement, and says what is given up; says what feedback cannot change, such as a mode that the input does not reach.
- Missteps:
  - loses the minus sign in u = −Kx, and so adds what should be taken away
  - expects a gain on the position alone to calm an oscillation
  - expects u = −Kx to bring the state to another target than the origin
- Seeds, to be varied and never asked word for word:
  - predict: On a level track without friction, only the gain on the position is raised: what do the eigenvalues do, and does the motion ever stop?
  - explain: Which gain acts like a spring and which like friction, and where do you see that in the matrix?
  - limit: The plant's spring and the gain on the position together pull toward 0 and stay as they are, and the gain on the velocity is made larger and larger: what happens to the two eigenvalues, and why does the position then come home slowly?
  - transfer: You balance a broom on your hand: what are the states, what is the input, and what goes wrong when you watch only the angle?

### `pole-placement`

- L2 looks like: finds the gains for two wanted eigenvalues of a second-order plant by comparing coefficients.
- L3 looks like: explains why the gains are the wanted coefficients minus the plant's own; predicts how the first push grows when the poles are moved out.
- L4 looks like: chooses the poles from a settling time, an overshoot that is still allowed and a limit on the input; says when no choice of gains can do it.
- Missteps:
  - compares the gains with the eigenvalues, and not with the coefficients of their polynomial
  - asks for poles far to the left as if they cost nothing
  - asks for one complex eigenvalue without its mirror image
- Seeds, to be varied and never asked word for word:
  - predict: A mass with no spring and no friction starts at rest, away from the origin. The wanted eigenvalues move out to twice their distance from the origin, in the same direction: by how much do the two wanted coefficients grow, and by how much the first push?
  - explain: Why do the gains change with the plant when the closed loop stays the same?
  - limit: The input gets a weaker and weaker grip on the plant: what happens to the gains that keep the poles in place, and when does the method stop working?
  - connect: How is the choice of two eigenvalues the same as the choice of a natural frequency and a damping ratio?

## Where this shows up

- `state-modes`: the lines of the eigenvectors, and one exponential on each.
- `internal-stability`: both eigenvalues in the tinted half, so that every start comes home.
- `state-feedback`: *k₀* adds a spring to the plant and *k₁* adds friction.
- `pole-placement`: the drag of the filled marks, read backward into gains.
- `eigenvectors`: the directions in which the matrix only stretches, here seen as paths that do not bend.
- `second-order-system`: the same plane. The distance of a pair from the origin is the natural frequency.
- `matrix-exponential`: it carries the start along its path.
- `inverted-pendulum`: the plant with a negative spring.
- `lqr`: chooses the marks by weighing the push against the error.
- `actuator-saturation`: what happens when the hardest push is more than the motor has.
- Later: EE 128: an observer guesses the state that is not measured, and its own eigenvalues are placed in the same way.

## Page text

The `<title>` is "State flow · momentos". `*x*` stands for a variable in italics. On the page *x₁* is in `--c1`, *u*, *k₀* and *k₁* in `--c2`, and "filled marks" in `--c3`. The words "eigenvalue" and "line" stay in the color of the text, because they belong to both `--c3` and `--c4`.

- Header `Concept:` The eigenvalues of A say where the flow of x' = Ax goes, and feedback u = -Kx moves them
- Header `Course:` EE 128 (modes, internal stability, state feedback, pole placement), EE 120
- Header `Play with:` Drag the start of the path, drag the eigenvalues with feedback, change the plant, and turn the feedback off
- Header `Should click:` Eigenvalues on the left bring every path home, off the real axis they make it turn, and the farther left they are the harder the input has to push
- Title: The flow of a state-space system
- Lede: The state of this plant is a point in a plane: a position and a velocity. Every point has a direction in which it moves on, and together these directions are a flow. Two numbers say where it all goes, and feedback lets you choose them.
- Key of `plane`: path · flow · eigenvector lines, the last only while there are any
- Key of `roots`: with feedback · without, the first only while the feedback is on
- Key of `time`: position x₁ · input u · settled, the last only while its line is drawn
- Caption of `plane`: Position to the right, velocity up. The path runs for 6 s, with a dot at each second. Drag the ring to start elsewhere, or focus it and use the arrow keys. It catches on the lines.
- Caption of `roots`: Real part to the right, imaginary part up. While the feedback is on, drag a filled mark to choose the eigenvalues, or focus it and use the arrow keys.
- Caption of `time`: The same 6 s against time. A dotted line, while there is one, is the time from which *x₁* stays under 2% of its start. The scale of *u* follows the push.
- What should click:
  - **Left means home.** The real part of an eigenvalue is a rate. While both filled marks lie in the tinted half, every path ends at the origin, whatever its start. Drag them across the axis, and every path runs away.
  - **Up means turning.** The imaginary part says how fast the state turns: with ±2j, one turn takes 3.14 s. Drag the marks down to the real axis: the turning stops, and a line appears on which the flow points straight in. Drag one of them along the axis, and there are two such lines.
  - **A line keeps its paths.** Put the filled marks at −1 and −4 1/s, and the start on one of the two lines. The path never leaves it. On the steep line, that of −4 1/s, it has settled after 0.98 s, on the flat one only after 3.91 s.
  - **Faster costs more.** Press reset, and drag the marks from −1 ± 2j to −4 ± 2j. The state settles after 1.04 s and not after 3.74 s. But the first push grows from 10.5 m/s² to 33 m/s², because *k₀* grows with the square of the distance of the marks from the origin.
  - **The plant disappears.** Leave the feedback on and move *a₀* and *a₁*. The flow does not change at all. Only the gains do, and with them the push.
  - **Stable is not straight home.** Press reset, and start at 0 m with 4 m/s. The position first runs out to 1.03 m, and only then does it come back.
  - **One good path proves nothing.** Press reset, turn the feedback off, and start at 1 m and −2 m/s, on the line that points in. The position settles after 1.96 s, and all looks well. Every start beside that line runs away. So ask the eigenvalues, and not one path.
  - **What the page leaves out.** A real motor has a hardest push, and beyond it none of this holds. And here both states are known at every moment. On a real plant they have to be measured or guessed.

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

# Plan: What a matrix can reach, and what it loses

```json plan
{
  "id": "range-nullspace",
  "title": "What a matrix can reach, and what it loses",
  "status": "built",
  "kind": "tool",
  "courses": ["EECS 127", "EE 128"],
  "topics": ["range-nullspace", "rank-nullity", "linear-systems"],
  "prerequisites": ["dot-product", "projection"],
  "size": "M",
  "tool": "maths/linear-algebra/range-and-null-space.html",
  "checks": "plans/checks/range-nullspace.py"
}
```

## Concept

Ax mixes the columns of A. When the columns point in different directions, the mixes fill the plane and every b has one x. When they line up, the outputs collapse onto a line, and just as much is lost at the input: a whole line of x goes to zero.

## Picture

A = [a₁ a₂] has two columns in the plane. All entries are plain numbers without a unit. x = (x₁, x₂) is an input, Ax = x₁a₁ + x₂a₂ its output, b a target among the outputs. The rank r is 0, 1 or 2.

Order on the page: title, lede, a row of two figures that stay side by side down to 561 px, the matrix with the buttons and the checkbox, a row of three cards, the notes.

**The frame of both figures.** The viewBox is "-32 0 472 466": a square of 440 by 440 with a margin on the left and below. The numbers stand in the margin, where no point reaches. Everything but the rings, the triangles and the names is cut off at the square.

**Figure 1, `inputs`.** Both axes from −3 to 3, 66 px per unit, the origin at (220, 220). In this order:
- Grid lines at −3 to 3 in `--grid`, the two through the origin in `--ink-3`. Dots at every half from −2.5 to 2.5 in both directions, 121 of them, 3.6 px, `--ink-3`.
- The numbers −3 to 3 below and on the left.
- Rank 0 only: the whole square tinted in `--c4`.
- The solutions of Ax = b when they are a line: a band 9 px wide in `--c3` at opacity 0.3. When they are the whole plane: a tint in `--c3`.
- Rank 1 only: the null space, a solid line through the origin, 2 px, `--c4`. A dashed line through x beside it (`--c4`, 7 5), unless x is in the null space itself.
- The solution, or the shortest one when there is a whole line of them: a ring in `--c3`, radius 8. When it lies outside the figure: a small triangle in `--c3` at the edge that points to it.
- The arrow x, 2.2 px, `--ink`, with a ring at its tip that is dragged.
- Names: "x", "solution" or "solutions", "null space", "same Ax" (at the dashed line).

**Figure 2, `outputs`.** Both axes from −4 to 4, 52 px per unit, the origin at (220, 220). In this order:
- Grid lines at −4 to 4.
- The range in `--ink`: the whole square tinted at opacity 0.05 (rank 2), a band 12 px wide through the origin at opacity 0.13 (rank 1), a dot of radius 9 at the origin at opacity 0.2 (rank 0).
- The 121 dots of figure 1 after A, in the same look. The numbers −4 to 4 below and on the left.
- The parts of Ax, tip to tail: x₁a₁ from the origin in `--c1`, then x₂a₂ from there in `--c2`, arrows 7 px wide at opacity 0.35.
- The columns a₁ in `--c1` and a₂ in `--c2`: arrows from the origin, 2.2 px, with a ring at the tip.
- When b is off the range: a dashed line in `--c3` from b to the closest point of the range, with a dot there.
- b, a ring in `--c3`. Ax, a dot of radius 5 in `--ink`. When Ax lies outside the figure, a small triangle in `--ink` at the edge points to it.
- Names: "a₁", "a₂", "b", "Ax", and with rank 1 "range" at the band.

**Names find their own place.** For each name the page tries spots round its point, or round several points of its line, and takes the one that covers the least: other names, rings and axis numbers count most, then lines, then the distance. No name stands on its own line.

**The matrix** in brackets: the first column in `--c1`, the second in `--c2`.

**The cards.**
- "what the matrix keeps": the sum "r + (2 − r) = 2" in large figures. Under the three numbers: "kept: rank", "lost: null space" (in `--c4`), "columns". Then "determinant = …". Then a sentence.
- "what x gives": "Ax = (2.5, 1)" large, "= 1.5 a₁ + 1 a₂" with the parts in their colors, "x = (1.5, 1)". Then a sentence.
- "solutions of Ax = b": "one", "none", "a whole line" or "every x" large in `--c3`. Then a line about x, then "b = (−2, −1), … from the range". Then a sentence.

| Where | When | Text |
|---|---|---|
| first line under figure 1 | rank 2 | Null space: only the origin. |
| | rank 1 | Null space: the line through (−2, 1). (the numbers from `nullLine`) |
| | rank 0 | Null space: every input. |
| first line under figure 2 | rank 2 | Range: the whole plane. |
| | rank 1 | Range: the line through a₁. (a₂ when a₁ is zero) |
| | rank 0 | Range: only the origin. |
| card 1 | rank 2 | The columns point in different directions, so nothing is lost. |
| | rank 1 | The columns lie on one line. One dimension of output is gone, and one dimension of input is free. |
| | rank 0 | Both columns are zero. Every input ends at the origin. |
| card 2 | Ax = b | This is b, so x is a solution. |
| | rank 2, not b | Not b. No other x ends here. |
| | rank 1, not b, x in the null space | The null space ends at 0, wherever on it x is. |
| | rank 1, not b, elsewhere | Not b. Every x on the dashed line ends here. |
| | rank 0, not b | Not b. Every x ends here. |
| card 3, the line about x | one | x = (−1, −1), and ", beyond the reach of x" when it is |
| | a whole line | the shortest: x = (−0.4, −0.8), and ", beyond the reach of x" when it is |
| | every x | the shortest: x = (0, 0) |
| | none | the closest that A reaches: (1.2, 0.6) |
| card 3, the sentence | one | When b moves by 0.1, the solution moves by up to 0.16. (0.1 times `swing`) |
| | a whole line | Add any step along the null space, and it is still a solution. |
| | every x | The zero matrix sends every x to 0, and b is 0. |
| | none, rank 1 | b is off the range, so no mix of the columns ends there. |
| | none, rank 0 | The zero matrix reaches only the origin. |

Numbers have at most two decimals. One under 0.05 that is not zero has up to four, so that it does not read as zero.

Below 1000 px and below 780 px the letters in the figures grow, so that they stay at 11 px or more on the screen. The page draws itself again when one of these widths is passed, so that the names find new places.

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| the first column and its part | a₁, x₁a₁ | `--c1` |
| the second column and its part | a₂, x₂a₂ | `--c2` |
| the target and the solutions | b | `--c3` |
| the null space, and the inputs that share an output | | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| x | draggable ring in figure 1 | the input | −3 to 3 in both parts | 0.1 | (1.5, 1) | the arrow keys, to the next tenth |
| a₁ | draggable ring in figure 2 | the first column | −4 to 4 in both parts | 0.1 | (1, 0) | the same |
| a₂ | draggable ring in figure 2 | the second column | −4 to 4 in both parts | 0.1, or 0.1 times a₁ while the box is ticked | (1, 1) | the same. While the box is ticked, a key moves a₂ along the line of a₁, to the side the key points to |
| b | draggable ring in figure 2 | the target | −4 to 4 in both parts | 0.1 | (−2, −1) | the same. When the range is a line and lies on the way, b stops on it |
| a₂ on the line of a₁ | checkbox | keeps a₂ = t a₁ | | t in tenths | off | Space |
| identity, shear, rank 1 | buttons | A | [[1, 0], [0, 1]], [[1, 1], [0, 1]], [[1, 2], [0.5, 1]] | | shear | Enter, Space |
| put x on a solution | button | x | | | | Enter, Space |
| reset | button | everything | | | | Enter, Space |

- A press on a ring takes the ring nearest to the pointer, because rings may overlap. Of rings at the same place it takes the one that has the focus, else the later one of a₁, a₂, b. A press without a move changes nothing.
- A drag of b lands on the range when that is a line and closer than 0.1. Without this and the extra stop of the keys, b could not be put on most lines.
- Ticking the box turns a₂ onto the line of a₁, to the side it leans to, with nearly the length it had (`multiple`). From then on, moving a₁ takes a₂ along with the same t, made smaller when a₂ would leave the figure. Unticking it moves nothing. The box cannot be ticked while a₁ is zero, because then there is no line.
- "identity" and "shear" untick the box. "rank 1" ticks it, with t = 2. The three leave x and b where they are. The button of the current matrix has `aria-pressed="true"`.
- "put x on a solution" moves x to the solution, or to the shortest one. When there is a whole line of them and x cannot reach the shortest, it moves x to the nearest one that x can reach (`reachable`). It is disabled when there is none, when x can reach none, and when x is there already.
- While the box is ticked and a₁ is zero, a₂ waits at zero too and cannot move. A press there takes a₁.
- What moves when each control changes: x moves its arrow, the dashed line, the pale arrows and Ax. A column moves the dots of figure 2, the range, the null space and the solutions. b moves the solutions and the gap.
- Reset: the shear, x = (1.5, 1), b = (−2, −1), the box unticked.
- Motion: nothing animates, so `prefers-reduced-motion` changes nothing. The page redraws only when the state changes, or when one of the two widths is passed.
- From the console: `window.TOOL.state` is `{ a1, a2, x, b, t }`, with t null while the box is unticked, and `window.TOOL.set({ … })` changes the fields it is given.
- The one thing that should click: turn a₂ onto the line of a₁. The dots on the right fold flat into a line, and at that moment a line appears on the left: every x on it goes to the same place. One dimension of output is gone, and one dimension of input is free. With b off the line there is no x at all, and with b on it there are infinitely many.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. `a1`, `a2`, `x`, `b`, `p` and `d` are lists of two plain numbers. Any real numbers are valid unless a line says otherwise.

One approximation runs through all of them: a determinant, an entry or a distance closer to zero than 10⁻⁹ counts as zero. This is wrong for columns that are not quite on one line and have a determinant that small. On the page the columns move in tenths, and a₂ in hundredths while the box is ticked, so no determinant other than zero comes below 0.001.

### `det(a1, a2)`, `rank(a1, a2)`, `mix(a1, a2, x)`

- Return: a1₁a2₂ − a1₂a2₁; 0, 1 or 2; the output x₁a1 + x₂a2.

### `nullLine(a1, a2)` and `rangeLine(a1, a2)`

- Return, for rank 1: an input that A sends to 0, with 1 as its second part: [−t, 1] with t = a1·a2 / a1·a1, or [1, 0] when a1 is zero. And the column that spans the range: a1, or a2 when a1 is zero.
- For rank 0 and 2 both return null.

### `closest(a1, a2, b)` and `gap(a1, a2, b)`

- Return: the point of the range nearest to b (b itself for rank 2, the foot of the perpendicular on the line for rank 1, the origin for rank 0); and its distance from b.

### `count(a1, a2, b)` and `solve(a1, a2, b)`

- Return: how many x solve Ax = b, as "one", "none", "line" or "plane"; and the solution, or the shortest one of many, or null when there is none.
- Formula: Cramer's rule for rank 2. For rank 1 the shortest solution is Aᵀb divided by the sum of the squares of all entries.

### `swing(a1, a2)`

- Returns: how far the solution moves at most when b moves by 1, or null when the rank is below 2.
- Formula: the larger singular value over |det|, which is one over the smaller singular value. The larger one squared is half of f + √((a1·a1 − a2·a2)² + 4 (a1·a2)²), with f the sum of the squares of all entries.

### `limit(a1)`, `times(a1, t)`, `multiple(a1, a2)`, `aim(a1, p)`, `slide(a1, t, dx, dy)`

- `limit` returns the largest t in tenths with t·a1 within 4 of both axes, or null when a1 is zero.
- `times` returns t·a1 in hundredths, without a stray last digit.
- `multiple` returns the t that ticking the box gives: the length of a2 over that of a1, in tenths, at least 0.1 unless a2 is zero, and at most `limit`, negative when a2 leans away from a1. Null when a1 is zero.
- `aim` returns the t in tenths, within `limit`, whose point is nearest to p. Null when a1 is zero.
- `slide` returns t after a key press toward (dx, dy): 0.1 more or less, whichever goes to that side, and t itself when the key is at right angles to a1.

### `step(v, way, edge)`, `land(a1, a2, p)`, `press(a1, a2, b, dx, dy)`

- `step` returns the next tenth above v (way 1) or below it (way −1), at most `edge` from zero.
- `land` returns where a drag of b to p ends: on the range when it is a line within 0.1 of p, pulled in along it so that both parts stay within 4, else on tenths within 4.
- `press` returns where a key takes b: to the next tenth, or to the range when that is a line and comes first. One of dx and dy is 1 or −1, the other one is 0.

### `reachable(s, n, edge)`

The solution that x is put on. s is the only solution, with n null, or the shortest one of a line of them along n. Returns s when both its parts lie within `edge`. Else, with a line, the end of `chord(s, n, edge)` that is nearer to s. Null when x can reach none.

### `chord(p, d, half)`

- Returns: the two ends of the line through p along d inside the square from −half to half, the end toward d last, or null when the line passes the square by.

## Check cases

Computed by `plans/checks/range-nullspace.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "det", "args": [[1, 0], [1, 1]], "expect": 1.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "the shear keeps areas: 1"},
  {"fn": "det", "args": [[0, 1], [1, 0]], "expect": -1.0, "tol": 1e-09, "units": "", "tag": "sign", "note": "the columns of the identity swapped: below zero"},
  {"fn": "det", "args": [[2, 1], [1, 0.5]], "expect": 0.0, "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "a2 is half of a1: exactly 0"},
  {"fn": "det", "args": [[2, 1], [1.9, 1]], "expect": 0.1, "tol": 1e-09, "units": "", "tag": "typical", "note": "two columns in nearly the same direction: 0.1"},
  {"fn": "rank", "args": [[1, 0], [0, 1]], "expect": 2, "tol": 1e-09, "units": "", "tag": "typical", "note": "the identity keeps both dimensions"},
  {"fn": "rank", "args": [[2, 1], [1, 0.5]], "expect": 1, "tol": 1e-09, "units": "", "tag": "typical", "note": "a2 is half of a1: one dimension is left"},
  {"fn": "rank", "args": [[1.3, 0.7], [0.91, 0.49]], "expect": 1, "tol": 1e-09, "units": "", "tag": "typical", "note": "a2 is 0.7 times a1, with products that a computer does not hold exactly: still 1"},
  {"fn": "rank", "args": [[0, 0], [1, 2]], "expect": 1, "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "a1 is zero: whatever a2 is, the rank is 1 at most"},
  {"fn": "rank", "args": [[0, 0], [0, 0]], "expect": 0, "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "the zero matrix keeps nothing"},
  {"fn": "rank", "args": [[2, 1], [1.9, 1]], "expect": 2, "tol": 1e-09, "units": "", "tag": "typical", "note": "nearly the same direction is still two directions"},
  {"fn": "rank", "args": [[2, 1], [1, 0.5000000001]], "expect": 1, "tol": 1e-09, "units": "", "tag": "breaks", "note": "the determinant is 0.0000000002, so the true rank is 2. The tool takes a determinant under 0.000000001 for zero and says 1. On the page no determinant other than zero comes below 0.001"},
  {"fn": "mix", "args": [[1, 0], [1, 1], [1, 1.5]], "expect": [2.5, 1.5], "tol": 1e-09, "units": "", "tag": "typical", "note": "1 of a1 and 1.5 of a2"},
  {"fn": "mix", "args": [[2, 1], [1, 0.5], [-0.5, 1]], "expect": [0.0, 0.0], "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "half a step back along a1 cancels a step along a2: 0"},
  {"fn": "nullLine", "args": [[2, 1], [1, 0.5]], "expect": [-0.5, 1.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "a2 = 0.5 a1: half a step back along a1 undoes a step along a2"},
  {"fn": "nullLine", "args": [[1, 0.5], [2, 1]], "expect": [-2.0, 1.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "a2 = 2 a1: two steps back along a1 undo a step along a2"},
  {"fn": "nullLine", "args": [[1, 1], [-1, -1]], "expect": [1.0, 1.0], "tol": 1e-09, "units": "", "tag": "sign", "note": "a2 = -a1: equal parts of both cancel"},
  {"fn": "nullLine", "args": [[1, 2], [0, 0]], "expect": [0.0, 1.0], "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "a2 is zero: x2 has no effect, so the x2 axis goes to 0"},
  {"fn": "nullLine", "args": [[0, 0], [1, 2]], "expect": [1.0, 0.0], "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "a1 is zero: the x1 axis goes to 0"},
  {"fn": "nullLine", "args": [[1, 0], [1, 1]], "expect": null, "tol": 1e-09, "units": "", "tag": "typical", "note": "rank 2: only the origin goes to 0, so there is no line"},
  {"fn": "rangeLine", "args": [[2, 1], [1, 0.5]], "expect": [2.0, 1.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "every output lies along a1"},
  {"fn": "rangeLine", "args": [[0, 0], [-1, 1]], "expect": [-1.0, 1.0], "tol": 1e-09, "units": "", "tag": "sign", "note": "a1 is zero: every output lies along a2"},
  {"fn": "rangeLine", "args": [[1, 0], [1, 1]], "expect": null, "tol": 1e-09, "units": "", "tag": "typical", "note": "rank 2: the range is the plane, not a line"},
  {"fn": "closest", "args": [[2, 1], [1, 0.5], [1, 3]], "expect": [1.9999999999999998, 0.9999999999999999], "tol": 1e-09, "units": "", "tag": "typical", "note": "the point of the range nearest to b = (1, 3)"},
  {"fn": "gap", "args": [[2, 1], [1, 0.5], [1, 3]], "expect": 2.23606797749979, "tol": 1e-09, "units": "", "tag": "typical", "note": "b = (1, 3) is this far from the range"},
  {"fn": "gap", "args": [[2, 1], [1, 0.5], [-2, -1]], "expect": 0.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "b = (-2, -1) is on the range"},
  {"fn": "gap", "args": [[0, 0], [0, 0], [3, 4]], "expect": 5.0, "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "the zero matrix reaches only the origin, 5 away from (3, 4)"},
  {"fn": "count", "args": [[1, 0], [1, 1], [-2, -1]], "expect": "one", "tol": 1e-09, "units": "", "tag": "typical", "note": "columns in two directions: one x for every b"},
  {"fn": "solve", "args": [[1, 0], [1, 1], [-2, -1]], "expect": [-1.0, -1.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "the solution"},
  {"fn": "count", "args": [[2, 1], [1, 0.5], [-2, -1]], "expect": "line", "tol": 1e-09, "units": "", "tag": "typical", "note": "b on the range: a whole line of x"},
  {"fn": "solve", "args": [[2, 1], [1, 0.5], [-2, -1]], "expect": [-0.8, -0.4], "tol": 1e-09, "units": "", "tag": "typical", "note": "the shortest of the solutions"},
  {"fn": "count", "args": [[2, 1], [1, 0.5], [1, 3]], "expect": "none", "tol": 1e-09, "units": "", "tag": "typical", "note": "b off the range: no x at all"},
  {"fn": "solve", "args": [[2, 1], [1, 0.5], [1, 3]], "expect": null, "tol": 1e-09, "units": "", "tag": "typical", "note": "nothing to return"},
  {"fn": "count", "args": [[0, 0], [0, 0], [0, 0]], "expect": "plane", "tol": 1e-09, "units": "", "tag": "typical", "note": "the zero matrix and b = 0: every x"},
  {"fn": "solve", "args": [[0, 0], [0, 0], [0, 0]], "expect": [0.0, 0.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "the shortest is the origin"},
  {"fn": "count", "args": [[0, 0], [0, 0], [1, 0]], "expect": "none", "tol": 1e-09, "units": "", "tag": "typical", "note": "the zero matrix and any other b: no x"},
  {"fn": "solve", "args": [[0, 0], [0, 0], [1, 0]], "expect": null, "tol": 1e-09, "units": "", "tag": "typical", "note": "nothing to return"},
  {"fn": "solve", "args": [[2, 1], [1.9, 1], [2, 1]], "expect": [1.0, 0.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "b = a1, so x = (1, 0)"},
  {"fn": "solve", "args": [[2, 1], [1.9, 1], [2, 1.1]], "expect": [-0.9, 2.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "b moved up by 0.1 with columns that nearly line up: x jumps to (-0.9, 2)"},
  {"fn": "swing", "args": [[1, 0], [0, 1]], "expect": 1.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "the identity: the solution moves exactly as far as b"},
  {"fn": "swing", "args": [[1, 0], [1, 1]], "expect": 1.6180339887498947, "tol": 1e-09, "units": "", "tag": "typical", "note": "the shear: at most 1.62 times as far"},
  {"fn": "swing", "args": [[2, 1], [1.9, 1]], "expect": 30.99832141354379, "tol": 1e-09, "units": "", "tag": "typical", "note": "nearly the same direction: up to 31 times as far"},
  {"fn": "swing", "args": [[2, 1], [1.999999, 1]], "expect": 3162277.027712926, "tol": 1e-06, "units": "", "tag": "limit-infinity", "note": "a2 closer and closer to a1: the solution moves millions of times as far"},
  {"fn": "swing", "args": [[2, 1], [1, 0.5]], "expect": null, "tol": 1e-09, "units": "", "tag": "limit-infinity", "note": "a2 on the line of a1: there is no single solution to follow"},
  {"fn": "limit", "args": [[1.3, 0.7]], "expect": 3.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "3 times 1.3 is 3.9 and 3.1 times 1.3 is above 4"},
  {"fn": "limit", "args": [[0, 0]], "expect": null, "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "a zero column has no line"},
  {"fn": "multiple", "args": [[2, 1], [-1, 2]], "expect": 1.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "two columns of the same length at right angles: a2 is turned onto a1 itself"},
  {"fn": "multiple", "args": [[2, 1], [-2, 0]], "expect": -0.9, "tol": 1e-09, "units": "", "tag": "sign", "note": "a2 leans away from a1: it is turned onto the far side"},
  {"fn": "multiple", "args": [[2, 1], [4, 4]], "expect": 2.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "a2 is longer than the box allows: the largest multiple that fits"},
  {"fn": "multiple", "args": [[4, 4], [0.1, 0]], "expect": 0.1, "tol": 1e-09, "units": "", "tag": "typical", "note": "a2 is very short: it takes the smallest multiple, and does not vanish"},
  {"fn": "times", "args": [[1.3, 0.7], 0.7], "expect": [0.91, 0.49], "tol": 1e-09, "units": "", "tag": "typical", "note": "0.7 times a1, without a stray last digit"},
  {"fn": "aim", "args": [[1, 0.5], [2.1, 0.7]], "expect": 2.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "the point of the line of a1 nearest to (2.1, 0.7) is 1.96 times a1, and the nearest tenth is 2"},
  {"fn": "aim", "args": [[1, 0.5], [-9, -9]], "expect": -4.0, "tol": 1e-09, "units": "", "tag": "limit-infinity", "note": "far outside, the last multiple that fits: -4"},
  {"fn": "aim", "args": [[0, 0], [1, 1]], "expect": null, "tol": 1e-09, "units": "", "tag": "limit-zero", "note": "a zero column has no line to aim at"},
  {"fn": "slide", "args": [[-1, 0.5], 2, 1, 0], "expect": 1.9, "tol": 1e-09, "units": "", "tag": "sign", "note": "a1 points to the left, so the right arrow key makes the multiple smaller"},
  {"fn": "slide", "args": [[1, 0], 2, 0, 1], "expect": 2, "tol": 1e-09, "units": "", "tag": "typical", "note": "a key at right angles to the line does nothing"},
  {"fn": "slide", "args": [[1, 0], 4, 1, 0], "expect": 4.0, "tol": 1e-09, "units": "", "tag": "typical", "note": "at the last multiple that fits it stays"},
  {"fn": "step", "args": [0.3, 1, 3], "expect": 0.4, "tol": 1e-09, "units": "", "tag": "typical", "note": "from a tenth to the next one"},
  {"fn": "step", "args": [-0.8571, -1, 3], "expect": -0.9, "tol": 1e-09, "units": "", "tag": "sign", "note": "from between two tenths down to the lower one"},
  {"fn": "step", "args": [3, 1, 3], "expect": 3.0, "tol": 1e-09, "units": "", "tag": "limit-infinity", "note": "at the edge it stays"},
  {"fn": "land", "args": [[2, 1], [1, 0.5], [1.03, 0.55]], "expect": [1.0439999999999998, 0.5219999999999999], "tol": 1e-09, "units": "", "tag": "typical", "note": "a drag within 0.1 of the range lands on it"},
  {"fn": "land", "args": [[2, 1], [1, 0.5], [1.03, 0.75]], "expect": [1.0, 0.8], "tol": 1e-09, "units": "", "tag": "typical", "note": "farther away it lands on tenths"},
  {"fn": "land", "args": [[2, 1], [1, 0.5], [4.2, 2.05]], "expect": [4.0, 2.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "outside the box it is brought back to the edge"},
  {"fn": "land", "args": [[1, 0], [1, 1], [-0.26, 9]], "expect": [-0.3, 4.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "rank 2: every place can be reached, so there is nothing to land on"},
  {"fn": "press", "args": [[2, 1], [1, 0.5], [1, 0.6], 1, 0], "expect": [1.1, 0.6], "tol": 1e-09, "units": "", "tag": "typical", "note": "a key takes b to the next tenth"},
  {"fn": "press", "args": [[2, 1], [1, 0.5], [1.1, 0.6], 0, -1], "expect": [1.1, 0.5500000000000002], "tol": 1e-09, "units": "", "tag": "typical", "note": "the range lies on the way: b stops on it"},
  {"fn": "press", "args": [[2, 1], [1, 0.5], [1.1, 0.55], 0, -1], "expect": [1.1, 0.5], "tol": 1e-09, "units": "", "tag": "typical", "note": "from the range it goes on to the next tenth"},
  {"fn": "press", "args": [[2, 1], [1, 0.5], [4, 1], 1, 0], "expect": [4.0, 1.0], "tol": 1e-09, "units": "", "tag": "typical", "note": "at the edge it stays"},
  {"fn": "chord", "args": [[1, 1.5], [-0.5, 1], 3], "expect": [[3.0, -2.5], [0.25, 3.0]], "tol": 1e-09, "units": "", "tag": "typical", "note": "the line through x = (1, 1.5) along the null space, cut off at 3"},
  {"fn": "chord", "args": [[0, 5], [1, 0], 3], "expect": null, "tol": 1e-09, "units": "", "tag": "typical", "note": "a line that passes the square by"},
  {"fn": "reachable", "args": [[-0.4, -0.8], [-2, 1], 3], "expect": [-0.4, -0.8], "tol": 1e-09, "units": "", "tag": "typical", "note": "x can reach the shortest solution"},
  {"fn": "reachable", "args": [[3.2, 1.6], [-0.5, 1], 3], "expect": [3.0, 2.0000000000000004], "tol": 1e-09, "units": "", "tag": "typical", "note": "the shortest is out of reach, and (3, 2) is the nearest one that is not"},
  {"fn": "reachable", "args": [[3.2, 0], null, 3], "expect": null, "tol": 1e-09, "units": "", "tag": "typical", "note": "the only solution is out of reach"},
  {"fn": "reachable", "args": [[3.5, 3.5], [1, -1], 3], "expect": null, "tol": 1e-09, "units": "", "tag": "typical", "note": "a whole line of solutions, and x can reach none"}
]
```

## Misconceptions

- “Two equations in two unknowns have one solution.” What the tool shows instead: with rank 1 the answer depends on b. Off the range the card says "none", on it "a whole line", and "one" appears only when the columns point in different directions.
- “The null space is where Ax lands when it is zero.” What the tool shows instead: the null space is drawn among the inputs, on the left. It is a set of x. Where they land is one point of the right figure, the origin.
- “A small determinant means nearly no solution.” What the tool shows instead: with a₁ = (2, 1) and a₂ = (1.9, 1) the determinant is 0.1 and there is one solution for every b. Move b by one key press and the solution jumps.

## Quiz hooks

The same content is in `rubrics/maths/linear-algebra.json`.

### `range-nullspace`

- L2 looks like: finds a basis of the range and one of the null space of a given matrix by elimination, and gives their dimensions.
- L3 looks like: sketches the inputs and the outputs of a 2 × 2 matrix of rank 1 side by side; explains why any two solutions of Ax = b differ by a step in the null space; predicts for which b there is none.
- L4 looks like: uses the two spaces in a problem that does not name them, such as the states that an input can reach or a circuit with no ground; says why noise hides the rank of a measured matrix, and what to look at instead.
- Missteps:
  - puts the null space among the outputs, as the place where zero lands
  - reads a basis of the range from the reduced matrix, and not from the columns of A
  - finds one solution of Ax = b and forgets to add the null space
  - calls the null space empty when it holds only the zero vector
- Seeds, to be varied and never asked word for word:
  - predict: The second column of a 2 × 2 matrix is turned slowly until it lies on the line of the first: what happens to the set of outputs, and what to the set of inputs that go to zero?
  - explain: Why two different solutions of Ax = b are enough to know that there are infinitely many.
  - limit: Two columns come closer and closer to one line without reaching it: does Ax = b keep its solution, and what happens to it?
  - transfer: Four sensors read i₁ + i₂, i₂ + i₃, i₁ + i₃ and once more i₁ + i₂. Can two different sets of currents give the same readings, can every set of four readings occur, and which space answers which question?

### `rank-nullity`

- L2 looks like: counts the pivots and the free unknowns of a given matrix, and gets one number from the other.
- L3 looks like: explains the sum as each dimension of the input being kept or lost; predicts from the shape alone what a wide matrix has to lose and what a tall one cannot reach.
- L4 looks like: settles a question by the count, without elimination, such as whether one more measurement can help; says why a product of two matrices never has a larger rank than either of them.
- Missteps:
  - adds the two numbers up to the number of rows
  - takes a full set of independent columns to mean that every b is reached, also for a tall matrix
  - counts the zero vector as one dimension
- Seeds, to be varied and never asked word for word:
  - predict: A wide matrix gets one more column: which of the two numbers can change, and by how much?
  - explain: Why a matrix with more columns than rows sends some input other than zero to zero.
  - limit: All columns of a matrix shrink to multiples of one vector: what are the rank and the size of the null space then?
  - transfer: A robot arm has more motors than directions to move in: what does the null space of its matrix mean for the arm, and how large is it at least?

### `linear-systems`

- L2 looks like: solves a system of two or three equations by elimination, and says whether it has one solution, none or infinitely many.
- L3 looks like: tells the case from a sketch of the columns and b; explains why there are never exactly two solutions; predicts how the solution moves as the columns turn toward each other.
- L4 looks like: writes the system for a circuit or a fit, checks that it has one answer before solving it, and says what a nearly singular system does to noise.
- Missteps:
  - expects one solution whenever there are as many equations as unknowns
  - takes a determinant of zero to mean no solution, without looking at b
  - takes a small determinant to mean almost no solution
  - divides by a pivot that can be zero
- Seeds, to be varied and never asked word for word:
  - predict: b is moved a little off the only line that a matrix can reach: how does the number of solutions change?
  - explain: Why Ax = b cannot have exactly two solutions, using the point halfway between them.
  - limit: Two columns of length 1 point almost the same way, and b lies off their line. The angle between them is halved: what happens to the two unknowns, and what signs do they have?
  - transfer: The node voltages of a circuit with no ground are asked for: how many answers are there, and what fixes one?

## Where this shows up

- `linear-systems`: the range says whether *Ax* = *b* has a solution, and the null space says whether it has more than one.
- `rank-nullity`: the same count for any matrix. Kept plus lost is the number of columns.
- `least-squares`: when *b* is off the range, ask for the closest point that *A* reaches. It is where the dashed line on the right ends.
- `orthogonal-complement`: the null space stands at right angles to the rows of *A*, and the shortest solution at right angles to the null space.
- `condition-number`: how far the solution can move when *b* moves, measured against their sizes.
- `nodal-analysis`: a circuit with no ground lets all node voltages rise together and no current changes. That shift is the null space of its matrix.
- `unconstrained-quadratic`: the flat line of a trough is the null space of its matrix.
- `controllability`: the states that an input can reach are the range of a matrix built from *A* and *B*.
- `observability`: a state in the null space of a matrix built from *A* and *C* never shows at the output.
- Later: EE 128: the reachable states and the hidden states of a system are these two spaces.

## Page text

The `<title>` is "range and null space · momentos". `*x*` stands for a variable in italics. On the page a₁ and x₁a₁ are in `--c1`, a₂ and x₂a₂ in `--c2`, b and the words "solution" and "solutions" in `--c3`, "null space" and the "dashed line" of figure 1 in `--c4`.

- Header `Concept:` A matrix mixes its columns. When they point in different directions the mixes fill the plane and every b has one x. When they line up, the outputs fold onto a line and a whole line of inputs goes to zero
- Header `Course:` EECS 127 (range, null space, rank, linear systems), EE 128 (reachable and hidden states)
- Header `Play with:` Drag the two columns, the input x and the target b. Tick the box to keep the columns on one line
- Header `Should click:` Turn one column onto the line of the other: the outputs fold flat, and at that moment a line of inputs appears that all go to the same place
- Title: What a matrix can reach, and what it loses
- Lede: *Ax* is a mix of the columns of *A*: *x₁* steps of *a₁*, then *x₂* steps of *a₂*. With the two in different directions, the mixes reach every point of the plane. Turn *a₂* onto the line of *a₁*, and the plane of outputs folds flat. What happens to the inputs at that moment?
- Caption of `inputs`: The inputs *x*, with dots on a grid of them: *x₁* to the right, *x₂* up. Drag *x*, or focus it and use the arrow keys. With rank 1 the solid line is the null space. When *x* is off it, the dashed line holds the inputs with the same *Ax* as *x*. A ring marks the solution of *Ax* = *b*, a wide band a whole line of them. When the solution lies outside, a small triangle at the edge points to it.
- Caption of `outputs`: The outputs *Ax*, with the same dots after *A*: the first part to the right, the second up. The pale arrows are *x₁a₁* and *x₂a₂*, tip to tail: they end at *Ax*. The gray tint is the range: all of the plane, or a band, or the origin alone. When *b* is off the range, a dashed line joins it to the closest point of the range. Drag *a₁*, *a₂* and *b*, or focus one and use the arrow keys.
- What should click:
  - **A recipe and its result.** *x* is a recipe: *x₁* steps of *a₁*, then *x₂* steps of *a₂*. The pale arrows on the right walk it and end at *Ax*. The equation *Ax* = *b* asks for the recipe that ends at *b*.
  - **Two directions reach everything.** With *a₁* and *a₂* in different directions the walk can end anywhere, so the range is the whole plane. There is only one way to each place. So every *b* has exactly one solution.
  - **Fold the outputs, and the inputs open up.** Press “rank 1”. The dots on the right lie flat on one line now, and that line is the range. At the same moment a line appears on the left. Here *a₂* is 2 *a₁*, so two steps back along *a₁* undo one step along *a₂*. *x* = (−2, 1) goes to 0, and so does every multiple of it. That line is the null space.
  - **Kept and lost add up.** The inputs have two dimensions, one for each column. A dimension is either kept, and counts in the rank, or lost, and counts in the null space. So the two numbers add up to 2, the number of columns, whatever the matrix.
  - **Same output, shifted input.** With the same matrix, move *x* two steps to the left and one step up with the arrow keys. That runs along the dashed line, and *Ax* is back where it was. Two inputs give the same output exactly when they differ by a step in the null space. So one solution of *Ax* = *b*, plus the null space, gives all of them.
  - **No x, one x, or a whole line.** Two equations in two unknowns need not have one solution. With rank 1 it depends on *b*. Off the range no mix of the columns gets there, and there is none. On the range there is a whole line of them. There are never exactly two.
  - **The null space lives on the left.** It is a set of inputs, not the place where they land. They all land on one point of the right figure, the origin.
  - **Nearly on one line.** Untick the box and set *a₁* = (2, 1) and *a₂* = (1.9, 1). The determinant is 0.1, and still every *b* has exactly one solution. For *b* = (2, 1) it is *x* = (1, 0). Move *b* up by 0.1, and it jumps to (−0.9, 2). Columns that nearly line up do not take the solution away. They make it shaky.
  - **Zero, or nearly zero.** With computed numbers a determinant is hardly ever exactly zero. This page takes one smaller than 0.000000001 for zero. For the columns (2, 1) and (1, 0.5000000001) it would say rank 1, and the truth is 2. The columns you can set here never come that close: their smallest determinant other than zero is 0.001.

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

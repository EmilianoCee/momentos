# Plan: Duality: a wall or a price

```json plan
{
  "id": "lagrangian-duality",
  "title": "Duality: a wall or a price",
  "status": "built",
  "kind": "tool",
  "courses": ["EECS 127"],
  "topics": ["lagrangian", "dual-problem", "weak-duality", "strong-duality"],
  "prerequisites": ["optimization-problem", "convex-function", "shadow-price"],
  "size": "M",
  "tool": "maths/optimization/lagrangian-duality.html",
  "checks": "plans/checks/lagrangian-duality.py"
}
```

## Concept

Put a price in place of a limit, and the lowest priced cost is a floor under the true answer: on a bowl the best price lifts it right up to the answer, and a bulge can leave a gap.

## Picture

A delivery drone flies at one steady speed x, in m/s, and takes the power f(x), in W. It takes least at 10 m/s. Hovering takes more, and flying faster takes more and more. It must make at least b m/s: that is the wall. In place of the wall there can be a price λ, in W per m/s: the drone is charged λ for each m/s that is missing to b, and gets λ back for each m/s to spare. The power with this bill added is the priced power L(x, λ) = f(x) + λ(b − x). Its lowest value over all speeds is the floor g(λ). The lowest power that the wall allows is the answer. The pick is the speed with the lowest priced power.

There are two drones. With one way to fly the power curve is one bowl, with 500 W at its best speed of 10 m/s. With two ways to fly the drone has rotors and wings and uses whichever takes less. That is two bowls, with 100 W at 10 m/s and 900 W at 30 m/s. They cross at 30 m/s, and there the curve bulges up. In the code `ways` is the text `"one"` or `"two"`.

Layout, from top to bottom inside `main`: the title, the lede, a `.twin` with figure 1 (`tilt`) on the left and figure 2 (`floors`) on the right, one `.controls` row, a `.bench` with figure 3 (`string`) on the left and the three cards, one above the other, on the right, then the `.notes` section. `.twin` is the tool's own grid: two equal columns with a gap of 28 px, and one column on screens up to 560 px wide. It takes the place of the template's `.pair`, which puts the second figure under the first on screens up to 860 px wide. There the curve would tilt out of sight while the price moves. The tool's own CSS also sets `margin-top: 28px` on the `.bench`, and puts it in one column on screens up to 1000 px wide.

**Common to all figures.** Each `svg` has `role="group"` and an `aria-label`:
- `tilt`: "Power against speed: the power curve, the same curve tilted by the price about a pin at the wall, and the level of its lowest point".
- `floors`: "The floor against the price: a curve that bends down only, under the level line of the answer".
- `string`: "Power against speed, not tilted: a straight line with the slope of the price touches the curve from below, and its height at the wall is the floor".

A label is 16 px italic serif with a 4 px `--surface` outline behind the letters. The place given for a text is the start, the middle or the end of its baseline, as the text says. Labels are drawn after everything else except the transparent handles. No label takes the pointer. Axis numbers and axis titles are 10 px `--mono` in `--ink-3`. On a screen up to 1000 px wide, labels are 21 px and axis numbers and titles 14 px in figures 1 and 2. On a screen up to 560 px wide, labels are 22 px and axis numbers and titles 18 px in figure 3. A curve is a line through its points at every 0.5 of the axis across. Things marked "clipped" are cut off outside the frame of their figure. The wall's handle is a circle of radius 7 px, filled with `--surface` and outlined 2.4 px in `--c4`: it is the pin. The price's handle is a dot of radius 7 px in `--c2`. Over each handle lies a transparent circle of radius 17 px with the template's class `handle`, which takes the focus and the pointer. On a screen up to 1000 px wide its radius is 21 px in figures 1 and 2, and on a screen up to 560 px wide it is 26 px in figure 3. In what follows F = `floor(ways, b, λ)`, A = `answer(ways, b)` and S = `speeds(ways, λ)`.

**Figure 1, `tilt`, viewBox 520 by 420.** Power against speed, tilted by the price. Across: speed from 0 to 50 m/s, at x = 52 + 9 × speed. Up: power from −300 to 1500 W, at y = 320 − 0.2 × power. The frame is x = 52 to 502, y = 20 to 380. In this order:
- Upright lines at 0, 10, 20, 30, 40 and 50 m/s and lines across at −300, 0, 300, 600, 900, 1200 and 1500 W, over the whole frame, 1 px, in `--grid`, and in `--ink-3` for 0 m/s and for 0 W.
- The side that the wall forbids: a rectangle from the left edge of the frame to b, over the whole height of the frame, filled with `--c4` at opacity 0.08.
- The wall: an upright line at b over the whole height of the frame, 2 px, `--c4`.
- Clipped: the power curve `power(ways, x)`, 1.4 px, `--c1`, opacity 0.6.
- Clipped: the priced curve `priced(ways, b, λ, x)`, 2.6 px, `--c2`.
- Clipped: the floor: a line across at F from the first speed of S to the right edge of the frame, 2 px, `--c3`.
- The answer: a line across at A.power from A.speed to the right edge of the frame, 1.4 px, dashed (7 4), `--c1`. It lies over the floor's line, so that its dashes still show when the floor has reached the answer.
- Clipped: a dot of radius 6 px in `--c3` at each speed of S, at the height F.
- When b is below 10: a dot of radius 6 px in `--c1` at (A.speed, A.power).
- The wall's handle at (b, `power(ways, b)`).
- When A.power − F is 0: a dot of radius 4 px in `--c3` at (A.speed, A.power). It lies inside the ring of the pin, or on the answer's dot when b is below 10. So the floor can be seen to arrive.
- Numbers for the speed at y = 398: 0 to 50, every 10, centered. Numbers for the power ending at x = 44, 3 px under their line: "−300", "0", "300", "600", "900", "1200", "1500". "speed, m/s" ends at x = 502, y = 415. "power, W" starts at x = 52, y = 12.
- Labels: "wall" in `--c4`, starting 8 px right of the wall at y = 372. "answer" in `--c1`, ending at x = 498, 8 px above its line. "floor" in `--c3`, ending at x = 498, 24 px under its line, or 12 px above it when F is below −180 W. It is not drawn when F is below −300 W.

**Figure 2, `floors`, viewBox 520 by 420.** The floor against the price, with the same height for the same power as in figure 1, so that the floor and the answer run level from one figure to the other. Across: the price from 0 to 70 W per m/s, at x = 52 + 6.4 × price. Up: as in figure 1. The frame is x = 52 to 500, y = 20 to 380. In this order:
- Upright lines at 0 to 70, every 10, and the same lines across as in figure 1, over the whole frame, 1 px, in `--grid`, and in `--ink-3` for the price 0 and for 0 W.
- Clipped: for each of the steady speeds x = 0, 5, 10 up to 50 m/s a straight line from (0, `priced(ways, b, 0, x)`) to (70, `priced(ways, b, 70, x)`), 1 px, `--c2`, opacity 0.3.
- Clipped: the same line for each speed of S, 1.8 px, `--c2`, opacity 0.8. It touches the floor curve at the price λ.
- The answer: a line across at A.power over the whole width of the frame, 1.4 px, dashed (7 4), `--c1`.
- Clipped: the floor curve `floor(ways, b, price)`, 2.6 px, `--c3`.
- Clipped: a line across at F from the left edge of the frame to λ, 1 px, dotted (2 4), `--c3`.
- Clipped: the distance, when A.power − F is above 0: an upright line at λ from F to A.power, 1.4 px, `--ink-2`.
- The price's handle at λ, at the height F, or at y = 380 when F is below −300 W.
- Numbers for the price at y = 398: 0 to 70, every 10, centered. Numbers for the power as in figure 1. "price, W per m/s" ends at x = 500, y = 415. "power, W" starts at x = 52, y = 12.
- Labels: "answer" in `--c1`, starting at x = 60, 12 px above its line. "floor" in `--c3`, starting at x = 60, 40 px under the height of `floor(ways, b, 0)`. "gap" in `--ink-2`, centered on the line of the distance, 12 px above the answer. It is drawn only when λ is `highest(ways, b).price` and the distance is above 0.

**Figure 3, `string`, viewBox 640 by 352.** The same floor, with the curve left alone and a straight line held under it. Across: speed from 0 to 50 m/s, at x = 56 + 11.2 × speed. Up: power from 0 to 1762.5 W, at y = 302 − 0.16 × power, so that the point where the line touches is in the frame at every price. The frame is x = 56 to 616, y = 20 to 302. In this order:
- Lines across at 0, 300, 600, 900, 1200 and 1500 W over the whole width of the frame, 1 px, in `--grid`, and in `--ink-3` for 0 W.
- The side that the wall forbids and the wall, as in figure 1.
- Clipped: the power curve, 2.6 px, `--c1`.
- Clipped: the line `under(ways, b, λ, x)` from 0 to 50 m/s, 2 px, `--c2`.
- With two ways to fly: the string, a straight line between the points of the power curve at the two speeds of `tie(ways)`, 1.4 px, dashed (7 4), `--c1`. It lies over the line, so that its dashes still show at 40 W per m/s, where the two fall together.
- When b is below 10: a dot of radius 6 px in `--c1` at (A.speed, A.power).
- A dot of radius 5 px in `--c2` at (x, `power(ways, x)`) for each speed x of S, where the line touches the curve.
- Clipped: the floor: a dot of radius 6 px in `--c3` on the wall at the height F.
- The wall's handle at (b, `power(ways, b)`).
- Clipped: the floor's dot once more, with radius 4 px, so that it stays in sight when the floor comes up to the pin.
- Numbers for the speed at y = 320: 0 to 50, every 10, centered. Numbers for the power ending at x = 48, 3 px under their line. "speed, m/s" ends at x = 616, y = 343. "power, W" starts at x = 12, y = 14.
- Labels: "answer" in `--c1`, ending 12 px left of the point (A.speed, A.power) and 10 px above it. When b is below 10 it starts 12 px right of that point and 16 px above it. "floor" in `--c3`, starting 12 px right of the wall and 24 px under the floor's dot. It is not drawn when F is below 160 W.

**How numbers are written.** A whole number has no decimals, every other number has one. b is whole and λ is even, so every speed and every power on the page is a multiple of 0.5. Rounding to the nearest such multiple before writing takes off the last bits of the floating-point result, and nothing else. A number below zero has the sign "−". Everywhere in the text of the page a non-breaking space joins a number and its unit, and a number and "%". In a formula every space is a non-breaking one too, except those before =, ≤, ≥, + and − outside brackets, so that a line can only break before a sign. The letters x, b, λ, L, g, f, p and d of a formula are in italics (`<var>`), without their index, star or exponent. A share of the time is a whole number of per cent, written as `Math.round(100 * share)` and " %", such as "50 %".

**Live lines.** Each caption starts with one line of numbers, 12.5 px `--mono`, above the caption's text.
- Figure 1, in `--c2`: "at 20 W per m/s the drone picks 20 m/s". With two speeds in S: "at 40 W per m/s the drone picks 20 m/s or 40 m/s".
- Figure 2, in `--c3`: "floor 800 W, answer 900 W", with "answer 900 W" in `--c1`.
- Figure 3, in `--c2`: "20 W more for each m/s, and 800 W at the wall", with "800 W at the wall" in `--c3`.

**The three cards,** each with an `h2` and a rule above it. Big lines are 26 px `--serif`, lines of numbers 13 px `--mono`, sentences 15 px `--serif` in `--ink-2`.
- "with the wall": the big line "900 W" in `--c1`, from A.power. A line of numbers "at 30 m/s", from A.speed. A sentence:
  - b above 10: "Of the speeds that the wall allows, the slowest is the cheapest."
  - b is 10: "The wall stands at the cheapest speed of all."
  - b below 10: "The cheapest speed of all is allowed. The wall is not touched."
- "with the price": the big line "800 W" in `--c3`, from F. A line of numbers with x the first speed of S and s = `short(b, x)`: "600 W + 10 m/s × 20 W per m/s", with "600 W" in `--c1`, from `power(ways, x)`, and "20 W per m/s" in `--c2`. When s is below 0 it is "1125 W − 5 m/s × 50 W per m/s", with the size of s after a minus sign. The line breaks only before the "+" or the "−". A sentence:
  - Two speeds in S: "20 m/s and 40 m/s are equally cheap at this price. The bill is for the first."
  - s above 0: "The drone picks 20 m/s. That is 10 m/s too slow."
  - s is 0: "The drone picks 30 m/s by itself. It needs no wall."
  - s below 0: "The drone picks 35 m/s. That is 5 m/s more than it must."
- "between them": the big line "100 W" in `--ink`, from A.power − F. A sentence, with H = `highest(ways, b)`:
  - λ below H.price: "A higher price lifts the floor."
  - λ above H.price: "A lower price lifts the floor."
  - λ equal to H.price and the difference 0: "The floor meets the answer. There is no gap."
  - λ equal to H.price and the difference above 0, with M = `mix(ways, b)`: "No price lifts the floor higher: this is the gap. A mix of two speeds closes it. With 50 % of the time at 40 m/s and the rest at 20 m/s the drone makes 30 m/s and takes 700 W on average."

**Steady heights.** Each live line, and each line and sentence of the cards, always takes the height of its longest version, so that nothing moves under the pointer when a line breaks. For this the text shares one grid cell with unseen copies of its longest versions, with `aria-hidden="true"` and `visibility: hidden`. The copies are:
- Figure 1: "at 40 W per m/s the drone picks 20 m/s or 40 m/s".
- Figure 2: "floor −1144.5 W, answer 100 W".
- Figure 3: "58 W more for each m/s, and −1144.5 W at the wall".
- "with the wall", the sentence: the first and the third version.
- "with the price", the line of numbers: "1120.5 W − 38.5 m/s × 42 W per m/s". The sentence: the first version.
- "between them", the sentence: "No price lifts the floor higher: this is the gap. A mix of two speeds closes it. With 95 % of the time at 40 m/s and the rest at 20 m/s the drone makes 39 m/s and takes 1060 W on average."

**Colored words.** In the lede, in the captions and in the paragraphs of "What should click", but not in their bold headings, the words "power" and "answer" are in `--c1`, "price" and "prices" in `--c2`, "floor" in `--c3`, "wall" and "pin" in `--c4`. No other form of these words is colored, and the list "Where this shows up" stays plain.

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| the power, and the answer | f, W | `--c1` |
| the price, and the power with the price added | λ, L | `--c2` |
| the floor | g | `--c3` |
| the wall | b | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| wall | draggable handle in figure 1, and the same in figure 3 | b, the least speed, in m/s | 2 to 40 | 1 | 30 | right and up: 1 more; left and down: 1 less; Page Up and Page Down: 5 more and 5 less; Home: 2; End: 40 |
| price | draggable handle in figure 2 | λ, in W per m/s | 0 to 70 | 2 | 20 | right and up: 2 more; left and down: 2 less; Page Up and Page Down: 10 more and 10 less; Home: 0; End: 70 |
| one way to fly, two ways to fly | two buttons, one of them pressed | `ways` | one, two | | one | Tab, Enter, Space |
| best price | button | sets λ to `highest(ways, b).price` | | | | Enter, Space |
| reset | button | | | | | Enter, Space |

- The `.controls` row holds, from left to right: "one way to fly", "two ways to fly", "best price", "reset". The first two have `aria-pressed`, and the template's own style shows which one is pressed.
- Dragging the wall's handle sets b to the speed under the pointer, in figure 1 (X − 52)/9 and in figure 3 (X − 56)/11.2, and the handle slides along the power curve. Dragging the price's handle sets λ to the price under the pointer, (X − 52)/6.4, and the handle slides along the floor curve. Only the place across counts. Every value is rounded to its step and held in its range.
- Pressing a handle without moving the pointer changes no value, so that a click can give it the focus. Only the first button drags. A drag ends when the button is up, also when the page never saw it go up.
- On a touch screen a finger on a handle drags it, and a finger anywhere else on a figure scrolls the page. For this the tool's CSS sets `touch-action: manipulation` on the figures, and each handle prevents the default of `touchstart`, with a listener that is not passive.
- Each handle has `role="slider"`, `tabindex="0"`, `aria-valuemin`, `aria-valuemax` and `aria-valuenow`. The wall's handles have `aria-label` "Wall, the least speed" and `aria-valuetext` such as "30 meters per second". The price's handle has `aria-label` "Price" and `aria-valuetext` such as "20 watts per meter per second, floor 800 watts".
- What moves when each control changes: the wall moves its line and the pin, and above 10 m/s also the answer. It moves the priced curve up or down, so that it goes through the new pin, and tilts the floor curve about its start at the price 0. The price tilts the priced curve in figure 1, moves the dot along the floor curve in figure 2 and turns the line in figure 3. The power curve, the answer and the floor curve stay. The two buttons change the power curve and all that follows from it, and keep b and λ.
- Best price: when λ is that price already, nothing is redrawn.
- Reset: one way to fly, b = 30, λ = 20. When that is the state already, nothing is redrawn.
- Motion: nothing animates, so `prefers-reduced-motion` changes nothing. The page redraws at once when the state changes, and only then, with no `requestAnimationFrame`.
- From the console: `window.TOOL.state` is the object `{ ways, b, price }`, and `window.TOOL.set({ … })` changes the fields it is given and redraws.
- The one thing that should click: raise the price and the curve tilts about the pin until the pin is its lowest point. Then the floor has reached the answer. Switch to two ways to fly and the pin sits on a bulge: no tilt makes it the lowest point, and 200 W are left.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. `ways` is `"one"` or `"two"`, b a speed in m/s, `price` in W per m/s, x a speed in m/s. `MATHS` also carries the table `WAYS = { one: [[10, 500, 1]], two: [[10, 100, 2], [30, 900, 2]] }`: for each bowl its best speed in m/s, its least power in W and its bend in W per (m/s)². Two powers count as equal when they differ by less than 10⁻⁷ W. That margin is the constant `EPS` in the block, and it is the only approximation in it.

### `power(ways, x)`

- Returns: the power in W: the least of best power + bend · (x − best speed)² over the bowls of `WAYS[ways]`.
- Valid for: any x.
- Approximation: none. The bowls themselves are a model of a drone, not a measurement.

### `priced(ways, b, price, x)`

- Returns: `power(ways, x)` + price · (b − x), in W.
- Sign convention: a speed below b is charged, a speed above b gets something back.
- Valid for: any x and any price.
- Approximation: none.

### `short(b, x)`

- Returns: b − x, in m/s: how much speed is missing.
- Sign convention: above zero is too slow, below zero is speed to spare.
- Valid for: any b and x.
- Approximation: none.

### `speeds(ways, price)`

- Returns: the list of the speeds with the lowest priced power, in rising order, in m/s: one speed, or two when two bowls tie. It does not depend on b.
- How: a bowl [s, e, k] tilted by the price has its lowest point at s + price/(2k), and there power − price · x is e − price · s − price²/(4k). Keep the speeds of the bowls whose value is within EPS of the lowest.
- Why it is enough to look at each bowl alone: the power curve is the lower of the bowls, so its lowest priced point is the lowest of theirs.
- Valid for: any price.
- Approximation: the margin EPS.

### `floor(ways, b, price)`

- Returns: the lowest priced power over all speeds, in W: price · b plus the lowest of the values e − price · s − price²/(4k).
- Sign convention: only for prices of 0 or more is it sure to be a floor under the answer.
- Valid for: any price.
- Approximation: none.

### `answer(ways, b)`

- Returns: `{ speed, power }`: the lowest power over the speeds of b or more, in m/s and W, and the speed that has it.
- How: compare b itself and the best speed of each bowl that is b or more. Take the lowest power, and of equal ones the slowest speed.
- Valid for: any b of 0 or more.
- Approximation: the margin EPS.

### `tie(ways)`

- Returns: `{ price, speeds }`: the price at which the two bowls tie, in W per m/s, and the two speeds of `speeds(ways, price)`. `null` with one bowl.
- Formula: with bowls of the same bend the price is the difference of their least powers over the difference of their best speeds.
- Valid for: one bowl, or two of the same bend.
- Approximation: none.

### `highest(ways, b)`

- Returns: `{ price, floor }`: the price of 0 or more with the highest floor, in W per m/s and W.
- How: compare `floor` at the price 0, at 2k(b − s) for each bowl [s, e, k] when that is above 0, and at the price of `tie(ways)` when there is one. Take the highest floor, and of equal ones the lowest price.
- Why these are enough: on each side of the price of the tie the floor curve is one parabola that bends down, and the top of that parabola is at the price where the picked speed is b.
- Valid for: any b of 0 or more.
- Approximation: the margin EPS.

### `mix(ways, b)`

- Returns: `{ slow, fast, share, power }`: the two speeds of `tie(ways)` in m/s, the share of the time at the fast one that makes b on average, (b − slow)/(fast − slow), and the average power in W. `null` when there is no tie, or when b is not strictly between the two speeds.
- Why it is right: the average power of any mix lies on the straight line between its two points of the power curve, and the lowest such line over b is the one that touches the curve twice.
- Valid for: any b of 0 or more.
- Approximation: none.

### `under(ways, b, price, x)`

- Returns: `floor(ways, b, price)` + price · (x − b), in W: the height at the speed x of the straight line with the slope `price` that touches the power curve from below. At x = b it is the floor.
- Valid for: any x and any price.
- Approximation: none.

## Check cases

Computed by `plans/checks/lagrangian-duality.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "power", "args": ["one", 30], "expect": 900, "tol": 1e-09, "units": "W", "tag": "typical", "note": "one way to fly, 30 m/s"},
  {"fn": "power", "args": ["one", 0], "expect": 600, "tol": 1e-09, "units": "W", "tag": "other", "note": "one way to fly, hovering on the spot"},
  {"fn": "power", "args": ["two", 20], "expect": 300, "tol": 1e-09, "units": "W", "tag": "typical", "note": "two ways to fly, 20 m/s: on the rotors"},
  {"fn": "power", "args": ["two", 40], "expect": 1100, "tol": 1e-09, "units": "W", "tag": "typical", "note": "two ways to fly, 40 m/s: on the wings"},
  {"fn": "power", "args": ["two", 28], "expect": 748, "tol": 1e-09, "units": "W", "tag": "other", "note": "two ways to fly, 28 m/s: still on the rotors"},
  {"fn": "power", "args": ["two", 30], "expect": 900, "tol": 1e-09, "units": "W", "tag": "other", "note": "two ways to fly, 30 m/s: both ways take the same"},
  {"fn": "priced", "args": ["one", 30, 20, 20], "expect": 800, "tol": 1e-09, "units": "W", "tag": "typical", "note": "20 m/s where 30 are asked for, at 20 W per m/s: 600 W of power and 200 W for the 10 m/s that are missing"},
  {"fn": "priced", "args": ["one", 30, 20, 30], "expect": 900, "tol": 1e-09, "units": "W", "tag": "other", "note": "at the wall itself the price changes nothing: 900 W"},
  {"fn": "priced", "args": ["one", 30, 20, 40], "expect": 1200, "tol": 1e-09, "units": "W", "tag": "sign", "note": "10 m/s to spare earn 200 W: 1400 W of power become 1200 W"},
  {"fn": "priced", "args": ["two", 30, 40, 40], "expect": 700, "tol": 1e-09, "units": "W", "tag": "other", "note": "two ways, 10 m/s to spare at 40 W per m/s: 1100 W of power become 700 W"},
  {"fn": "short", "args": [30, 20], "expect": 10, "tol": 1e-09, "units": "m/s", "tag": "typical", "note": "10 m/s too slow"},
  {"fn": "short", "args": [30, 35], "expect": -5, "tol": 1e-09, "units": "m/s", "tag": "sign", "note": "5 m/s to spare come out below zero"},
  {"fn": "speeds", "args": ["one", 20], "expect": [20], "tol": 1e-09, "units": "m/s", "tag": "typical", "note": "one way, 20 W per m/s: the drone picks 20 m/s"},
  {"fn": "speeds", "args": ["one", 0], "expect": [10], "tol": 1e-09, "units": "m/s", "tag": "limit-zero", "note": "no price: the cheapest speed of all, 10 m/s"},
  {"fn": "speeds", "args": ["two", 39], "expect": [19.75], "tol": 1e-09, "units": "m/s", "tag": "other", "note": "two ways, just below the price of the jump: on the rotors"},
  {"fn": "speeds", "args": ["two", 40], "expect": [20, 40], "tol": 1e-09, "units": "m/s", "tag": "typical", "note": "two ways, 40 W per m/s: 20 m/s and 40 m/s are equally cheap"},
  {"fn": "speeds", "args": ["two", 41], "expect": [40.25], "tol": 1e-09, "units": "m/s", "tag": "other", "note": "two ways, just above the price of the jump: on the wings"},
  {"fn": "floor", "args": ["one", 30, 20], "expect": 800, "tol": 1e-09, "units": "W", "tag": "typical", "note": "the lowest priced power at 20 W per m/s, 100 W below the answer"},
  {"fn": "floor", "args": ["one", 30, 40], "expect": 900, "tol": 1e-09, "units": "W", "tag": "typical", "note": "at 40 W per m/s the floor meets the answer"},
  {"fn": "floor", "args": ["one", 30, 0], "expect": 500, "tol": 1e-09, "units": "W", "tag": "limit-zero", "note": "no price: the floor is the least power of all, 500 W"},
  {"fn": "floor", "args": ["one", 30, 1000], "expect": -229500, "tol": 1e-09, "units": "W", "tag": "limit-infinity", "note": "a far too high price: a floor far below zero, true and useless"},
  {"fn": "floor", "args": ["two", 30, 40], "expect": 700, "tol": 1e-09, "units": "W", "tag": "typical", "note": "two ways, at the price of the jump"},
  {"fn": "floor", "args": ["two", 2, 58], "expect": -1144.5, "tol": 1e-09, "units": "W", "tag": "other", "note": "two ways, at least 2 m/s, 58 W per m/s: the drone picks 44.5 m/s, on the wings"},
  {"fn": "floor", "args": ["one", 2, -10], "expect": 555, "tol": 1e-09, "units": "W", "tag": "sign", "note": "a price below zero: 555 W lies above the answer of 500 W, so it is no floor"},
  {"fn": "answer", "args": ["one", 30], "expect": {"speed": 30, "power": 900}, "tol": 1e-09, "units": "m/s and W", "tag": "typical", "note": "at least 30 m/s: the slowest speed allowed is the cheapest"},
  {"fn": "answer", "args": ["one", 5], "expect": {"speed": 10, "power": 500}, "tol": 1e-09, "units": "m/s and W", "tag": "other", "note": "at least 5 m/s: the wall is not touched"},
  {"fn": "answer", "args": ["two", 30], "expect": {"speed": 30, "power": 900}, "tol": 1e-09, "units": "m/s and W", "tag": "other", "note": "two ways, at least 30 m/s: the same 900 W"},
  {"fn": "answer", "args": ["two", 5], "expect": {"speed": 10, "power": 100}, "tol": 1e-09, "units": "m/s and W", "tag": "other", "note": "two ways, at least 5 m/s: the wall is not touched"},
  {"fn": "answer", "args": ["two", 25], "expect": {"speed": 25, "power": 550}, "tol": 1e-09, "units": "m/s and W", "tag": "other", "note": "two ways, at least 25 m/s: the slowest speed allowed is the cheapest"},
  {"fn": "answer", "args": ["two", 35], "expect": {"speed": 35, "power": 950}, "tol": 1e-09, "units": "m/s and W", "tag": "other", "note": "two ways, at least 35 m/s: on the wings"},
  {"fn": "tie", "args": ["one"], "expect": null, "tol": 1e-09, "units": "", "tag": "other", "note": "one way: every price picks one speed"},
  {"fn": "tie", "args": ["two"], "expect": {"price": 40, "speeds": [20, 40]}, "tol": 1e-09, "units": "W per m/s and m/s", "tag": "typical", "note": "two ways: the price at which the drone jumps, and the speeds on both sides"},
  {"fn": "highest", "args": ["one", 30], "expect": {"price": 40, "floor": 900}, "tol": 1e-09, "units": "W per m/s and W", "tag": "typical", "note": "one way: the highest floor is the answer, 900 W"},
  {"fn": "highest", "args": ["one", 5], "expect": {"price": 0, "floor": 500}, "tol": 1e-09, "units": "W per m/s and W", "tag": "limit-zero", "note": "a wall that is not touched has the best price 0"},
  {"fn": "highest", "args": ["two", 30], "expect": {"price": 40, "floor": 700}, "tol": 1e-09, "units": "W per m/s and W", "tag": "breaks", "note": "two ways: the highest floor is 700 W and the answer is 900 W. No price does the work of the wall"},
  {"fn": "highest", "args": ["two", 15], "expect": {"price": 20, "floor": 150}, "tol": 1e-09, "units": "W per m/s and W", "tag": "other", "note": "two ways, a wall below 20 m/s: no gap"},
  {"fn": "highest", "args": ["two", 40], "expect": {"price": 40, "floor": 1100}, "tol": 1e-09, "units": "W per m/s and W", "tag": "other", "note": "two ways, a wall at 40 m/s: the gap has just closed"},
  {"fn": "highest", "args": ["two", 5], "expect": {"price": 0, "floor": 100}, "tol": 1e-09, "units": "W per m/s and W", "tag": "other", "note": "two ways, a wall that is not touched: the best price is 0"},
  {"fn": "highest", "args": ["two", 25], "expect": {"price": 40, "floor": 500}, "tol": 1e-09, "units": "W per m/s and W", "tag": "other", "note": "two ways, a wall at 25 m/s: the highest floor is 500 W and the answer is 550 W"},
  {"fn": "highest", "args": ["two", 35], "expect": {"price": 40, "floor": 900}, "tol": 1e-09, "units": "W per m/s and W", "tag": "other", "note": "two ways, a wall at 35 m/s: the highest floor is 900 W and the answer is 950 W"},
  {"fn": "mix", "args": ["two", 30], "expect": {"slow": 20, "fast": 40, "share": 0.5, "power": 700}, "tol": 1e-09, "units": "m/s, share of the time, W", "tag": "typical", "note": "half of the time at each speed: 30 m/s and 700 W on average"},
  {"fn": "mix", "args": ["two", 25], "expect": {"slow": 20, "fast": 40, "share": 0.25, "power": 500}, "tol": 1e-09, "units": "m/s, share of the time, W", "tag": "other", "note": "a quarter of the time at 40 m/s: 25 m/s and 500 W on average"},
  {"fn": "mix", "args": ["one", 30], "expect": null, "tol": 1e-09, "units": "", "tag": "other", "note": "one way: no mix beats one steady speed"},
  {"fn": "mix", "args": ["two", 20], "expect": null, "tol": 1e-09, "units": "", "tag": "other", "note": "two ways, a wall at 20 m/s: the drone flies there steadily"},
  {"fn": "under", "args": ["one", 30, 20, 20], "expect": 600, "tol": 1e-09, "units": "W", "tag": "typical", "note": "the line of slope 20 touches the power curve at 20 m/s, 600 W"},
  {"fn": "under", "args": ["one", 30, 20, 30], "expect": 800, "tol": 1e-09, "units": "W", "tag": "typical", "note": "its height at the wall is the floor, 800 W"},
  {"fn": "under", "args": ["two", 30, 40, 20], "expect": 300, "tol": 1e-09, "units": "W", "tag": "other", "note": "two ways, the line of slope 40 touches the power curve at 20 m/s, 300 W"}
]
```

## Misconceptions

- "The lowest point of the Lagrangian is the answer." What the tool shows instead: at 20 W per m/s the drone picks 20 m/s, 10 m/s too slow, and the floor is 800 W. The answer is 900 W.
- "Where the slope of the Lagrangian is zero, there is its lowest point." What the tool shows instead: with two ways to fly, the wall at 25 m/s and 60 W per m/s the tilted curve is level at the pin, and its lowest point is at 45 m/s, 400 W further down.
- "The higher the price, the better the bound." What the tool shows instead: past 40 W per m/s the drone flies faster than it must, the bill pays it back, and the floor comes down again.
- "A penalty is only paid for breaking the limit." What the tool shows instead: speed to spare earns something back, so the tilted curve lies below the power curve on the allowed side.
- "The floor needs a bowl." What the tool shows instead: with two ways to fly every floor is still at most the answer. Only the gap is new.
- "With the right price you can steer to any speed." What the tool shows instead: with two ways to fly no price makes the drone pick a speed between 20 and 40 m/s. It jumps.
- "A bulge in the cost always leaves a gap." What the tool shows instead: with two ways to fly and the wall at 15 m/s there is no gap. The line of the best price stays under the whole curve.
- "When the cost bulges, the dual problem has false tops too." What the tool shows instead: the power curve bulges up, and the floor curve still bends down only.

## Quiz hooks

The same content is in `rubrics/maths/optimization.json`.

### `lagrangian`

- L2 looks like: writes the Lagrangian of a small problem with the right signs and one price for each limit, and minimizes it over x at given prices.
- L3 looks like: explains with a sketch how the price tilts the cost about the points where the limit just holds; predicts which way the lowest point moves when the price rises; says why the price must not be negative.
- L4 looks like: decides for a problem in words which limits to price and which to keep; gives each price its unit and its meaning; says when no price makes the wanted point the lowest one.
- Missteps:
  - writes the limit the wrong way round, so that breaking it earns something
  - takes the price for a penalty that is zero inside the allowed region, although staying inside earns something
  - takes the lowest point of the Lagrangian at any price for the answer
  - allows a negative price on an inequality, or insists on a positive one for an equation
- Seeds, to be varied and never asked word for word:
  - predict: the limit is broken at the lowest point of the Lagrangian, and its price is doubled: which way does that point move, and can the limit be broken by more than before?
  - explain: why every priced curve goes through the same point at the edge of the allowed region, whatever the price.
  - limit: the price of a limit goes to zero, and then to very large values: what does the priced problem care about at each end?
  - transfer: a design program returns the amplifier with the least value of power minus c times gain, for any number c that you type in: how do you use it to find the least power with a gain of at least 100, what is the unit of c, and when will no c do?

### `dual-problem`

- L2 looks like: computes the floor as a function of the prices by minimizing over x, finds the prices where it is minus infinity and turns that into limits on the prices, and then finds the highest floor.
- L3 looks like: sketches the floor against the price as the lowest of many straight lines; explains why it bends down only, also for a cost with bulges; reads from its slope whether the limit is broken.
- L4 looks like: uses the dual to pick the easier of two problems, such as one price in place of thousands of variables; finds the best point from the best price, and says when that fails because several points are equally cheap.
- Missteps:
  - for a minimum problem, maximizes over x or minimizes over the prices
  - skips the case minus infinity, and loses the limits on the prices that come from it
  - says that the floor bends up because the cost is a bowl
  - forgets that the prices of inequalities must not be negative when looking for the highest floor
  - expects one price for each variable, although there is one for each limit
- Seeds, to be varied and never asked word for word:
  - predict: at the present price, which is above zero, every point that the priced problem can pick has room to spare: is the best price higher or lower, and how do you know without computing another floor?
  - explain: why the floor as a function of the price has no false tops, even when the cost has several dips.
  - limit: the cost and the one limit are straight lines in x, and x may be any number: for which prices is the floor finite, and what becomes of the other prices in the dual problem?
  - transfer: a hundred machines share one supply of cooling water, each gains less from every further liter, and nobody knows all the machines: how can one number, sent to every operator, steer them to the best total?

### `weak-duality`

- L2 looks like: computes a floor from given prices and a cost from an allowed point, checks the signs of the prices and that the point is allowed, and writes down the interval that holds the answer.
- L3 looks like: explains it with the picture: the best allowed point is still there when prices replace the walls, and the prices can only lower its cost. Says that no bowl is needed.
- L4 looks like: uses it as a certificate: stops a search when the two numbers are close enough, proves that a guess is best, or shows from floors that rise without end that no point is allowed.
- Missteps:
  - thinks that it needs a convex problem
  - takes the cost of a point that breaks a limit for an upper bound
  - keeps the floor when the problem is a maximum, where prices give a ceiling
  - sees a distance between one floor and one allowed point and concludes that strong duality fails
- Seeds, to be varied and never asked word for word:
  - predict: you have an allowed point that costs 12 and a floor of 11. Somebody offers an allowed point that costs 10.5: what do you answer?
  - explain: why a floor computed from a price that is far too high is still true.
  - limit: as the prices grow the floors rise without end: what does that say about the allowed points?
  - transfer: a route planner returns a tour of 100 km after a minute of searching: what could it add, so that you know the tour is within 5 km of the shortest without trying them all?

### `strong-duality`

- L2 looks like: computes the answer and the highest floor of a small problem and compares them; or shows that the problem is convex and finds a point with room to spare inside its curved limits.
- L3 looks like: shows with a sketch why a bowl whose bottom is cut off by the wall has a straight line that touches it at the wall and stays below it, and why a bulge need not; measures the gap from the line that touches twice.
- L4 looks like: says what a zero gap buys: a check for a guessed point, the price as the slope of the answer, a second problem to solve instead. Knows the exceptions: a convex problem with a gap because there is no room to spare, and a problem that is not convex and has none.
- Missteps:
  - says that every convex problem has no gap
  - says that a problem that is not convex always has a gap
  - takes a point with room to spare as necessary, although it is only enough
  - asks for room to spare in straight limits too
  - compares the answer with the floor at some price instead of the highest floor
- Seeds, to be varied and never asked word for word:
  - predict: a wall keeps you away from the bottom of a bowl, so the best point stands at the wall, and there is no gap. Far behind the wall, among the forbidden points, the cost is now pressed down into a deeper and deeper dip: what happens to the answer, and when does a gap open?
  - explain: why a straight line that touches the cost at the wall, stays below it everywhere, and does not rise toward the forbidden side proves that there is no gap.
  - limit: only the points left of a wall are allowed, and one straight line that falls to the right touches the cost from below at two points. The wall moves from the first to the second: how does the gap begin, grow and end?
  - transfer: a colleague sends a plan and calls it the cheapest there is, and says for each limit what one more unit of it would save: how do you check the claim without solving the problem again, and how can the check fail although the claim is right?

## Where this shows up

- `kkt-conditions`: with no gap, the best price makes the tilted curve level at the best speed that the wall allows. So the slope of the power there equals the best price: two pushes in balance.
- `complementary-slackness`: with no gap either the best speed stands right at the wall, or the best price is zero.
- `shadow-price`: with no gap the best price is how fast the answer climbs when the wall moves up.
- `slaters-condition`: a straight wall and a bowl leave no gap. When the limit is a bowl too, such as x² − 4 ≤ 0, one allowed point with room to spare is enough.
- `convex-hull`: take two ways to fly, slide the wall up from 10 m/s and press "best price" at each stop. In the third figure the floor then runs along the power curve, and along the string where the curve bulges. That is the lower edge of the hull of the curve.
- `minimax-inequality`: name the price first and let the drone answer, or the other way round. Whoever moves second does no worse.
- `fenchel-conjugate`: for each slope one straight line pushed up from below, as in the third figure.
- `lp-duality`: the same with a profit to be made large. There the prices give a ceiling in place of a floor.
- `penalty-constraint-equivalence`: a cap on the size of x, or a price on it. On a bowl the two give the same answers.
- Later: CS 170: in a game where one side wins what the other loses, a gap can open when each must commit to one move. Mixing moves closes it.

## Page text

The `<title>` is "duality: a wall or a price · momentos".

- Header `Concept:` Put a price in place of a limit, and the lowest priced cost is a floor under the true answer. On a bowl the floor can reach the answer, a bulge can leave a gap
- Header `Course:` EECS 127 (Lagrangian, dual function, weak and strong duality)
- Header `Play with:` Drag the wall, drag the price, switch from one way to fly to two
- Header `Should click:` The price tilts the power curve about a pin at the wall. When some tilt makes the pin the lowest point there is no gap, and on a bulge no tilt does
- Title: Duality: a wall or a price
- Lede: A drone takes the least **power** at 10 m/s. Hovering takes more, and flying faster takes more and more. It must make at least a certain speed: that is a **wall**, and the least power that it allows is the **answer**. Now take the wall away. Put a **price** on each m/s that is missing, and pay it back for each m/s to spare. What the cheapest flight costs then, bill included, is a **floor** under the answer. How high can you lift the floor?
- Caption of `tilt`: The thin curve is the power: a bowl. With two ways to fly, on rotors or on wings, it is the lower of two bowls. The thick curve is the power with the price added: a charge for each m/s below the wall, and watts back for each m/s above it. The price tilts the curve about the pin at the wall, because there it changes nothing. A tilted parabola is the same parabola, moved. So with one way to fly the thick curve seems to slide. The drone picks the speed where the thick curve is lowest, and the height there is the floor. Drag the pin to move the wall, or focus it and use the arrow keys. The price is the dot in the next figure.
- Caption of `floors`: The floor for every price. Each thin line is the power with the price added at one steady speed. It starts at the power alone, and its slope is the speed that is missing: it climbs when that speed is too slow, and falls when it is faster than it must be. At each price the floor is the lowest of all such lines. The line of a speed that is picked now is drawn stronger. When the floor lies lower than the figure shows, the dot waits at the lower edge. Drag the dot to change the price, or focus it and use the arrow keys.
- Caption of `string`: The same floor without the tilt. Leave the power curve alone and push a straight line up from below until it touches. Its slope is the price. It is the level line of the floor in the first figure with the tilt taken out, so it touches at the speed the drone picks. From there to the wall it climbs or falls by the bill, so its height at the wall is the floor. With two ways to fly, the dashed string shows what a mix of 20 m/s and 40 m/s takes on average. Drag the pin.
- What should click:
  - **A wall or a price.** A wall forbids a speed. A price only charges for it, and pays back for speed to spare. Why pay back? Because then the bill is one straight line in the speed, and all it does is tilt the power curve. The power with the price added is called the Lagrangian. Right at the wall nothing is missing and nothing is to spare, so no price moves that point. That is the pin.
  - **Every price of zero or more gives a floor.** The thick curve always goes through the pin, so its lowest point is never above the pin. With the wall at 10 m/s or more the pin is the answer. Without the picture, and for every wall: the best speed that the wall allows is still there when the price takes the wall's place. It is not too slow, so such a price never makes it more expensive, and the cheapest flight costs at most the answer. This is weak duality, and it needs no bowl. The power at any allowed speed is a ceiling over the answer. So one allowed speed and one price trap the answer between two numbers.
  - **A price below zero spoils it.** It charges for speed to spare, and that can lift the lowest point above the answer. With one way to fly and the wall at 2 m/s, a price of −10 W per m/s gives 555 W, and the answer is 500 W. That is why the price in the second figure stops at zero.
  - **Look for the highest floor.** While the price is too low the drone flies too slowly, and a higher price lifts the floor. When the price is too high it flies faster than it must, and a lower price lifts the floor. The search for the best price is called the dual problem. It has no false tops. At each price the floor is the lowest of many straight lines, one for each speed. As the price rises, another line becomes the lowest only if it climbs less. So the floor curve only bends down, whatever the power curve looks like.
  - **On a bowl the price does the work of the wall.** Take one way to fly and the wall at 30 m/s. At that speed the power climbs by 40 W for each m/s. A price of 40 W per m/s just balances that, so the tilted curve is level at the pin. A tilted bowl is still a bowl, so its level point is its lowest point. The drone picks 30 m/s by itself, and the floor meets the answer at 900 W. This is strong duality. In the third figure the line of that price touches the curve right at the wall.
  - **On a bulge it cannot.** Take two ways to fly and the wall at 30 m/s. The pin sits where the drone changes from rotors to wings, and there the curve bulges up. Tilt as you like: something beside the pin is always lower. At 40 W per m/s the drone jumps from 20 to 40 m/s, past the wall. The highest floor is 700 W and the answer is 900 W. The 200 W between them are the duality gap. In the third figure no line can touch the curve at the wall and stay under all of it. The best line touches at 20 and at 40 m/s and passes 200 W under the pin.
  - **What the gap is worth.** Let the same drone fly half of the time at 20 m/s and half of the time at 40 m/s. On average it makes 30 m/s and takes 700 W, exactly the highest floor. So the gap is what it costs to have to keep one steady speed. On a bowl a mix never takes less than the steady speed between, and there is no gap.
  - **The whole curve counts.** With two ways to fly there is a gap for every wall between 20 and 40 m/s, and for no other. Put the wall at 25 m/s and the price at 60 W per m/s. The tilted curve is level at the pin, and the pin is lower than everything near it. But 45 m/s is lower still, so this floor lies 400 W under the answer. A slope of zero is not enough. The best price, 40 W per m/s, leaves a gap of 50 W.
  - **By hand.** One way to fly, the wall at 30 m/s. With the speed x in m/s, the price λ in W per m/s and powers in W, the thick curve is the Lagrangian L = 500 + (x − 10)² + λ(30 − x). First hold the price. L is a bowl in x, so its lowest point is where the slope 2(x − 10) − λ is zero: x = 10 + λ/2. Put that back in and x is gone, which leaves the floor: g(λ) = 500 + 20λ − λ²/4. Now look for the highest floor among the prices of zero or more. The slope 20 − λ/2 is zero at λ = 40, and g(40) = 900. The speed at that price is x = 10 + 40/2 = 30. It is allowed and takes 900 W, exactly the floor, so nothing allowed can take less. With the wall at 5 m/s the slope is −5 − λ/2, which is zero only at a price below zero. That price does not count, and the best price is zero.
  - **By hand, with a gap.** With two ways to fly the power is the lower of 100 + 2(x − 10)² and 900 + 2(x − 30)². With the wall at 30 m/s each bowl gives a floor of its own, 100 + 20λ − λ²/8 and 900 − λ²/8, and the lower one counts. Up to λ = 40 that is the first, which climbs. From there on it is the second, which falls. So the highest floor is at λ = 40: 700 W.
  - **Some floors are minus infinity.** Here every price has a lowest point, because the bowls bend up. A power that climbs in a straight line is different. Say it is 5 W for each m/s, no speed is below zero and the wall stands at 30 m/s: L = 5x + λ(30 − x) = 30λ + (5 − λ)x. At a price above 5 W per m/s every further m/s earns more than it takes, and L falls without end. Such a floor is minus infinity and worth nothing, so those prices are ruled out. The dual problem then has an extra limit, λ ≤ 5 W per m/s. Up to that price nothing beats standing still, and the floor is 30λ. So the highest floor is 150 W, and that is the answer.
  - **In the course's letters.** The power is f₀(x) and the wall at b is f₁(x) = b − x ≤ 0. The power with the price added is L(x, λ) = f₀(x) + λ f₁(x). The floor is the dual function, g(λ) = min L(x, λ) over all x. The answer is p* = min f₀(x) over the allowed x, and the highest floor is d* = max g(λ) over λ ≥ 0. Weak duality says d* ≤ p*, strong duality says d* = p*, and the gap is p* − d*. A bowl is called convex. A curve that only bends down is called concave, and g always is. Several limits get one price each, and the price of an equation may have either sign. With a curved limit every point where f₁(x) = 0 is a pin. Books often draw the third figure with b − x across: the same picture, mirrored.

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

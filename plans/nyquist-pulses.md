# Plan: Pulses that leave each other alone

```json plan
{
  "id": "nyquist-pulses",
  "title": "Pulses that leave each other alone",
  "status": "built",
  "kind": "tool",
  "courses": ["EE 121"],
  "topics": ["nyquist-criterion", "raised-cosine", "intersymbol-interference", "eye-diagram"],
  "prerequisites": ["fourier-transform", "sampling-theorem", "rect-and-sinc"],
  "size": "L",
  "tool": "signals/symbols/nyquist-pulses.html",
  "checks": "plans/checks/nyquist-pulses.py"
}
```

## Concept

Pulses may overlap as much as they like, as long as each one is zero at the instants at which the others are read. In frequency that means: copies of the pulse's spectrum, one symbol rate apart, add up to a flat line.

## Picture

One symbol goes out every T = 1 ms, so the symbol rate is 1 kHz. A symbol is +1 V or −1 V. It scales a raised-cosine pulse p(t) that is 1 at its middle. The roll-off β says how soft the edge of the spectrum is. The width w is the pulse's own symbol time in units of T: the pulse is zero at every whole multiple of w ms. At w = 1 these zeros lie on the instants at which the other symbols are read.

Order on the page: title, lede, figure 1 over the full width, the controls, figures 2 and 3 side by side down to 561 px, a row of four cards, the notes. Above each figure stands a key in letters of the page, with a sample of each line, so no name stands inside a figure.

**Figure 1, `train`, viewBox 900 by 300.** Time from −1 to 9 ms, 84 px per ms, −1 ms at x = 48. Volts from −2.6 to 2.6, 44 px per V, 0 V at y = 158.
- Light grid lines at every ms and every volt, the line of 0 V in `--ink-3`. Numbers −1 to 8 and "9 ms" along the lower edge, −2 to 1 and "2 V" along the left edge.
- At the top, eight buttons drawn in the figure, one above each symbol's own time (0 to 7 ms), with "+1 V" or "−1 V" on them.
- The instants at which the symbols are read: eight dotted vertical lines in `--ink-3`, at 0 to 7 ms plus the shift of the reading instant.
- The eight scaled pulses in `--c1`, thin and pale. One of them, that of the symbol that was pointed at or focused last, is drawn heavier, with a small dot at each of the other seven instants.
- Their sum, 3 px, in `--c2`, with a dot at each instant.
- Beside each dot, 9 px to its right, a bar in `--c3` from the symbol's own part to the reading: what the neighbors put in.

**Figure 2, `band`, viewBox 440 by 280.** Frequency from −1.5 to 1.5 kHz, 370/3 px per kHz, −1.5 kHz at x = 48. Height from 0 to 2 V/kHz, 110 px per V/kHz, 0 at y = 246.
- Grid lines at every 0.5 kHz and every 0.5 V/kHz. Numbers −1 to 1 and "kHz" along the lower edge, 0 to 1.5 and "2 V/kHz" along the left edge.
- The spectrum P(f) of one pulse in `--c1`, 2.2 px, the area under it tinted. Its copies at −2, −1, 1 and 2 kHz in `--c1`, thin and pale.
- The sum of all copies in `--c4`, 3.4 px.

**Figure 3, `eye`, viewBox 440 by 280.** Time from −1 to 1 ms around the middle of a symbol, 185 px per ms, −1 ms at x = 48. Volts from −2.8 to 2.8, 39 px per V, 0 V at y = 136.
- Grid lines at every 0.5 ms and every volt. Numbers −1 to 0.5 and "1 ms" along the lower edge, −2 to 1 and "2 V" along the left edge.
- The wave of 64 fixed symbols, sent again and again, cut into 64 pieces of 2 ms, one around each symbol, laid on top of each other: thin lines in `--c2` at opacity 0.4. The 64 symbols hold every run of six symbols once.
- The reading instant: a vertical line in `--ink` with a ring at its lower end. It is dragged.
- On that line, while the eye is open there: a bar in `--c2` with short ends, from the highest reading of a −1 V to the lowest reading of a +1 V.

**The cards**, in the order of the figures above them. Each has a large number, a line or two in small letters and a sentence.

| Card | Large | Small | Sentence |
|---|---|---|---|
| "band" | (1 + β)/2wT in Hz, `--c1` | (1 + β) / (2 × w ms) with the numbers put in | below 500 Hz: Too little for 1000 symbols each second. That takes at least 500 Hz. |
| | | | at 500 Hz: The least band for 1000 symbols each second. Only the brick wall of width 1 works in it. |
| | | | above: 1.25 times the least band for 1000 symbols each second. |
| "sum of the copies" | the ripple in percent, `--c4` | "ripple, from" lowest "to" highest V/kHz | flat: Flat. So a reading in the middle is clean. |
| | | | lowest is 0: The copies do not overlap, and halfway between them nothing is left. |
| | | | else: Not flat, so the neighbors reach into the readings. |
| "from the neighbors" | the largest leftover in V, `--c3` | at most, over the 64 readings of the eye | zero: Every reading is its own symbol and nothing else. |
| | | | w = 1, off the middle: The pulse fits, but it is read beside its zeros. |
| | | | w not 1, in the middle: The pulse is not zero where its neighbors are read. |
| | | | both: The pulse does not fit, and it is read off the middle as well. |
| "opening of the eye" | its height in V or "closed", `--c2` | lowest +1 V: …, highest −1 V: … | open: With the threshold in the middle of it, noise below half of it changes no decision. (with the number) |
| | | | closed: Some +1 V reads no higher than some −1 V. No threshold tells them apart. |

The first line under each figure changes with the state:

| Figure | When | Text |
|---|---|---|
| 1 | nothing left over | Each dot is its own symbol, exactly +1 V or −1 V. |
| | else | In this row the neighbors put up to 0.31 V into a reading. (the largest leftover of the eight) |
| 2 | flat | The copies add up to a flat line. |
| | lowest is 0 | The copies do not overlap. |
| | else | The sum of the copies is not flat. |
| 3 | open | The eye is open by 2 V at the reading instant. |
| | closed | The eye is closed at the reading instant. |

Numbers have at most two decimals, percentages and hertz none. A voltage under 0.05 V that is not zero has up to four decimals, so that it does not read as zero.

Below 1000 px and below 780 px the letters in the figures grow, so that they stay at 11 px or more on the screen.

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| the pulse of one symbol and its spectrum | p(t), P(f) | `--c1` |
| the sum of the pulses, and the eye | | `--c2` |
| what the neighbors leave in a reading | | `--c3` |
| the sum of the copies in frequency | | `--c4` |

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| roll-off β | slider | β | 0 to 1 | 0.05 | 0.25 | the arrow keys |
| width of the pulse | slider | w | 0.7 to 1.5 | 0.05 | 1 | the arrow keys |
| reading instant | slider | how late the symbols are read, in ms | −0.5 to 0.5 | 0.02 | 0 | the arrow keys |
| the line in the eye | draggable line | the same quantity | the same | 0.02 | 0 | the arrow keys, Home and End |
| the eight symbols | buttons in figure 1 | the sign of a symbol | +1 V or −1 V | | + + − + − + + − | Enter, Space |
| reset | button | everything | | | | Enter, Space |

- A click on a symbol, or Enter or Space while it has the focus, flips it. Pointing at a symbol or moving the focus to it makes its pulse the heavier one, and it stays so until another symbol is chosen. At the start it is the third.
- What moves when each control changes: β and w change the pulses, their sum, the spectrum, its copies and the eye. The reading instant moves the dotted lines, the dots and the bars of figure 1 and the line in the eye, and leaves figure 2 alone. A flip changes only figure 1.
- Reset: the start values, all eight symbols included.
- Motion: nothing animates, so `prefers-reduced-motion` changes nothing. The page redraws only when the state changes.
- From the console: `window.TOOL.state` is `{ beta, width, late, symbols, pick }`, and `window.TOOL.set({ … })` changes the fields it is given.
- The one thing that should click: at a match the readings are exact although the pulses overlap wildly, and the sum of the copies is flat. Make the pulse a little too wide and the flat line dips, and at the same moment every dot gets a bar. β changes neither at the right instant. It decides how fast the eye closes when the instant is wrong, and what that costs in band.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. Times are in ms, frequencies in kHz, `width` is w, `late` is the shift of the reading instant in ms, and `symbols` is a list of +1 and −1. Valid for β from 0 to 1, a width from 0.5 to 3 and any time or frequency.

The pulses are ideal: they have no beginning and no end, and nothing happens to them on the way. A real pulse is cut off, and then it is only nearly zero at the other instants.

### `pulse(t, beta, width)`

- Returns: the pulse in V for a symbol of 1 V, 1 at t = 0.
- Formula: sinc(t/w) · cos(πβt/w) / (1 − (2βt/w)²), with sinc(x) = sin(πx)/(πx).
- The second factor is 0/0 at t = w/(2β). With y = |2βt/w| it equals (π/2) · sinc((y − 1)/2) / (1 + y) for every y, and that form has no such place.

### `spectrum(f, beta, width)` and `band(beta, width)`

- Return: P(f) in V/kHz, and the end of the band in Hz, 500 (1 + β)/w.
- Formula, with a = 2w|f|: w up to a = 1 − β, nothing from a = 1 + β on, and w/2 · (1 − sin(π(a − 1)/(2β))) between them. For β = 0 the value on the edge a = 1 is w/2, which is what every β > 0 has there.

### `copies(f, beta, width)`, `edges(beta, width)`, `ripple(beta, width)`

- Return: the sum of P(f − k) over all whole k, in V/kHz; its lowest and highest value as a list of two; and the highest minus the lowest in percent of the mean. The mean over f is p(0) = 1 V/kHz for every pulse.
- The lowest and the highest value lie at f = 0 and f = 0.5 kHz, in one order or the other. The reference script searched for them over all 357 settings of β and w and found them nowhere else.

### `wave(t, symbols, beta, width)` and `leftover(n, symbols, late, beta, width)`

- Return: the sum of the pulses of a finite row at time t, in V; and what the other symbols put into the reading of symbol n (counted from 0), which is the reading at n + late minus the symbol's own part.

### `message()`, `tones(beta, width)`, `sound(list, t)`, `loop(t, beta, width)`

- `message` returns the 64 symbols of the eye, a list of +1 and −1.
- `tones` returns the endless wave of that message as a list of [k, c, s]: a cosine of k/64 kHz with the amplitude c and a sine with the amplitude s, in V. A wave that repeats every 64 ms has only these tones, and the pulse passes each of them with the weight P(k/64)/64, twice that for k > 0.
- `sound` adds such a list up at time t. `loop` does both steps for one time.

### `readings(late, beta, width)`, `worst(late, beta, width)`, `opening(late, beta, width)`

- `readings` returns the 64 readings of the endless wave at n + late, in V.
- `worst` returns the largest distance of a reading from its symbol's own part.
- `opening` returns the lowest reading of a +1 V and the highest reading of a −1 V. The eye is open by their difference, and closed when that is not above zero.

## Check cases

Computed by `plans/checks/nyquist-pulses.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "pulse", "args": [0, 0.25, 1], "expect": 1.0, "tol": 1e-09, "units": "V", "tag": "limit-zero", "note": "at its own middle every pulse is 1 V"},
  {"fn": "pulse", "args": [1, 0.25, 1], "expect": 0.0, "tol": 1e-09, "units": "V", "tag": "typical", "note": "one symbol later it is zero: the next symbol is read there"},
  {"fn": "pulse", "args": [0.5, 0.25, 1], "expect": 0.6273706428612, "tol": 1e-09, "units": "V", "tag": "typical", "note": "halfway between two symbols it is still large"},
  {"fn": "pulse", "args": [-2.5, 0.25, 1], "expect": 0.0866218096359, "tol": 1e-09, "units": "V", "tag": "sign", "note": "it is the same before its middle as after it, so it starts before its own symbol"},
  {"fn": "pulse", "args": [1, 0.25, 1.1], "expect": 0.0939662504935, "tol": 1e-09, "units": "V", "tag": "typical", "note": "a pulse that is 10% too wide is not zero where the next symbol is read"},
  {"fn": "pulse", "args": [1, 0.25, 0.9], "expect": -0.0910979932045, "tol": 1e-09, "units": "V", "tag": "sign", "note": "one that is 10% too narrow leaves something of the other sign"},
  {"fn": "pulse", "args": [2, 0.25, 1], "expect": 0.0, "tol": 1e-09, "units": "V", "tag": "breaks", "note": "the usual formula is 0/0 here, at width/(2 beta). The pulse is not: it is zero, because this is also a reading instant"},
  {"fn": "pulse", "args": [0.75, 0.5, 0.75], "expect": 0.0, "tol": 1e-09, "units": "V", "tag": "breaks", "note": "the same 0/0 on a zero of the sinc"},
  {"fn": "pulse", "args": [0.5, 1, 1], "expect": 0.5, "tol": 1e-09, "units": "V", "tag": "breaks", "note": "0/0 again, between two zeros: the pulse is exactly one half"},
  {"fn": "pulse", "args": [2.5, 0, 1], "expect": 0.1273239544735, "tol": 1e-09, "units": "V", "tag": "limit-zero", "note": "roll-off 0: the pulse is a sinc, 2/(5 pi)"},
  {"fn": "pulse", "args": [100.5, 0, 1], "expect": 0.0031672625491, "tol": 1e-09, "units": "V", "tag": "limit-infinity", "note": "100 symbols away the sinc still has 3 mV"},
  {"fn": "pulse", "args": [100.5, 0.5, 1], "expect": -2.217583e-07, "tol": 1e-09, "units": "V", "tag": "limit-infinity", "note": "with roll-off 0.5 there is 0.2 microvolt left"},
  {"fn": "pulse", "args": [1.2, 1, 0.7], "expect": 0.0084157900947, "tol": 1e-09, "units": "V", "tag": "typical", "note": "a narrow and soft pulse has nearly died after one symbol"},
  {"fn": "spectrum", "args": [0, 0.25, 1], "expect": 1.0, "tol": 1e-09, "units": "V/kHz", "tag": "typical", "note": "the flat part has the height of the width"},
  {"fn": "spectrum", "args": [0.5, 0.25, 1], "expect": 0.5, "tol": 1e-09, "units": "V/kHz", "tag": "typical", "note": "at half the symbol rate it has fallen to one half"},
  {"fn": "spectrum", "args": [-0.45, 0.25, 1], "expect": 0.7938926261462, "tol": 1e-09, "units": "V/kHz", "tag": "sign", "note": "on the soft edge, the same on both sides"},
  {"fn": "spectrum", "args": [0.7, 0.25, 1], "expect": 0.0, "tol": 1e-09, "units": "V/kHz", "tag": "typical", "note": "past the end of the band there is nothing"},
  {"fn": "spectrum", "args": [0.5, 0, 1], "expect": 0.5, "tol": 1e-09, "units": "V/kHz", "tag": "limit-zero", "note": "roll-off 0, on the very edge of the brick wall: half its height"},
  {"fn": "spectrum", "args": [0.4, 1, 1.5], "expect": 0.5182372542188, "tol": 1e-09, "units": "V/kHz", "tag": "typical", "note": "roll-off 1 has no flat part at all"},
  {"fn": "band", "args": [0.25, 1], "expect": 625.0, "tol": 1e-09, "units": "Hz", "tag": "typical", "note": "the start: 625 Hz"},
  {"fn": "band", "args": [0, 1], "expect": 500.0, "tol": 1e-09, "units": "Hz", "tag": "limit-zero", "note": "roll-off 0: the least band for 1000 symbols each second"},
  {"fn": "band", "args": [1, 1], "expect": 1000.0, "tol": 1e-09, "units": "Hz", "tag": "typical", "note": "roll-off 1 takes twice the least"},
  {"fn": "band", "args": [0, 1.05], "expect": 476.1904761904761, "tol": 1e-09, "units": "Hz", "tag": "typical", "note": "a wider pulse without a soft edge falls below 500 Hz"},
  {"fn": "band", "args": [1, 0.7], "expect": 1428.5714285714287, "tol": 1e-09, "units": "Hz", "tag": "typical", "note": "the widest band on the page"},
  {"fn": "copies", "args": [0.31, 0.25, 1], "expect": 1.0, "tol": 1e-09, "units": "V/kHz", "tag": "typical", "note": "at a match the sum is 1 V/kHz at every frequency"},
  {"fn": "copies", "args": [0.5, 1, 1], "expect": 1.0, "tol": 1e-09, "units": "V/kHz", "tag": "typical", "note": "also with the softest edge"},
  {"fn": "copies", "args": [0.5, 0, 1], "expect": 1.0, "tol": 1e-09, "units": "V/kHz", "tag": "limit-zero", "note": "two brick walls that just touch: half and half"},
  {"fn": "copies", "args": [0.5, 0.25, 1.1], "expect": 0.4534362224783, "tol": 1e-09, "units": "V/kHz", "tag": "typical", "note": "a pulse that is too wide: the edges meet too low"},
  {"fn": "copies", "args": [0.5, 0.25, 0.9], "expect": 1.4290067270632, "tol": 1e-09, "units": "V/kHz", "tag": "typical", "note": "one that is too narrow: they pile up"},
  {"fn": "copies", "args": [0.5, 0, 1.05], "expect": 0.0, "tol": 1e-09, "units": "V/kHz", "tag": "breaks", "note": "less than 500 Hz of band: the copies do not meet and nothing is left between them"},
  {"fn": "copies", "args": [0.25, 1, 0.7], "expect": 0.9976055376402, "tol": 1e-09, "units": "V/kHz", "tag": "typical", "note": "three copies overlap here"},
  {"fn": "copies", "args": [-2.5, 0.25, 1.1], "expect": 0.4534362224783, "tol": 1e-09, "units": "V/kHz", "tag": "sign", "note": "the sum repeats every 1 kHz, to both sides"},
  {"fn": "edges", "args": [0.25, 1], "expect": [1.0, 1.0], "tol": 1e-06, "units": "V/kHz", "tag": "typical", "note": "flat: lowest and highest are both 1"},
  {"fn": "edges", "args": [0.25, 1.1], "expect": [0.4534362224783, 1.1], "tol": 1e-06, "units": "V/kHz", "tag": "typical", "note": "from 0.45 to 1.1"},
  {"fn": "edges", "args": [0.25, 0.9], "expect": [0.9, 1.4290067270632], "tol": 1e-06, "units": "V/kHz", "tag": "typical", "note": "from 0.9 to 1.43"},
  {"fn": "edges", "args": [0, 1.5], "expect": [0.0, 1.5], "tol": 1e-06, "units": "V/kHz", "tag": "limit-zero", "note": "the widest brick wall: from nothing to 1.5"},
  {"fn": "ripple", "args": [0.5, 1], "expect": 0.0, "tol": 0.0001, "units": "%", "tag": "typical", "note": "no ripple at a match"},
  {"fn": "ripple", "args": [0.25, 1.05], "expect": 32.4467844093695, "tol": 0.0001, "units": "%", "tag": "typical", "note": "5% too wide: the sum swings by 32% of its mean"},
  {"fn": "ripple", "args": [1, 0.7], "expect": 2.9243026422414, "tol": 0.0001, "units": "%", "tag": "typical", "note": "far too narrow but very soft: only 3%"},
  {"fn": "wave", "args": [3, [1, 1, -1, 1, -1, 1, 1, -1], 0.25, 1], "expect": 1.0, "tol": 1e-09, "units": "V", "tag": "typical", "note": "at the reading of symbol 3 the sum is that symbol"},
  {"fn": "wave", "args": [5.48, [1, 1, -1, 1, -1, 1, 1, -1], 0.25, 1], "expect": 1.7667905989596, "tol": 1e-09, "units": "V", "tag": "typical", "note": "between two readings it swings to 1.77 V"},
  {"fn": "wave", "args": [5.5, [1, 1, -1, 1, -1, 1, 1, -1], 0, 1], "expect": 1.9287833680562, "tol": 1e-09, "units": "V", "tag": "limit-zero", "note": "with roll-off 0 it goes higher still"},
  {"fn": "wave", "args": [4.5, [1, 1, 1, 1, 1, 1, 1, 1], 1, 1], "expect": 1.0, "tol": 1e-09, "units": "V", "tag": "typical", "note": "eight equal symbols on the softest pulse: 1 V halfway between the readings as well"},
  {"fn": "wave", "args": [1000.5, [1, 1, -1, 1, -1, 1, 1, -1], 0, 1], "expect": -0.0006369279632, "tol": 1e-09, "units": "V", "tag": "limit-infinity", "note": "a thousand symbols later the brick-wall pulses still hum along"},
  {"fn": "leftover", "args": [4, [1, 1, -1, 1, -1, 1, 1, -1], 0, 0.25, 1], "expect": 0.0, "tol": 1e-09, "units": "V", "tag": "typical", "note": "a match read in the middle: nothing from the neighbors"},
  {"fn": "leftover", "args": [4, [1, 1, -1, 1, -1, 1, 1, -1], 0, 0.25, 1.1], "expect": 0.1547986805206, "tol": 1e-09, "units": "V", "tag": "typical", "note": "too wide: the neighbors reach in"},
  {"fn": "leftover", "args": [0, [1, 1, -1, 1, -1, 1, 1, -1], 0.1, 0, 1], "expect": 0.2093490093085, "tol": 1e-09, "units": "V", "tag": "typical", "note": "0.1 ms late with roll-off 0"},
  {"fn": "leftover", "args": [0, [1, 1, -1, 1, -1, 1, 1, -1], 0.1, 1, 1], "expect": 0.0435712875453, "tol": 1e-09, "units": "V", "tag": "typical", "note": "0.1 ms late with roll-off 1"},
  {"fn": "leftover", "args": [7, [1, 1, -1, 1, -1, 1, 1, -1], -0.1, 0.25, 1], "expect": 0.0295266262665, "tol": 1e-09, "units": "V", "tag": "sign", "note": "0.1 ms early"},
  {"fn": "message", "args": [], "expect": [-1, -1, -1, -1, -1, -1, 1, -1, -1, -1, -1, 1, 1, -1, -1, -1, 1, -1, 1, -1, -1, -1, 1, 1, 1, -1, -1, 1, -1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1, -1, -1, 1, 1, 1, 1, -1, 1, -1, 1, -1, 1, 1, 1, -1, 1, 1, -1, 1, 1, 1, 1, 1, 1], "tol": 1e-09, "units": "V", "tag": "other", "note": "the 64 symbols of the eye: as a ring they hold every run of six once"},
  {"fn": "loop", "args": [7, 0.25, 1], "expect": -1.0, "tol": 1e-09, "units": "V", "tag": "typical", "note": "at a reading the endless wave is the symbol itself"},
  {"fn": "loop", "args": [7.5, 0.25, 1], "expect": -1.4270692534803, "tol": 1e-09, "units": "V", "tag": "typical", "note": "between two readings"},
  {"fn": "loop", "args": [71.5, 0.25, 1], "expect": -1.4270692534803, "tol": 1e-09, "units": "V", "tag": "typical", "note": "64 ms later it is the same again"},
  {"fn": "loop", "args": [34.5, 0, 1.35], "expect": -2.6595463921748, "tol": 1e-09, "units": "V", "tag": "typical", "note": "one of the highest places of all settings"},
  {"fn": "worst", "args": [0, 0.25, 1], "expect": 0.0, "tol": 1e-09, "units": "V", "tag": "typical", "note": "a match read in the middle: every reading is clean"},
  {"fn": "worst", "args": [0, 0.25, 1.05], "expect": 0.2328211855163, "tol": 1e-09, "units": "V", "tag": "typical", "note": "5% too wide"},
  {"fn": "worst", "args": [0, 0.25, 1.1], "expect": 0.4519578845138, "tol": 1e-09, "units": "V", "tag": "typical", "note": "10% too wide: up to 0.45 V from the neighbors"},
  {"fn": "worst", "args": [0, 0.25, 0.9], "expect": 0.3973654753054, "tol": 1e-09, "units": "V", "tag": "typical", "note": "10% too narrow: up to 0.4 V"},
  {"fn": "worst", "args": [0.1, 0, 1], "expect": 0.3911640914754, "tol": 1e-09, "units": "V", "tag": "typical", "note": "0.1 ms late with the brick wall: 0.39 V"},
  {"fn": "worst", "args": [0.1, 1, 1], "expect": 0.0780015274697, "tol": 1e-09, "units": "V", "tag": "typical", "note": "0.1 ms late with the softest edge: 0.08 V"},
  {"fn": "worst", "args": [-0.1, 0, 1], "expect": 0.3911246882915, "tol": 1e-09, "units": "V", "tag": "sign", "note": "early is as bad as late"},
  {"fn": "opening", "args": [0, 0.25, 1], "expect": [1.0, -1.0], "tol": 1e-09, "units": "V", "tag": "typical", "note": "the eye is 2 V high"},
  {"fn": "opening", "args": [0.3, 1, 1], "expect": [0.5259326688792, -0.5308185790668], "tol": 1e-09, "units": "V", "tag": "typical", "note": "0.3 ms late with roll-off 1: still 1.06 V open"},
  {"fn": "opening", "args": [0.3, 0, 1], "expect": [-0.1656284165146, -0.0474555001133], "tol": 1e-09, "units": "V", "tag": "breaks", "note": "0.3 ms late with roll-off 0: some +1 V reads lower than some -1 V, so no threshold works"},
  {"fn": "opening", "args": [0.5, 1, 1], "expect": [0.0, 0.0], "tol": 1e-09, "units": "V", "tag": "typical", "note": "halfway to the next symbol the softest eye has just closed"},
  {"fn": "opening", "args": [0, 0, 1.5], "expect": [-0.7507126558379, 0.3505091543485], "tol": 1e-09, "units": "V", "tag": "typical", "note": "far too wide and no soft edge: closed even in the middle"}
]
```

## Misconceptions

- “Pulses must not overlap.” What the tool shows instead: at the start every pulse runs through all the others, and still each dot is exactly +1 V or −1 V. Only the instants of reading count.
- “A narrower pulse has less interference.” What the tool shows instead: at the width 0.9 the band is wider and the neighbors still put in up to 0.4 V, because the zeros have moved off the instants of reading. The sum of the copies piles up where it should be flat.
- “The brick-wall sinc is the best pulse, because it takes the least band.” What the tool shows instead: with β = 0 a reading 0.1 ms late gets up to 0.39 V from the neighbors in the 64 readings of the eye, and more in a longer message. With β = 1 it is never more than 0.08 V. The tail of the sinc falls only like 1/t.

## Quiz hooks

The same content is in `rubrics/signals/symbols.json`.

### `nyquist-criterion`

- L2 looks like: checks a given pulse or a given spectrum against the rule at a given symbol rate, and finds the highest rate that a given band allows.
- L3 looks like: sketches the shifted copies of a spectrum and their sum, and explains why a flat sum means clean readings; predicts what happens to both when the symbol rate goes up by a tenth.
- L4 looks like: applies the rule to the pulse that arrives, after the channel and the receiver's filter; finds every rate at which one pulse works; says what the rule leaves out, such as noise and an error in timing.
- Missteps:
  - asks for pulses that do not overlap at all
  - shifts the copies by the bandwidth, and not by the symbol rate
  - adds up the sizes of the copies when the spectrum has a phase
  - mixes up the symbol rate with the least one-sided band, which is half of it
- Seeds, to be varied and never asked word for word:
  - predict: A pulse that leaves its neighbors alone at one symbol rate is used at half that rate, and then at a rate that is a tenth higher: does it still, in each case?
  - explain: Why the copies of the spectrum have to add up to a constant, starting from the list of readings of a single pulse.
  - limit: The symbol rate climbs toward twice the band, and past it: how many shapes of the spectrum are left that fit?
  - transfer: A filter has a spectrum in the shape of a triangle: at which symbol rates can it serve as a pulse without interference?

### `raised-cosine`

- L2 looks like: finds the band from the roll-off and the symbol rate, or the symbol rate from the band, at baseband and around a carrier.
- L3 looks like: sketches the spectrum and the pulse for a small and a large β; explains why the soft edge has to be odd about half the symbol rate, so that what one copy lacks there the next one has.
- L4 looks like: chooses β for a link by weighing the band against the error of the clock and the peak of the wave; says when another shape with the same symmetry would serve as well.
- Missteps:
  - expects β to change the readings at the right instants
  - counts the band around a carrier as one-sided, or the other way round
  - takes the smallest β to be the best one, whatever the clock does
- Seeds, to be varied and never asked word for word:
  - predict: The roll-off is raised at a fixed symbol rate: what happens to the band, to the tails and to the peaks between the readings?
  - explain: Why a softer edge in frequency makes the tails die sooner in time.
  - limit: β goes to zero while the receiver reads a little late: what happens to the worst reading as the message gets longer and longer?
  - transfer: A channel around a carrier is given with its width: how many symbols fit through it each second for two values of β, and what does the larger one buy?

### `intersymbol-interference`

- L2 looks like: takes the values of a pulse at the reading instants and lists what a reading can be, the worst one first.
- L3 looks like: explains the leftover as the symbols convolved with the sampled pulse; predicts what an echo, a wrong rate or a late clock does to it.
- L4 looks like: tells interference from noise in measured readings; chooses between a lower rate, another pulse and an equalizer, and says what each costs.
- Missteps:
  - wants to cure it with more power, which scales the leftovers just as much
  - counts only the symbol before, and forgets the one after
  - takes the typical leftover for the worst one
- Seeds, to be varied and never asked word for word:
  - predict: The transmitter doubles its voltage on a line with an echo: what happens to the errors that come from the echo, and to those that come from noise?
  - explain: Why a reading can be wrong although there is no noise at all.
  - limit: The channel adds an echo of every pulse, exactly one symbol late, and the echo gets stronger and stronger: at which strength does the first pattern of symbols fail, without noise?
  - transfer: A camera moves while the shutter is open: how is the blur of one row of pixels the same thing, and what plays the part of the reading instant?

### `eye-diagram`

- L2 looks like: reads the height, the width and the best instant from an eye, and finds the height from the values of the pulse.
- L3 looks like: explains that each line of the eye belongs to one pattern of neighbors; predicts how the eye changes with the roll-off, with noise and with a clock that shakes.
- L4 looks like: names the fault of a link from its eye, such as noise, an echo, a limited band or a shaking clock, and says which setting to change.
- Missteps:
  - reads the noise margin off the outer edge of the lines, and not off the opening
  - reads where the lines cross, and not where they are farthest apart
  - thinks that an eye shows one symbol, and not all patterns at once
- Seeds, to be varied and never asked word for word:
  - predict: The symbols take four levels where there were two, with the same peak voltage: how many eyes are there, and how high is each?
  - explain: Why the lines of an eye come together at the reading instant and spread between two of them.
  - limit: The roll-off goes to zero: what happens to the width of the eye, and what to its height at the right instant?
  - transfer: The same signal is shown on an oscilloscope that is triggered by the data and not by the clock: what does its eye hide?

## Where this shows up

- `nyquist-criterion`: the rule of this page, in time and in frequency.
- `raised-cosine`: the family of pulses used here. *β* runs from the brick wall to the softest edge.
- `intersymbol-interference`: what the bars beside the dots show. An echo on the way puts it there too, even when the pulse was right when it was sent.
- `eye-diagram`: the height of the opening says how much noise a decision can stand, and its width how much error in timing.
- `sqrt-nyquist`: the shaping is split between the two ends, and only both together have to meet the rule.
- `symbol-timing`: the receiver has to find the middle of the eye. The larger *β* is, the less it matters when it misses it by a little.
- `bandwidth-occupied`: the factor 1 + *β* in the width of a channel is the price that is paid here.
- `sampling-theorem`: the same copies. There they have to stay apart, and here they have to add up to a flat line.
- `time-bandwidth`: make the pulse wider, and its spectrum gets narrower and higher.
- Later: EE 121: the matched filter turns this rule into one about the square root of the spectrum.

## Page text

The `<title>` is "Nyquist pulses · momentos". `*x*` stands for a variable in italics. On the page "heavier pulse" is in `--c1`, "sum of the pulses" and "eye" in `--c2`, "neighbors" in `--c3` and "sum of the copies" in `--c4`.

- Header `Concept:` Pulses may overlap as long as each one is zero at the instants at which the others are read. In frequency: copies of the spectrum, one symbol rate apart, add up to a flat line
- Header `Course:` EE 121 (Nyquist criterion, raised cosine, intersymbol interference, eye diagram)
- Header `Play with:` Change the roll-off and the width of the pulse, read a little early or late, and flip any of the eight symbols
- Header `Should click:` The pulses overlap wildly and every reading is still exact, as long as the copies of the spectrum add up to a flat line
- Title: Pulses that leave each other alone
- Lede: A symbol goes out every 1 ms, and each one sends a pulse that lasts far longer than that. The pulses run through each other, and the wire carries only their sum. Still every symbol can be read without an error. How?
- Key of `train`: one pulse for each symbol · the sum of the pulses · put in by the neighbors
- Key of `band`: one pulse and its copies · the sum of the copies
- Key of `eye`: 64 pieces of the wave · read here
- Caption of `train`: Eight symbols, one every 1 ms. The dots are the readings, at the dotted lines. A bar beside a dot is what the neighbors put into that reading. The heavier pulse is that of one symbol, at the start the third, and its small dots show what it leaves at the other instants. Point at another symbol to choose it. Click it to flip it, or focus it and press Enter.
- Caption of `band`: The spectrum of one pulse in the middle, and its copies at every whole kHz, one symbol rate apart. The heavy line is the sum of the copies.
- Caption of `eye`: The wave of 64 other symbols, sent again and again, cut into pieces of 2 ms and laid on top of each other. Drag the line to read earlier or later, or focus it and use the arrow keys. The upright bar on it, while there is one, is the opening of the eye.
- What should click:
  - **Look only at the dots.** At the start the sum of the pulses swings up to 1.77 V. But at each dot it is exactly +1 V or −1 V, and nothing is read anywhere else.
  - **Zero at the right places.** Point at a symbol and follow its pulse. It runs through all the others, and it is zero at each instant at which one of them is read. That is the whole trick. Pulses may overlap as much as they like.
  - **The same rule in frequency.** Read one pulse every 1 ms. At a match you get a single 1 and otherwise zeros, and such a list holds every frequency equally. Its spectrum is the sum of the copies, because reading at that rate puts a copy at every whole kHz. So that sum has to be a flat line.
  - **Too wide, too narrow.** Keep *β* = 0.25 and set the width to 1.1. The zeros move off the instants, the sum of the copies dips to 0.45 V/kHz, and a reading in the eye gets up to 0.45 V from its neighbors. Now set it to 0.9. The pulse is narrower, and that does not help: the copies pile up to 1.43 V/kHz, and the neighbors still put in up to 0.4 V.
  - **What the roll-off buys.** Back at width 1, *β* changes nothing at the dots. It decides how fast the tails die, and so what a small error in timing costs. Read 0.1 ms late: with *β* = 0 the neighbors put in up to 0.39 V in the 64 readings of the eye, and a longer message can make it worse without end. With *β* = 1 it is never more than 0.08 V. The price is the band, 1000 Hz instead of 500 Hz.
  - **The brick wall is not the best pulse.** With *β* = 0 it takes the least band. But its tail falls only like 1/*t*, so many symbols add to the error. Read 0.3 ms late, and its eye is closed. With *β* = 1 the eye is still open by 1.06 V.
  - **Below 500 Hz nothing helps.** Set *β* = 0 and the width to 1.05. The band is 476 Hz, and there is a gap between the copies. A sum with a gap is never flat, whatever the shape of the pulse. So 1000 symbols each second need at least 500 Hz.
  - **What the page leaves out.** These pulses have no beginning and no end. A real one is cut off, and the channel changes its shape on the way. The rule is about the pulse that arrives, not the one that was sent.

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

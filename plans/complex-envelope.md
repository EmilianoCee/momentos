# Plan: Riding along with the carrier

```json plan
{
  "id": "complex-envelope",
  "title": "Riding along with the carrier",
  "status": "built",
  "kind": "tool",
  "courses": ["EE 121"],
  "topics": ["complex-envelope", "quadrature-modulation", "phase-modulation", "carrier-offset"],
  "prerequisites": ["complex-exponential", "amplitude-modulation"],
  "size": "L",
  "tool": "signals/modulation/complex-envelope.html",
  "checks": "plans/checks/complex-envelope.py"
}
```

## Concept

Everything a passband signal says, apart from its carrier, is in a slow arrow: its length is the envelope and its angle is the phase. Ride along at the carrier's frequency and the arrow is all that is left.

## Picture

A carrier of 10 kHz and a message of 1 kHz, over 2 ms. The signal is x(t) = I(t) cos(2πf_c t) − Q(t) sin(2πf_c t), a real voltage with an amplitude of 1 V for the bare carrier. The complex envelope is the arrow I(t) + jQ(t).

The picture to keep is a turntable. The axes I and Q are painted on it, and it turns with the receiver's carrier. Who stands on it sees only the slow arrow. Who stands beside it sees everything turn, and the shadow of the arrow on the flat axis is the signal. One checkbox changes between the two places.

Order on the page: title, lede, the buttons for what is sent with a line that says what the choice means, the other controls, the plane beside the time figure (1 to 1.55 in width, one above the other below 781 px), a row of four cards, the notes.

**Figure 1, `plane`, viewBox 440 by 432.** Volts from −2.6 to 2.6 on both axes, 70 px per V, the center at (238, 206). AM at the depth 1.5 reaches 2.5 V.
- Light grid lines at every volt, the two lines of 0 V in `--ink-3`, a faint circle at 1 V (the length of the bare carrier) and the rim of the turntable at 2.6 V. Numbers −2 to 1 and "2 V" along the lower and the left edge.
- On the turntable: the positive half of the I axis in `--c1` and of the Q axis in `--c2`, thin, with their names just outside the rim.
- Where the tip goes in the 2 ms: pale, in `--c3`, a line or, for the four phases, four dots. The part up to the present time is drawn stronger.
- The arrow at the present time, 3 px, in `--c3`. Its parts I and Q as wide translucent bands on the axes, in `--c1` and `--c2`, with dotted lines from the tip to the axes.
- The angle: an arc in `--c4` from the I axis to the arrow, 24 px from the center.
- Only from outside: the shadow of the arrow on the flat axis, a wide translucent band in `--ink` with a dot at its end, and a dotted line from the tip down to it. The bands of I and Q are left out there.

**Figure 2, `time`, viewBox 640 by 519.** Three panels over one time axis, 0 to 2 ms, 288 px per ms, 0 ms at x = 48. One line in `--ink` runs through all three at the present time, with a ring below the last one. It is broken between the panels, where their names stand.
- Top, −2.6 to 2.6 V, 32 px per V, 0 V at y = 111: the signal in `--ink`, and its envelope ±|I + jQ| in `--c3`. Light vertical lines every 0.1 ms, at the tops of the bare carrier.
- Middle, −2.6 to 2.6 V, 22 px per V, 0 V at y = 283: I in `--c1` and Q in `--c2`, as the receiver reads them.
- Bottom, −180° to 180°, 50 px per 180°, 0° at y = 424: the angle in `--c4`, as the receiver reads it. The line is broken where the angle jumps.
- While the receiver is off, dotted lines in the same colors show I, Q and the angle as they were sent.
- Each panel has its name above it, with the words in the colors of the lines. A dot marks each line at the present time.

One time axis for the signal and for what is received was chosen over two separate figures: volts and degrees do not share an axis, but they do share the moment, and the line shows all of them at once.

**The cards.** Each has a large number, a line in small letters and a sentence.

| Card | Large | Small | Sentence |
|---|---|---|---|
| "two numbers" | I in `--c1`, Q in `--c2`, as received | I and Q at the receiver | With the receiver's own carrier they give the signal back: −1.17 V. (with the number) |
| "one arrow" | its length in `--c3`, its angle in `--c4` or "no angle" | its length and its angle | see below |
| "frequency now" | f_c + (dφ/dt)/2π in kHz or "none", `--c4` | 10 kHz + 0.54 kHz (the second number is the turning of the arrow as sent) | not turning: As sent, the arrow keeps its angle, so the wave keeps the pace of the carrier. |
| | | | turning ahead: As sent, the arrow turns counterclockwise, so the wave is faster than the carrier. |
| | | | turning back: As sent, the arrow turns clockwise, so the wave is slower than the carrier. |
| | | no arrow, no angle | at the center: At this moment there is no arrow that could turn. |
| | | no arrow, no angle | nothing sent: There is no wave. |
| "turned by the receiver" | −360° · Δf · t, `--ink` | the receiver runs at 10.05 kHz (with the number) | Δf = 0: It runs with the carrier, so nothing turns. |
| | | | else: The receiver's I is 0.964 of the I that was sent, plus 0.267 of the Q. (with the numbers, three decimals, and “minus” when the second is below zero) |

The sentence of "one arrow":

| Sent | When | Text |
|---|---|---|
| AM with a carrier | depth up to 1 | Only the length carries the message. |
| | depth above 1 | Too deep. Past the center the length grows again, while the message goes on down. |
| AM without one | | The arrow passes the center, so the length alone loses the sign of the message. |
| phase modulation | | Only the angle carries the message. The length stays 1 V. |
| two messages | | Neither of them is one of the two messages. Those were sent as I and Q. |
| four phases | | The length stays 1 V. The angle carries the message. |
| AM with a carrier, phase modulation | depth 0 | This is the bare carrier. It carries no message. |
| AM without one, two messages | depth 0 | Nothing is sent. |

The line under the buttons:

| Sent | Text |
|---|---|
| AM with a carrier | The message, a cosine of 1 kHz, changes the height of the wave. The bare carrier is sent along with it. |
| AM without one | The message, a cosine of 1 kHz, multiplies the carrier. The bare carrier is not sent. |
| phase modulation | The message, a cosine of 1 kHz, pushes the wave ahead and back, and leaves its height alone. |
| two messages | A cosine of 1 kHz on the carrier, and a sine of 1.5 kHz on a carrier a quarter turn ahead, both at once. |
| four phases | Every 0.5 ms the carrier jumps to another phase: 45°, 135°, −45°, −135°. |

The first line under each figure changes with the state:

| Figure | When | Text |
|---|---|---|
| 1 | from outside | From outside: I and Q turn 10 times in each ms. (10 plus Δf in kHz) |
| | riding along, nothing sent | Nothing is sent, so there is no arrow. |
| | riding along, Δf not 0 | 50 Hz too fast: the picture turns clockwise. (too slow: counterclockwise) |
| | AM or phase modulation, depth 0 | The bare carrier: the arrow stands still. |
| | AM with a carrier | The tip moves to and fro on a line. |
| | AM without one | The tip moves to and fro on a line through the center. |
| | phase modulation | The tip moves to and fro on an arc of a circle. |
| | two messages | The tip draws a curve in the plane. |
| | four phases | The tip jumps between four places on a circle. |
| 2 | always | At 0.86 ms the signal is −1.17 V and its envelope 1.45 V. |

Numbers have at most two decimals, times at most three. A voltage under 0.05 V that is not zero has up to four decimals, so that it does not read as zero.

Colors, the same in the figure, the numbers and the prose:

| Quantity | Symbol | Color |
|---|---|---|
| what is on the cosine carrier | I | `--c1` |
| what is on the carrier a quarter turn ahead | Q | `--c2` |
| the length of the arrow: the envelope | \|I + jQ\| | `--c3` |
| the angle of the arrow, and the frequency | φ | `--c4` |

The signal itself is drawn in `--ink`.

## Interaction

| Control | Kind | Quantity | Range | Step | Start | Keys |
|---|---|---|---|---|---|---|
| what is sent | five buttons | AM with a carrier, AM without one, phase modulation, two messages, four phases | | | AM with a carrier | Enter, Space |
| depth | slider | modulation index for AM with a carrier, V for AM without one and for two messages, rad for phase modulation | 0 to 1.5 | 0.05 | 0.7 | the arrow keys |
| receiver off by | slider | Δf in Hz, positive when the receiver is too fast | −500 to 500 | 10 | 0 | the arrow keys |
| the line in the time figure | draggable line | the time t in ms | 0 to 2 | 0.01 by key, 0.005 by pointer | 0.86 | the arrow keys, Home and End |
| ride along | checkbox | the place from which the plane is seen | on, off | | on | Space |
| play | button | runs the time | | | off | Enter, Space |
| reset | button | everything | | | | Enter, Space |

- A press anywhere in the time figure brings the line there, and the drag goes on from it. A press on the line itself does not move it.
- The depth does not apply to the four phases. Its slider is disabled there, and its number reads "fixed".
- What moves when each control changes: the choice and the depth change all curves. Δf changes the plane and the two lower panels, and leaves the signal and its envelope alone. The time moves the arrow, the dots and the line. "ride along" changes only the plane.
- Play runs through the 2 ms in 12 s, which is 6000 times slower than real, and starts again at 0. A press on the time figure or a key on the line stops it. Under `prefers-reduced-motion` there is no play button, and nothing moves by itself.
- Reset: the start values, and play is off.
- The page redraws only when the state changes. The curves are drawn again only when the choice, the depth or Δf change.
- From the console: `window.TOOL.state` is `{ kind, depth, offset, t, ride, playing }` with the kinds "am", "dsb", "pm", "iq" and "four", and `window.TOOL.set({ … })` changes the fields it is given.
- The one thing that should click: AM moves the arrow along a line, phase modulation moves it along a circle, and two messages move it anywhere in the plane. An offset at the receiver turns the whole picture, and a receiver that reads only I hears the message fade in and out.

## Maths

Every function below goes on `MATHS`, with exactly this name and these arguments. Times are in ms, frequencies in kHz, voltages in V, `offset` in Hz, `depth` from 0 to 1.5. An arrow is a list of two numbers, its parts on the two axes. Valid for t from 0 to 2 ms, `turned`, `left` and `leak` for every t.

The carrier runs at f_c = 10 kHz and stands at its top at t = 0. The band around it is narrow enough for the arrow to be slow against it. The jumps between the four phases are instantaneous, which no real sender can do.

### `sent(kind, t, depth)`

- Returns: [I, Q] in V.
- "am": 1 + d cos(2πt) on I. "dsb": d cos(2πt) on I. "pm": [cos φ, sin φ] with φ = d cos(2πt). "iq": d cos(2πt) on I and d sin(3πt) on Q. "four": [cos φ, sin φ] with φ = 45°, 135°, −45°, −135° for 0.5 ms each. The last one lasts up to and with 2 ms.

### `spinning(kind, t, depth)` and `passband(kind, t, depth)`

- `spinning` returns the same arrow seen from outside: turned ahead by the carrier's angle θ = 20πt, [I cos θ − Q sin θ, I sin θ + Q cos θ].
- `passband` returns the signal in V, the first of these two numbers.

### `turned(offset, t)`, `left(offset, t)` and `received(kind, t, depth, offset)`

- `turned` returns the angle in degrees by which the picture has turned for the receiver: −0.36 · offset · t. A receiver that runs too fast sees the picture fall behind.
- `left` returns its cosine, the share of a message on I that is still on I.
- `leak` returns minus its sine, the share of what was sent on Q that comes over to I. So the receiver's I is `left` times the I that was sent, plus `leak` times the Q.
- `received` returns the arrow as sent, turned by that angle.

### `length(z)` and `angle(z)`

- Return: √(I² + Q²) in V, and the angle in degrees, above −180 and up to 180. An arrow shorter than 10⁻⁹ V has no angle: null.

### `frequency(kind, t, depth)`

- Returns: f_c + (dφ/dt)/2π in kHz, for the arrow as sent. With I and Q it is f_c + (I Q′ − Q I′) / (2π(I² + Q²)).
- "pm": 10 − d sin(2πt). "iq": the formula with I′ = −2πd sin(2πt) and Q′ = 3πd cos(3πt). The others: 10. Null where the arrow has no length.

## Check cases

Computed by `plans/checks/complex-envelope.py`. Copy this block into the tool unchanged.

```json check-cases
[
  {"fn": "sent", "args": ["am", 0, 0.7], "expect": [1.7, 0.0], "tol": 1e-07, "units": "V", "tag": "typical", "note": "AM with a carrier at a peak of the message: 1.7 V, all of it on I"},
  {"fn": "sent", "args": ["am", 0.5, 0.7], "expect": [0.3, 0.0], "tol": 1e-07, "units": "V", "tag": "typical", "note": "at a dip of the message: 0.3 V"},
  {"fn": "sent", "args": ["am", 0.5, 1.5], "expect": [-0.5, 0.0], "tol": 1e-07, "units": "V", "tag": "sign", "note": "too deep: the arrow has gone through the center to the other side"},
  {"fn": "sent", "args": ["am", 0.3, 0], "expect": [1.0, 0.0], "tol": 1e-07, "units": "V", "tag": "limit-zero", "note": "depth 0: only the carrier, an arrow that stands still"},
  {"fn": "sent", "args": ["dsb", 0.5, 1], "expect": [-1.0, 0.0], "tol": 1e-07, "units": "V", "tag": "sign", "note": "AM without a carrier points the other way at a dip"},
  {"fn": "sent", "args": ["dsb", 0.4, 0], "expect": [0.0, 0.0], "tol": 1e-07, "units": "V", "tag": "limit-zero", "note": "depth 0 without a carrier: nothing is sent"},
  {"fn": "sent", "args": ["pm", 0, 1], "expect": [0.54030230639, 0.84147098484], "tol": 1e-07, "units": "V", "tag": "typical", "note": "phase modulation at a peak: turned by 1 rad, the length still 1 V"},
  {"fn": "sent", "args": ["pm", 0.5, 1.5], "expect": [0.07073723109, -0.99749498962], "tol": 1e-06, "units": "V", "tag": "sign", "note": "at a dip it is turned the other way"},
  {"fn": "sent", "args": ["pm", 0.25, 1], "expect": [0.99999999949, 0.0], "tol": 1e-07, "units": "V", "tag": "typical", "note": "at a zero of the message it lies on the I axis"},
  {"fn": "sent", "args": ["iq", 0.1, 1], "expect": [0.80901699437, 0.80901699437], "tol": 1e-07, "units": "V", "tag": "typical", "note": "two messages at once, one on each axis"},
  {"fn": "sent", "args": ["iq", 1.5, 1], "expect": [-1.0, 1.0], "tol": 1e-07, "units": "V", "tag": "typical", "note": "at 1.5 ms both are at -1 V and at 1 V"},
  {"fn": "sent", "args": ["four", 0.2, 1], "expect": [0.70710678119, 0.70710678119], "tol": 1e-07, "units": "V", "tag": "typical", "note": "the first of the four phases: 45 degrees"},
  {"fn": "sent", "args": ["four", 0.5, 1], "expect": [-0.70710678119, 0.70710678119], "tol": 1e-07, "units": "V", "tag": "typical", "note": "exactly at 0.5 ms the second phase begins"},
  {"fn": "sent", "args": ["four", 2, 1], "expect": [-0.70710678119, -0.70710678119], "tol": 1e-07, "units": "V", "tag": "typical", "note": "the last instant still belongs to the last phase"},
  {"fn": "passband", "args": ["am", 0.05, 0.7], "expect": -1.66573956141, "tol": 1e-07, "units": "V", "tag": "typical", "note": "half a period of the carrier after a top: the lower edge of the envelope"},
  {"fn": "passband", "args": ["am", 0.025, 0.7], "expect": 0.0, "tol": 1e-07, "units": "V", "tag": "typical", "note": "a quarter of a period after a top the signal is zero, whatever the message"},
  {"fn": "passband", "args": ["am", 0.5, 1.5], "expect": -0.5, "tol": 1e-07, "units": "V", "tag": "sign", "note": "too deep: at a top of the bare carrier the signal is at a bottom"},
  {"fn": "passband", "args": ["dsb", 0.3, 1], "expect": -0.30901699437, "tol": 1e-07, "units": "V", "tag": "typical", "note": "at a top of the carrier it is the message itself"},
  {"fn": "passband", "args": ["pm", 0.1, 1], "expect": 0.69021007807, "tol": 1e-07, "units": "V", "tag": "typical", "note": "phase modulation: the top of the wave has moved away from the top of the carrier"},
  {"fn": "passband", "args": ["iq", 0.325, 1], "expect": -0.07845909573, "tol": 1e-07, "units": "V", "tag": "typical", "note": "a quarter of a period after a top only Q is left, with its sign turned"},
  {"fn": "passband", "args": ["four", 0.7, 1], "expect": -0.70710678119, "tol": 1e-07, "units": "V", "tag": "typical", "note": "the second phase at a top of the bare carrier"},
  {"fn": "spinning", "args": ["am", 0.1, 0.7], "expect": [1.56631189606, 0.0], "tol": 1e-07, "units": "V", "tag": "typical", "note": "after one whole turn of the carrier the spinning arrow is back on the I axis"},
  {"fn": "spinning", "args": ["am", 0.025, 0.7], "expect": [0.0, 1.69138183842], "tol": 1e-07, "units": "V", "tag": "typical", "note": "after a quarter turn it points straight up, and its shadow is zero"},
  {"fn": "spinning", "args": ["pm", 0.13, 1], "expect": [-0.84077133027, 0.54139040436], "tol": 1e-07, "units": "V", "tag": "typical", "note": "its shadow on the flat axis is the signal"},
  {"fn": "spinning", "args": ["iq", 0.4625, 0.8], "expect": [0.01933432708, 1.08077665617], "tol": 1e-07, "units": "V", "tag": "typical", "note": "the same for two messages"},
  {"fn": "received", "args": ["am", 0.7, 0.7, 0], "expect": [0.78368810394, 0.0], "tol": 1e-07, "units": "V", "tag": "limit-zero", "note": "no offset: what was sent"},
  {"fn": "received", "args": ["dsb", 0.5, 1, 500], "expect": [0.0, 1.0], "tol": 1e-07, "units": "V", "tag": "typical", "note": "500 Hz too fast: after 0.5 ms the picture has made a quarter turn, and nothing is left on I"},
  {"fn": "received", "args": ["dsb", 1, 1, 500], "expect": [-1.0, 0.0], "tol": 1e-07, "units": "V", "tag": "sign", "note": "after 1 ms it has made half a turn: the message is back upside down"},
  {"fn": "received", "args": ["dsb", 1, 1, -500], "expect": [-1.0, 0.0], "tol": 1e-07, "units": "V", "tag": "typical", "note": "too slow by as much: after half a turn the other way it is the same"},
  {"fn": "received", "args": ["dsb", 0.4, 1, -200], "expect": [-0.70894699644, -0.38974690945], "tol": 1e-07, "units": "V", "tag": "sign", "note": "too slow: the picture turns to the left"},
  {"fn": "received", "args": ["iq", 0.3, 1, 200], "expect": [-0.17355999228, 0.40107347794], "tol": 1e-07, "units": "V", "tag": "typical", "note": "the two messages leak into each other"},
  {"fn": "received", "args": ["four", 1.2, 1, 100], "expect": [0.03141075908, -0.99950656037], "tol": 1e-07, "units": "V", "tag": "typical", "note": "the third phase, turned by 43 degrees"},
  {"fn": "received", "args": ["pm", 1.3, 0.6, -500], "expect": [-0.72685308505, -0.68679297664], "tol": 1e-07, "units": "V", "tag": "typical", "note": "phase modulation with the largest offset"},
  {"fn": "length", "args": [[0.3, -0.4]], "expect": 0.5, "tol": 1e-07, "units": "V", "tag": "typical", "note": "the length of an arrow"},
  {"fn": "length", "args": [[0, 0]], "expect": 0.0, "tol": 1e-07, "units": "V", "tag": "limit-zero", "note": "no arrow"},
  {"fn": "angle", "args": [[1, 1]], "expect": 45.0, "tol": 1e-07, "units": "degrees", "tag": "typical", "note": "halfway between the axes"},
  {"fn": "angle", "args": [[0, -0.5]], "expect": -90.0, "tol": 1e-07, "units": "degrees", "tag": "sign", "note": "straight down"},
  {"fn": "angle", "args": [[-0.5, 0]], "expect": 180.0, "tol": 1e-07, "units": "degrees", "tag": "sign", "note": "to the left: 180 degrees and not -180"},
  {"fn": "angle", "args": [[0, 0]], "expect": null, "tol": 1e-07, "units": "degrees", "tag": "breaks", "note": "at the center the arrow has no direction"},
  {"fn": "frequency", "args": ["am", 0.3, 0.7], "expect": 10.0, "tol": 1e-07, "units": "kHz", "tag": "typical", "note": "AM never changes the frequency"},
  {"fn": "frequency", "args": ["am", 0.4, 1.5], "expect": 10.0, "tol": 1e-07, "units": "kHz", "tag": "typical", "note": "also not when the arrow points the other way"},
  {"fn": "frequency", "args": ["pm", 0.75, 1], "expect": 11.00000000038, "tol": 1e-07, "units": "kHz", "tag": "typical", "note": "the message rises fastest here: 1 kHz above the carrier"},
  {"fn": "frequency", "args": ["pm", 0.25, 1], "expect": 8.99999999964, "tol": 1e-07, "units": "kHz", "tag": "sign", "note": "it falls fastest here: 1 kHz below"},
  {"fn": "frequency", "args": ["pm", 0.25, 1.5], "expect": 8.49999996988, "tol": 1e-06, "units": "kHz", "tag": "sign", "note": "with a larger swing: 1.5 kHz below"},
  {"fn": "frequency", "args": ["pm", 0, 1], "expect": 9.99999999991, "tol": 1e-07, "units": "kHz", "tag": "typical", "note": "at a peak of the message the angle stands still for a moment"},
  {"fn": "frequency", "args": ["pm", 0.6, 0], "expect": 10.0, "tol": 1e-07, "units": "kHz", "tag": "limit-zero", "note": "depth 0: the bare carrier"},
  {"fn": "frequency", "args": ["iq", 0.25, 1], "expect": 11.41421356237, "tol": 1e-07, "units": "kHz", "tag": "typical", "note": "two messages turn the arrow as well: 1.41 kHz above the carrier"},
  {"fn": "frequency", "args": ["iq", 0.9, 0.4], "expect": 9.09182183999, "tol": 1e-07, "units": "kHz", "tag": "typical", "note": "smaller messages turn it just as fast"},
  {"fn": "frequency", "args": ["four", 0.8, 1], "expect": 10.0, "tol": 1e-07, "units": "kHz", "tag": "typical", "note": "between two jumps the four phases run at the frequency of the carrier"},
  {"fn": "frequency", "args": ["dsb", 0.25, 1], "expect": null, "tol": 1e-07, "units": "kHz", "tag": "breaks", "note": "the arrow is at the center, so there is nothing to turn"},
  {"fn": "turned", "args": [50, 1], "expect": -18.0, "tol": 1e-07, "units": "degrees", "tag": "typical", "note": "50 Hz too fast: 18 degrees behind after 1 ms"},
  {"fn": "turned", "args": [-500, 2], "expect": 360.0, "tol": 1e-07, "units": "degrees", "tag": "typical", "note": "500 Hz too slow: a full turn ahead after 2 ms"},
  {"fn": "turned", "args": [0, 1.3], "expect": 0.0, "tol": 1e-07, "units": "degrees", "tag": "limit-zero", "note": "tuned right: the picture stands still"},
  {"fn": "turned", "args": [50, 1000000.0], "expect": -18000000.0, "tol": 0.001, "units": "degrees", "tag": "limit-infinity", "note": "however small the offset, it goes on turning: 50,000 turns after 1000 s"},
  {"fn": "left", "args": [0, 1.7], "expect": 1.0, "tol": 1e-07, "units": "", "tag": "limit-zero", "note": "tuned right: all of the message stays on I"},
  {"fn": "left", "args": [500, 0.25], "expect": 0.70710678119, "tol": 1e-07, "units": "", "tag": "typical", "note": "an eighth of a turn: 0.71 of it is left"},
  {"fn": "left", "args": [500, 0.5], "expect": 0.0, "tol": 1e-07, "units": "", "tag": "typical", "note": "a quarter turn: nothing"},
  {"fn": "left", "args": [-500, 1], "expect": -1.0, "tol": 1e-07, "units": "", "tag": "sign", "note": "half a turn: all of it, upside down"},
  {"fn": "leak", "args": [0, 1.7], "expect": 0.0, "tol": 1e-07, "units": "", "tag": "limit-zero", "note": "tuned right: nothing comes over from Q"},
  {"fn": "leak", "args": [500, 0.5], "expect": 1.0, "tol": 1e-07, "units": "", "tag": "typical", "note": "a quarter turn: I reads what was sent on Q"},
  {"fn": "leak", "args": [-200, 0.3], "expect": -0.36812455268, "tol": 1e-07, "units": "", "tag": "sign", "note": "too slow: it comes over upside down"}
]
```

## Misconceptions

- “The complex envelope is complex because the signal is.” What the tool shows instead: from outside, the shadow of the arrow is the signal, one real voltage. Two real numbers describe its amplitude and its phase, and one complex number carries both.
- “Q is what is left over when I is wrong.” What the tool shows instead: with two messages, Q is a second road at the same frequency with a message of its own. Only a receiver that is off mixes the two.
- “Phase modulation changes the envelope a little.” What the tool shows instead: the arrow never changes its length, whatever the depth, and the envelope is a flat line.

## Quiz hooks

The same content is in `rubrics/signals/modulation.json`.

### `complex-envelope`

- L2 looks like: writes a given signal around a carrier as I and Q, goes from an amplitude and a phase to I and Q and back, and builds the signal from a given envelope.
- L3 looks like: sketches the path of the arrow for a given modulation; explains why the signal is the shadow of the arrow once that turns with the carrier; predicts how the arrow moves when the amplitude or the phase changes.
- L4 looks like: works out a filter, a delay or a mixer directly on the envelope, without going back to the carrier; says when a slow arrow is a good description, which takes a band that is narrow against the carrier.
- Missteps:
  - takes the signal itself to be complex
  - loses the minus sign of the sine part, and so reads every angle backward
  - forgets the factor of two after mixing down and filtering
- Seeds, to be varied and never asked word for word:
  - predict: The same signal is described with a carrier that is 1 kHz higher: what does its arrow do now, and what about it stays the same?
  - explain: Why two real numbers for each moment are enough to describe a wave around a carrier, and why one is not.
  - limit: The band around the carrier gets wider and wider, until it is as wide as the carrier frequency itself: what becomes of the picture of a slow arrow?
  - transfer: A pendulum whose swing slowly changes is seen only in the light of a lamp that flashes once in each period: what does one see, and which of the two numbers is missing?

### `quadrature-modulation`

- L2 looks like: builds the signal from two messages, and finds what comes out of each branch of the receiver, with the factor that the mixing leaves.
- L3 looks like: explains with an average over one period why the cosine branch does not hear the message on the sine; predicts what a phase error in the receiver does to both.
- L4 looks like: compares the band and the power with other ways to send two messages; names what spoils the separation, such as a phase error, two unequal branches or a channel that is not symmetric about the carrier.
- Missteps:
  - thinks that messages in the same band can never be separated
  - expects a phase error only to weaken the messages, and forgets that each leaks into the other
  - adds the two amplitudes as they are, although they stand at a right angle
- Seeds, to be varied and never asked word for word:
  - predict: The receiver's carrier is 30° behind: what is heard in the branch that should hold only the first message?
  - explain: Why the product of a cosine and a sine of one frequency leaves nothing after the filter, although neither of them is zero.
  - limit: The phase error grows from 0° to 90°: what does each branch deliver at the two ends?
  - connect: How is sending two messages on one frequency like giving a vector by its two coordinates, and what does a turned pair of axes do to them?

### `phase-modulation`

- L2 looks like: writes the signal for a given message, and finds its instantaneous frequency and the largest deviation from the carrier.
- L3 looks like: sketches the path of the arrow for a small and for a large swing; explains why the envelope stays flat; predicts where the wave is squeezed and where it is stretched.
- L4 looks like: chooses between modulating the phase and modulating the amplitude for a given amplifier and channel; shows with the arrow why a small swing looks like AM with its carrier turned by a quarter turn, and when that stops being true.
- Missteps:
  - expects the frequency to be highest where the message is highest, which is true of FM
  - thinks that a constant message can be read without a reference for the phase
  - takes a flat envelope for a signal without sidebands
- Seeds, to be varied and never asked word for word:
  - predict: The message is a triangle wave: what do the frequency and the envelope of the signal do?
  - explain: Why an amplifier that clips the tops of the wave does little harm to phase modulation, and ruins AM.
  - limit: The swing grows until the arrow reaches half a turn to each side: what goes wrong at the receiver?
  - transfer: The ticks of a clock come a little early and a little late, in step with a slow vibration: how is that phase modulation, and what is the message?

### `carrier-offset`

- L2 looks like: finds the angle by which the picture has turned after a given time, and what a receiver that reads one axis gets then.
- L3 looks like: explains the fading on one axis as the projection of a turning arrow; predicts which way the picture turns when the receiver runs too fast or too slow, and what the spectrum of the received envelope does.
- L4 looks like: finds the offset from what is received, by the turning of known symbols or by the place of a line in the spectrum, and undoes it; says which ways of sending are not hurt, and how large an offset can be before it can no longer be told.
- Missteps:
  - treats an offset like a fixed phase error, and expects a constant loss
  - turns the picture back with the wrong sign, and doubles the offset
  - expects an envelope detector to suffer as well
- Seeds, to be varied and never asked word for word:
  - predict: A steady arrow is received with an offset of 200 Hz and looked at once in each ms: where are the points, and after how many looks do they repeat?
  - explain: Why the spectrum of a real message splits into two copies when only one axis is read, and only moves when both are.
  - limit: The offset gets smaller and smaller without ever being zero: is a short message hurt, and is an endless one?
  - transfer: A wheel with one painted spoke seems to turn slowly backward on film: what plays the part of the carrier, of the receiver and of the offset?

## Where this shows up

- `complex-envelope`: the arrow of this page.
- `quadrature-modulation`: two messages at once, one on each axis.
- `phase-modulation`: the message is in the angle, and the length stays the same.
- `carrier-offset`: the picture turns at a steady rate. A receiver stops it by turning its readings back at the same rate.
- `envelope-detection`: reads only the length. It needs no carrier of its own, and it fails when the arrow passes the center.
- `synchronous-demodulation`: reads only *I*, so it needs the exact phase of the carrier.
- `frequency-modulation`: the message says how fast the angle turns.
- `constellation`: the four places at which the arrow stops. More places carry more bits at a time.
- `ft-frequency-shift`: riding along moves the part of the spectrum around 10 kHz down to zero. Its mirror image goes from −10 kHz to −20 kHz, and a filter takes it away.
- `phasors-impedance`: a phasor is an arrow that stands still, because its wave never changes.
- Later: EE 142: the two mixers of a radio front end deliver I and Q, and everything after them works on the slow arrow.

## Page text

The `<title>` is "Complex envelope · momentos". `*x*` stands for a variable in italics. On the page *I* is in `--c1`, *Q* in `--c2`, "envelope" and "length" in `--c3`, and "angle" in `--c4`.

- Header `Concept:` Apart from its carrier, a passband signal is a slow arrow I + jQ: its length is the envelope and its angle is the phase
- Header `Course:` EE 121 (complex envelope, quadrature modulation, phase modulation, carrier offset)
- Header `Play with:` Choose what is sent and how deep, move through the time, put the receiver off by a few hertz, and step off the turntable
- Header `Should click:` AM moves the arrow along a line and phase modulation along a circle, and a receiver that is off sees the whole picture turn
- Title: Riding along with the carrier
- Lede: A radio wave swings fast and says little. Here it makes 10 swings in each ms, while the message takes 1 ms for one. Ride along with the carrier, and its swinging is gone. What is left is a slow arrow, and it holds everything that was sent.
- Key of `plane`: the arrow · the angle · I · Q, and from outside: the arrow · the angle · the signal
- Names of the panels of `time`: the signal and its envelope · at the receiver: I and Q · at the receiver: the angle, and while Δf is not 0 also: dotted: as it was sent
- Caption of `plane`: The arrow at the chosen time. Pale: the way of its tip in the 2 ms, for someone who rides along. With “ride along” you turn with the receiver's own carrier and see what it sees. Without it you stand outside, and the shadow of the arrow on the flat axis is the signal.
- Caption of `time`: The upright lines in the top panel are 0.1 ms apart, at the tops of the bare carrier. While the receiver runs too fast or too slow, dotted lines show what was sent. Drag the line through the time, or focus it and use the arrow keys.
- What should click:
  - **The arrow is the slow part.** Untick “ride along” and move the time in small steps. The whole picture turns with the carrier, and the shadow of the arrow is the signal. Tick it again: you turn along, and only the slow part still moves.
  - **AM runs along a line.** At the depth 0.7 the arrow slides between 0.3 V and 1.7 V, and its angle stays 0°. Now set the depth to 1.5. At 0.5 ms the arrow has gone through the center to −0.5 V. Who reads only the length takes that for +0.5 V.
  - **Phase modulation runs along a circle.** The length stays 1 V, so the envelope is a flat line. The message is in the angle, which swings by 57° to each side at the depth 1. Where it turns fastest, the wave is squeezed or stretched: it runs at 9 kHz at 0.25 ms, and at 11 kHz at 0.75 ms.
  - **Two messages, one frequency.** *Q* rides on a carrier that is a quarter turn ahead of that of *I*, and neither disturbs the other. The arrow is bound to no line and to no circle now, and each axis reads its own message.
  - **A receiver that runs too fast.** Send AM without a carrier, and set the receiver off by 500 Hz. The picture turns once in 2 ms. After 0.5 ms all of the message has gone from *I* to *Q*, and after 1 ms it is back on *I*, upside down. Who reads only *I* hears it fade in and out. Who reads the length notices nothing.
  - **The signal is real.** At the antenna there is one voltage. An amplitude and a phase describe it, and the complex number only keeps those two together.
  - **What the page leaves out.** Here the carrier is only 10 times as fast as the message, so that you can see its swings. On the air it is often a thousand times as fast. And a real sender cannot jump from one phase to the next. It rounds the corners.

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

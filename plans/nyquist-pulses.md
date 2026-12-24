# Plan: Pulses that leave each other alone

```json plan
{
  "id": "nyquist-pulses",
  "title": "Pulses that leave each other alone",
  "status": "stub",
  "kind": "tool",
  "courses": ["EE 121"],
  "topics": ["nyquist-criterion", "raised-cosine", "intersymbol-interference", "eye-diagram"],
  "prerequisites": ["fourier-transform", "sampling-theorem", "rect-and-sinc"],
  "size": "L",
  "tool": "signals/symbols/nyquist-pulses.html"
}
```

## Concept

Pulses may overlap as much as they like, as long as each one is zero at the instants at which the others are read. In frequency that means: copies of the pulse's spectrum, one symbol rate apart, add up to a flat line.

## Picture

One symbol every T = 1 ms. The symbols are ±1 V.

Figure 1 (900 by 300): time from −1 ms to 9 ms. Eight symbols, each with its own scaled pulse drawn thin, and their sum drawn heavy. Vertical ticks at the reading instants, with a dot on the sum. The part of each reading that comes from the neighbors is drawn as a short bar beside the dot.

Figure 2 (440 by 280): the spectrum P(f) of one pulse against f from −1.5 kHz to 1.5 kHz, its copies shifted by ±1 kHz drawn thin, and the sum of all copies drawn heavy.

Figure 3 (440 by 280): the eye: the wave of 64 fixed symbols, cut into pieces of 2 ms and laid on top of each other, with the reading instant marked.

Readouts: the roll-off β, the bandwidth (1 + β)/2T in Hz, the largest leftover from the neighbors in volts, the height of the eye at the reading instant in volts, and the ripple of the sum of copies in percent.

Colors: `--c1` the pulse of one symbol and its spectrum, `--c2` the sum of the pulses and the eye, `--c3` the leftover from the neighbors, `--c4` the sum of the copies in frequency.

## Interaction

Controls: the roll-off β from 0 to 1 in steps of 0.05. The width of the pulse, as the ratio of its own symbol time to T, from 0.7 to 1.5 in steps of 0.05, where 1 is a match. The reading instant from −0.5 ms to 0.5 ms off the middle, in steps of 0.02 ms, also dragged as a line in the eye. Each symbol in figure 1 can be flipped with a click, or with Enter.

What should click: at a match the readings are exact although the pulses overlap wildly, and the sum of the copies is flat. Make the pulse a little too wide in time and the copies no longer meet: the flat line dips, and every reading carries some of its neighbors. β does not change the readings at the right instant. It decides how fast the eye closes when the instant is wrong, and what that costs in bandwidth.

## Misconception

“Pulses must not overlap.” They may, and in a narrow band they must. Second: “a wider band is wasted.” It pays for a pulse whose tail dies quickly, so that a small error in timing costs little. Third: “the brick-wall sinc is the best pulse, because it takes the least band.” Its tail falls only like 1/t, and a small timing error lets many neighbors in.

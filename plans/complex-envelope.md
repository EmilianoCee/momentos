# Plan: Riding along with the carrier

```json plan
{
  "id": "complex-envelope",
  "title": "Riding along with the carrier",
  "status": "stub",
  "kind": "tool",
  "courses": ["EE 121"],
  "topics": ["complex-envelope", "quadrature-modulation", "phase-modulation", "carrier-offset"],
  "prerequisites": ["complex-exponential", "amplitude-modulation"],
  "size": "L",
  "tool": "signals/modulation/complex-envelope.html"
}
```

## Concept

Everything a passband signal says, apart from its carrier, is in a slow arrow: its length is the envelope and its angle is the phase. Ride along at the carrier's frequency and the arrow is all that is left.

## Picture

A carrier of 10 kHz and a message of 1 kHz, over 2 ms.

Figure 1 (420 by 420, both axes from −2 to 2 in volts): the I-Q plane. The path of the complex envelope I(t) + jQ(t), and the arrow at the present time t.

Figure 2 (900 by 260): the passband signal x(t) = I(t) cos(2πf_c t) − Q(t) sin(2πf_c t) against time, with the envelope ±|I + jQ| drawn on it, and the present time as a line.

Figure 3 (440 by 260): the message as the receiver gets it back from the angle, and from I alone, against time.

Readouts: I, Q, the length in volts, the angle in degrees, the present frequency in kHz, and the receiver's offset Δf in Hz.

Colors: `--c1` I and what is read from it, `--c2` Q, `--c3` the length: the envelope, `--c4` the angle and the frequency.

## Interaction

Controls: buttons choose what is sent: AM with a carrier, AM without one, phase modulation, two messages on I and Q, and four phases one after the other. The time t is dragged in figure 2, and moves by 0.01 ms with the arrow keys. The depth of the modulation from 0 to 1.5. The offset Δf of the receiver from −500 Hz to 500 Hz in steps of 10 Hz. A play button, which is off at the start and stays off under reduced motion.

What should click: AM moves the arrow along a line, phase modulation moves it along a circle, and two messages move it anywhere in the plane. An offset at the receiver turns the whole picture, and a receiver that reads only I hears the message fade in and out.

## Misconception

“The complex envelope is complex because the signal is.” The signal is real. Two real numbers describe its amplitude and its phase, and one complex number carries both. Second: “Q is what is left when I is wrong.” It is a second road at the same frequency. Third: “phase modulation changes the envelope.” Its arrow never changes in length.

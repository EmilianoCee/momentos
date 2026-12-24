# Plan: The flow of a state-space system

```json plan
{
  "id": "state-flow",
  "title": "The flow of a state-space system",
  "status": "stub",
  "kind": "tool",
  "courses": ["EE 128", "EE 120"],
  "topics": ["state-modes", "internal-stability", "state-feedback", "pole-placement"],
  "prerequisites": ["eigenvectors", "state-space-model"],
  "size": "L",
  "tool": "systems/state-space/state-flow.html"
}
```

## Concept

ẋ = Ax gives every point of the plane a velocity. The eigenvalues of A say where the flow goes: into the origin, away from it, or around it. Feedback u = −Kx changes the matrix, and with it the flow.

## Picture

A plant with two states and one input: x₁ a position in meters, x₂ a velocity in meters per second, ẋ₂ = −a₀x₁ − a₁x₂ + u.

Figure 1 (440 by 440, axes ±2 m and ±4 m/s): the state plane. A grid of short arrows for the flow, the path from the start x(0), and the eigenvectors as lines when the eigenvalues are real.

Figure 2 (440 by 440, real part from −6 to 3, imaginary part from −5 to 5, in 1/s): the complex plane. The eigenvalues of A as open marks and those of A − BK as filled ones, with the stable half tinted.

Figure 3 (900 by 260): x₁ and the input u against time, from 0 s to 6 s.

Readouts: both eigenvalues in 1/s, K, the largest |u| in m/s², the time after which x₁ stays within 2% of its start, and one word for the flow: node, focus, center or saddle, with stable or unstable.

Colors: `--c1` the state and its path, `--c2` the input u, `--c3` the eigenvalues with feedback, `--c4` the eigenvalues without it.

## Interaction

Controls: the start x(0) is dragged in figure 1. The filled eigenvalues are dragged in figure 2, as a pair or along the real axis, and K follows from them. The plant's a₀ from −4 to 9 and a₁ from −2 to 6. A checkbox turns the feedback off. Every handle moves with the arrow keys, by 0.1.

What should click: the left half of figure 2 means that every path ends at the origin. A distance up from the real axis means that it turns on the way. With real eigenvalues, a start on an eigenvector stays on that line. And the farther left the eigenvalues are dragged, the quicker the state settles and the harder the input has to push in the first moment.

## Misconception

“Stable means that the state shrinks from the start.” A path can swing far out before it comes in. Second: “place the poles as far left as you like.” The input grows with the square of that distance. Third: “the output looks fine, so the system is stable.” A mode that the output does not see can still run away.

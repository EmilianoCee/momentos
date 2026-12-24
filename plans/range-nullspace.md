# Plan: What a matrix can reach, and what it loses

```json plan
{
  "id": "range-nullspace",
  "title": "What a matrix can reach, and what it loses",
  "status": "stub",
  "kind": "tool",
  "courses": ["EECS 127", "EE 128"],
  "topics": ["range-nullspace", "rank-nullity", "linear-systems"],
  "prerequisites": ["dot-product", "projection"],
  "size": "M",
  "tool": "maths/linear-algebra/range-and-null-space.html"
}
```

## Concept

Ax mixes the columns of A. When the columns point in different directions, the mixes fill the plane and every b has one x. When they line up, the outputs collapse onto a line, and just as much is lost at the input: a whole line of x goes to zero.

## Picture

A = [a₁ a₂], two columns in the plane, of plain numbers.

Figure 1 (440 by 440, axes from −3 to 3, equal scales): the inputs. A grid of points, the arrow x, and, when the rank is 1, the null space as a line through the origin, with the line through x that is parallel to it: all the inputs that give the same output.

Figure 2 (440 by 440, axes from −4 to 4): the outputs. The same grid after A. The columns a₁ and a₂ as arrows, Ax built from them tip to tail, the target b, and the range: the whole plane tinted, or a line. When b cannot be reached, the closest point that can, and the gap.

Readouts: the rank, the size of the null space, their sum (always 2), the determinant, the number of solutions of Ax = b (one, none, or a whole line), the solution x, or the shortest one, and the distance from b to the range.

Colors: `--c1` a₁ and its part x₁a₁, `--c2` a₂ and its part x₂a₂, `--c3` the target b and the solutions, `--c4` the null space and the inputs that share an output.

## Interaction

Controls: x, a₁, a₂ and b are dragged, and move by 0.1 with the arrow keys. A checkbox snaps a₂ onto the line of a₁, which makes the rank exactly 1. Buttons set three matrices: the identity, a shear, and one of rank 1. A button puts x on a solution.

What should click: turn a₂ onto the line of a₁. The grid on the right folds flat into a line, and at that moment a line appears on the left: every x on it goes to the same place. One dimension of output is gone, and one dimension of input is free. With b off the line there is no x at all, and with b on it there are infinitely many.

## Misconception

“Two equations in two unknowns have one solution.” Only if the columns point in different directions. Second: “the null space is where Ax lands when it is zero.” It is a set of inputs, and it lives in the left picture. Third: “a small determinant means nearly no solution.” There is one, and it moves far when b moves a little.

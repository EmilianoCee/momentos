# EECS 127: curriculum

<!-- Generated from curricula/eecs-127.json by scripts/build.py. Do not edit: edit the JSON. -->

**EECS 127: Optimization Models in Engineering.** Tier 1. Scope taken from SP26.

Built from:

- Homework 1 to 14 of Spring 2026, which define the current scope
- One version of each of the four Spring 2026 quizzes
- 16 past exams from Spring 2016 to Spring 2024, tagged part by part
- The course reader, Spring 2024 edition
- The Spring 2026 course calendar and syllabus

Notes:

- Spring 2026 had no midterm: four short quizzes in discussion with no notes (20%), participation (15%) and a final (65%). Homework carried no marks. A later term may differ.
- All four Spring 2026 quizzes in the survey repeat a homework problem of that term: homework 2, 3, 6 and 9. The homework is the best preparation for them.
- Quizzes count as exam items here (see docs/decisions/0014-quizzes-are-exam-items.md).
- The exams from 2019 to 2024 followed midterms, so their finals say little about units 1 to 5. With no midterm, a final may give the linear algebra more room.
- The Fenchel conjugate is in the Spring 2026 calendar but in none of the homework, quizzes or exams seen, so it is flagged not-yet-assessed.
- LASSO is written both with and without a factor 1/2 on the squared error. With it the soft threshold is λ, without it λ/2. Check which one a question uses.
- Discussions are not included: they were not available when this was built.
- The three exams of Spring 2016 come from an earlier form of the course, then called EE 127. Two of their ideas have no homework or later exam item: the subgradient and the barrier method. Both are flagged old-exams-only.

## Mastery target

L4 on every concept marked 4 below, L3 on the rest. The levels and what counts as evidence are in [docs/levels.md](../docs/levels.md).

## Outline and coverage

Weight is how much a concept is assessed: an exam item counts 1, halved for every 4 years of age; a homework, discussion, lab or practice item counts 0.5 in the scope term and 0.25 before it. The identifiers name where it is assessed, so you can find the item in your own copy of the materials.

### Norms and least squares

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [dot product](../index.html#dot-product) | L4 | 2.155 | 1.655 | SP26 HW1 Q3a, SP24 MT Q11c, SP23 FINAL Q5b, SP20 FINAL Q6b |  |  |
| [Cauchy-Schwarz](../index.html#cauchy-schwarz) | L4 | 4.298 | 2.298 | SP26 HW3 Q1a, SP26 HW3 Q1b, SP26 HW5 Q1a, SP26 HW7 Q5b, SP24 FINAL Q10c, SP24 FINAL Q14c, SP24 MT Q10, SP16 MT1 Q7 |  |  |
| [norm](../index.html#norm) | L4 | 14.052 | 11.052 | SP26 HW1 Q3a, SP26 HW13 Q3b, SP26 HW3 Q1a, SP26 HW3 Q1b, SP26 HW5 Q5b, SP26 HW5 Q5c, SP24 FINAL Q14a, SP24 FINAL Q14c, and 20 more |  |  |
| [dual norm](../index.html#dual-norm) | L4 | 3.111 | 2.611 | SP26 HW12 Q3b, SP23 MT Q13a, SP23 MT Q13b, SP23 MT Q13c, SP20 FINAL Q9d, SP19 FINAL Q10b, SP16 MT1 Q4 |  |  |
| [projection](../index.html#projection) | L4 | 5.569 | 3.069 | SP26 HW3 Q3g, SP26 HW4 Q3e, SP26 HW5 Q4a, SP26 HW5 Q4b, SP26 HW6 Q4c, SP24 FINAL Q5b, SP24 MT Q11c, SP20 MT Q4c, and 5 more |  | [built](../plans/least-squares.md) |
| [linear systems](../index.html#linear-systems) | L4 | 3.961 | 2.461 | SP26 HW1 Q5a, SP26 HW2 Q4b, SP26 HW2 Q4c, FA23 MT Q6a, FA23 MT Q6b, SP23 FINAL Q13d, FA22 MT Q9a, SP16 FINAL Q1 |  | [built](../plans/range-nullspace.md) |
| [least squares](../index.html#least-squares) | L4 | 10.038 | 5.538 | SP26 HW1 Q4a, SP26 HW1 Q4b, SP26 HW1 Q4c, SP26 HW12 Q4b, SP26 HW5 Q2c, SP26 HW5 Q2d, SP26 HW7 Q4d, SP26 HW7 Q4e, and 16 more |  | [built](../plans/least-squares.md) |
| [choosing the error measure](../index.html#error-norms) | L4 | 3.5 | 0 | SP26 HW12 Q4a, SP26 HW12 Q4c, SP26 HW13 Q3b, SP26 HW13 Q3d, SP26 HW13 Q3e, SP26 HW14 Q1a, SP26 HW14 Q1b |  |  |

### Subspaces and QR

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [Gram-Schmidt and QR](../index.html#gram-schmidt-qr) | L4 | 7.319 | 4.319 | SP26 HW1 Q3b, SP26 HW2 Q1c, SP26 HW2 Q4a, SP26 HW2 Q4b, SP26 HW2 Q4c, SP26 HW6 Q1d, FA23 MT Q9c, FA23 MT Q9d, and 9 more |  |  |
| [orthonormal matrix](../index.html#orthonormal-matrix) | L4 | 6.288 | 4.288 | SP26 HW1 Q3b, SP26 HW2 Q4b, SP26 HW4 Q4a, SP26 HW6 Q1a, FA23 MT Q9a, FA23 MT Q9d, SP23 MT Q9a, FA22 MT Q3a, and 5 more |  |  |
| [range and null space](../index.html#range-nullspace) | L4 | 18.822 | 9.822 | SP26 QUIZ2 Q1b, SP26 QUIZ2 Q1c, SP26 HW1 Q5a, SP26 HW1 Q5b, SP26 HW1 Q6a, SP26 HW1 Q6b, SP26 HW1 Q6c, SP26 HW2 Q1a, and 30 more |  | [built](../plans/range-nullspace.md) |
| [rank and nullity](../index.html#rank-nullity) | L4 | 7.831 | 5.831 | SP26 QUIZ2 Q1c, SP26 HW1 Q5b, SP26 HW11 Q2b, SP26 HW2 Q1d, SP26 HW3 Q5c, SP24 MT Q9b, FA23 MT Q4b, FA23 MT Q4c, and 7 more |  | [built](../plans/range-nullspace.md) |
| [orthogonal complement](../index.html#orthogonal-complement) | L4 | 4.245 | 1.745 | SP26 HW2 Q1a, SP26 HW2 Q1b, SP26 HW2 Q1c, SP26 HW2 Q1d, SP26 HW5 Q2b, FA23 MT Q6c, FA22 MT Q7e, SP20 FINAL Q6b, and 1 more |  | [built](../plans/least-squares.md) |
| [minimum-norm solution](../index.html#minimum-norm-solution) | L4 | 2.095 | 1.595 | SP26 HW5 Q2e, FA23 MT Q6c, FA22 MT Q9b, FA22 MT Q9e |  |  |

### Symmetric matrices and the SVD

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [determinant](../index.html#determinant) | L4 | 2 | 0 | SP26 HW2 Q5a, SP26 HW2 Q5b, SP26 HW2 Q5c, SP26 HW3 Q4d |  |  |
| [eigenvectors](../index.html#eigenvectors) | L4 | 5.828 | 2.828 | SP26 QUIZ1 Q1a, SP26 QUIZ1 Q1b, SP26 HW2 Q2, SP26 HW2 Q3, SP26 HW3 Q2a, SP26 HW3 Q2b, SP26 HW3 Q2c, SP26 HW6 Q5e, and 3 more |  |  |
| [spectral theorem](../index.html#spectral-theorem) | L4 | 11.594 | 8.594 | SP26 QUIZ1 Q1a, SP26 QUIZ1 Q1b, SP26 HW2 Q2, SP26 HW2 Q3, SP26 HW3 Q4a, SP26 HW3 Q4c, SP26 HW4 Q3c, SP26 HW6 Q5a, and 13 more |  | [built](../plans/quadratic-form.md) |
| [Rayleigh quotient](../index.html#rayleigh-quotient) | L4 | 5.491 | 2.991 | SP26 HW3 Q3h, SP26 HW4 Q3a, SP26 HW5 Q3a, SP26 HW5 Q5a, SP26 HW6 Q4b, SP23 MT Q11, SP23 MT Q7a, FA22 MT Q8, and 5 more |  | [built](../plans/quadratic-form.md) |
| [positive semidefinite](../index.html#positive-semidefinite) | L4 | 16.728 | 9.728 | SP26 HW3 Q4a, SP26 HW6 Q4b, SP26 HW6 Q5a, SP26 HW6 Q5b, SP26 HW6 Q5c, SP26 HW6 Q5d, SP26 HW6 Q5e, SP26 HW7 Q3b, and 27 more |  | [built](../plans/quadratic-form.md) |
| [matrix square root](../index.html#matrix-square-root) | L4 | 2.707 | 1.207 | SP26 HW3 Q4b, SP26 HW6 Q5c, SP26 HW6 Q5d, SP24 MT Q9a, FA22 MT Q8 |  |  |
| [trace](../index.html#trace) | L4 | 4.473 | 2.973 | SP26 HW5 Q1a, SP26 HW5 Q1b, SP26 HW8 Q3, FA23 FINAL Q6a, FA23 FINAL Q8, SP23 MT Q13a, SP23 MT Q13b, SP19 MT1 Q4a, and 1 more |  |  |
| [singular value decomposition](../index.html#svd) | L4 | 30.917 | 21.917 | SP26 QUIZ2 Q1a, SP26 QUIZ2 Q1b, SP26 QUIZ2 Q1c, SP26 QUIZ2 Q1d, SP26 HW3 Q2d, SP26 HW3 Q4b, SP26 HW3 Q4c, SP26 HW3 Q4d, and 51 more |  | [built](../plans/svd.md) |
| [principal components](../index.html#pca) | L4 | 13.078 | 5.078 | SP26 HW3 Q3a, SP26 HW3 Q3b, SP26 HW3 Q3c, SP26 HW3 Q3d, SP26 HW3 Q3e, SP26 HW3 Q3f, SP26 HW3 Q3g, SP26 HW3 Q3h, and 19 more |  |  |
| [matrix norm](../index.html#matrix-norm) | L4 | 13.455 | 9.455 | SP26 HW5 Q1a, SP26 HW5 Q1b, SP26 HW5 Q1c, SP26 HW5 Q3a, SP26 HW5 Q3b, SP26 HW5 Q5a, SP26 HW5 Q5b, SP26 HW5 Q5c, and 20 more |  | [built](../plans/svd.md) |
| [low-rank approximation](../index.html#low-rank-approximation) | L4 | 8.534 | 5.034 | SP26 HW1 Q6c, SP26 HW5 Q4c, SP26 HW5 Q4d, SP26 HW6 Q1a, SP26 HW6 Q1b, SP26 HW6 Q1c, SP26 HW6 Q1d, FA23 MT Q9a, and 10 more |  |  |
| [pseudo-inverse](../index.html#pseudo-inverse) | L4 | 2.948 | 1.448 | SP26 HW5 Q2d, SP26 HW5 Q2e, SP26 HW9 Q2f, FA23 MT Q6a, FA22 MT Q9b, SP20 MT Q6f |  |  |
| [power iteration](../index.html#power-iteration) | L4 | 2 | 1.5 | SP26 HW3 Q2c, FA22 MT Q7a, FA22 MT Q7b, FA22 MT Q7c |  |  |

### Vector calculus

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [gradient](../index.html#gradient) | L4 | 5.883 | 3.883 | SP26 HW4 Q1b, SP26 HW4 Q1c, SP26 HW7 Q5a, SP26 HW7 Q5b, SP24 MT Q8a, FA23 MT Q8a, FA23 MT Q8b, SP23 MT Q12a, and 3 more |  |  |
| [level sets](../index.html#level-sets) | L4 | 3.802 | 1.802 | SP26 HW10 Q2a, SP26 HW11 Q4a, SP26 HW3 Q4a, SP26 HW4 Q1c, SP24 FINAL Q8a, SP23 MT Q5b, FA22 FINAL Q4b |  |  |
| [directional derivative](../index.html#directional-derivative) | L4 | 1 | 0 | SP26 HW7 Q5a, SP26 HW7 Q5b |  |  |
| [Jacobian](../index.html#jacobian) | L4 | 1.802 | 1.302 | SP26 HW4 Q1a, SP24 MT Q8b, SP23 MT Q7b |  |  |
| [chain rule for vectors](../index.html#multivariable-chain-rule) | L4 | 5.186 | 2.186 | SP26 HW4 Q1a, SP26 HW4 Q1b, SP26 HW4 Q2a, SP26 HW4 Q2b, SP26 HW4 Q2c, SP26 HW4 Q2d, SP24 FINAL Q13, SP24 MT Q8a, and 2 more |  |  |
| [Hessian](../index.html#hessian) | L4 | 2.953 | 2.453 | SP26 HW4 Q1b, SP24 MT Q8a, FA23 MT Q8a, FA22 MT Q4b, SP20 MT Q1a, SP19 MT1 Q4d |  |  |
| [Taylor approximation](../index.html#taylor-approximation) | L4 | 1 | 0 | SP26 HW4 Q1c, SP26 HW7 Q5a |  |  |
| [level ground at a minimum](../index.html#first-order-optimality) | L4 | 7.608 | 4.608 | SP26 HW13 Q4b, SP26 HW13 Q4c, SP26 HW5 Q2c, SP26 HW7 Q3d, SP26 HW8 Q1a, SP26 HW9 Q2a, SP24 FINAL Q8b, FA23 FINAL Q10, and 9 more |  |  |
| [shapes of a quadratic](../index.html#unconstrained-quadratic) | L4 | 7.901 | 2.901 | SP26 HW13 Q1a, SP26 HW7 Q4a, SP26 HW7 Q4b, SP26 HW7 Q4c, SP26 HW7 Q4d, SP26 HW7 Q4e, SP26 HW9 Q2a, SP26 HW9 Q2b, and 9 more |  | [built](../plans/quadratic-form.md) |

### Ridge regression and its relatives

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [condition number](../index.html#condition-number) | L4 | 3.207 | 0.707 | SP26 HW13 Q1c, SP26 HW13 Q1d, SP26 HW13 Q1e, SP26 HW5 Q3b, SP26 HW8 Q1e, SP24 FINAL Q8a |  | [built](../plans/svd.md) |
| [ridge regression](../index.html#ridge-regression) | L4 | 6.577 | 3.077 | SP26 HW13 Q4e, SP26 HW13 Q4f, SP26 HW13 Q5d, SP26 HW7 Q6d, SP26 HW8 Q1a, SP26 HW8 Q1b, SP26 HW8 Q1g, SP24 MT Q11d, and 6 more |  | [built](../plans/ridge-lasso.md) |
| [Tikhonov regularization](../index.html#tikhonov-regularization) | L4 | 2.284 | 1.784 | SP26 HW12 Q4b, SP23 MT Q12a, SP23 MT Q12b, SP19 MT1 Q7b, SP19 MT1 Q7c |  |  |
| [principal component regression](../index.html#pc-regression) | L4 | 1.414 | 1.414 | SP24 MT Q11d, SP24 MT Q11e | not-yet-assessed |  |
| [fitting as the likeliest guess](../index.html#mle-map-regression) | L3 | 0.5 | 0 | SP26 HW7 Q1c |  |  |

### Convexity

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [convex set](../index.html#convex-set) | L4 | 9.646 | 4.646 | SP26 HW6 Q2b, SP26 HW6 Q2c, SP26 HW6 Q2d, SP26 HW6 Q4a, SP26 HW6 Q4b, SP26 HW6 Q4c, SP26 HW7 Q3a, SP26 HW7 Q3b, and 14 more |  |  |
| [convex hull](../index.html#convex-hull) | L4 | 1.095 | 0.595 | SP26 HW7 Q3c, SP23 MT Q8d |  |  |
| [hyperplanes and half-spaces](../index.html#hyperplane-halfspace) | L4 | 10.297 | 6.797 | SP26 QUIZ3 Q1c, SP26 HW11 Q2a, SP26 HW11 Q2b, SP26 HW11 Q2c, SP26 HW11 Q2d, SP26 HW11 Q2e, SP26 HW6 Q2b, SP26 HW6 Q2c, and 12 more |  |  |
| [separating hyperplane](../index.html#separating-hyperplane) | L4 | 1.595 | 0.595 | SP26 HW11 Q5, SP26 HW14 Q4b, FA23 FINAL Q15b |  |  |
| [cones](../index.html#cones) | L4 | 2.878 | 2.378 | SP26 HW8 Q3, FA23 FINAL Q14b, FA23 FINAL Q14c, FA23 FINAL Q9a, FA23 FINAL Q9b |  |  |
| [convex function](../index.html#convex-function) | L4 | 13.331 | 10.331 | SP26 HW12 Q1c, SP26 HW13 Q5a, SP26 HW7 Q1a, SP26 HW7 Q1b, SP26 HW7 Q1d, SP26 HW7 Q2a, SP24 FINAL Q10a, SP24 MT Q5a, and 20 more |  |  |
| [subgradient](../index.html#subgradient) | L3 | 0.53 | 0.53 | SP16 FINAL Q3a, SP16 FINAL Q3b, SP16 MT2 Q3 | old-exams-only |  |
| [epigraph](../index.html#epigraph) | L4 | 0.354 | 0.354 | SP20 MT Q1b | old-exams-only |  |
| [tangents stay below](../index.html#first-order-convexity) | L4 | 2.866 | 2.366 | SP26 QUIZ3 Q1a, SP26 HW6 Q3a, FA23 FINAL Q13, SP23 FINAL Q13f, SP16 FINAL Q7b |  |  |
| [curvature never negative](../index.html#second-order-convexity) | L4 | 7.12 | 4.62 | SP26 HW10 Q4a, SP26 HW6 Q2a, SP26 HW7 Q1b, SP26 HW7 Q1c, SP26 HW7 Q1d, SP24 FINAL Q10a, SP24 MT Q5a, FA23 FINAL Q11a, and 6 more |  |  |
| [building convex functions](../index.html#convexity-preserving-operations) | L4 | 10.875 | 7.375 | SP26 QUIZ3 Q1a, SP26 QUIZ3 Q1b, SP26 QUIZ3 Q1c, SP26 HW10 Q1a, SP26 HW13 Q3a, SP26 HW6 Q2a, SP26 HW6 Q2d, SP26 HW6 Q3a, and 13 more |  |  |
| [perspective of a function](../index.html#perspective-function) | L4 | 3 | 2 | SP26 QUIZ3 Q1b, SP26 QUIZ3 Q1c, SP26 HW6 Q3b, SP26 HW6 Q3c |  |  |

### Descent methods

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [gradient descent](../index.html#gradient-descent) | L4 | 9.486 | 6.986 | SP26 HW13 Q2, SP26 HW7 Q6a, SP26 HW7 Q6c, SP26 HW8 Q1b, SP26 HW8 Q1f, SP24 FINAL Q8b, SP24 MT Q7, FA23 FINAL Q13, and 10 more |  | [built](../plans/gradient-descent.md) |
| [step size and speed](../index.html#gd-convergence) | L4 | 10.845 | 5.345 | SP26 HW13 Q1d, SP26 HW13 Q1e, SP26 HW7 Q6a, SP26 HW7 Q6b, SP26 HW7 Q6c, SP26 HW7 Q6d, SP26 HW8 Q1b, SP26 HW8 Q1c, and 14 more |  | [built](../plans/gradient-descent.md) |
| [between two bowls](../index.html#strong-convexity-and-smoothness) | L4 | 0.595 | 0.595 | FA23 FINAL Q13 | not-yet-assessed |  |
| [stochastic gradient descent](../index.html#stochastic-gradient-descent) | L4 | 1.5 | 0 | SP26 HW8 Q1f, SP26 HW8 Q1h, SP26 HW8 Q1i |  |  |
| [projected gradient descent](../index.html#projected-gradient-descent) | L3 | 0 | 0 |  | reader-only |  |
| [Newton's method](../index.html#newtons-method) | L4 | 5.642 | 4.642 | SP26 HW13 Q1a, SP26 HW13 Q2, SP24 FINAL Q13, FA23 FINAL Q4c, SP23 FINAL Q6a, SP23 FINAL Q6b, FA22 FINAL Q12a, FA22 FINAL Q12d, and 3 more |  |  |
| [coordinate descent](../index.html#coordinate-descent) | L4 | 1 | 0 | SP26 HW13 Q1b, SP26 HW13 Q1c |  |  |

### Duality and the KKT conditions

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [optimization problem](../index.html#optimization-problem) | L4 | 3.629 | 3.129 | SP26 HW9 Q1a, SP24 FINAL Q9c, SP23 MT Q5a, FA22 FINAL Q5a, FA22 FINAL Q6b, SP19 FINAL Q9c, SP16 MT1 Q1a, SP16 MT1 Q1b, and 1 more |  |  |
| [approached but never reached](../index.html#infimum-vs-minimum) | L4 | 1.677 | 0.177 | SP26 HW10 Q3c, SP26 HW10 Q4b, SP26 HW10 Q4c, SP16 MT1 Q1c |  |  |
| [convex problem](../index.html#convex-problem) | L4 | 9.495 | 4.995 | SP26 QUIZ4 Q1c, SP26 HW10 Q2a, SP26 HW10 Q3a, SP26 HW10 Q4a, SP26 HW10 Q5a, SP26 HW13 Q3a, SP26 HW7 Q2b, SP26 HW7 Q3d, and 12 more |  |  |
| [rewriting a problem](../index.html#problem-transformations) | L4 | 5.009 | 3.509 | SP26 HW13 Q4a, SP26 HW9 Q3a, SP26 HW9 Q3b, SP24 FINAL Q10b, SP24 FINAL Q7b, SP23 FINAL Q9a, FA22 FINAL Q6a, FA22 FINAL Q6c, and 1 more |  |  |
| [lids and slack variables](../index.html#epigraph-reformulation) | L4 | 10.62 | 5.62 | SP26 HW11 Q1, SP26 HW11 Q4c, SP26 HW12 Q1a, SP26 HW12 Q1d, SP26 HW12 Q2a, SP26 HW12 Q3a, SP26 HW12 Q4a, SP26 HW13 Q3c, and 14 more |  |  |
| [active constraints](../index.html#active-constraints) | L4 | 8.254 | 4.754 | SP26 HW10 Q2a, SP26 HW10 Q3a, SP26 HW11 Q3b, SP26 HW14 Q2h, SP26 HW14 Q4a, SP26 HW7 Q3d, SP26 HW9 Q3b, SP24 FINAL Q10b, and 8 more |  |  |
| [Lagrangian](../index.html#lagrangian) | L4 | 13.435 | 7.935 | SP26 QUIZ4 Q1a, SP26 QUIZ4 Q1b, SP26 HW10 Q1b, SP26 HW10 Q5b, SP26 HW14 Q2d, SP26 HW14 Q2e, SP26 HW8 Q5a, SP26 HW9 Q2e, and 19 more |  | [built](../plans/lagrangian-duality.md) |
| [dual problem](../index.html#dual-problem) | L4 | 18.047 | 10.047 | SP26 QUIZ4 Q1b, SP26 QUIZ4 Q1c, SP26 HW10 Q3c, SP26 HW10 Q4b, SP26 HW10 Q4c, SP26 HW10 Q4d, SP26 HW12 Q3b, SP26 HW12 Q3c, and 29 more |  | [built](../plans/lagrangian-duality.md) |
| [weak duality](../index.html#weak-duality) | L4 | 3.129 | 2.129 | SP26 HW8 Q4, SP26 HW9 Q1b, FA23 FINAL Q5e, SP20 FINAL Q9c, SP20 FINAL Q9e, SP20 FINAL Q9f, SP19 MT2 Q5d, SP16 MT2 Q1d |  | [built](../plans/lagrangian-duality.md) |
| [who moves first](../index.html#minimax-inequality) | L4 | 2.245 | 1.245 | SP26 HW12 Q3b, SP26 HW9 Q1b, FA23 FINAL Q12b, SP20 FINAL Q9d, SP19 FINAL Q11a |  |  |
| [strong duality](../index.html#strong-duality) | L4 | 11.185 | 6.185 | SP26 HW10 Q1b, SP26 HW10 Q1c, SP26 HW10 Q2b, SP26 HW10 Q3c, SP26 HW10 Q4d, SP26 HW10 Q4e, SP26 HW13 Q5c, SP26 HW14 Q2b, and 15 more |  | [built](../plans/lagrangian-duality.md) |
| [Slater's condition](../index.html#slaters-condition) | L4 | 7.952 | 4.952 | SP26 HW10 Q2b, SP26 HW10 Q3b, SP26 HW10 Q4e, SP26 HW13 Q5c, SP26 HW14 Q2b, SP26 HW9 Q3e, SP24 FINAL Q11b, FA23 FINAL Q5d, and 7 more |  |  |
| [KKT conditions](../index.html#kkt-conditions) | L4 | 10.267 | 5.767 | SP26 HW10 Q2c, SP26 HW10 Q3b, SP26 HW10 Q5c, SP26 HW10 Q5d, SP26 HW10 Q5e, SP26 HW14 Q2c, SP26 HW14 Q2f, SP26 HW14 Q3b, and 15 more |  |  |
| [barrier method](../index.html#barrier-method) | L3 | 0.354 | 0.354 | SP16 FINAL Q5b, SP16 FINAL Q5c | old-exams-only |  |
| [complementary slackness](../index.html#complementary-slackness) | L4 | 6.823 | 4.823 | SP26 HW10 Q5d, SP26 HW10 Q5e, SP26 HW14 Q2i, SP26 HW14 Q3a, SP24 FINAL Q11c, SP24 FINAL Q6b, FA23 FINAL Q11b, SP23 FINAL Q12a, and 6 more |  | [built](../plans/linear-program.md) |
| [shadow price](../index.html#shadow-price) | L4 | 2.884 | 0.884 | SP26 HW10 Q1a, SP26 HW10 Q1b, SP26 HW10 Q1c, SP26 HW10 Q1d, SP24 FINAL Q6b, SP16 MT2 Q1g |  | [built](../plans/linear-program.md) |
| [Fenchel conjugate](../index.html#fenchel-conjugate) | L3 | 0 | 0 |  | not-yet-assessed |  |

### Problem classes: LP, QP, SOCP

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [linear program](../index.html#linear-program) | L4 | 14.822 | 7.822 | SP26 HW11 Q1, SP26 HW11 Q3a, SP26 HW11 Q3b, SP26 HW11 Q4a, SP26 HW11 Q4b, SP26 HW11 Q4c, SP26 HW11 Q4e, SP26 HW12 Q1a, and 22 more |  | [built](../plans/linear-program.md) |
| [corners of a polyhedron](../index.html#polyhedron-vertex) | L4 | 5.844 | 3.844 | SP26 HW11 Q3a, SP26 HW11 Q3b, SP26 HW11 Q4d, SP26 HW11 Q4e, SP24 FINAL Q6a, FA23 FINAL Q12a, SP23 FINAL Q10a, SP23 FINAL Q11, and 3 more |  | [built](../plans/linear-program.md) |
| [dual of a linear program](../index.html#lp-duality) | L4 | 3.896 | 1.896 | SP26 HW8 Q5b, SP26 HW8 Q5c, SP26 HW9 Q5a, SP26 HW9 Q5b, SP24 FINAL Q6b, FA23 FINAL Q5c, SP23 FINAL Q10b |  |  |
| [quadratic program](../index.html#quadratic-program) | L4 | 13.552 | 9.052 | SP26 QUIZ4 Q1a, SP26 QUIZ4 Q1b, SP26 QUIZ4 Q1c, SP26 HW12 Q1b, SP26 HW12 Q1d, SP26 HW12 Q6, SP26 HW13 Q3c, SP26 HW14 Q2a, and 15 more |  |  |
| [quadratic constraints](../index.html#qcqp) | L4 | 1.689 | 1.189 | SP26 HW12 Q6, SP23 FINAL Q8a, SP23 FINAL Q8b |  |  |
| [second-order cone program](../index.html#socp) | L4 | 8.026 | 4.526 | SP26 HW12 Q1b, SP26 HW12 Q2a, SP26 HW12 Q2b, SP26 HW12 Q3a, SP26 HW12 Q3b, SP26 HW12 Q3c, SP26 HW12 Q6, SP24 FINAL Q12a, and 8 more |  |  |
| [semidefinite program](../index.html#semidefinite-program) | L4 | 1.358 | 1.358 | SP24 MT Q6, SP20 FINAL Q8b, SP19 FINAL Q9d | not-yet-assessed |  |
| [from words to a problem](../index.html#optimization-modeling) | L4 | 5.423 | 3.423 | SP26 HW12 Q2a, SP26 HW12 Q2b, SP26 HW12 Q4a, SP26 HW12 Q5a, SP24 FINAL Q9a, SP24 FINAL Q9b, SP23 FINAL Q11, SP20 FINAL Q6a, and 5 more |  |  |
| [ladder of problem classes](../index.html#problem-taxonomy) | L4 | 3.595 | 1.595 | SP26 HW12 Q1b, SP26 HW12 Q1c, SP26 HW12 Q6, SP26 HW14 Q2a, FA23 FINAL Q4a, FA22 FINAL Q11a, FA22 FINAL Q9a |  |  |

### Sparsity, support vector machines and games

| Concept | Target | Weight | Exams | Assessed in | Flags | Plan |
|---|---|---|---|---|---|---|
| [LASSO](../index.html#lasso) | L4 | 9.018 | 4.518 | SP26 HW12 Q1d, SP26 HW12 Q5a, SP26 HW12 Q5b, SP26 HW12 Q5c, SP26 HW13 Q4a, SP26 HW13 Q4b, SP26 HW13 Q4c, SP26 HW13 Q4f, and 8 more |  | [built](../plans/ridge-lasso.md) |
| [why the 1-norm gives zeros](../index.html#l1-sparsity) | L4 | 5.414 | 1.914 | SP26 HW12 Q5a, SP26 HW12 Q5c, SP26 HW13 Q4d, SP26 HW13 Q4e, SP26 HW13 Q4f, SP26 HW13 Q5e, SP26 HW3 Q1b, SP24 FINAL Q14d, and 3 more |  | [built](../plans/ridge-lasso.md) |
| [soft thresholding](../index.html#soft-thresholding) | L4 | 2 | 0.5 | SP26 HW13 Q4b, SP26 HW13 Q4c, SP26 HW13 Q4d, FA22 FINAL Q10 |  | [built](../plans/ridge-lasso.md) |
| [a price or a budget](../index.html#penalty-constraint-equivalence) | L4 | 2.5 | 0 | SP26 HW13 Q5a, SP26 HW13 Q5b, SP26 HW13 Q5c, SP26 HW13 Q5d, SP26 HW13 Q5e |  |  |
| [support vector machine](../index.html#support-vector-machine) | L4 | 3.487 | 1.487 | SP26 HW14 Q2i, SP26 HW14 Q3c, SP26 HW14 Q4a, SP26 HW14 Q4b, FA23 FINAL Q15a, FA23 FINAL Q15b, SP19 FINAL Q12c |  |  |
| [soft-margin SVM](../index.html#soft-margin-svm) | L4 | 7.163 | 3.663 | SP26 HW14 Q2a, SP26 HW14 Q2e, SP26 HW14 Q2f, SP26 HW14 Q2g, SP26 HW14 Q3a, SP26 HW14 Q3b, SP26 HW14 Q3c, SP23 FINAL Q9b, and 8 more |  |  |
| [matrix games](../index.html#matrix-game) | L4 | 2.378 | 2.378 | FA23 FINAL Q12a, FA23 FINAL Q12b, FA23 FINAL Q12c, SP19 FINAL Q11a, SP19 FINAL Q11b | not-yet-assessed |  |

## Priority order

Heaviest first. Study and build tools in this order.

1. singular value decomposition (30.917)
2. range and null space (18.822)
3. dual problem (18.047)
4. positive semidefinite (16.728)
5. linear program (14.822)
6. norm (14.052)
7. quadratic program (13.552)
8. matrix norm (13.455)
9. Lagrangian (13.435)
10. convex function (13.331)
11. principal components (13.078)
12. spectral theorem (11.594)
13. strong duality (11.185)
14. building convex functions (10.875)
15. step size and speed (10.845)
16. lids and slack variables (10.62)
17. hyperplanes and half-spaces (10.297)
18. KKT conditions (10.267)
19. least squares (10.038)
20. convex set (9.646)
21. convex problem (9.495)
22. gradient descent (9.486)
23. LASSO (9.018)
24. low-rank approximation (8.534)
25. active constraints (8.254)
26. second-order cone program (8.026)
27. Slater's condition (7.952)
28. shapes of a quadratic (7.901)
29. rank and nullity (7.831)
30. level ground at a minimum (7.608)
31. Gram-Schmidt and QR (7.319)
32. soft-margin SVM (7.163)
33. curvature never negative (7.12)
34. complementary slackness (6.823)
35. ridge regression (6.577)
36. orthonormal matrix (6.288)
37. gradient (5.883)
38. corners of a polyhedron (5.844)
39. eigenvectors (5.828)
40. Newton's method (5.642)
41. projection (5.569)
42. Rayleigh quotient (5.491)
43. from words to a problem (5.423)
44. why the 1-norm gives zeros (5.414)
45. chain rule for vectors (5.186)
46. rewriting a problem (5.009)
47. trace (4.473)
48. Cauchy-Schwarz (4.298)
49. orthogonal complement (4.245)
50. linear systems (3.961)
51. dual of a linear program (3.896)
52. level sets (3.802)
53. optimization problem (3.629)
54. ladder of problem classes (3.595)
55. choosing the error measure (3.5)
56. support vector machine (3.487)
57. condition number (3.207)
58. weak duality (3.129)
59. dual norm (3.111)
60. perspective of a function (3)
61. Hessian (2.953)
62. pseudo-inverse (2.948)
63. shadow price (2.884)
64. cones (2.878)
65. tangents stay below (2.866)
66. matrix square root (2.707)
67. a price or a budget (2.5)
68. matrix games (2.378)
69. Tikhonov regularization (2.284)
70. who moves first (2.245)
71. dot product (2.155)
72. minimum-norm solution (2.095)
73. determinant (2)
74. power iteration (2)
75. soft thresholding (2)
76. Jacobian (1.802)
77. quadratic constraints (1.689)
78. approached but never reached (1.677)
79. separating hyperplane (1.595)
80. stochastic gradient descent (1.5)
81. principal component regression (1.414)
82. semidefinite program (1.358)
83. convex hull (1.095)
84. coordinate descent (1)
85. directional derivative (1)
86. Taylor approximation (1)
87. between two bowls (0.595)
88. subgradient (0.53)
89. fitting as the likeliest guess (0.5)
90. barrier method (0.354)
91. epigraph (0.354)
92. Fenchel conjugate (0)
93. projected gradient descent (0)

## Course outline

- Weeks 1 to 2: least squares, norms, Gram-Schmidt and QR, the four subspaces, symmetric matrices
- Weeks 3 to 5: principal components, the SVD, vector calculus, low-rank approximation, ridge regression
- Week 6: convex sets and functions
- Weeks 7 to 8: gradient descent and stochastic gradient descent
- Weeks 8 to 11: weak and strong duality, the KKT conditions, the Fenchel conjugate
- Weeks 12 to 13: linear, quadratic and second-order cone programs, the 1-norm and LASSO, Newton's method
- Week 14: support vector machines

## Sources

- Course page and calendar, Spring 2026: <https://eecs127.github.io/> (accessed 2026-12-21)
- Syllabus, Spring 2026: <https://eecs127.github.io/syllabus/> (accessed 2026-12-21)
- Catalog entry: <https://undergraduate.catalog.berkeley.edu/courses/1063022> (accessed 2026-11-15)

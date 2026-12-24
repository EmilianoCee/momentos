# momentos

A place to build intuition for maths, physics, signals, systems and circuits, and to find out, with evidence,
how well you actually understand them.

It has three parts.

- **A knowledge map** ([`index.html`](index.html)): every idea is a piece of text, every folder a circle, and
  every hairline a connection that says what carries over from one idea to the next.
- **Small interactive tools:** drag a vector, sweep a frequency, watch a capacitor charge. Each one exists to make
  a single idea click.
- **A mastery record:** quizzes that find your level on each topic, grade your answers against written anchors,
  and bring topics back for review before you forget them.

The map, the tools, the plans and the quizzes are shared. Your levels and your history are yours: they live in a
folder that git ignores, so a fork never carries anyone else's record.

Most of this is built with an LLM and then checked. See [Accuracy](#accuracy).

## Start here

Open [`index.html`](index.html) in a browser. Click a topic to see what it builds on, what it leads to, a question
to check yourself with, and its tool if it has one. Scroll to zoom, drag to pan, press `/` to search. Upright text
has a tool behind it. *Italic* text is planned.

## Start your own record

One step, from the root of your fork (it needs Python 3, nothing else):

```bash
python3 scripts/learner.py init your-handle
```

That creates `learner/`, which is ignored by git and is its own private git repository. Pick a handle, not your
name. Then open `learner/profile.md`, list your courses, and ask an LLM that can read the repo for the onboarding
quiz ("onboard me"). [docs/learner-record.md](docs/learner-record.md) explains every file.

Pulling updates from the original repo can never touch `learner/`.

## Get quizzed

In Claude Code, or any agent that reads `AGENTS.md`, say one of these from the repo root:

| Say | What happens |
|---|---|
| `quiz me EE 120` | questions on that course, weakest and most overdue topics first, mixed across topics |
| `quiz me convolution` | one topic, pitched one level above where your evidence puts you |
| `review` | whatever is due today |
| `exam prep EE 105 FINAL` | questions weighted by how often each topic has been examined |
| `where am I` | your progress in each course against its mastery target |

The session reads your record, asks one question at a time, grades each answer, and writes the evidence back.

With no repo access (a chat in a browser), run this and paste what it prints:

```bash
python3 scripts/learner.py export --course "EE 120"
```

The chat ends with an evidence block. Paste it back with `python3 scripts/learner.py paste`.

### Make it a game

```bash
python3 scripts/game.py play
```

That opens a page with your rank, XP, daily and weekly challenges, badges, and a boss for every unit and exam. On a Mac, a
double click on `Play.command` in this folder does the same. The large button at the top of the page, **Play**, puts a past
question in front of you with the clock running. The game runs on your machine only. Every point is worked out from answers
you gave, so nobody can hand you XP, and XP never changes a level. The rules are in [docs/game.md](docs/game.md), and every
challenge and badge is in [game/CATALOG.md](game/CATALOG.md).

The page also deals drills: number questions that a script writes, marks and explains, with no LLM. They take a topic
to L2. After that the questions ask for reasons, and those need a reader.

### Practice on paper

The climb from L2 to L4 is done by hand. The game deals a sheet of real past questions from the exams, homework and
discussions you have collected. You work them on paper or a tablet with the clock running, lock each answer, and open the
cue, the hint and the solution one at a time if you are stuck. When the answer was written beforehand, the lock shows it, you
mark yourself, and the page says at once whether the question is won. Then you drop in a scan and an agent grades it.

**Ranked** is the other kind of sheet: past exam questions that the program picks, no help before the lock, and one number that
moves after each of them. It is the points out of 100 that you would earn on a past final today.

| Say | What happens |
|---|---|
| `give me a sheet, 50 minutes` | questions that fit the time and what you need, with a cue, a hint and a solution for each part |
| `grade my sheet` | points, level and the first wrong step for every part, recorded as evidence |
| `fill the shelf for EECS 127` | the answers of the questions that come next are written beforehand, so **Play** finds them ready |
| `write the ladders for my next ranked questions` | their answers are written beforehand, so you see each result at once |
| `load the questions of EE 121` | your new files become questions that can be dealt |

Your papers stay on your machine: git ignores them. How it works is in [docs/sheets.md](docs/sheets.md).

### The ladder

Understanding belongs to a topic, not to a person, so a level is kept per topic.

| Level | You can |
|---|---|
| L0 unseen | only recognize the name |
| L1 recognize | state the definition with notes open |
| L2 compute | solve the standard problems by procedure |
| L3 picture | explain why, sketch it, predict what a parameter change does |
| L4 use | solve an unfamiliar problem with it, and say where it breaks |
| L5 teach | derive it from scratch and connect it to other fields |

Mastery is L4, with evidence, still holding at a review a week or more later. A self-rating never counts for more
than L1. The rules are in [docs/levels.md](docs/levels.md), and why they are what they are is in
[docs/mastery.md](docs/mastery.md).

## Tool index

<!-- tool-index:begin (generated by scripts/build.py; do not edit) -->
| Tool | Topics on the map | What should click |
|---|---|---|
| [`circuits/amplifiers/current-mirror.html`](circuits/amplifiers/current-mirror.html) | current-source load, current mirror, diode-connected transistor, channel-length modulation | The copy is exact only when the two drains sit at the same voltage; any difference costs about λΔV, and below V_OV the mirror stops being a current source. |
| [`circuits/amplifiers/ideal-op-amp.html`](circuits/amplifiers/ideal-op-amp.html) | ideal op-amp, feedback | As A rises, the voltage between the inputs shrinks toward zero and the gain stops depending on A. The rule needs negative feedback and an output that is free to move. |
| [`circuits/amplifiers/single-stage-amplifiers.html`](circuits/amplifiers/single-stage-amplifiers.html) | intrinsic gain, common-source stage, common-gate stage, source follower, output swing | Common source inverts and amplifies, common gate takes its input at 1/g_m, the follower gives just under 1 from a low output resistance; each gain is a slope, and the swing ends where saturation ends. |
| [`circuits/amplifiers/small-signal-analysis.html`](circuits/amplifiers/small-signal-analysis.html) | operating point, small-signal analysis, MOS small-signal model, transconductance | g_m belongs to the bias point, not to the transistor: move the point and the slope changes. "Small" means small next to the overdrive. |
| [`circuits/kcl-kvl-resistors.html`](circuits/kcl-kvl-resistors.html) | Ohm's law, KCL, KVL, dividers, nodal analysis | Dots per second into a node equal dots per second out. Walking round a loop always returns to the height you started at. Dividers are those two rules applied once. |
| [`devices/mos/mos-capacitor.html`](devices/mos/mos-capacitor.html) | MOS capacitor, flatband voltage, accumulation, depletion, inversion, threshold voltage, MOS C–V curve | Below threshold the body answers deeper, with depletion; above it, at the surface, with electrons: the depletion stops growing and every further volt buys C_ox worth of channel charge. |
| [`devices/mos/mosfet-channel.html`](devices/mos/mosfet-channel.html) | MOSFET regions, triode region, pinch-off, square law | The current is the same in every slice, so a thinner sheet needs a stronger field; at V_DS = V_OV the sheet at the drain vanishes, the extra voltage drops across a short gap, and the current stops growing. |
| [`devices/pn-junction/diode-current.html`](devices/pn-junction/diode-current.html) | forward bias, minority-carrier profiles, diode I–V, diode small-signal model, diffusion capacitance, recombination and lifetime | The current is exponential because the barrier sets the edge density exponentially and the current is the slope from there; the light side and the shorter of W and L set I_S. |
| [`devices/pn-junction/pn-junction.html`](devices/pn-junction/pn-junction.html) | pn junction in equilibrium, depletion region, built-in potential, depletion width, reverse bias, depletion capacitance, diffusion current, Einstein relation | The light side holds the width; ρ, E and φ are each the integral of the one before; reverse bias widens the region as a square root and lowers C_j; and equilibrium is two large currents canceling, which needs D/μ = kT/q. |
| [`devices/semiconductors/carriers-and-doping.html`](devices/semiconductors/carriers-and-doping.html) | energy bands, intrinsic carriers, mass-action law, doping, potential and doping | Adding electrons removes holes, the dopants cancel to their difference, and every decade of density moves the Fermi level the same 59.9 meV. |
| [`devices/semiconductors/drift-and-mobility.html`](devices/semiconductors/drift-and-mobility.html) | mobility, drift current, resistivity, velocity saturation | The drift is a small bias on fast random motion; mobility is how much of each push survives to the next collision, so more dopants mean lower mobility and a resistivity that falls less than the doping rises. |
| [`maths/linear-algebra/least-squares.html`](maths/linear-algebra/least-squares.html) | projection, least squares, orthogonal complement | If the leftover leans toward a column, moving that way shortens it, so the shortest one is at right angles to every column |
| [`maths/linear-algebra/quadratic-form.html`](maths/linear-algebra/quadratic-form.html) | spectral theorem, Rayleigh quotient, positive semidefinite, shapes of a quadratic | Raising b makes one direction steeper and the other one flatter until the bowl is a trough and then a saddle. Ax lines up with x exactly where the height is largest and smallest |
| [`maths/linear-algebra/range-and-null-space.html`](maths/linear-algebra/range-and-null-space.html) | linear systems, range and null space, rank and nullity | Turn one column onto the line of the other: the outputs fold flat, and at that moment a line of inputs appears that all go to the same place |
| [`maths/linear-algebra/svd.html`](maths/linear-algebra/svd.html) | singular value decomposition, matrix norm, condition number | When Ax and Ap are at right angles, one is the longest arrow on the ellipse and the other the shortest, and their ratio is how much worse an error in y can get in x |
| [`maths/linear-algebra/vector-products.html`](maths/linear-algebra/vector-products.html) | dot product, projection, cross product | Both products come out of one right triangle: b split into a part along a and a part across a |
| [`maths/optimization/gradient-descent.html`](maths/optimization/gradient-descent.html) | gradient descent, step size and speed | One step size has to serve both axes: too long for the steep one and the path runs away, too short for the flat one and it crawls |
| [`maths/optimization/lagrangian-duality.html`](maths/optimization/lagrangian-duality.html) | Lagrangian, dual problem, weak duality, strong duality | The price tilts the power curve about a pin at the wall. When some tilt makes the pin the lowest point there is no gap, and on a bulge no tilt does |
| [`maths/optimization/linear-program.html`](maths/optimization/linear-program.html) | complementary slackness, shadow price, linear program, corners of a polyhedron | A shadow price is the slope of the best value against a limit: zero while there is room left, and good only until another wall takes over |
| [`maths/probability/decision-regions.html`](maths/probability/decision-regions.html) | Q function, maximum likelihood decision, probability of error, constellation | The noise only has to cover half the distance to the nearest neighbor. Turning and shifting change no errors, and a shift costs energy |
| [`maths/regression/ridge-lasso.html`](maths/regression/ridge-lasso.html) | ridge regression, LASSO, why the 1-norm gives zeros, soft thresholding | A disk is met at an ordinary point and a diamond often at a corner, and a corner is where a coefficient is exactly zero |
| [`signals/complex-periodicity.html`](signals/complex-periodicity.html) | complex plane, Euler's formula, complex exponential, periodicity | Continuous time always closes the loop (T = 2π/ω). Discrete time closes it only if a whole number of steps makes a whole number of turns, and a whole extra turn per step changes nothing you can see. |
| [`signals/modulation/complex-envelope.html`](signals/modulation/complex-envelope.html) | quadrature modulation, complex envelope, carrier offset, phase modulation | AM moves the arrow along a line and phase modulation along a circle, and a receiver that is off sees the whole picture turn |
| [`signals/sampling/aliasing.html`](signals/sampling/aliasing.html) | aliasing | The frequency axis folds like a paper strip at fs/2, fs, 3fs/2, …: going up past fs/2 the output comes back down. A fold mirrors the cosine, so its phase changes sign; a whole wrap by fs changes nothing. |
| [`signals/sampling/sampling-copies.html`](signals/sampling/sampling-copies.html) | sampling theorem, aliasing, reconstruction | Overlapping copies add, and no filter can take them apart again. Above 2W there is a whole range of cutoffs that work, from W to ωs − W, and it shrinks to nothing as ωs comes down to 2W. |
| [`signals/symbols/nyquist-pulses.html`](signals/symbols/nyquist-pulses.html) | intersymbol interference, Nyquist criterion for pulses, raised-cosine pulse, eye diagram | The pulses overlap wildly and every reading is still exact, as long as the copies of the spectrum add up to a flat line |
| [`systems/bode-plot.html`](systems/bode-plot.html) | transfer function, poles and zeros, Bode plot | At the corner the real and imaginary parts are equal, so /H/ is 1/√2 (−3 dB) and the phase is −45°; the phase needs a decade on each side to finish its turn. |
| [`systems/convolution.html`](systems/convolution.html) | convolution, properties of convolution | The area of x(τ)h(t − τ) is y(t); two boxes give a trapezoid whose ramps last the shorter width and whose flat top lasts the difference of the widths; an impulse spawns one whole shifted copy. |
| [`systems/rc-rl-step-response.html`](systems/rc-rl-step-response.html) | step response, first-order systems | Only v_C and i_L are continuous. Every other voltage and current can jump, and the circuits at t = 0⁺ and t → ∞ are resistor circuits you already know how to solve. |
| [`systems/region-of-convergence-z.html`](systems/region-of-convergence-z.html) | region of convergence, z-transform | A pole inside the ring gives a term that runs forward from n = 0, a pole outside it a term that runs backward from n = −1, with a minus sign. Stable means the unit circle is strictly inside the ring, never on its edge. |
| [`systems/region-of-convergence.html`](systems/region-of-convergence.html) | region of convergence | A pole left of the strip gives a term that runs forward from t = 0, a pole right of it a term that runs backward, with a minus sign. Stable means the jω axis is strictly inside the strip, never on its edge. |
| [`systems/state-space/state-flow.html`](systems/state-space/state-flow.html) | modes of a state-space system, internal stability, state feedback, pole placement | Eigenvalues on the left bring every path home, off the real axis they make it turn, and the farther left they are the harder the input has to push |
<!-- tool-index:end -->

## Add a tool

1. Start from confusion: something you can compute but cannot picture.
2. Ask for the next one on the list ("build the next tool"), or write a plan for your own idea ("write a plan for
   ..."). Plans are in [`plans/`](plans/BACKLOG.md), and their format is in [docs/plans.md](docs/plans.md).
3. The tool is one self-contained `.html` file in its topic's folder. The rules are in
   [docs/tools.md](docs/tools.md).
4. Before committing: `python3 scripts/build.py`, then `python3 scripts/check.py`.

## What is inside

```
index.html         the knowledge map (its data is generated from map/)
map/               the map's source, one small file per folder
maths/ physics/ signals/ systems/ circuits/ devices/    the tools, by area
curricula/         what each course covers, where it is assessed, and the mastery target
rubrics/           what each level looks like on each topic, for grading
plans/             one plan per tool, and the backlog in priority order
prompts/           the learning pre-prompt and the quiz protocol for a plain chat
templates/         the starting point for a tool and for a learner's record
scripts/           build, check, the learner record, the maths tests
docs/              the charter, the conventions, the decision records
AGENTS.md          the rules every LLM follows in this repo (CLAUDE.md imports it)
learner/           yours alone, never shared (created by the command above)
```

To add a course of your own, paste [prompts/add-my-courses.md](prompts/add-my-courses.md) into an agent. The work left on the shared content is in [docs/roadmap.md](docs/roadmap.md).

## Accuracy

A tool built by an LLM can look convincing and be subtly wrong: a sign error, a mislabeled axis, an approximation
that holds only in a special case. Three things guard against that here.

- Every tool keeps its maths apart from its drawing, with check cases beside it, and
  `node scripts/test-tools.js` runs them.
- A tool built from a plan carries the plan's check cases, which were computed by a separate reference script.
- The header of each tool has a `Checked:` line saying what was compared with what. It is only written for
  something that was actually checked.

That is not the same as checking a tool against your own lecture notes, which is still worth doing the first time
you use one. If something turns out wrong, fix it or delete it. A wrong intuition is worse than none.

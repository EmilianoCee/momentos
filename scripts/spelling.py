#!/usr/bin/env python3
"""American spelling, in words and in names in code, with one exception: the word "maths" stays.

  python3 scripts/spelling.py                    list the British words in the tracked files
  python3 scripts/spelling.py --fix              change them
  python3 scripts/spelling.py learner/ladders    look at other files or folders, also with --fix

The check "spelling" in scripts/check.py uses the same list. Links are left alone, and so is the CSS keyword disc.
"""

import re
import subprocess
import sys
from pathlib import Path

import momentos as m

# British on the left, American on the right. To add a word, add its forms too.
WORDS = dict(pair.split(":") for pair in """
acknowledgement:acknowledgment afterwards:afterward ageing:aging aluminium:aluminum amongst:among analogue:analog
analogues:analogs analyse:analyze analysed:analyzed analysing:analyzing anticlockwise:counterclockwise
apologise:apologize artefact:artifact artefacts:artifacts authorise:authorize authorised:authorized
backwards:backward behaviour:behavior behaviours:behaviors burnt:burned cancelled:canceled cancelling:canceling
capitalise:capitalize capitalised:capitalized catalogue:catalog catalogues:catalogs catalyse:catalyze
categorise:categorize centimetre:centimeter centimetres:centimeters centre:center centred:centered centres:centers
centring:centering channelled:channeled characterise:characterize characterised:characterized
characterises:characterizes cheque:check colour:color coloured:colored colouring:coloring colourless:colorless
colours:colors criticise:criticize crystallise:crystallize customise:customize defence:defense
diagonalisation:diagonalization diagonalise:diagonalize diagonalised:diagonalized digitise:digitize
digitised:digitized disc:disk discretisation:discretization discretise:discretize discretised:discretized
discs:disks draught:draft emphasise:emphasize emphasised:emphasized enrol:enroll enrolment:enrollment
equalisation:equalization equalise:equalize equalised:equalized equaliser:equalizer factorisation:factorization
factorise:factorize factorised:factorized favour:favor favourable:favorable favoured:favored favourite:favorite
favourites:favorites favours:favors fibre:fiber fibres:fibers finalise:finalize flavour:flavor flavours:flavors
focussed:focused focussing:focusing fulfil:fulfill fulfils:fulfills generalisation:generalization
generalise:generalize generalised:generalized generalises:generalizes grey:gray greyed:grayed greys:grays
harbour:harbor harmonise:harmonize honour:honor hypothesise:hypothesize idealisation:idealization idealise:idealize
idealised:idealized initialisation:initialization initialise:initialize initialised:initialized
instalment:installment ionisation:ionization ionise:ionize ionised:ionized ionises:ionizes ionising:ionizing
itemise:itemize judgement:judgment judgements:judgments kerb:curb kerbs:curbs kilometre:kilometer
kilometres:kilometers labelled:labeled labelling:labeling labour:labor leant:leaned learnt:learned levelled:leveled
levelling:leveling licence:license licences:licenses linearisation:linearization linearise:linearize
linearised:linearized linearises:linearizes linearising:linearizing litre:liter litres:liters localise:localize
localised:localized magnetisation:magnetization magnetised:magnetized manoeuvre:maneuver materialise:materialize
maximisation:maximization maximise:maximize maximised:maximized maximiser:maximizer maximises:maximizes
maximising:maximizing memorise:memorize memorised:memorized memorising:memorizing metre:meter metres:meters
micrometre:micrometer micrometres:micrometers millimetre:millimeter millimetres:millimeters
minimisation:minimization minimise:minimize minimised:minimized minimiser:minimizer minimisers:minimizers
minimises:minimizes minimising:minimizing mislabelled:mislabeled modelled:modeled modelling:modeling mould:mold
nanometre:nanometer nanometres:nanometers neighbour:neighbor neighbourhood:neighborhood neighbouring:neighboring
neighbourly:neighborly neighbours:neighbors neutralise:neutralize neutralised:neutralized
normalisation:normalization normalise:normalize normalised:normalized normalises:normalizes normalising:normalizing
offence:offense optimisation:optimization optimise:optimize optimised:optimized optimiser:optimizer
optimises:optimizes optimising:optimizing organise:organize organised:organized orthogonalise:orthogonalize
orthonormalise:orthonormalize paralyse:paralyze parameterise:parameterize parameterised:parameterized
parametrise:parametrize parametrised:parametrized penalise:penalize penalised:penalized penalises:penalizes
plough:plow polarisation:polarization polarised:polarized practise:practice practised:practiced practises:practices
practising:practicing prioritise:prioritize prioritised:prioritized programme:program programmes:programs
quantisation:quantization quantise:quantize quantised:quantized quantiser:quantizer randomise:randomize
randomised:randomized rationalise:rationalize realisation:realization realise:realize realised:realized
realises:realizes realising:realizing recognisable:recognizable recognise:recognize recognised:recognized
recognises:recognizes recognising:recognizing regularisation:regularization regularise:regularize
regularised:regularized rigour:rigor sceptic:skeptic sceptical:skeptical scrutinise:scrutinize signalling:signaling
skilful:skillful specialise:specialize specialised:specialized spelt:spelled stabilisation:stabilization
stabilise:stabilize stabilised:stabilized stabilises:stabilizes stabilising:stabilizing standardise:standardize
standardised:standardized storey:story storeys:stories summarise:summarize summarised:summarized
summarises:summarizes symmetrise:symmetrize synchronisation:synchronization synchronise:synchronize
synchronised:synchronized theatre:theater towards:toward travelled:traveled travelling:traveling tumour:tumor
tumours:tumors tunnelling:tunneling tyre:tire unlabelled:unlabeled utilise:utilize vapour:vapor vectorise:vectorize
visualisation:visualization visualise:visualize visualised:visualized whilst:while
""".split())

EXEMPT = {"scripts/spelling.py", "map/renames.json"}   # the list itself, and the old ids that records still use
SUFFIXES = {".md", ".json", ".py", ".js", ".mjs", ".html", ".css", ".txt", ".command", ""}
LEAVE = re.compile(r"https?://\S+|list-style(?:-type)?:\s*disc")
WORD = re.compile(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])")     # also the parts of a camelCase name


def american(word):
    """The American form of one word, in the same case, or None when the word is fine."""
    new = WORDS.get(word.lower())
    if not new:
        return None
    return new.upper() if word.isupper() and len(word) > 1 else new.capitalize() if word[0].isupper() else new


def change(text):
    """(the text in American spelling, [(line, old word, new word)])."""
    found, out, at = [], [], 0

    def words(part, start):
        def one(hit):
            new = american(hit.group(0))
            if new:
                found.append((text.count("\n", 0, start + hit.start()) + 1, hit.group(0), new))
            return new or hit.group(0)
        return WORD.sub(one, part)

    for keep in LEAVE.finditer(text):
        out += [words(text[at:keep.start()], at), keep.group(0)]
        at = keep.end()
    return "".join(out) + words(text[at:], at), found


def selftest():
    """[(case, got, wanted)]"""
    return [
        ("a word keeps its case", change("Colour, COLOUR and colour")[0], "Color, COLOR and color"),
        ("a part of a name in code changes", change("discsOf(labelledRow)")[0], "disksOf(labeledRow)"),
        ("maths stays", change("Maths and maths")[0], "Maths and maths"),
        ("a link stays", change("see https://example.org/colour now, colour")[0], "see https://example.org/colour now, color"),
        ("the CSS keyword stays", change("ul { list-style: disc; } .disc {}")[0], "ul { list-style: disc; } .disk {}"),
        ("the line of a word is given", change("one\ntwo colours")[1], [(2, "colours", "colors")]),
        ("a word inside a longer word is left alone", change("discuss, recentred")[0], "discuss, recentred"),
    ]


def looked_at(path):
    """The name of a file in this repo when it is one to look at, or None. A file outside the repo keeps its path."""
    path = Path(path).resolve()
    name = path.relative_to(m.ROOT).as_posix() if path.is_relative_to(m.ROOT) else str(path)
    return name if path.is_file() and path.suffix in SUFFIXES and name not in EXEMPT else None


def tracked():
    """Every file that git tracks or would track."""
    done = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=m.ROOT, capture_output=True, text=True)
    return [m.ROOT / line for line in done.stdout.splitlines() if line.strip()]


def files(paths):
    for given in paths:
        path = Path(given)
        yield from (p for p in sorted(path.rglob("*")) if p.is_file()) if path.is_dir() else [path]


def main():
    args = [a for a in sys.argv[1:] if a != "--fix"]
    fix, total = "--fix" in sys.argv, 0
    for path in files(args) if args else tracked():
        name = looked_at(path)
        if not name:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        new, found = change(text)
        total += len(found)
        for line, old, word in [] if fix else found:
            print(f"{name}:{line}: {old} -> {word}")
        if fix and found:
            path.write_text(new, encoding="utf-8")
            print(f"{name}: {len(found)} changed")
    print(f"{total} British words{' changed' if fix else ''}.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Materials: a picture of each question in the learner's own course files, so a practice sheet can show it.

    python3 scripts/materials.py scan                              read every course and write the pictures
    python3 scripts/materials.py scan --course "EECS 127"          one course
    python3 scripts/materials.py scan --source "EECS 127 SP24 MT"  one exam, homework or quiz
    python3 scripts/materials.py list                              questions found for each source, and what is missing
    python3 scripts/materials.py check                             the index points at files that exist
    python3 scripts/materials.py selftest                          test the parts on made-up input

It reads course-materials/ (never tracked), course-survey/*.tsv (which questions there are) and course-survey/files.json
(which file holds which source). It writes course-survey/pictures/index.json and PNG files, as docs/sheets.md describes.

In files.json, "solutions" equal to "file" says the file holds worked answers. A PDF with no printed "Solution:" then
gets pictures only of the questions with no red ink, and a markdown file of this kind gets no questions at all.

A PDF question gets one greyscale picture a page, from its number to the next one. Page headers, footers, scratch pages
and empty answer boxes are left out. Where a file prints solutions, each part is cut off before its solution. A markdown
question gets its first and last line. Nothing from a course file is written anywhere else.

Needs poppler (pdftotext and pdftoppm) for PDF files. Standard library only.
"""

import argparse
import csv
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import zlib
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import momentos as m  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MATERIALS = ROOT / "course-materials"
SURVEY = ROOT / "course-survey"
FILES = SURVEY / "files.json"
PICTURES = SURVEY / "pictures"
INDEX = PICTURES / "index.json"

DPI = 160
SLIDE_DPI = 110                  # a slide is much wider than a page
DARK = 235                       # a gray level below this is ink
TO_INK = bytes(1 if v < DARK else 0 for v in range(256))
MIN_PROSE = 60                   # letters. A range with fewer is an answer space, not a question


class Missing(Exception):
    """Something this checkout does not have. The message says what to do."""


# ---------------------------------------------------------------- names and tables

def source_course(source):
    return " ".join(source.split()[:2])


def slug(text):
    return re.sub(r"[^a-z0-9.]+", "-", text.lower()).strip("-")


def tables():
    """{source_id: [question, ...]} in the order the tables list them."""
    if not SURVEY.is_dir():
        raise Missing("course-survey/ is not in this checkout. It is local to one learner; there is nothing to scan.")
    found = {}
    for path in sorted(SURVEY.glob("*.tsv")):
        with open(path, newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                source, item = row.get("source_id"), row.get("item")
                if not source or not item:
                    continue
                question = m.split_item(item)[0]
                questions = found.setdefault(source, [])
                if question not in questions:
                    questions.append(question)
    if not found:
        raise Missing("course-survey/ has no table with the columns source_id and item.")
    return found


def files_map():
    if not FILES.is_file():
        raise Missing('course-survey/files.json is missing. Write it by hand: {"<source_id>": {"file": "<path in '
                      'course-materials>", "solutions": null, "minutes": null}}')
    return json.loads(FILES.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- words on a PDF page

def need_poppler():
    for tool in ("pdftotext", "pdftoppm"):
        if not shutil.which(tool):
            raise Missing(f"{tool} was not found. Install poppler (on macOS: brew install poppler).")


def pdf_pages(path):
    """[{w, h, lines: [{x0, y0, x1, y1, text, words: [(text, x0, y0)]}]}] in points, top of page is 0."""
    run = subprocess.run(["pdftotext", "-bbox-layout", str(path), "-"], capture_output=True, check=True)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", run.stdout.decode("utf-8", "replace"))
    space = "{http://www.w3.org/1999/xhtml}"
    pages = []
    for page in ET.fromstring(text).iter(space + "page"):
        lines = []
        for line in page.iter(space + "line"):
            words = [(w.text or "", float(w.get("xMin")), float(w.get("yMin"))) for w in line.findall(space + "word")]
            if words:
                lines.append(make_line(float(line.get("xMin")), float(line.get("yMin")),
                                       float(line.get("xMax")), float(line.get("yMax")), words))
        lines.sort(key=lambda item: (item["y0"], item["x0"]))
        pages.append({"w": float(page.get("width")), "h": float(page.get("height")), "lines": lines})
    return pages


def make_line(x0, y0, x1, y1, words):
    return {"x0": x0, "y0": y0, "x1": x1, "y1": y1, "words": words, "text": " ".join(w[0] for w in words)}


STYLES = (                       # the first style that finds the most numbers wins
    ("problem", re.compile(r"^(?:Problem|PROBLEM|Prob\.?|Question)\s*(\d{1,2})(?!\d)")),
    ("number", re.compile(r"^(\d{1,2})\.(?!\d)")),
    ("paren", re.compile(r"^\((\d{1,2})\)")),
    ("bracket", re.compile(r"^(\d{1,2})\)(?!\d)")),
    ("exercise", re.compile(r"^(?:Exercise\s*|Problem\s*#\s*)(\d{1,2})(?!\d)")),
    ("titled", re.compile(r"^(\d{1,2})\s+(?=[A-Z])")),
)


SCORE_LINE = re.compile(r":\s*_*\s*/\s*\d+\s*$")     # "Question 1: /30" on a cover is a score box, not a question


def sequence(pages, pattern, wanted):
    """Headings 1, 2, 3 ... in order, near one left margin. -> {number: (page, y, x)}

    The rules on a cover, its score table and a formula sheet can have the same numbers. So every "1" is tried, and of
    the runs that find the most numbers, the one with the most room between its headings holds the questions.
    """
    candidates = []
    for p, page in enumerate(pages):
        for line in page["lines"]:
            got = pattern.match(line["text"])
            if not got or line["x0"] >= 0.45 * page["w"]:
                continue
            row = " ".join(other["text"] for other in sorted(page["lines"], key=lambda o: o["x0"])
                           if abs(other["y0"] - line["y0"]) < 4)        # "/30" can be a line of its own
            if not SCORE_LINE.search(row):
                candidates.append((int(got.group(1)), p, line["y0"], line["x0"]))
    best, most = {}, (0, 0.0)
    for first in [c for c in candidates if c[0] == 1] or [None]:
        found = run_from(first, candidates, wanted)
        at = sorted((p * pages[0]["h"] + y) for p, y, _ in found.values())
        size = (sum(n <= wanted for n in found), sum(math.log(max(1.0, b - a)) for a, b in zip(at, at[1:])))
        if size > most:
            best, most = found, size
    return best


def run_from(first, candidates, wanted):
    """The run of headings that starts with this "1", or without one."""
    found, last, margin = {}, (-1, -1.0), None
    number = 1
    if first:
        found[1] = first[1:]
        number, last, margin = 2, first[1:3], first[3]
    while True:
        here = [c for c in candidates if c[0] == number and (c[1], c[2]) > last
                and (margin is None or -20 <= c[3] - margin <= 19)]
        if here:
            close = [c for c in here if margin is None or abs(c[3] - margin) <= 6]
            _, p, y, x = (close or here)[0]
            found[number] = (p, y, x)
            last, margin = (p, y), x
        elif number > wanted:
            break
        number += 1
    return found


def find_headings(pages, wanted):
    """The question headings of a paged document. wanted: the highest question number in the tables."""
    best = {}
    for _, pattern in STYLES:
        got = sequence(pages, pattern, wanted)
        if sum(n <= wanted for n in got) > sum(n <= wanted for n in best):
            best = got
    return best


def slide_headings(pages):
    """A slide deck: a title at the top starts a question, and questions are numbered by their order.
    Only the first slide of each title is kept, because later slides often give answers away. -> {number: page}"""
    seen, found = [], {}
    for p, page in enumerate(pages):
        for line in page["lines"]:
            if line["y0"] > 0.2 * page["h"] or line["x0"] > 0.2 * page["w"]:
                continue
            if re.match(r"^(?:Problem\s*\d+|\d+\.\s)", line["text"]):
                title = re.sub(r"\W+", "", line["text"].lower())[:30]
                if title not in seen:
                    seen.append(title)
                    found[len(seen)] = p
                break
    return found


HEADER_WORDS = re.compile(r"student ID|Name and SID|\bSID\b.*[:#]|your name|©|All Rights Reserved|"
                          r"EECS 127/227AT (?:Quiz|Midterm|Final)|^Page \d", re.I)


def page_edges(pages, headings=()):
    """[(top, bottom)] in points: what is left of each page without its running header and footer.

    headings: the (page, y) of each question. "Problem 2 (30 points)" at the top of a page is no running header.
    """
    seen = {}
    for p, page in enumerate(pages):
        for line in page["lines"]:
            if (line["y0"] < 0.14 * page["h"] or line["y0"] > 0.86 * page["h"]) and len(line["text"]) >= 8:
                seen.setdefault((re.sub(r"\d+", "#", line["text"]), round(line["y0"] / 8)), set()).add(p)
    edges = []
    for p, page in enumerate(pages):
        top, bottom = 0.0, page["h"]
        def furniture(line, high):
            if (p, line["y0"]) in headings:
                return False
            key = (re.sub(r"\d+", "#", line["text"]), round(line["y0"] / 8))
            place = line["x0"] > 0.8 * page["w"] if high else line["y0"] > 0.89 * page["h"] or line["text"] == str(p + 1)
            outside = (top == 0 or line["y0"] < top + 20) if high else (bottom == page["h"] or line["y1"] > bottom - 20)
            number = re.fullmatch(r"\d{1,3}(?: ?/ ?\d{1,3})?", line["text"]) and place and outside      # a bare page number. Further in, it is a number of the text
            margin = line["y0"] < 0.085 * page["h"] if high else line["y0"] > 0.9 * page["h"]
            return (margin and len(seen.get(key, ())) >= max(3, len(pages) // 4)) or number or HEADER_WORDS.search(line["text"])

        def rows(upwards):                      # lines side by side make one row; one furniture line marks the row
            done = []
            for line in sorted(page["lines"], key=lambda o: o["y0"], reverse=upwards):
                if done and abs(done[-1][0]["y0"] - line["y0"]) < 4:
                    done[-1].append(line)
                else:
                    done.append([line])
            return done

        for row in rows(False):              # from the top down: it ends at the first line of real text
            if row[0]["y0"] >= 0.14 * page["h"] or not any(furniture(line, True) for line in row):
                if row[0]["y0"] < 0.025 * page["h"]:
                    continue                    # clipped text left over above the running header
                break
            top = max(top, max(line["y1"] for line in row) + 3)
        for row in rows(True):               # and the same from the bottom up
            if row[0]["y0"] <= 0.86 * page["h"] or not any(furniture(line, False) for line in row):
                break
            bottom = min(bottom, min(line["y0"] for line in row) - 2)
        edges.append((top, bottom))
    return edges


SCRATCH = re.compile(r"extra page|scratch ?(?:work|paper|space)|doodle page|intentionally (?:left )?blank|"
                     r"additional space|extra space for|will not be graded|"
                     r"blank work ?sheet|^\W*blank\W*\d*\W*$", re.I)
APPENDIX = re.compile(r"read the following instructions|(?:midterm|final)(?: \d)? instructions|"
                      r"^\W*(?:some |useful )?(?:equations|formula sheet|notes)\W*$|equations and constants|"
                      r"^Laplace Transform Pairs|^\W*(?:\d\.)?\s*Table of Laplace Transforms|not all of the equations here are required|^(?:periodic table)", re.I | re.M)


def page_kind(page, edges):
    """'scratch' pages are left out, an 'appendix' page ends the last question, anything else is 'body'."""
    lines = [line["text"] for line in page["lines"] if edges[0] <= line["y0"] < edges[1]]
    text = "\n".join(lines)
    if APPENDIX.search("\n".join(lines[:6])):
        return "appendix"
    everything = " ".join(line["text"] for line in page["lines"])      # its notice can sit where a header does
    if SCRATCH.search(everything) and len(everything.split()) < 110:
        return "scratch"
    return "body"


def slices(pages, edges, start, end):
    """The parts of pages from start to end, both (page, y). -> [(page, top, bottom)]"""
    out = []
    for p in range(start[0], min(end[0], len(pages) - 1) + 1):
        top, bottom = edges[p]
        if p == start[0]:
            top = max(top, start[1])
        else:
            kind = page_kind(pages[p], edges[p])
            if kind == "appendix":
                break
            if kind == "scratch":
                continue
        if p == end[0]:
            bottom = min(bottom, end[1])
        if bottom - top > 4:
            out.append((p, top, bottom))
    return out


def solution_marks(pages):
    """Where each printed solution starts: the top of everything that shares a line with the word."""
    marks = []
    for p, page in enumerate(pages):
        for line in page["lines"]:
            for text, _, y in line["words"]:
                if re.fullmatch(r"Solutions?[:.]", text):
                    marks.append((p, min(other["y0"] for other in page["lines"] if -7 <= other["y0"] - y <= 5)))
    return sorted(marks)


def part_strips(pages, start, end):
    """Parts and solutions alternate: -> [(start, end)], one for each part, with every solution left out."""
    marks = [mark for mark in solution_marks(pages) if start < mark < end]
    labels = []
    for p, page in enumerate(pages):
        for line in page["lines"]:
            got = re.match(r"^\(([a-z])\)", line["text"])
            if got and start <= (p, line["y0"]) < end:
                labels.append((p, line["y0"], line["x0"], got.group(1)))
    if not marks:
        return [(start, end)]
    indent = labels[0][2] if labels else 0
    strips, cursor, letter = [], start, "a"
    for index, mark in enumerate(marks):
        if cursor is None or mark <= cursor:
            continue
        strips.append((cursor, (mark[0], mark[1] - 2)))
        for label in labels:                                # the letters used by the strip just closed
            if cursor <= (label[0], label[1]) < mark and label[3] == letter and abs(label[2] - indent) <= 4:
                letter = chr(ord(letter) + 1)
        following = [lab for lab in labels if (lab[0], lab[1]) > mark and lab[3] == letter
                     and abs(lab[2] - indent) <= 4]
        cursor = (following[0][0], following[0][1] - 3) if following else None
    if cursor is not None and not any(mark > cursor for mark in marks):
        strips.append((cursor, end))                        # a last part with no solution printed
    return strips


# ---------------------------------------------------------------- pixels

def read_pgm(data):
    """A binary PGM -> (width, height, gray bytes)."""
    got = re.match(rb"P5\s+(?:#[^\n]*\n\s*)*(\d+)\s+(\d+)\s+(\d+)\s", data)
    if not got:
        raise ValueError("not a binary PGM")
    width, height = int(got.group(1)), int(got.group(2))
    return width, height, data[got.end():got.end() + width * height]


def ink_rows(width, pixels):
    return [pixels[i:i + width].translate(TO_INK) for i in range(0, len(pixels), width)]


def last_ink(width, pixels):
    """The number of the lowest row with ink, or -1."""
    rows = ink_rows(width, pixels)
    for y in range(len(rows) - 1, -1, -1):
        if 1 in rows[y]:
            return y
    return -1


def bars(rows, width):
    """Long horizontal rules: [[top, bottom, x0, x1]]"""
    least = b"\x01" * int(0.4 * width)
    found = []
    for y, row in enumerate(rows):
        x0 = row.find(least)
        if x0 < 0:
            continue
        x1 = row.find(b"\x00", x0)
        x1 = width - 1 if x1 < 0 else x1 - 1
        if found and found[-1][1] == y - 1:
            found[-1][1] = y
        else:
            found.append([y, y, x0, x1])
    return found


def erase_empty_boxes(width, lines, least=40):
    """Whiten answer boxes: two long rules, two sides, and nothing inside. lines: a list of gray rows."""
    rows = [line.translate(TO_INK) for line in lines]
    found = bars(rows, width)
    for upper, lower in zip(found, found[1:]):
        x0, x1 = upper[2], upper[3]
        if abs(x0 - lower[2]) > 6 or abs(x1 - lower[3]) > 6 or lower[0] - upper[1] < least:
            continue
        inside = rows[upper[1] + 1:lower[0]]
        if any(1 in row[x0 + 6:x1 - 5] for row in inside):
            continue
        sides = sum(1 in row[max(0, x0 - 5):x0 + 6] and 1 in row[x1 - 5:x1 + 6] for row in inside)
        if sides < 0.9 * len(inside):
            continue
        left, right = max(0, x0 - 6), min(width, x1 + 7)
        for y in range(upper[0], lower[1] + 1):
            lines[y] = lines[y][:left] + b"\xff" * (right - left) + lines[y][right:]
    return lines


def squeeze(lines, longest=56, keep=40):
    """Shorten long blank stretches, and drop blank rows at the top and bottom."""
    out, blank = [], []
    for line in lines:
        if 1 in line.translate(TO_INK):
            if out:
                out.extend(blank[:keep] if len(blank) > longest else blank)
            blank = []
            out.append(line)
        else:
            blank.append(line)
    return out


def write_png(path, width, lines):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    raw = b"".join(b"\x00" + line for line in lines)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, len(lines), 8, 0, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


class Renderer:
    def __init__(self, path, dpi):
        self.path, self.dpi, self.cache = path, dpi, {}

    def page(self, p):
        if p not in self.cache:
            number = str(p + 1)
            run = subprocess.run(["pdftoppm", "-r", str(self.dpi), "-gray", "-f", number, "-l", number,
                                  str(self.path)], capture_output=True, check=True)
            self.cache[p] = read_pgm(run.stdout)
        return self.cache[p]

    def cut(self, p, top, bottom):
        """-> (width, [gray rows]) for one part of a page, empty boxes and long gaps removed."""
        width, height, pixels = self.page(p)
        scale = self.dpi / 72
        first, last = max(0, int(top * scale)), min(height, int(bottom * scale) + 1)
        lines = [pixels[y * width:(y + 1) * width] for y in range(first, last)]
        return width, squeeze(erase_empty_boxes(width, lines))


def red_ink(renderer, parts):
    """How many clearly red pixels the parts of a page hold, at low resolution. Worked answers are often in red."""
    count, dpi = 0, 50
    for p, top, bottom in parts:
        number = str(p + 1)
        data = subprocess.run(["pdftoppm", "-r", str(dpi), "-f", number, "-l", number, str(renderer.path)],
                              capture_output=True, check=True).stdout
        got = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", data)
        width, height = int(got.group(1)), int(got.group(2))
        for y in range(max(0, int(top * dpi / 72)), min(height, int(bottom * dpi / 72))):
            row = data[got.end() + 3 * width * y:got.end() + 3 * width * (y + 1)]
            count += sum(r > 140 and r - g > 70 and r - b > 70 for r, g, b in zip(row[::3], row[1::3], row[2::3]))
    return count


def save_pictures(renderer, parts, folder, name):
    """Write one PNG for each (page, top, bottom) that has ink. All share their left and right edges."""
    cuts = []
    for part in parts:
        width, lines = renderer.cut(*part)
        if len(lines) >= 8:
            cuts.append((width, lines))
    if not cuts:
        return []
    left, right = min(c[0] for c in cuts), 0
    for width, lines in cuts:
        for line in lines:
            ink = line.translate(TO_INK)
            x = ink.find(1)
            if x >= 0:
                left, right = min(left, x), max(right, ink.rfind(1))
    left, right = max(0, left - 16), right + 17
    folder.mkdir(parents=True, exist_ok=True)
    names = []
    for number, (width, lines) in enumerate(cuts, 1):
        end = min(width, right)
        margin = [b"\xff" * (end - left)] * 10
        path = folder / f"{name}-{number}.png"
        write_png(path, end - left, margin + [line[left:end] for line in lines] + margin)
        names.append(path.relative_to(PICTURES).as_posix())
    return names


# ---------------------------------------------------------------- one PDF source

PREAMBLE = re.compile(r"(?:following|these) (?:parameters|values|constants)|unless (?:specified|otherwise|stated)", re.I)


def question_number(question):
    got = re.findall(r"\d+", question)
    return int(got[-1]) if got else 0


def hand_cuts(entry, pages):
    """{question: [(page, top, bottom)]} from "cuts" in files.json: for a scan, or a paper that shows answers. There
    [2, 0.1, 0.45] is page 2, from a tenth to 45% of its height. A question that it does not name gets no picture."""
    out = {}
    for question, strips in entry["cuts"].items():
        for page, top, bottom in strips:
            if not (1 <= page <= len(pages) and 0 <= top < bottom <= 1):
                raise Missing(f"{entry['file']}: the cut [{page}, {top}, {bottom}] of {question} is not on a page of the file")
            height = pages[page - 1]["h"]
            out.setdefault(question, []).append((page - 1, top * height, bottom * height))
    return out


def scan_pdf(source, entry, questions, folder):
    need_poppler()
    path = MATERIALS / entry["file"]
    pages = pdf_pages(path)
    numbers = {question_number(q): q for q in questions}
    deck = pages[0]["w"] >= 900 and pages[0]["w"] > pages[0]["h"]
    renderer = Renderer(path, SLIDE_DPI if deck else DPI)
    found = {}
    if "cuts" in entry:
        for question, strips in hand_cuts(entry, pages).items():
            got = save_pictures(renderer, strips, folder, slug(question)) if question in questions else []
            if got:
                found[question] = {"page": strips[0][0] + 1, "pictures": got}
        return found
    if deck:
        starts = slide_headings(pages)
        for number, question in sorted(numbers.items()):
            if number in starts:
                p = starts[number]
                got = save_pictures(renderer, [(p, 0, pages[p]["h"])], folder, slug(question))
                if got:
                    found[question] = {"page": p + 1, "pictures": got}
        return found

    headings = find_headings(pages, max(numbers))
    edges = page_edges(pages, {(p, y) for p, y, _ in headings.values()})
    order = sorted((p, y) for p, y, _ in headings.values())
    shared = []
    if source.startswith("EE 105") and headings:            # constants printed once, above the first question
        p, y, _ = headings[min(headings)]
        above = [line for line in pages[p]["lines"] if edges[p][0] <= line["y0"] < y - 3]
        if PREAMBLE.search(" ".join(line["text"] for line in above)):
            shared = [(p, above[0]["y0"] - 3, y - 3)]
    with_solutions = entry.get("solutions") == entry["file"]
    for number, question in sorted(numbers.items()):
        if number not in headings:
            continue
        p, y, _ = headings[number]
        later = [at for at in order if at > (p, y)]
        end = (later[0][0], later[0][1] - 3) if later else (len(pages) - 1, pages[-1]["h"])
        start = (p, y - 3)
        if solution_marks(pages):
            parts = [part for a, b in part_strips(pages, start, end) for part in slices(pages, edges, a, b)]
        else:
            parts = slices(pages, edges, start, end)
            if with_solutions and red_ink(renderer, parts) > 25:
                continue                                    # answers written on the page: show nothing of it
        got = save_pictures(renderer, shared + parts, folder, slug(question))
        if got:
            found[question] = {"page": p + 1, "pictures": got}
    return found


# ---------------------------------------------------------------- markdown

MD_STYLES = (                    # (name, pattern, which number of the question it gives)
    ("mt", re.compile(r"^\S{0,8}?(?:MT|E)\d\.(\d+)\s*\(\s*\d+\s*[Pp]oints?"), "last"),
    ("hw", re.compile(r"^\S{0,16}?HW\s?\d+\.(\d+)(?!\d)"), "last"),
    ("problem", re.compile(r"^Problem\s?(\d{1,2})\s*:"), "first"),
    ("titled", re.compile(r"^(\d{1,2}) ?(?=[A-Z(\\])"), "first"),
    ("points", re.compile(r"^(?:[\d:\-]+\s+)*(\d{1,2})(?:/|[.)](?=\s*\(\s*\d+\s*(?:pts?|points)))"), "first"),
    ("page-top", re.compile(r"^(\d{1,2})\.\s+\S"), "first"),
    ("dot", re.compile(r"^(\d{1,2})\.\s+\S"), "first"),
)
LOOSE = {                        # for a heading that the scan glued to other text, tried only between its neighbors
    "mt": re.compile(r"(?:MT|E)\d\.(\d+)\s*\(\s*\d+\s*[Pp]oints"),
}
SOLUTION_LINE = re.compile(r"^[\s*#>_]*(?:Solutions?|SOLUTIONS?|Sol\.)(?:\s*[:.*]|\s*$)")
AFTER_EXAM = re.compile(r"^[\s*#\\]*(?:extra page|scratch ?(?:paper|work|page)|doodle page|this page (?:is )?intentionally|"
                        r"blank page|formula sheet\W*$|appendix\W*$|"
                        r"(?:some )?useful (?:formulas|facts|identities|transforms|equations)\W*$)", re.I)


PAGE_END = re.compile(r"^(?:$|## Page|\d+$|Page \d+ of \d+|Additional (?:work)?space|(?:FIRST )?Name\s*:.*ID|"
                      r"(?:Lab|Discussion)[^:]*:\s*SID|.*LAST Name\s*:.*SID)", re.I)


def clean(line):
    return re.sub(r"^\s*(?:#+\s*|\*\*|\\textbf\{|\\(?:sub)?section\*?\{)*", "", line)


def page_tops(lines):
    """Line numbers (from 0) of the first line of text on each page."""
    tops, waiting = set(), True
    for i, line in enumerate(lines):
        if line.startswith("## Page"):
            waiting = True
        elif waiting and line.strip() and not line.strip().isdigit():
            tops.add(i)
            waiting = False
    return tops


def md_sequence(lines, name, pattern, wanted):
    tops = page_tops(lines) if name == "page-top" else None
    candidates = []
    for i, raw in enumerate(lines):
        line = clean(raw)
        got = pattern.match(line)
        if not got or re.search(r"\(\s*[Cc]ontinued", line):
            continue
        if name == "titled" and not re.search(r"point|\(\s*\d+", " ".join(lines[i:i + 3])):
            continue
        if tops is not None and i not in tops:
            continue
        candidates.append((int(got.group(1)), i))
    found, last, number = {}, -1, 1
    while True:
        here = [i for n, i in candidates if n == number and i > last]
        if here:
            found[number] = last = here[0]
        elif number > wanted:
            return found
        number += 1


def md_questions(lines, questions):
    """-> {question: {"line", "end"}}, counted from 1."""
    best, best_count, which, chosen_style = {}, 0, "first", None
    for name, pattern, kind in MD_STYLES:
        index = -1 if kind == "last" else 0
        numbers = {int(re.findall(r"\d+", q)[index]) for q in questions}
        got = md_sequence(lines, name, pattern, max(numbers))
        count = len(numbers & set(got))
        if count / len(numbers) > best_count:
            best, best_count, which, chosen_style = got, count / len(numbers), kind, name
    for number in range(1, max(best, default=0) + 2):     # a number the chosen style missed, between its neighbors
        if number in best or not best:
            continue
        low = max((i for n, i in best.items() if n < number), default=-1)
        high = min((i for n, i in best.items() if n > number), default=len(lines))
        for name, pattern, kind in MD_STYLES:
            if name != chosen_style:
                continue
            pattern, find = LOOSE.get(name, pattern), LOOSE[name].search if name in LOOSE else pattern.match
            here = [i for i in range(low + 1, high) for got in [find(clean(lines[i]))]
                    if got and int(got.group(1)) == number
                    and (name != "titled" or re.search(r"point|\(\s*\d+", " ".join(lines[i:i + 3])))]
            if not here and name == "page-top":
                here = [i for i in range(low + 1, high) if re.match(rf"{number}\.\s+[A-Z]", clean(lines[i]))]
            if here:
                best[number] = here[0]
                break
    order = sorted(best.values())
    result = {}
    for question in questions:
        number = int(re.findall(r"\d+", question)[-1 if which == "last" else 0])
        if number not in best:
            continue
        start = best[number]
        stop = next((i for i in order if i > start), len(lines))
        for i in range(start + 1, stop):
            if SOLUTION_LINE.match(lines[i]) or AFTER_EXAM.match(clean(lines[i])):
                stop = i
                break
        while stop > start + 1 and PAGE_END.match(lines[stop - 1].strip()):
            stop -= 1
        body = "\n".join(lines[start:stop])
        if sum(c.isalpha() for c in body) < MIN_PROSE:
            continue
        item = {"line": start + 1, "end": stop}
        if figure_missing(body):
            item["figure_missing"] = True
        result[question] = item
    return result


def figure_missing(text):
    """The question speaks of a figure and the markdown holds neither an image nor a transcription of one."""
    if not re.search(r"(?i)figure|shown (?:below|above)|depicted|(?:plot|graph|circuit|diagram) (?:below|above)|"
                     r"(?:below|following) (?:plot|graph|circuit|diagram|block)", text.replace("\n", " ")):
        return False
    if re.search(r"!\[|<img|\\begin\{(?:tikz|circuitikz)|ASCII|SPICE|```", text):
        return False
    blocks = re.findall(r"\*\[Image OCR\](.*?)\[End OCR\]\*", text, re.S)
    return not any(len([line for line in block.splitlines() if line.strip()]) > 4 for block in blocks)


def scan_md(entry, questions):
    if entry.get("solutions") == entry["file"]:
        return {}                       # an answer key, typed or handwritten: no line range in it is safe to show
    lines = (MATERIALS / entry["file"]).read_text(encoding="utf-8", errors="replace").split("\n")
    return md_questions(lines, questions)


# ---------------------------------------------------------------- commands

def read_index():
    return json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.is_file() else {}


def chosen(sources, course, source):
    names = [s for s in sorted(sources)
             if (not course or source_course(s).lower() == course.lower()) and (not source or s == source)]
    if not names:
        raise Missing(f"no source in the tables matches {source or course!r}.")
    return names


def scan(course=None, source=None):
    if not MATERIALS.is_dir():
        raise Missing("course-materials/ is not in this checkout. Sheets still work: the learner brings their own copy.")
    sources, mapping = tables(), files_map()
    mine, failed, unmapped = {}, [], []                     # mine: what this run found out, None for a paper it could not read
    for name in chosen(sources, course, source):
        entry = mapping.get(name)
        if not entry:
            unmapped.append(name)
            continue
        if not (MATERIALS / entry["file"]).is_file():
            failed.append(f"{name}: no file course-materials/{entry['file']}")
            mine[name] = None
            continue
        course_slug = slug(source_course(name))
        folder = PICTURES / course_slug / slug(" ".join(name.split()[2:]))
        if folder.is_dir():
            for old in folder.glob("*.png"):
                old.unlink()
        kind = "pdf" if entry["file"].lower().endswith(".pdf") else "md"
        try:
            found = (scan_pdf(name, entry, sources[name], folder) if kind == "pdf"
                     else scan_md(entry, sources[name]))
        except (subprocess.CalledProcessError, ET.ParseError, ValueError) as error:
            failed.append(f"{name}: {type(error).__name__} while reading {entry['file']}")
            mine[name] = None
            continue
        mine[name] = {"file": entry["file"], "kind": kind, "solutions": entry.get("solutions"),
                       "minutes": entry.get("minutes"), "questions": found}
        print(f"{name}: {len(found)} of {len(sources[name])}")
    PICTURES.mkdir(parents=True, exist_ok=True)
    index = {name: found for name, found in {**read_index(), **mine}.items() if found}      # read now: another scan may have ended meanwhile
    INDEX.write_text(json.dumps(index, indent=1) + "\n", encoding="utf-8")
    if unmapped:
        print(f"not in files.json, so not scanned: {len(unmapped)} sources, such as {unmapped[0]}")
    for line in failed:
        print("failed:", line)
    return 1 if failed else 0


def show_list(course=None, source=None):
    sources, index = tables(), read_index()
    total, have, unmapped = 0, 0, {}
    for name in chosen(sources, course, source):
        if name not in index:
            unmapped[source_course(name)] = unmapped.get(source_course(name), 0) + 1
            continue
        found = index[name]["questions"]
        missing = [q for q in sources[name] if q not in found]
        flagged = [q for q in found if found[q].get("figure_missing")]
        total += len(sources[name])
        have += len(sources[name]) - len(missing)
        print(f"{name:24} {len(sources[name]) - len(missing):3} of {len(sources[name]):<3}"
              + (f" missing: {' '.join(missing)}" if missing else "")
              + (f" figure missing: {' '.join(flagged)}" if flagged else ""))
    print(f"\n{have} of {total} questions found in the scanned sources.")
    for course_name, count in sorted(unmapped.items()):
        print(f"{course_name}: {count} sources not scanned.")
    return 0


def check():
    if not INDEX.is_file():
        raise Missing("there is no course-survey/pictures/index.json yet. Run: python3 scripts/materials.py scan")
    index, bad, count = read_index(), [], 0
    for name, entry in index.items():
        path = MATERIALS / entry["file"]
        if not path.is_file():
            bad.append(f"{name}: no file {entry['file']}")
            continue
        length = len(path.read_text(encoding="utf-8", errors="replace").split("\n")) if entry["kind"] == "md" else 0
        if entry["solutions"] and not (MATERIALS / entry["solutions"]).is_file():
            bad.append(f"{name}: no solutions file {entry['solutions']}")
        for question, item in entry["questions"].items():
            count += 1
            if entry["kind"] == "pdf":
                gone = [p for p in item["pictures"] if not (PICTURES / p).is_file()]
                if gone or not item["pictures"]:
                    bad.append(f"{name} {question}: missing picture")
            elif not 1 <= item["line"] <= item["end"] <= length:
                bad.append(f"{name} {question}: lines {item['line']} to {item['end']} are not in the file")
    for line in bad:
        print(line)
    print(f"checked {len(index)} sources and {count} questions: {len(bad)} problems.")
    return 1 if bad else 0


# ---------------------------------------------------------------- self-test

def selftest():
    failures = []

    def expect(name, got, want):
        if got != want:
            failures.append(f"{name}: got {got!r}, wanted {want!r}")

    for item, want in (("Q7a", ("Q7", "a")), ("HW11.4a", ("HW11.4", "a")), ("E1.1b", ("E1.1", "b")),
                       ("MT3.1c.i", ("MT3.1", "c.i")), ("P2", ("P2", "")), ("Q2a-c", ("Q2", "a-c")),
                       ("HW6.2a-ii", ("HW6.2", "a-ii")), ("Prelab 3.1", ("Prelab 3.1", "")), ("Q12", ("Q12", ""))):
        expect(f"split_item {item}", m.split_item(item), want)
    if SURVEY.is_dir():                                     # and every item in the local tables keeps all its text
        for path in SURVEY.glob("*.tsv"):
            with open(path, newline="", encoding="utf-8") as handle:
                for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                    item = (row.get("item") or "").strip()
                    if item:
                        question, part = m.split_item(item)
                        if question + part != item or not re.search(r"\d$", question):
                            failures.append(f"split_item on an item in {path.name}: {item!r}")

    def page(*rows):
        lines = [make_line(x, y, x + 200, y + 10, [(w, x, y) for w in text.split()]) for x, y, text in rows]
        return {"w": 612.0, "h": 792.0, "lines": lines}

    header = (80, 30, "Made Up Course running header")
    pages = [page(header, (80, 100, "1. Apples"), (95, 140, "2. a list inside apples"), (300, 760, "1")),
             page(header, (110, 200, "2. a number far from the margin"), (80, 300, "2. Pears (4 pts)")),
             page(header, (80, 100, "(a) Count them."), (80, 400, "3. Plums"))]
    got = find_headings(pages, 3)
    expect("headings", {n: at[:2] for n, at in got.items()}, {1: (0, 100), 2: (1, 300), 3: (2, 400)})
    edges = page_edges(pages)
    expect("header cut", edges[0][0], 43)
    expect("footer cut", edges[0][1], 758)
    for text, want in (("Some equations", "appendix"), ("equations, just to write them down.", "body")):
        expect(f"page kind of {text!r}", page_kind(page((80, 100, text)), (0, 792)), want)
    cover = [page((80, 100, "Question 1:"), (300, 100, "/30"), (80, 300, "Question 1. Kites"))]
    expect("score box", find_headings(cover, 1)[1][:2], (0, 300))
    again = [page(header, (80, 60, "a line of the question"), (80, 80, "the same formula line"), (80, 200, "x"))
             for _ in range(3)]
    again[0]["lines"][1] = make_line(80, 60, 280, 70, [("(c) only once", 80, 60)])
    expect("a repeated line below real text stays", page_edges(again)[0][0], 43)
    words = [page((80, 100, "Problem 1: Kites"), (80, 200, "1. not a heading here"), (80, 300, "Problem 2: Drums"))]
    expect("problem style", sorted(find_headings(words, 2)), [1, 2])
    for style, rows in (("exercise", ("Exercise 1 (Kites.)", "Exercise 2 (Drums.)")), ("number sign", ("Problem #1", "Problem #2")), ("bracket", ("1) [2 points] Kites", "2) [3 points] Drums")),
                        ("title with no dot", ("1 Kites on a string", "2 Drums"))):
        got = find_headings([page((80, 100, rows[0]), (80, 200, "1. not a heading here"), (80, 300, rows[1]))], 2)
        expect(f"{style} style", {n: at[:2] for n, at in got.items()}, {1: (0, 100), 2: (0, 300)})
    scanned = [page((80, 100, "a scan")), page((80, 100, "its second page"))]
    expect("cuts placed by hand", hand_cuts({"file": "x.pdf", "cuts": {"Q1": [[1, 0.5, 1], [2, 0, 0.25]]}}, scanned), {"Q1": [(0, 396, 792), (1, 0, 198)]})
    try:
        hand_cuts({"file": "x.pdf", "cuts": {"Q1": [[3, 0, 1]]}}, scanned)
        failures.append("a cut on a page that is not there was accepted")
    except Missing:
        pass
    quiz = [page((48, 60, "1. Shapes"), (100, 90, "(a) Name one."), (120, 120, "Solution: square"),
                 (100, 200, "(b) Name two."), (120, 230, "Solution: square, circle"))]
    strips = part_strips(quiz, (0, 57), (0, 792))
    expect("strips", strips, [((0, 57), (0, 118)), ((0, 197), (0, 228))])

    width, height = 200, 100
    gray = bytearray(b"\xff" * (width * height))
    gray[60 * width + 10] = 0
    pgm = b"P5\n200 100\n255\n" + bytes(gray)
    w, h, pixels = read_pgm(pgm)
    expect("pgm size", (w, h, len(pixels)), (200, 100, 20000))
    expect("last ink", last_ink(w, pixels), 60)
    expect("no ink", last_ink(w, b"\xff" * 400), -1)

    lines = [bytearray(b"\xff" * width) for _ in range(120)]
    for y in (10, 90):
        lines[y][20:180] = b"\x00" * 160
    for y in range(10, 91):
        lines[y][20] = lines[y][179] = 0
    lines[110][50] = 0
    lines[2][50] = 0
    boxed = [bytes(line) for line in lines]
    expect("empty box", sum(0 in line for line in erase_empty_boxes(width, list(boxed))), 2)
    full = list(boxed)
    full[50] = full[50][:100] + b"\x00" + full[50][101:]
    expect("box with something in it", sum(0 in line for line in erase_empty_boxes(width, full)), 83)
    expect("squeeze", len(squeeze(erase_empty_boxes(width, list(boxed)))), 42)

    md = ["## Page 1", "", "HW9.1 Kites. " + "word " * 40, "See the figure below.", "## Page 2", "2",
          "HW9.2 Drums. " + "word " * 40, "Solution: hidden " + "word " * 40]
    got = md_questions(md, ["HW9.1", "HW9.2"])
    expect("markdown", got, {"HW9.1": {"line": 3, "end": 4, "figure_missing": True}, "HW9.2": {"line": 7, "end": 7}})

    md = ["MT1.1 (5 Points) " + "word " * 30, "useful to know that " + "word " * 30,
          "glued text before MT1.2(5Points) " + "word " * 30, "MT1.3 (5 Points) " + "word " * 30]
    got = md_questions(md, ["MT1.1", "MT1.2", "MT1.3"])
    expect("markdown, glued heading", {q: (at["line"], at["end"]) for q, at in got.items()},
           {"MT1.1": (1, 2), "MT1.2": (3, 3), "MT1.3": (4, 4)})

    for line in failures:
        print("FAIL", line)
    print("the pictures' own cases pass" if not failures else f"selftest: {len(failures)} failed")
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("scan", "list", "check", "selftest"))
    parser.add_argument("--course")
    parser.add_argument("--source")
    args = parser.parse_args()
    try:
        if args.command == "scan":
            return scan(args.course, args.source)
        if args.command == "list":
            return show_list(args.course, args.source)
        return check() if args.command == "check" else selftest()
    except Missing as problem:
        print(problem, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

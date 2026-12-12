"""The slides of the final presentation as IDML, for Affinity (File > Open) or InDesign.

The page is 16:9 in 4K, 3840 x 2160 pt. The grid follows the Digital Presentation Landscape Grid
System v2 (1280 x 720 pt) with its type scale and baseline times 3, but on 12 columns. The gutter is
one baseline (45 pt). Top and sides have the same margin, two baselines (90 pt). The footer is one
line whose baseline sits on the bottom margin, and the 6 rows end two baselines above it, so the
footer lives in the bottom margin.

The deck is light. Dark slides open each section: they use master B and the "Dark" twin of every
style. The type and the colours follow the brand: one typeface (Neue Haas Grotesk Display),
hierarchy by size and not by weight, monochrome plus the accent #FF4500 only on the period of a
display word, at most once a slide.

Text frames put the cap height of their first line on a row line (FirstBaselineOffset =
CapHeight). The grid itself is not in the files: the layout is computed on it here.

The layout is computed in 4K, and every measure written to the files goes through r(), which
scales it by OUT. So the deck comes in two sizes that never drift apart: 4K, and 1920 x 1080 with
everything (page, positions, type, strokes) at half size.

    python3 docs/presentation/build_idml.py            # both IDML files
    python3 docs/presentation/build_idml.py --preview  # also a PDF preview of each (needs pymupdf)
"""
import argparse
import json
import math
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
NAME = "agent-as-a-judge-presentation"

# ---- brand ---------------------------------------------------------------------------------
FAMILY = "Neue Haas Grotesk Display"
FACES = {"Regular": "NeueHaasGroteskDisplay-Regular", "Medium": "NeueHaasGroteskDisplay-Medium",
         "Italic": "NeueHaasGroteskDisplay-Italic", "Bold": "NeueHaasGroteskDisplay-Bold"}
CAP = 0.715  # cap height / em (OS/2 sCapHeight)
FONT_DIR = Path.home() / "Documents/personal/branding/assets/fonts"  # only for the preview
# The light swatches are the deck's; the dark ones are for the section slides.
# Muted and Faint are two lighter greys, only for the bars of the charts.
SWATCHES = {"Background": "F6F6F6", "Foreground": "0A0A0A", "Neutral": "464646", "Accent": "FF4500",
            "Muted": "B9B9B9", "Faint": "DCDCDC",
            "Background Dark": "0A0A0A", "Foreground Dark": "F6F6F6", "Neutral Dark": "B9B9B9",
            "Muted Dark": "464646", "Faint Dark": "2A2A2A",
            "Pale": "ECECEC", "Pale Dark": "1A1A1A"}  # Pale: the field behind the loop of the diagram

# ---- page and grid -------------------------------------------------------------------------
SCALE = 3  # the grid system's 1280 x 720 -> 3840 x 2160
W, H = 1280.0 * SCALE, 720.0 * SCALE
BASELINE = 15.0 * SCALE  # 45
COLUMNS = 12
GUTTER = BASELINE
MARGIN = 2 * BASELINE  # top, left and right; the footer's baseline is this far from the bottom
COL = (W - 2 * MARGIN - (COLUMNS - 1) * GUTTER) / COLUMNS  # 263.75

# The grid system's scale (size = 0.85 x leading, leading a multiple of the 15 pt baseline),
# with the display word added on top, all times SCALE. Headings are Regular: the size makes the
# hierarchy.
PARA = {name: dict(s, size=s["size"] * SCALE, leading=s["leading"] * SCALE) for name, s in {
    "Display": {"size": 204, "leading": 180},
    "Section": {"size": 136, "leading": 160},  # the word of a section slide: two thirds of the display
    "Number": {"size": 85, "leading": 100},  # a key number in a row of numbers: "61–68%" fits three columns
    "Figure": {"size": 68, "leading": 80},  # a key number beside a chart, the name of a setup
    "Headline": {"size": 63.75, "leading": 75},  # the title of a content slide
    "Title": {"size": 51, "leading": 60},
    "Subtitle": {"size": 38.25, "leading": 45},
    "Heading": {"size": 25.5, "leading": 30},
    "Body": {"size": 15.9375, "leading": 18.75},  # a step under the grid's 19.125: the heading stands out
    "Small": {"size": 12.75, "leading": 15},
    "Caption": {"size": 9.5625, "leading": 11.25, "color": "Neutral"},
}.items()}
CHAR = {
    "Medium": {"face": "Medium"},  # inline emphasis: key words, names of tools
    "Italic": {"face": "Italic"},  # institutions, places
    "Neutral": {"color": "Neutral"},  # secondary information
    "Accent": {"color": "Accent"},  # only the period of a display word, once a slide
    "Link": {"underline": True},  # a web address, clickable in the exported PDF
}
REPO = "https://github.com/DominikPanzarella/agent-as-a-judge"
DARK = " Dark"  # the suffix of the dark twin of a style or swatch

FOOTER_BASELINE = H - MARGIN
FOOTER = (FOOTER_BASELINE - CAP * PARA["Caption"]["size"], FOOTER_BASELINE)  # cap height to baseline
ROW = (FOOTER[0] - 2 * BASELINE - MARGIN - 5 * GUTTER) / 6
ROWS = [(MARGIN + i * (ROW + GUTTER), MARGIN + i * (ROW + GUTTER) + ROW) for i in range(6)]
BOTTOM = H - ROWS[-1][1]  # the bottom margin of the rows: the footer sits in it

# The cover is one block, centred in the space for the content (from the top margin to the top of
# the footer) and then snapped up to a row line: the display word, a gap of COVER_GAP, then the
# title (two lines of Subtitle, then the Heading one baseline lower). The block runs from the cap
# height of the display word to the baseline of the Heading.
COVER_GAP = 9 * BASELINE
_COVER_TEXT_HEIGHT = (CAP * PARA["Subtitle"]["size"] + PARA["Subtitle"]["leading"]
                      + BASELINE + PARA["Heading"]["leading"])
_COVER_HEIGHT = CAP * PARA["Display"]["size"] + COVER_GAP + _COVER_TEXT_HEIGHT
# Centred with a gap of COVER_GAP, then raised to the nearest row line above, so the display word
# starts on a guide.
_COVER_CENTRED = (MARGIN + FOOTER[0] - _COVER_HEIGHT) / 2
COVER_TOP = max(y for row in ROWS for y in row if y <= _COVER_CENTRED)
# The title and the authors end on the bottom line of the fifth row: the baseline of the Heading
# and of the last author's line sits on it. COVER_TEXT is the cap height of the title's first line.
COVER_BOTTOM = ROWS[4][1]
COVER_TEXT = COVER_BOTTOM - _COVER_TEXT_HEIGHT
# The authors, one above the other, are exactly as tall as the title: from the cap height of its
# first line to the baseline of the Heading. The space between the two authors makes up the rest.
COVER_AUTHORS_GAP = _COVER_TEXT_HEIGHT - CAP * PARA["Body"]["size"] - 3 * PARA["Body"]["leading"]
# A section slide starts its word where the cover starts "Judge.", and its line two rows lower.
SECTION_TOP = COVER_TOP
SECTION_TEXT = SECTION_TOP + 2 * (ROW + GUTTER)


OUT = 1.0  # the scale of the files written: 1 for 4K, 0.5 for 1920 x 1080; build() sets it
SIZES = {"": 1.0, "-1920x1080": 0.5}  # file name suffix: scale


def r(v):
    """A measure as written to the IDML, scaled to the size being built."""
    return f"{v * OUT:.3f}".rstrip("0").rstrip(".")


def col_x(c):
    return MARGIN + c * (COL + GUTTER)


def span(c0, c1):
    """The left and right edge of columns c0 to c1 (0-based, inclusive)."""
    return col_x(c0), col_x(c1) + COL


def colour(name, dark):
    """The swatch of a colour token on a light or on a dark slide (the accent is the same)."""
    return name + DARK if dark and name != "Accent" else name


# ---- the slides ----------------------------------------------------------------------------
# A slide: {"dark": bool, "frames": [...], "shapes": [...]}. A frame: left and right edge, the cap
# height of its first line, its bottom, its paragraphs. A paragraph: (style, runs, align, before),
# a run (text, character style or None) or (text, character style, web address) for a link. A
# shape: ("rect", x0, y0, x1, y1, fill), ("box", x0, y0, x1, y1, fill, stroke, weight), ("poly",
# points, fill), ("line", points, stroke, weight) or ("dot", x, y, radius, fill, stroke, weight).
#
# A content slide: its title on the first row, where we are in the top right corner, its claim in
# the Subtitle on the second row, then its evidence on rows three to six.

def frame(cols, top, bottom, *paragraphs):
    return {"x": span(*cols), "top": top, "bottom": bottom, "paras": paragraphs}


def at(x0, x1, top, bottom, *paragraphs):
    """A frame anywhere, not only on the columns: for the labels of the charts."""
    return {"x": (x0, x1), "top": top, "bottom": bottom, "paras": paragraphs}


def label(x0, x1, baseline, style, text, cs=None, align="LeftAlign"):
    """One line whose baseline is at `baseline`."""
    top = baseline - CAP * PARA[style]["size"]
    return at(x0, x1, top, top + PARA[style]["leading"] * 2, p(style, (text, cs), align=align))


TIED = ("Subtitle", "Heading", "Body")  # styles that wrap: their last two words stay on one line


def tie(text):
    """The last space as a no-break space, so a paragraph never ends on one word alone."""
    head, sep, tail = text.rpartition(" ")
    return f"{head}\u00a0{tail}" if sep and head.strip() else text


def p(style, *runs, align="LeftAlign", before=0):
    """A paragraph; before is the space above it, on top of its leading. In a plain run, **text**
    is set in Medium: the brand's emphasis, for names of models and tools and the key figures."""
    out = []
    for t in runs:
        if isinstance(t, str):
            out += [(part, "Medium" if i % 2 else None) for i, part in enumerate(t.split("**")) if part]
        else:
            out.append(t)
    if style in TIED and out and " " in out[-1][0].strip():
        out[-1] = (tie(out[-1][0]),) + tuple(out[-1][1:])
    return (style, out, align, before)


def slide(*frames, dark=False, shapes=()):
    return {"dark": dark, "frames": list(frames), "shapes": list(shapes)}


def rule(cols, y):
    """A thin neutral rule over columns, as the brand puts over every entry: drawn on the bottom
    line of the row above the entry."""
    x0, x1 = span(*cols)
    return ("line", [(x0, y), (x1, y)], "Muted", 3)


END = ROWS[-1][1]
BLOCKS = ROWS[3][0]  # blocks of text and key numbers start on the fourth row
CHART = ROWS[2][0]  # charts on the third


def section(word, number, line):
    """A dark section slide: the word at the height of "Judge.", what the section answers under it,
    the number, if any, in the top right corner."""
    frames = [frame((0, 11), SECTION_TOP, SECTION_TEXT, p("Section", word, (".", "Accent"))),
              frame((0, 6), SECTION_TEXT, END, p("Heading", (line, "Neutral")))]
    if number:
        frames.append(frame((9, 11), MARGIN, ROWS[0][1],
                            p("Small", (f"Section {number:02d}", "Neutral"), align="RightAlign")))
    return slide(*frames, dark=True)


def content(title, where, lead, *parts):
    """A light slide; parts are each a list of frames and a list of shapes."""
    frames = [frame((0, 10), ROWS[0][0], ROWS[0][1], p("Headline", title)),
              frame((9, 11), MARGIN, ROWS[0][1], p("Small", (where, "Neutral"), align="RightAlign")),
              frame((0, 10), ROWS[1][0], ROWS[1][1], p("Subtitle", lead))]
    shapes = []
    for f, s in parts:
        frames += f
        shapes += s
    return slide(*frames, shapes=shapes)


# From the cap height of a block's label to that of its heading: one line of Small and half a
# baseline, so that a heading in two lines still leaves room before the body on the next row.
HEADING_GAP = PARA["Small"]["leading"] + BASELINE / 2


def blocks(*columns, top=BLOCKS, heading_style="Heading"):
    """Side by side blocks: each a column span, a small label, a heading and a body, under a rule.
    Blocks leave a whole empty column between them, not only the gutter."""
    frames, shapes = [], []
    for cols, small, heading, body in columns:
        frames.append(frame(cols, top, END, *[p("Small", (line, "Neutral")) for line in small.split("\n")]))
        if heading:  # its own frame, so its cap height sits as far under the label whatever its size
            frames.append(frame(cols, top + label_height(columns) + HEADING_GAP, END, p(heading_style, heading)))
        if body:  # every body of the row starts at the same height, under room for the longest heading
            frames.append(frame(cols, row_below(top + body_offset(columns, heading_style)), END, p("Body", body)))
        shapes.append(rule(cols, top - GUTTER))
    return frames, shapes


def icons_over(*columns, top=BLOCKS):
    """An icon over each block, on the row above its rule, as big as the Heading: the same icons as
    the diagram of the system, the judge's in the accent."""
    size = PARA["Heading"]["size"]
    bottom = top - GUTTER - BASELINE  # one baseline over the rule
    return [], [sh for cols, kind in columns
                for sh in icon(kind, span(*cols)[0], bottom - size,
                               "Accent" if kind == "judge" else "Foreground", size)]


def heading_lines(text, style, width):
    """How many lines a heading takes, wrapped word by word as the preview and Affinity wrap it,
    measured on the brand's font when PyMuPDF is there, estimated at 0.5 em a character if not."""
    size = PARA[style]["size"]
    try:
        import pymupdf
        font = pymupdf.Font(fontfile=str(FONT_DIR / f"{FACES['Regular']}.otf"))

        def length(t):
            return font.text_length(t, size)
    except (ImportError, RuntimeError):
        def length(t):
            return 0.5 * size * len(t)
    lines, line = 1, ""
    for word in tie(text.replace("**", "")).split(" "):
        trial = f"{line} {word}".strip()
        if line and length(trial) > width:
            lines, line = lines + 1, word
        else:
            line = trial
    return lines


def body_offset(columns, heading_style):
    """From the top of a block to a baseline under its heading: the label, then the heading in as
    many lines as the longest one of the row needs. The body starts on the next row line."""
    lines = max([heading_lines(heading, heading_style, span(*cols)[1] - span(*cols)[0])
                 for cols, _, heading, _ in columns if heading] or [1])
    size = PARA[heading_style]
    return label_height(columns) + HEADING_GAP + CAP * size["size"] + (lines - 1) * size["leading"] + BASELINE


def label_height(columns):
    """The lines that the longest label of a row adds after its first."""
    return (max(small.count("\n") for _, small, _, _ in columns)) * PARA["Small"]["leading"]


def row_below(y):
    """The top of the first row that starts at or below y: text after a number or a heading is
    anchored there, so its cap height sits on a row line and never in a gutter."""
    return min(top for top, _ in ROWS if top >= y - 0.5)


def thanks():
    """The last slide: the questions, and where to find the code, as a link."""
    return slide(frame((0, 11), SECTION_TOP, SECTION_TEXT, p("Section", "Thanks", (".", "Accent"))),
                 frame((0, 6), SECTION_TEXT, END,
                       p("Heading", ("Questions? The code, the runs and the report:", "Neutral")),
                       p("Heading", (REPO.removeprefix("https://"), "Link", REPO))),
                 dark=True)


def question(name, text):
    """A light slide that opens the results of one research question: its name where a section
    slide has its word, the question under it, in the Subtitle."""
    return slide(frame((0, 11), SECTION_TOP, SECTION_TEXT, p("Section", name, (".", "Accent"))),
                 frame((9, 11), MARGIN, ROWS[0][1], p("Small", ("Results", "Neutral"), align="RightAlign")),
                 frame((0, 8), SECTION_TEXT, END, p("Subtitle", text)))


def number(cols, top, figure, note, style="Number"):
    """A key number, its cap height on a row line, and its note from the top of the next free row."""
    return [frame(cols, top, END, p(style, figure)),
            frame(cols, row_below(top + CAP * PARA[style]["size"] + BASELINE), END, p("Body", (note, "Neutral")))]


def numbers(*items):
    """Key numbers side by side from the fourth row, each under a rule."""
    return ([f for cols, figure, note in items for f in number(cols, BLOCKS, figure, note)],
            [rule(cols, BLOCKS - GUTTER) for cols, _, _ in items])


def side(cols, *items):
    """Key numbers beside a chart, on the third and on the fifth row, smaller than in a row."""
    return [f for (figure, note), top in zip(items, (ROWS[2][0], ROWS[4][0]))
            for f in number(cols, top, figure, note, "Figure")], []


# ---- the charts ----------------------------------------------------------------------------
# The charts of docs/figures, with the same data and the same form, redrawn as shapes and text in
# the deck's style: bars in the greys, intervals with caps, the value over each bar, at most one
# element of the slide in the accent. The numbers come from chart_data.json, which chart_data.py
# writes with the code of scripts/plot_results.py.

DATA = json.loads((HERE / "chart_data.json").read_text(encoding="utf-8"))
LIMIT_FILL = ["Muted", "Faint"]  # 4000 and 8000 tokens, as red and grey in the report
SMALL_CAP = CAP * PARA["Small"]["size"]


def merge(*parts):
    return [f for part in parts for f in part[0]], [s for part in parts for s in part[1]]


def bars(x0, x1, top, bottom, title, groups, series, lo, hi, ticks, axis=True, fmt="{:+d}", value="{:+.1f}",
         below=None, accent=None):
    """Grouped bars with their 95% intervals. series: (fill, values), fill a swatch or one for each
    group, values (value, low, high) for each group; below: a caption under each bar of a group;
    accent: the (group, series) of the one bar in the accent."""
    frames = [label(x0, x1, top + SMALL_CAP, "Small", title, "Neutral")] if title else []
    shapes = []
    plot_top, plot_bottom = top + 2 * BASELINE + PARA["Small"]["leading"], bottom - 4 * BASELINE
    left = x0 + (150 if axis else 0)

    def y(v):
        return plot_bottom - (v - lo) / (hi - lo) * (plot_bottom - plot_top)

    for v in ticks:
        if v != max(lo, 0):
            shapes.append(("line", [(left, y(v)), (x1, y(v))], "Faint", 2))
        if axis:
            frames.append(label(x0, left - 40, y(v) + SMALL_CAP / 2, "Small",
                                (fmt.format(v) if v else "0").replace("-", "−"), "Neutral", "RightAlign"))
    group_w = (x1 - left) / len(groups)
    bar_w = group_w * (0.26 if len(series) > 1 else 0.4)
    for g, name in enumerate(groups):
        centre = left + group_w * (g + 0.5)
        for s, (fill, values) in enumerate(series):
            fill = "Accent" if accent == (g, s) else (fill[g] if isinstance(fill, list) else fill)
            v, low, high = values[g]
            bx = centre - len(series) * bar_w / 2 + s * bar_w
            shapes.append(("rect", bx, min(y(0), y(v)), bx + bar_w, max(y(0), y(v)), fill))
            mid = bx + bar_w / 2
            shapes += [("line", [(mid, y(low)), (mid, y(high))], "Foreground", 4),
                       ("line", [(mid - 25, y(high)), (mid + 25, y(high))], "Foreground", 4),
                       ("line", [(mid - 25, y(low)), (mid + 25, y(low))], "Foreground", 4)]
            if fill == "Foreground":  # on a black bar the part of the interval inside it is drawn light
                bar_top, bar_bottom = min(y(0), y(v)), max(y(0), y(v))
                inside_top, inside_bottom = max(y(high), bar_top), min(y(low), bar_bottom)
                if inside_top < inside_bottom:
                    shapes.append(("line", [(mid, inside_top), (mid, inside_bottom)], "Background", 4))
                shapes += [("line", [(mid - 25, yy), (mid + 25, yy)], "Background", 4)
                           for yy in (y(high), y(low)) if bar_top < yy < bar_bottom]
            frames.append(label(bx - 60, bx + bar_w + 60, y(high) - 40, "Small", value.format(v).replace("-", "−"),
                                align="CenterAlign"))
            if below:
                frames.append(label(bx - 60, bx + bar_w + 60, plot_bottom + 2 * BASELINE,
                                    "Small" if bar_w > 150 else "Caption",
                                    below[s] + (" tokens" if g == 0 and s == 0 and bar_w > 150 else ""),
                                    align="CenterAlign"))
        frames.append(label(centre - group_w / 2, centre + group_w / 2, bottom, "Small", name, align="CenterAlign"))
    shapes.append(("line", [(left, y(max(lo, 0))), (x1, y(max(lo, 0)))], "Foreground", 3))
    return frames, shapes


def gain_chart(cols):
    """full_differences.png: the gain of each setup, the three repetitions together."""
    x0, x1 = span(*cols)
    series = [(LIMIT_FILL[i], [DATA["gain"][s][i] for s in DATA["setups"]]) for i in range(2)]
    return bars(x0, x1, CHART, END, "Gain after the feedback, in points of 251 methods, with the 95% interval",
                DATA["setups"], series, -2, 6, range(-2, 7, 2), below=["4000", "8000"], accent=(0, 0))


def rejection_chart(cols):
    """full_after_rejection.png: after a NOT OK, the failing methods fixed and the passing broken."""
    x0, x1 = span(*cols)
    middle = (x0 + x1) / 2
    panels = []
    for (a, b), key, title, axis, accent in (
            ((x0, middle - GUTTER), "fixed", "Failing methods that get fixed, in %", True, (0, 0)),
            ((middle + GUTTER, x1), "broken", "Passing methods that get broken, in %", False, None)):
        series = [(LIMIT_FILL[i], [DATA[key][s][i][:3] for s in DATA["setups"]]) for i in range(2)]
        panels.append(bars(a, b, CHART, END, title, DATA["setups"], series, 0, 50, range(0, 51, 10), axis,
                           fmt="{:d}", value="{:.0f}", below=["4000", "8000"], accent=accent))
    return merge(*panels)


def judge_chart(cols):
    """full_judge.png: judge v1 against the tests on the first versions of C2, and on the pilot."""
    x0, x1 = span(*cols)
    middle = (x0 + x1) / 2
    names = list(DATA["judge"])
    fills = ["Foreground", "Muted", "Faint"]  # the pilot, 4000 and 8000 tokens
    panels = []
    for (a, b), key, title, axis in (((x0, middle - GUTTER), "tpr", "Passing methods it accepts (TPR), %", True),
                                     ((middle + GUTTER, x1), "tnr", "Failing methods it rejects (TNR), %", False)):
        series = [(fills, [DATA["judge"][n][key] for n in names])]
        panels.append(bars(a, b, CHART, END, title, names, series, 0, 100, range(0, 101, 25), axis,
                           fmt="{:d}", value="{:.0f}"))
    return merge(*panels)


def runs_chart(cols):
    """full_runs_compared.png: methods passing before (open dot) and after (full dot) the feedback,
    run by run, one panel per token limit. The first run of C2, the one that misled us, is the
    accent."""
    x0, x1 = span(*cols)
    lo, hi = 158, 202
    labels_w = 2 * (COL + GUTTER)
    gap = 3 * BASELINE  # between the panels: room between the 200 of one axis and the 160 of the next
    width = (x1 - x0 - labels_w - gap) / 2
    frames = [label(x0, x0 + labels_w + width, CHART + SMALL_CAP, "Small", "Methods that pass their tests, of 251",
                    "Neutral")]
    shapes = []
    # The legend, drawn and not typed: a dot, a gap, its name, and room before the next one.
    lx, ly = x0 + labels_w + width + gap, CHART + SMALL_CAP / 2
    for name, fill in (("before the feedback", "Background"), ("after the feedback", "Foreground")):
        shapes.append(("dot", lx + 14, ly, 14, fill, "Foreground", 4))
        frames.append(label(lx + 14 + 14 + 25, lx + 700, CHART + SMALL_CAP, "Small", name, "Neutral"))
        lx += 600
    rows_top, axis = CHART + 4 * BASELINE, END - BASELINE
    setups = DATA["setups"]
    # Each setup takes its name and four rows, and an empty row keeps it apart from the next one.
    step = (axis - 2 * BASELINE - rows_top) / (6 * len(setups) - 2)
    place = {}
    for i, setup in enumerate(setups):
        yy = rows_top + 6 * i * step
        frames.append(label(x0, x0 + labels_w, yy + SMALL_CAP / 2, "Small", setup, None))
        for j, row in enumerate(("repetition 1", "repetition 2", "repetition 3", "first run")):
            place[(setup, row)] = yy + (j + 1) * step
            frames.append(label(x0, x0 + labels_w - GUTTER, place[(setup, row)] + SMALL_CAP / 2, "Small", row,
                                "Neutral"))
    for k, (limit, panel) in enumerate(DATA["runs"].items()):
        left = x0 + labels_w + k * (width + gap)

        def x(v, left=left):
            return left + (v - lo) / (hi - lo) * width

        frames.append(label(left, left + width, CHART + SMALL_CAP + 2 * BASELINE, "Small",
                            f"{limit}, three repetitions", None))
        for v in range(160, 201, 10):
            shapes.append(("line", [(x(v), rows_top - BASELINE), (x(v), axis - BASELINE)], "Faint", 2))
            frames.append(label(x(v) - 100, x(v) + 100, axis + SMALL_CAP / 2, "Small", str(v), "Neutral",
                                "CenterAlign"))
        for setup, rows in panel.items():
            for row, before, after in rows:
                yy = place[(setup, row)]
                accent = (setup, row) == ("C2", "first run")
                ink = "Accent" if accent else "Foreground"
                shapes += [("line", [(x(before), yy), (x(after), yy)], "Accent" if accent else "Muted", 6),
                           ("dot", x(before), yy, 14, "Background", ink, 4),
                           ("dot", x(after), yy, 14, ink, None, 0)]
                frames.append(label(x(max(before, after)) + 50, x(max(before, after)) + 300, yy + SMALL_CAP / 2,
                                    "Small",
                                    f"{after - before:+d}".replace("-", "−"), "Accent" if accent else None))
    return frames, shapes


def who_chart(cols):
    """labels_who_is_right.png: our labels where judge v1 and the tests disagree."""
    x0, x1 = span(*cols)
    sides = [("the judge is right", "Foreground"), ("the tests are right", "Muted"), ("unclear", "Faint")]
    left = x0 + 2 * (COL + GUTTER)
    scale = (x1 - 150 - left) / 17
    frames = [label(x0, x1, CHART + SMALL_CAP, "Small",
                    f"Our labels of {sum(g[1] for g in DATA['who'])} methods: two raters, then a consensus",
                    "Neutral")]
    shapes = []
    height, step = 2 * BASELINE, 2.5 * BASELINE
    yy = CHART + 3 * BASELINE
    for heading, total, counts in DATA["who"]:
        frames.append(label(x0, x1, yy + CAP * PARA["Body"]["size"], "Body", f"{heading} ({total} methods)"))
        yy += 2.5 * BASELINE
        for (s, fill), n in zip(sides, counts):
            shapes.append(("rect", left, yy, left + max(n * scale, 4), yy + height, fill))
            frames.append(label(x0, left - GUTTER, yy + height / 2 + 14, "Small", s))
            frames.append(label(left + n * scale + 30, left + n * scale + 300, yy + height / 2 + 14, "Small", str(n)))
            yy += step
        yy += 1.5 * BASELINE
    return frames, shapes


# ---- the deck ------------------------------------------------------------------------------
# Eight minutes for 23 slides: about 25 seconds for each of the 15 content slides, a breath for the
# dividers and the three slides of the research questions.

def g(key, setup, limit=0):
    return DATA[key][setup][limit][0]


J4, J8, JP = (DATA["judge"][k] for k in ("4000 tokens", "8000 tokens", "pilot"))

# ---- the diagram of the system --------------------------------------------------------------
# docs/architecture.tex redrawn in the deck's style: three stages side by side on the columns, the
# loop on a pale field, boxes outlined in the neutral grey, the part that is only in C3 dashed. Each
# box has an icon on the left and, on its right, its name in the Body and its details in the Small.
# The boxes of a tier are as tall as its tallest, so icons and names line up across it.

STAGE_TOP = ROWS[2][0]  # the names of the three stages
BOX_PAD = 36
BOX_STROKE = 3
DETAILS_GAP = BASELINE / 3  # between the name of a box and its details
TIER_GAPS = (3 * BASELINE, 3 * BASELINE, 3 * BASELINE)  # above tier A (under the names), A to B, B to C


ICON = PARA["Body"]["size"]  # the side of an icon, as big as the type of the name beside it
ICON_GAP = 40  # between the icon and the text on its right
ICON_STROKE = 4


def icon(kind, x, y, ink="Foreground", size=ICON):
    """A line icon drawn on a 60 x 60 square, scaled to size, its top left corner at (x, y). The
    stroke grows more slowly than the icon, as the stems of a typeface do."""
    k = size / 60
    weight = ICON_STROKE * (size / ICON) ** 0.5

    def pt(px, py):
        return (x + px * k, y + py * k)

    def path(*pts):
        return ("stroke", [pt(*q) for q in pts], ink, weight)

    def ring(px, py, radius, fill=None):
        return ("dot", *pt(px, py), radius * k, fill, ink, weight)

    if kind == "data":  # three layers of a dataset
        return [path((4, y0), (56, y0), (56, y0 + 12), (4, y0 + 12), (4, y0)) for y0 in (4, 24, 44)]
    if kind == "filter":  # a funnel
        return [path((2, 4), (58, 4), (36, 30), (36, 56), (24, 48), (24, 30), (2, 4))]
    if kind == "code":  # </>
        return [path((18, 12), (2, 30), (18, 48)), path((42, 12), (58, 30), (42, 48)), path((35, 6), (25, 54))]
    if kind == "judge":  # a balance
        return [path((30, 4), (30, 54)), path((16, 56), (44, 56)), path((6, 14), (54, 14)),
                path((6, 14), (0, 34), (12, 34), (6, 14)), path((54, 14), (48, 34), (60, 34), (54, 14))]
    if kind == "memory":  # a clock that turns back
        return [ring(32, 32, 24, "Background"), path((32, 18), (32, 32), (42, 38)), path((2, 22), (8, 32), (16, 24))]
    if kind == "class":  # a page of code
        return [path((8, 2), (40, 2), (52, 14), (52, 58), (8, 58), (8, 2)), path((40, 2), (40, 14), (52, 14)),
                path((18, 28), (42, 28)), path((18, 38), (42, 38)), path((18, 48), (32, 48))]
    if kind == "tests":  # a checklist
        rows = (8, 30, 52)
        return ([path((2, y0), (7, y0 + 5), (16, y0 - 5)) for y0 in rows]
                + [path((26, y0), (58, y0)) for y0 in rows])
    if kind == "rewrite":  # redo: an arc turning clockwise, with a solid head at its end
        def arc(cx, cy, radius, t0, t1, step=-10):
            return [(cx + radius * math.cos(math.radians(t)), cy - radius * math.sin(math.radians(t)))
                    for t in range(t0, t1 + step, step)]
        line = arc(30, 32, 22, 60, -240)  # from the top right, clockwise, to the top left
        (tx, ty), t = line[-1], math.radians(-240)
        dx, dy = math.sin(t), math.cos(t)  # the direction of travel at the end, on the page
        head = [(tx + 11 * dx, ty + 11 * dy), (tx - 9 * dy, ty + 9 * dx), (tx + 9 * dy, ty - 9 * dx)]
        return [path(*line), ("poly", [pt(*q) for q in head], ink)]
    if kind == "verdict":  # a verdict alone: NOT OK, with no reason
        return [ring(30, 30, 26), path((20, 20), (40, 40)), path((40, 20), (20, 40))]
    if kind == "warning":  # a triangle with an exclamation mark
        return [path((30, 5), (57, 54), (3, 54), (30, 5)), path((30, 22), (30, 38)), ring(30, 46, 1.5, ink)]
    if kind == "question":  # a question mark in a circle
        hook = [(30 + 8 * math.cos(math.radians(t)), 23 - 8 * math.sin(math.radians(t))) for t in range(160, -91, -15)]
        return [ring(30, 30, 26), path(*hook, (30, 37)), ring(30, 45, 1.5, ink)]
    if kind == "gauge":  # a budget: a dial of three quarters with its needle
        dial = [(30 + 27 * math.cos(math.radians(t)), 34 - 27 * math.sin(math.radians(t)))
                for t in range(225, -46, -15)]
        return [path(*dial), path((30, 34), (44, 18)), ring(30, 34, 3, ink)]
    if kind == "agreement":  # two verdicts that overlap
        return [ring(22, 30, 20), ring(38, 30, 20)]
    if kind == "chart":  # bars on an axis
        return [path((2, 58), (58, 58)), path((10, 58), (10, 34), (20, 34), (20, 58)),
                path((26, 58), (26, 14), (36, 14), (36, 58)), path((42, 58), (42, 26), (52, 26), (52, 58))]
    raise ValueError(kind)


def box_content(name, details, width):
    """From the cap height of the name to the descenders of the last line of the details, or the
    bottom of the icon if that is lower. width is the text's, right of the icon."""
    body, small = PARA["Body"], PARA["Small"]
    detail_lines = sum(heading_lines(d, "Small", width) for d in details)
    text = (CAP * body["size"] + (heading_lines(name, "Body", width) - 1) * body["leading"]
            + (DETAILS_GAP + detail_lines * small["leading"] if details else 0) + 0.25 * small["size"])
    return max((CAP * body["size"] + ICON) / 2, text)


def node(cols, top, height, name, details=(), dashed=False, symbol=None, ink="Foreground"):
    """A box: its edges, and its frames and shapes. The icon on the left, centred on the capitals of
    the name; the name and the details on its right."""
    x0, x1 = span(*cols)
    text_top = top + BOX_PAD
    text_x0 = x0 + BOX_PAD + ICON + ICON_GAP
    frames = [at(text_x0, x1 - BOX_PAD, text_top, top + height, p("Body", name),
                 *[p("Small", (d, "Neutral"), before=DETAILS_GAP if i == 0 else 0) for i, d in enumerate(details)])]
    if dashed:  # dashes drawn one by one, so every application shows them the same
        shapes = [("rect", x0, top, x1, top + height, "Background")]
        dash, gap = 24, 16
        for (ax, ay), (bx, by) in (((x0, top), (x1, top)), ((x1, top), (x1, top + height)),
                                   ((x1, top + height), (x0, top + height)), ((x0, top + height), (x0, top))):
            length = abs(bx - ax) + abs(by - ay)
            t = 0
            while t < length:
                e = min(t + dash, length)
                shapes.append(("line", [(ax + (bx - ax) * t / length, ay + (by - ay) * t / length),
                                        (ax + (bx - ax) * e / length, ay + (by - ay) * e / length)],
                               "Neutral", BOX_STROKE))
                t = e + gap
    else:
        shapes = [("box", x0, top, x1, top + height, "Background", "Neutral", BOX_STROKE)]
    if symbol:
        shapes += icon(symbol, x0 + BOX_PAD, text_top + (CAP * PARA["Body"]["size"] - ICON) / 2, ink)
    edges = {"left": x0, "right": x1, "top": top, "bottom": top + height, "cx": (x0 + x1) / 2,
             "cy": top + height / 2}
    return edges, frames, shapes


def arrow(points, text=None, side="above"):
    """A line through points with a head at the last one, and its label over or under the middle of a
    horizontal arrow, or left of a vertical one."""
    (ax, ay), (bx, by) = points[-2], points[-1]
    length = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
    ux, uy = (bx - ax) / length, (by - ay) / length
    head, half = 26, 11
    base = (bx - ux * head, by - uy * head)
    shapes = [("line", points[:-1] + [base], "Neutral", 3),
              ("poly", [(bx, by), (base[0] - uy * half, base[1] + ux * half),
                        (base[0] + uy * half, base[1] - ux * half)], "Neutral")]
    frames = []
    if text:
        (sx, sy), (ex, ey) = points[0], points[-1]
        if sy == ey:
            mx = (sx + ex) / 2
            baseline = sy - 22 if side == "above" else sy + 22 + SMALL_CAP
            frames.append(label(mx - 250, mx + 250, baseline, "Small", text, "Neutral", "CenterAlign"))
        else:
            my = (sy + ey) / 2
            frames.append(label(sx - 520, sx - 22, my + SMALL_CAP / 2, "Small", text, "Neutral", "RightAlign"))
    return frames, shapes


SYSTEM = {  # name: columns, tier, box name, details, options
    "sources": ((0, 1), "A", "ClassEval", ["filtered by benchmarks+"], {"symbol": "data"}),
    "selection": ((0, 1), "B", "Class selection", ["71 classes, 289 methods"], {"symbol": "filter"}),
    "memory": ((6, 8), "A", "Judge memory, only in C3", ["its earlier reviews of the class"],
               {"dashed": True, "symbol": "memory"}),
    "coder": ((3, 4), "B", "Coder", ["Qwen 3.5 9B"], {"symbol": "code"}),
    "judge": ((6, 8), "B", "Judge", ["GPT-6 Luna", "reads the docstrings and the code so far,",
                                     "sees no tests, runs no code"], {"symbol": "judge", "ink": "Accent"}),
    "class": ((3, 4), "C", "Generated class", [], {"symbol": "class"}),
    "analysis": ((10, 11), "A", "Analysis", ["first against final versions"], {"symbol": "chart"}),
    "agreement": ((10, 11), "B", "Judge against tests", ["TPR, TNR, kappa"], {"symbol": "agreement"}),
    "harness": ((10, 11), "C", "Test harness", ["ClassEval tests,", "only for the grade"], {"symbol": "tests"}),
}


def system():
    heights = {}
    for cols, tier, name, details, _ in SYSTEM.values():
        width = span(*cols)[1] - span(*cols)[0] - 2 * BOX_PAD - ICON - ICON_GAP
        heights[tier] = max(heights.get(tier, 0), box_content(name, details, width) + 2 * BOX_PAD)
    tops, y = {}, STAGE_TOP
    for tier, gap in zip("ABC", TIER_GAPS):
        tops[tier] = y + gap
        y = tops[tier] + heights[tier]
    assert y <= END, f"the diagram ends at {y:.0f}, under the last row ({END:.0f})"
    nodes = {k: node(cols, tops[tier], heights[tier], name, details, **opts)
             for k, (cols, tier, name, details, opts) in SYSTEM.items()}
    e = {k: v[0] for k, v in nodes.items()}
    memory, judge = e["memory"], e["judge"]
    pad = BASELINE / 2  # the pale field around the loop: clear of the name of its stage above it
    field = ("rect", col_x(3) - pad, memory["top"] - pad, judge["right"] + pad, judge["bottom"] + pad, "Pale")
    frames = [label(*span(*cols), STAGE_TOP + SMALL_CAP, "Small", text, "Neutral")
              for cols, text in (((0, 2), "1   Data"), ((3, 8), "2   Generation loop, one method at a time"),
                                 ((10, 11), "3   Evaluation"))]
    shapes = [field]
    for _, f, sh in nodes.values():
        frames += f
        shapes += sh
    row, low = e["coder"]["cy"], e["class"]["cy"]  # the lines of the loop and of the grade
    links = [
        arrow([(e["sources"]["cx"], e["sources"]["bottom"]), (e["selection"]["cx"], e["selection"]["top"])]),
        arrow([(e["selection"]["right"], row), (e["coder"]["left"], row)], "prompt"),
        arrow([(e["coder"]["right"], row - 22), (judge["left"], row - 22)], "method"),
        arrow([(judge["left"], row + 22), (e["coder"]["right"], row + 22)], "feedback", "below"),
        arrow([(judge["cx"] - 60, judge["top"]), (judge["cx"] - 60, memory["bottom"])], "review"),
        arrow([(memory["cx"] + 60, memory["bottom"]), (memory["cx"] + 60, judge["top"])]),
        arrow([(judge["right"], row), (e["agreement"]["left"], row)], "verdicts"),
        arrow([(e["coder"]["cx"], e["coder"]["bottom"]), (e["class"]["cx"], e["class"]["top"])]),
        arrow([(e["class"]["right"], low), (e["harness"]["left"], low)]),
        arrow([(e["harness"]["cx"], e["harness"]["top"]), (e["agreement"]["cx"], e["agreement"]["bottom"])]),
        arrow([(e["agreement"]["cx"], e["agreement"]["top"]), (e["analysis"]["cx"], e["analysis"]["bottom"])]),
    ]
    for f, sh in links:
        frames += f
        shapes += sh
    return frames, shapes


SLIDES = [
    # Cover, centred as one block: the display word, and under it the title on the left and the
    # two authors on the right, one above the other and exactly as tall as the title.
    slide(
        frame((0, 11), COVER_TOP, COVER_TEXT, p("Display", "Judge", (".", "Accent"))),
        frame((0, 5), COVER_TEXT, END,
              p("Subtitle", "Can a judge agent make a coding agent better?"),
              p("Heading", ("Testing the future work of Agent-as-a-Judge", "Neutral"), before=BASELINE)),
        frame((9, 11), COVER_TEXT, END,
              p("Body", ("Dominik Panzarella", "Medium")), p("Body", ("Università della Svizzera italiana", "Italic")),
              p("Body", ("Daniele Buser", "Medium"), before=COVER_AUTHORS_GAP),
              p("Body", ("Università della Svizzera italiana", "Italic"))),
    ),
    content("The paper", "Introduction",
            "An agent that follows and judges the work of another agent.",
            blocks(((0, 2), "What the paper shows", "As reliable as human evaluators",
                    "On **DevAI** the judge follows the working agent requirement by requirement, and agrees with "
                    "people about as often as they agree with each other."),
                   ((4, 6), "What it leaves open", "Feedback during the task",
                    "The paper ends with an idea it does not test: the judge’s verdicts reach the agent while it "
                    "works, so it fixes a problem where it appears."),
                   ((8, 10), "Why it is not obvious", "A judge is sometimes wrong",
                    "Self-repair gains are small once the extra attempts are counted, and a wrong rejection sends "
                    "correct code back to be rewritten.")),
            icons_over(((0, 2), "agreement"), ((4, 6), "rewrite"), ((8, 10), "warning"))),
    section("Setup", 1, "One coder, one judge, 61 classes, every condition three times"),
    content("The system", "Setup",
            "Two agents in a loop; the tests stay outside it.",
            system()),
    content("Data and models", "Setup",
            "A small coder on purpose, and a judge from another family.",
            numbers(((0, 2), "251", "methods in 61 ClassEval classes, each with its unit tests. Ten more classes "
                     "served only to choose the judge."),
                    ((4, 6), "61–68%", "of the methods Qwen 3.5 9B passed in the pilot, "
                     "against 82% for the 27B: "
                     "the small coder leaves room for the feedback."),
                    ((8, 10), "1 of 7", "sets of instructions kept for GPT-6 Luna: the simplest, which reads only the "
                     "docstrings and the code."))),
    content("One method at a time", "Setup",
            "The tests never enter the loop: they only grade the result.",
            blocks(((0, 1), "01  Coder", "Writes the next method",
                    "**Qwen 3.5 9B** sees the class skeleton, the docstrings and the methods written so far."),
                   ((3, 4), "02  Judge", "OK or NOT OK, with a reason",
                    "**GPT-6 Luna** reads the docstrings and the code. It runs nothing and never sees the tests."),
                   ((6, 7), "03  Rewrite", "After a NOT OK, one rewrite",
                    "The coder gets the judge’s reason in the same conversation and writes the method again."),
                   ((9, 10), "04  Grade", "The tests grade both versions",
                    "First against final version of every method: the baseline is inside each run.")),
            icons_over(((0, 1), "code"), ((3, 4), "judge"), ((6, 7), "rewrite"), ((9, 10), "tests"))),
    content("Three setups", "Setup",
            "The control keeps the second try and drops the reason.",
            blocks(((0, 2), "Judge", "C2",
                    "The judge reviews each method. After a NOT OK the coder gets the reason and rewrites once."),
                   ((4, 6), "Judge with memory", "C3",
                    "As C2, and the judge also reads its earlier reviews of the same class."),
                   ((8, 10), "The control", "Control",
                    "As C2, but after a NOT OK the coder learns only the verdict, without the reason."),
                   heading_style="Figure"),
            icons_over(((0, 2), "judge"), ((4, 6), "memory"), ((8, 10), "verdict"))),
    content("How we measure", "Setup",
            "Every condition three times, under two token limits.",
            numbers(((0, 2), "3 × 2", "repetitions of each setup, with 4000 and with 8000 output tokens for the "
                     "coder: 18 runs of 251 methods."),
                    ((4, 6), "95%", "intervals on every gain, from the first and the final version of the same method, "
                     "paired; McNemar for the tests."),
                    ((8, 10), "2.66 $", "the cost of every run of the study, of a budget of 20 $."))),
    section("Results", 2, "Three questions, three answers"),
    question("RQ1", "Does the judge’s feedback after every method make the coder write better code?"),
    content("RQ1. Does the feedback help?", "Results",
            "A little, and only when the coder is in difficulty.",
            gain_chart((0, 7)),
            side((9, 11), (f"+{g('gain', 'C2'):.1f}", "points for C2 with 4000 tokens. 95% interval +0.4 to +5.6, "
                           "McNemar p = 0.006."),
                 (f"+{g('gain', 'C2', 1):.1f}", "points with 8000 tokens. Interval −1.4 to +4.5: we cannot tell "
                  "it from zero."))),
    content("One run is not enough", "Results",
            "One run said +8.4 points; three repetitions say +2.9.",
            runs_chart((0, 11))),
    content("The reason matters", "Results",
            "The judge’s reason, not the second try, fixes the code.",
            rejection_chart((0, 7)),
            side((9, 11), (f"{g('fixed', 'C2'):.0f}%", f"of the failing methods C2 fixes after a NOT OK with 4000 "
                           f"tokens; {g('fixed', 'Control'):.0f}% when the coder gets the verdict alone."),
                 (f"{g('broken', 'C2'):.0f}%", "of the passing methods a rewrite breaks: a wrong rejection has a "
                  "cost."))),
    content("Tokens first", "Results",
            "The token limit matters more than the judge.",
            numbers(((0, 2), "190", "of 251 methods pass with 8000 tokens and no feedback at all: C2’s first "
                     "versions."),
                    ((4, 6), "183", "pass with 4000 tokens and the feedback: C2’s final versions, on average."),
                    ((8, 10), "16–23", "of 251 first replies had no method with 4000 tokens: the coder spent the "
                     "limit on reasoning."))),
    question("RQ2", "If the judge remembers its earlier reviews of the class, does the code get better?"),
    content("RQ2. Does the memory help?", "Results",
            "No. C3 ends 0.5 points below C2 under both token limits.",
            numbers(((0, 2), "−0.5", "points, C3 against C2 with 4000 tokens. Interval −3.1 to +2.0."),
                    ((4, 6), "−0.5", "points with 8000 tokens. Interval −2.0 to +1.0."),
                    ((8, 10), "20", "of 345 verdicts change with the memory, as often as two passes of the same "
                     "judge differ: 7 of 71."))),
    question("RQ3", "How often is the judge wrong inside the loop?"),
    content("RQ3. How often is the judge wrong?", "Results",
            "It agrees with the tests less often than in the pilot.",
            judge_chart((0, 7)),
            side((9, 11), (f"{J4['kappa']:.2f}", f"Cohen’s kappa against the tests with 4000 tokens, "
                           f"{J8['kappa']:.2f} with 8000, {JP['kappa']:.2f} in the pilot."),
                 (f"{J4['tnr'][0]:.0f}%", "of the failing methods the judge rejects with 4000 tokens: it lets many "
                  "bugs through."))),
    content("Who is right", "Results",
            "When the two disagree, the judge is right more often.",
            who_chart((0, 7)),
            side((9, 11), ("22 of 35", "disagreements where the judge is right; the tests are right on 9, "
                           "and 4 are "
                           "unclear."),
                 ("6 of 18", "passing methods the judge rejects are correct code: its rejections are its weak "
                  "side."))),
    content("Where each one fails", "Results",
            "The tests ask for what the docstring never says.",
            blocks(((0, 2), "The judge says OK, the tests fail\nOur label: the code is correct", "add_stock",
                    "“Add a stock to the portfolio.” The test wants a stock already held merged by adding the "
                    "quantities: the docstring never says so. **12 of the judge’s 14 wins** look like this."),
                   ((4, 6), "The judge says NOT OK, the tests pass\nOur label: the code is wrong",
                    "_check_five_in_a_row",
                    "The method only counts ‘X’, so a run of ‘O’ is never found. No test checks it: a bug the "
                    "tests miss, and the judge sees."),
                   ((8, 10), "The judge says NOT OK, the tests pass\nOur label: the code is correct", "sell_stock",
                    "The judge wants a negative quantity refused, an input the docstring never describes. The "
                    "rewrite can break code that worked."))),
    section("Conclusion", 3, "What it means, and what we would do next"),
    content("Takeaways", "Conclusion",
            "A small help, and only where the coder is weak.",
            blocks(((0, 2), "01", "The feedback helps a weak coder, a little",
                    "**+2.9 points** with 4000 tokens; nothing we can tell from zero with 8000."),
                   ((4, 6), "02", "Tokens matter more than the judge",
                    "**8000 tokens** and no feedback beat 4000 tokens with it. The memory changes nothing."),
                   ((8, 10), "03", "The judge’s rejections are unreliable",
                    "Right on **22 of 35** disagreements, but **6 of the 18** passing methods it rejects are "
                    "correct.")),
            icons_over(((0, 2), "rewrite"), ((4, 6), "gauge"), ((8, 10), "judge"))),
    content("What comes next", "Conclusion",
            "The limits of one study, and three directions.",
            blocks(((0, 2), "Limits", "Wide intervals, small samples",
                    "The coder is unstable with 4000 tokens, a stronger coder leaves less room, and we labelled "
                    "48 methods after seeing the tests."),
                   ((4, 6), "Next", "A judge that writes its own tests",
                    "From the docstring, and runs them, as **CodeT** and **AgentCoder** do for the coder: feedback "
                    "grounded in evidence."),
                   ((8, 10), "Then", "A third verdict, and the flywheel",
                    "“Underspecified” as a verdict that never reaches the coder; rounds where the judge remembers "
                    "the mistakes people confirmed.")),
            icons_over(((0, 2), "warning"), ((4, 6), "tests"), ((8, 10), "question"))),
    thanks(),

]

# The footer of every slide, one line on the bottom margin: project, course, authors, page.
PAGE_NUMBER = "\x00page\x00"
FOOTER_FRAMES = [
    frame((0, 2), FOOTER[0], H, p("Caption", "Agent-as-a-Judge")),
    frame((3, 5), FOOTER[0], H, p("Caption", ("Neural Code Analysis — USI Lugano", "Italic"))),
    frame((6, 8), FOOTER[0], H, p("Caption", "Panzarella, Buser — 17 December 2026")),
    frame((9, 11), FOOTER[0], H, p("Caption", PAGE_NUMBER, align="RightAlign")),
]
MASTERS = {False: ("mA", "A", "Slide"), True: ("mB", "B", "Section")}


# ---- IDML ----------------------------------------------------------------------------------
DOM = "8.0"
NS = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging"'
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
OY = -H / 2  # spread coordinates: the page's top left corner is (0, -H/2)


def geometry(points, closed=True):
    pts = "".join(f'<PathPointType Anchor="{r(x)} {r(y + OY)}" LeftDirection="{r(x)} {r(y + OY)}" '
                  f'RightDirection="{r(x)} {r(y + OY)}"/>' for x, y in points)
    return (f'<Properties><PathGeometry><GeometryPathType PathOpen="{"false" if closed else "true"}">'
            f"<PathPointArray>{pts}</PathPointArray></GeometryPathType></PathGeometry></Properties>")


def box(x0, y0, x1, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


class Builder:
    def __init__(self):
        self.stories, self.n = {}, 0
        self.links = []  # (source id, web address)

    def nid(self, prefix):
        self.n += 1
        return f"{prefix}{self.n:04x}"

    def story(self, paras, dark):
        sid = self.nid("st")
        body = []
        for style, runs, align, before in paras:
            ranges = []
            for text, cs, *url in runs:
                content = ('<Content><?ACE 18?></Content>' if text == PAGE_NUMBER
                           else f"<Content>{escape(text)}</Content>")
                if url:  # the run is the source of a hyperlink to a web address
                    source = self.nid("hts")
                    self.links.append((source, url[0]))
                    content = (f'<HyperlinkTextSource Self="{source}" Name="{escape(url[0])}" Hidden="false" '
                               f'AppliedCharacterStyle="n">{content}</HyperlinkTextSource>')
                if cs == "Neutral" and dark:
                    cs += DARK
                ranges.append(f'<CharacterStyleRange AppliedCharacterStyle="CharacterStyle/'
                              f'{cs or "$ID/[No character style]"}">{content}</CharacterStyleRange>')
            body.append(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{style}{DARK if dark else ""}" '
                        f'Justification="{align}" SpaceBefore="{r(before)}">'
                        + "".join(ranges) + "<Br/></ParagraphStyleRange>")
        body[-1] = body[-1].replace("<Br/></ParagraphStyleRange>", "</ParagraphStyleRange>")
        self.stories[sid] = (
            HEAD + f'<idPkg:Story {NS} DOMVersion="{DOM}">\n'
            f'<Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n">'
            '<StoryPreference OpticalMarginAlignment="false" OpticalMarginSize="12" FrameType="TextFrameType" '
            'StoryOrientation="Horizontal" StoryDirection="LeftToRightDirection"/>'
            + "".join(body) + "</Story>\n</idPkg:Story>\n")
        return sid

    def text_frame(self, f, dark):
        sid = self.story(f["paras"], dark)
        x0, x1 = f["x"]
        return (f'<TextFrame Self="{self.nid("tf")}" ParentStory="{sid}" PreviousTextFrame="n" NextTextFrame="n" '
                'ContentType="TextType" ItemLayer="lyContent" Locked="false" ItemTransform="1 0 0 1 0 0" '
                'AppliedObjectStyle="ObjectStyle/$ID/[None]" FillColor="Swatch/None" StrokeColor="Swatch/None" '
                'StrokeWeight="0">' + geometry(box(x0, f["top"], x1, f["bottom"]))
                + '<TextFramePreference TextColumnCount="1" FirstBaselineOffset="CapHeight" '
                'MinimumFirstBaselineOffset="0" AutoSizingType="Off" VerticalJustification="TopAlign" '
                'IgnoreWrap="true"><Properties><InsetSpacing type="list"><ListItem type="unit">0</ListItem>'
                '<ListItem type="unit">0</ListItem><ListItem type="unit">0</ListItem>'
                '<ListItem type="unit">0</ListItem></InsetSpacing></Properties></TextFramePreference></TextFrame>')

    def shape(self, sh, dark):
        """A rectangle, a line or a dot of a chart, on the content layer."""
        kind = sh[0]
        common = ('ItemLayer="lyContent" Locked="false" ContentType="Unassigned" ItemTransform="1 0 0 1 0 0" '
                  'AppliedObjectStyle="ObjectStyle/$ID/[None]"')
        if kind == "rect":
            _, x0, y0, x1, y1, fill = sh
            return (f'<Rectangle Self="{self.nid("re")}" {common} FillColor="Color/{colour(fill, dark)}" '
                    'StrokeColor="Swatch/None" StrokeWeight="0">' + geometry(box(x0, y0, x1, y1)) + "</Rectangle>")
        if kind == "box":
            _, x0, y0, x1, y1, fill, stroke, weight = sh
            return (f'<Rectangle Self="{self.nid("re")}" {common} FillColor="Color/{colour(fill, dark)}" '
                    f'StrokeColor="Color/{colour(stroke, dark)}" StrokeWeight="{r(weight)}" '
                    'StrokeType="StrokeStyle/$ID/Solid">' + geometry(box(x0, y0, x1, y1)) + "</Rectangle>")
        if kind == "poly":
            _, points, fill = sh
            return (f'<Polygon Self="{self.nid("po")}" {common} FillColor="Color/{colour(fill, dark)}" '
                    'StrokeColor="Swatch/None" StrokeWeight="0">' + geometry(points) + "</Polygon>")
        if kind == "line":
            _, points, stroke, weight = sh
            return (f'<GraphicLine Self="{self.nid("li")}" {common} FillColor="Swatch/None" '
                    f'StrokeColor="Color/{colour(stroke, dark)}" StrokeWeight="{r(weight)}" '
                    'StrokeType="StrokeStyle/$ID/Solid" EndCap="ButtEndCap">'
                    + geometry(points, closed=False) + "</GraphicLine>")
        if kind == "stroke":  # a line of an icon: round ends and corners
            _, points, stroke, weight = sh
            return (f'<GraphicLine Self="{self.nid("li")}" {common} FillColor="Swatch/None" '
                    f'StrokeColor="Color/{colour(stroke, dark)}" StrokeWeight="{r(weight)}" '
                    'StrokeType="StrokeStyle/$ID/Solid" EndCap="RoundEndCap" EndJoin="RoundEndJoin">'
                    + geometry(points, closed=False) + "</GraphicLine>")
        _, cx, cy, radius, fill, stroke, weight = sh  # a dot
        k = 0.5522847498 * radius
        anchors = [(cx - radius, cy), (cx, cy + radius), (cx + radius, cy), (cx, cy - radius)]
        handles = [((cx - radius, cy - k), (cx - radius, cy + k)), ((cx - k, cy + radius), (cx + k, cy + radius)),
                   ((cx + radius, cy + k), (cx + radius, cy - k)), ((cx + k, cy - radius), (cx - k, cy - radius))]
        pts = "".join(f'<PathPointType Anchor="{r(x)} {r(y + OY)}" LeftDirection="{r(lx)} {r(ly + OY)}" '
                      f'RightDirection="{r(rx)} {r(ry + OY)}"/>'
                      for (x, y), ((lx, ly), (rx, ry)) in zip(anchors, handles))
        return (f'<Oval Self="{self.nid("ov")}" {common} '
                f'FillColor="{"Swatch/None" if fill is None else "Color/" + colour(fill, dark)}" '
                f'StrokeColor="{"Swatch/None" if stroke is None else "Color/" + colour(stroke, dark)}" '
                f'StrokeWeight="{r(weight)}"><Properties><PathGeometry><GeometryPathType PathOpen="false">'
                f"<PathPointArray>{pts}</PathPointArray></GeometryPathType></PathGeometry></Properties></Oval>")

    def background(self, dark):
        return (f'<Rectangle Self="{self.nid("bg")}" Name="Background" ItemLayer="lyContent" Locked="true" '
                'ContentType="Unassigned" ItemTransform="1 0 0 1 0 0" AppliedObjectStyle="ObjectStyle/$ID/[None]" '
                f'FillColor="Color/{colour("Background", dark)}" StrokeColor="Swatch/None" StrokeWeight="0">'
                + geometry(box(0, 0, W, H)) + "</Rectangle>")


def margins():
    edges = " ".join(r(e) for c in range(COLUMNS) for e in (c * (COL + GUTTER), c * (COL + GUTTER) + COL))
    return (f'<MarginPreference ColumnCount="{COLUMNS}" ColumnGutter="{r(GUTTER)}" Top="{r(MARGIN)}" '
            f'Bottom="{r(BOTTOM)}" Left="{r(MARGIN)}" Right="{r(MARGIN)}" ColumnDirection="Horizontal" '
            f'ColumnsPositions="{edges}"/>')


def page(self_id, name, master):
    return (f'<Page Self="{self_id}" Name="{name}" AppliedMaster="{master}" OverrideList="" TabOrder="" '
            f'GridStartingPoint="TopOutside" UseMasterGrid="true" GeometricBounds="0 0 {r(H)} {r(W)}" '
            f'ItemTransform="1 0 0 1 0 {r(OY)}" MasterPageTransform="1 0 0 1 0 0">{margins()}</Page>\n')


def graphic():
    swatches = "\n".join(
        f'<Color Self="Color/{name}" Model="Process" Space="RGB" '
        f'ColorValue="{" ".join(str(int(hexa[i:i + 2], 16)) for i in (0, 2, 4))}" ColorOverride="Normal" '
        f'AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="{name}" ColorEditable="true" '
        'ColorRemovable="true" Visible="true" SwatchCreatorID="7937"/>'
        for name, hexa in SWATCHES.items())
    return (HEAD + f'<idPkg:Graphic {NS} DOMVersion="{DOM}">\n'
            '<Color Self="Color/Black" Model="Process" Space="CMYK" ColorValue="0 0 0 100" '
            'ColorOverride="Specialblack" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Black" '
            'ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>\n'
            '<Color Self="Color/Paper" Model="Process" Space="CMYK" ColorValue="0 0 0 0" ColorOverride="Specialpaper" '
            'AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Paper" ColorEditable="true" '
            'ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>\n'
            '<Color Self="Color/Registration" Model="Registration" Space="CMYK" ColorValue="100 100 100 100" '
            'ColorOverride="Specialregistration" AlternateSpace="NoAlternateColor" AlternateColorValue="" '
            'Name="Registration" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>\n'
            + swatches + "\n"
            '<Ink Self="Ink/$ID/Process Cyan" Name="$ID/Process Cyan" Angle="75" ConvertToProcess="false" '
            'Frequency="70" NeutralDensity="0.61" PrintInk="true" TrapOrder="1" InkType="Normal"/>\n'
            '<Ink Self="Ink/$ID/Process Magenta" Name="$ID/Process Magenta" Angle="15" ConvertToProcess="false" '
            'Frequency="70" NeutralDensity="0.76" PrintInk="true" TrapOrder="2" InkType="Normal"/>\n'
            '<Ink Self="Ink/$ID/Process Yellow" Name="$ID/Process Yellow" Angle="0" ConvertToProcess="false" '
            'Frequency="70" NeutralDensity="0.16" PrintInk="true" TrapOrder="3" InkType="Normal"/>\n'
            '<Ink Self="Ink/$ID/Process Black" Name="$ID/Process Black" Angle="45" ConvertToProcess="false" '
            'Frequency="70" NeutralDensity="1.7" PrintInk="true" TrapOrder="4" InkType="Normal"/>\n'
            '<Swatch Self="Swatch/None" Name="None" ColorEditable="false" ColorRemovable="false" Visible="true" '
            'SwatchCreatorID="7937"/>\n<StrokeStyle Self="StrokeStyle/$ID/Solid" Name="$ID/Solid"/>\n'
            "</idPkg:Graphic>\n")


def fonts():
    items = "\n".join(
        f'<Font Self="di-font-{ps}" FontFamily="{FAMILY}" Name="{FAMILY} {st}" PostScriptName="{ps}" '
        f'Status="Installed" FontStyleName="{st}" FontType="OpenTypeCFF" WritingScript="0" '
        f'FullName="{FAMILY} {st}" FullNameNative="{FAMILY} {st}" FontStyleNameNative="{st}" '
        'PlatformName="$ID/" Version=""/>' for st, ps in FACES.items())
    return (HEAD + f'<idPkg:Fonts {NS} DOMVersion="{DOM}">\n<FontFamily Self="di-family" Name="{FAMILY}">\n'
            f"{items}\n</FontFamily>\n</idPkg:Fonts>\n")


def styles():
    font = f'<AppliedFont type="string">{FAMILY}</AppliedFont>'
    paras = "\n".join(
        f'<ParagraphStyle Self="ParagraphStyle/{name}{DARK if dark else ""}" Name="{name}{DARK if dark else ""}" '
        f'Imported="false" FontStyle="Regular" PointSize="{r(s["size"])}" '
        f'FillColor="Color/{colour(s.get("color", "Foreground"), dark)}" Hyphenation="false" '
        'KerningMethod="$ID/Metrics" Tracking="0" SpaceBefore="0" SpaceAfter="0" AppliedLanguage="$ID/English: USA">'
        f'<Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn>{font}'
        f'<Leading type="unit">{r(s["leading"])}</Leading></Properties></ParagraphStyle>'
        for dark in (False, True) for name, s in PARA.items())
    char_styles = dict(CHAR, **{"Neutral" + DARK: {"color": "Neutral" + DARK}})
    chars = "\n".join(
        f'<CharacterStyle Self="CharacterStyle/{name}" Name="{name}" Imported="false"'
        + (f' FontStyle="{s["face"]}"' if "face" in s else "")
        + (f' FillColor="Color/{s["color"]}"' if "color" in s else "")
        + (' Underline="true"' if s.get("underline") else "") + ">"
        + (f"<Properties>{font}</Properties>" if "face" in s else "") + "</CharacterStyle>"
        for name, s in char_styles.items())
    body = PARA["Body"]
    return (HEAD + f'<idPkg:Styles {NS} DOMVersion="{DOM}">\n<RootCharacterStyleGroup Self="u79">\n'
            '<CharacterStyle Self="CharacterStyle/$ID/[No character style]" Imported="false" '
            f'Name="$ID/[No character style]"/>\n{chars}\n</RootCharacterStyleGroup>\n'
            '<RootParagraphStyleGroup Self="u78">\n'
            '<ParagraphStyle Self="ParagraphStyle/$ID/[No paragraph style]" Name="$ID/[No paragraph style]" '
            f'Imported="false" FontStyle="Regular" PointSize="{r(body["size"])}" FillColor="Color/Foreground" '
            f'Hyphenation="false" KerningMethod="$ID/Metrics" Tracking="0"><Properties>{font}'
            f'<Leading type="unit">{r(body["leading"])}</Leading></Properties></ParagraphStyle>\n'
            '<ParagraphStyle Self="ParagraphStyle/$ID/NormalParagraphStyle" Name="$ID/NormalParagraphStyle" '
            'Imported="false"><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn></Properties>'
            f"</ParagraphStyle>\n{paras}\n</RootParagraphStyleGroup>\n"
            '<RootCellStyleGroup Self="u8d"><CellStyle Self="CellStyle/$ID/[None]" Name="$ID/[None]"/>'
            '</RootCellStyleGroup>\n'
            '<RootTableStyleGroup Self="u8f"><TableStyle Self="TableStyle/$ID/[No table style]" '
            'Name="$ID/[No table style]"/></RootTableStyleGroup>\n'
            '<RootObjectStyleGroup Self="u97"><ObjectStyle Self="ObjectStyle/$ID/[None]" Name="$ID/[None]"/>'
            '<ObjectStyle Self="ObjectStyle/$ID/[Normal Graphics Frame]" Name="$ID/[Normal Graphics Frame]"/>'
            '<ObjectStyle Self="ObjectStyle/$ID/[Normal Text Frame]" Name="$ID/[Normal Text Frame]"/>'
            "</RootObjectStyleGroup>\n</idPkg:Styles>\n")


def preferences():
    return (HEAD + f'<idPkg:Preferences {NS} DOMVersion="{DOM}">\n'
            f'<DocumentPreference PageHeight="{r(H)}" PageWidth="{r(W)}" PagesPerDocument="{len(SLIDES)}" '
            'FacingPages="false" DocumentBleedTopOffset="0" DocumentBleedBottomOffset="0" '
            'DocumentBleedInsideOrLeftOffset="0" DocumentBleedOutsideOrRightOffset="0" DocumentBleedUniformSize="true" '
            'AllowPageShuffle="true" PageBinding="LeftToRight" ColumnDirection="Horizontal" Intent="WebIntent"/>\n'
            + margins() + "\n"
            f'<GridPreference DocumentGridShown="false" DocumentGridSnapto="false" BaselineGridShown="false" '
            f'BaselineStart="{r(MARGIN)}" BaselineDivision="{r(BASELINE)}" BaselineViewThreshold="25" '
            'BaselineGridRelativeOption="TopOfPageOfBaselineGridRelativeOption" GridsInBack="true"/>\n'
            '<ViewPreference HorizontalMeasurementUnits="Points" VerticalMeasurementUnits="Points" '
            'TypographicMeasurementUnits="Points" TextSizeMeasurementUnits="Points" LineMeasurementUnits="Points" '
            'PointsPerInch="72"/>\n</idPkg:Preferences>\n')


def build(out, scale=1.0):
    global OUT
    OUT = scale
    b = Builder()
    masters = {}
    for dark, (mid, prefix, base) in MASTERS.items():
        items = [b.background(dark)] + [b.text_frame(f, dark) for f in FOOTER_FRAMES]
        masters[mid] = (
            HEAD + f'<idPkg:MasterSpread {NS} DOMVersion="{DOM}">\n'
            f'<MasterSpread Self="{mid}" Name="{prefix}-{base}" NamePrefix="{prefix}" BaseName="{base}" '
            'ShowMasterItems="true" PageCount="1" OverriddenPageItemProps="" PrimaryTextFrame="n" '
            'ItemTransform="1 0 0 1 0 0">\n'
            + page(f"{mid}pg", prefix, "n") + "\n".join(items) + "\n</MasterSpread>\n</idPkg:MasterSpread>\n")
    spreads = {}
    for i, s in enumerate(SLIDES, start=1):
        spreads[f"sp{i}"] = (
            HEAD + f'<idPkg:Spread {NS} DOMVersion="{DOM}">\n'
            f'<Spread Self="sp{i}" PageCount="1" BindingLocation="0" AllowPageShuffle="true" '
            'ItemTransform="1 0 0 1 0 0" ShowMasterItems="true" PageTransitionType="None" '
            'PageTransitionDirection="NotApplicable" PageTransitionDuration="Medium" FlattenerOverride="Default">\n'
            + page(f"pg{i}", str(i), MASTERS[s["dark"]][0])
            + "\n".join(b.shape(sh, s["dark"]) for sh in s["shapes"]) + "\n"
            + "\n".join(b.text_frame(f, s["dark"]) for f in s["frames"])
            + "\n</Spread>\n</idPkg:Spread>\n")

    designmap = (
        HEAD + '<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="8.0(370)" ?>\n'
        f'<Document {NS} DOMVersion="{DOM}" Self="d" StoryList="{" ".join(b.stories)}" Name="{out.name}" '
        'ZeroPoint="0 0" ActiveLayer="lyContent" CMYKProfile="$ID/" RGBProfile="$ID/" '
        'SolidColorIntent="UseColorSettings" AfterBlendingIntent="UseColorSettings" '
        'DefaultImageIntent="UseColorSettings" RGBPolicy="PreserveEmbeddedProfiles" '
        'CMYKPolicy="CombinationOfPreserveAndSafeCmyk" AccurateLABSpots="false">\n'
        '<Language Self="Language/$ID/English%3a USA" Name="$ID/English: USA" SingleQuotes="‘’" DoubleQuotes="“”" '
        'PrimaryLanguageName="$ID/English" SublanguageName="$ID/USA" Id="269" HyphenationVendor="Hunspell" '
        'SpellingVendor="Hunspell"/>\n'
        '<idPkg:Graphic src="Resources/Graphic.xml"/>\n<idPkg:Fonts src="Resources/Fonts.xml"/>\n'
        '<idPkg:Styles src="Resources/Styles.xml"/>\n<idPkg:Preferences src="Resources/Preferences.xml"/>\n'
        '<idPkg:Tags src="XML/Tags.xml"/>\n'
        '<Layer Self="lyContent" Name="Content" Visible="true" Locked="false" IgnoreWrap="false" ShowGuides="true" '
        'LockGuides="false" UI="true" Expendable="true" Printable="true">'
        '<Properties><LayerColor type="enumeration">Red</LayerColor></Properties></Layer>\n'
        + "".join(f'<idPkg:MasterSpread src="MasterSpreads/MasterSpread_{m}.xml"/>\n' for m in masters)
        + "".join(f'<idPkg:Spread src="Spreads/Spread_{s}.xml"/>\n' for s in spreads)
        + '<idPkg:BackingStory src="XML/BackingStory.xml"/>\n'
        + "".join(f'<idPkg:Story src="Stories/Story_{s}.xml"/>\n' for s in b.stories)
        + "".join(f'<HyperlinkURLDestination Self="HyperlinkURLDestination/{k}" DestinationURL="{escape(url)}" '
                  f'Name="{escape(url)}" Hidden="false" DestinationUniqueKey="{k}"/>\n'
                  f'<Hyperlink Self="hl{k}" Name="{escape(url)}" Source="{source}" Visible="false" '
                  f'Highlight="None" Width="Thin" BorderStyle="Solid" Hidden="false" DestinationUniqueKey="{k}">'
                  '<Properties><BorderColor type="enumeration">Black</BorderColor>'
                  f'<Destination type="object">HyperlinkURLDestination/{k}</Destination></Properties></Hyperlink>\n'
                  for k, (source, url) in enumerate(b.links, start=1))
        + "</Document>\n")
    container = (HEAD + '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                 '<rootfiles><rootfile full-path="designmap.xml" media-type="text/xml"/></rootfiles></container>\n')
    tags = HEAD + f'<idPkg:Tags {NS} DOMVersion="{DOM}"><XMLTag Self="XMLTag/Root" Name="Root"/></idPkg:Tags>\n'
    backing = (HEAD + f'<idPkg:BackingStory {NS} DOMVersion="{DOM}"><XmlStory Self="ubs" AppliedTOCStyle="n" '
               'TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n"><XMLElement Self="di2" '
               'MarkupTag="XMLTag/Root"/></XmlStory></idPkg:BackingStory>\n')

    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.adobe.indesign-idml-package",
                   compress_type=zipfile.ZIP_STORED)
        files = {"META-INF/container.xml": container, "designmap.xml": designmap,
                 "Resources/Graphic.xml": graphic(), "Resources/Fonts.xml": fonts(),
                 "Resources/Styles.xml": styles(), "Resources/Preferences.xml": preferences(),
                 "XML/Tags.xml": tags, "XML/BackingStory.xml": backing}
        files.update({f"MasterSpreads/MasterSpread_{m}.xml": data for m, data in masters.items()})
        files.update({f"Spreads/Spread_{s}.xml": data for s, data in spreads.items()})
        files.update({f"Stories/Story_{s}.xml": data for s, data in b.stories.items()})
        for name, data in files.items():
            z.writestr(name, data.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
    dark = sum(s["dark"] for s in SLIDES)
    print(f"{out.relative_to(HERE.parent.parent)}: {r(W)} x {r(H)} pt, {len(SLIDES)} slides ({dark} dark), "
          f"{len(b.stories)} text frames")


# ---- preview -------------------------------------------------------------------------------
def preview(out, scale=1.0):
    """The same frames drawn with PyMuPDF and the brand's font files, to check fit by eye. Line
    breaks are greedy, so they can differ slightly from Affinity's."""
    import pymupdf

    rgb = {k: tuple(int(v[i:i + 2], 16) / 255 for i in (0, 2, 4)) for k, v in SWATCHES.items()}
    faces = {name: pymupdf.Font(fontfile=str(FONT_DIR / f"{ps}.otf")) for name, ps in FACES.items()}
    doc = pymupdf.open()
    for number, s in enumerate(SLIDES, start=1):
        dark = s["dark"]
        pg = doc.new_page(width=W, height=H)
        pg.draw_rect(pg.rect, fill=rgb[colour("Background", dark)], width=0)
        for sh in s["shapes"]:
            if sh[0] == "rect":
                pg.draw_rect(pymupdf.Rect(*sh[1:5]), fill=rgb[colour(sh[5], dark)], width=0)
            elif sh[0] == "box":
                pg.draw_rect(pymupdf.Rect(*sh[1:5]), fill=rgb[colour(sh[5], dark)],
                             color=rgb[colour(sh[6], dark)], width=sh[7])
            elif sh[0] == "poly":
                pg.draw_polyline(sh[1], fill=rgb[colour(sh[2], dark)], color=None, width=0, closePath=True)
            elif sh[0] == "line":
                pg.draw_polyline(sh[1], color=rgb[colour(sh[2], dark)], width=sh[3])
            elif sh[0] == "stroke":
                pg.draw_polyline(sh[1], color=rgb[colour(sh[2], dark)], width=sh[3], lineCap=1, lineJoin=1)
            else:
                _, cx, cy, radius, fill, stroke, weight = sh
                pg.draw_circle((cx, cy), radius, fill=None if fill is None else rgb[colour(fill, dark)],
                               color=None if stroke is None else rgb[colour(stroke, dark)], width=weight)
        for f in FOOTER_FRAMES + list(s["frames"]):
            x0, x1 = f["x"]
            y = f["top"]
            for i, (style, runs, align, before) in enumerate(f["paras"]):
                st = PARA[style]
                y += CAP * st["size"] if i == 0 else st["leading"] + before
                words = []  # (word, face, colour), spaces kept on the word before
                for text, cs, *url in runs:
                    text = str(number) if text == PAGE_NUMBER else text
                    c = CHAR.get(cs, {})
                    face, token = c.get("face", "Regular"), c.get("color", st.get("color", "Foreground"))
                    words += [(w, face, colour(token, dark), url[0] if url else None)
                              for w in text.replace(" ", " \x01").split("\x01") if w]
                lines, current, width = [], [], 0
                for w, face, swatch, url in words:
                    ww = faces[face].text_length(w, st["size"])
                    if current and width + faces[face].text_length(w.rstrip(), st["size"]) > x1 - x0:
                        lines.append(current)
                        current, width = [], 0
                    current.append((w, face, swatch, ww, url))
                    width += ww
                lines.append(current)
                for k, ln in enumerate(lines):
                    if k:
                        y += st["leading"]
                    trailing = faces[ln[-1][1]].text_length(" ", st["size"]) if ln[-1][0].endswith(" ") else 0
                    length = sum(t[3] for t in ln) - trailing
                    x = {"RightAlign": x1 - length, "CenterAlign": (x0 + x1 - length) / 2}.get(align, x0)
                    for w, face, swatch, ww, url in ln:
                        tw = pymupdf.TextWriter(pg.rect)
                        tw.append((x, y), w, font=faces[face], fontsize=st["size"])
                        tw.write_text(pg, color=rgb[swatch])
                        if url:  # underlined as the Link style, and clickable
                            under = y + 0.1 * st["size"]
                            pg.draw_line((x, under), (x + ww, under), color=rgb[swatch], width=0.05 * st["size"])
                            pg.insert_link({"kind": pymupdf.LINK_URI, "uri": url,
                                            "from": pymupdf.Rect(x, y - CAP * st["size"], x + ww, under)})
                        x += ww
    if scale != 1:  # the same pages, drawn at the smaller size, with their links
        doc = pymupdf.open("pdf", doc.tobytes())  # links are read back only from a written document
        small = pymupdf.open()
        for page in doc:
            target = small.new_page(width=W * scale, height=H * scale)
            target.show_pdf_page(target.rect, doc, page.number)
            for link in page.get_links():
                target.insert_link({"kind": link["kind"], "uri": link["uri"], "from": link["from"] * scale})
        doc = small
    doc.save(out)
    print(f"{out.relative_to(HERE.parent.parent)}: preview")


def main():
    parser = argparse.ArgumentParser(description="The slides of the final presentation as IDML.")
    parser.add_argument("--preview", action="store_true", help="also write a PDF preview with PyMuPDF")
    args = parser.parse_args()
    for suffix, scale in SIZES.items():
        build(HERE / f"{NAME}{suffix}.idml", scale)
        if args.preview:
            preview(HERE / f"{NAME}{suffix}-preview.pdf", scale)


if __name__ == "__main__":
    main()

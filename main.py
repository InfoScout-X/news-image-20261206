#!/usr/bin/env python3
"""Render 6 December 2026's world news as one 1024x1024 PNG.

The program is fully offline: it reads nothing but the DejaVu fonts
bundled next to this file, and it writes a deterministic PNG to
``/output/entry.png`` (or to the path passed as ``argv[1]``).

The page is a newspaper front page: a masthead, a date line, one lead
story, then five further stories, each with a region tag, a bold
headline and a one-sentence summary.  All copy is fixed in ``STORIES``
below, so two runs write byte-identical files.

The headlines were compiled on 2026-12-06 from wire and press digests
of 6 December 2026 (sources are listed in README.md).  No figure is
invented: every number appears in at least two independent digests,
and any claim that was unverified at the time is labelled as a claim.
"""

import hashlib
import os
import sys
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

# --- Page geometry -------------------------------------------------------
SIZE = 1024
MARGIN = 44
CONTENT_WIDTH = SIZE - 2 * MARGIN
TEXT_COLUMN = 150          # width reserved for the region tags
TAG_GUTTER = 16

# --- Palette --------------------------------------------------------------
PAPER = (247, 243, 234)    # warm off-white newsprint
INK = (22, 21, 19)         # near-black body text
RED = (163, 31, 22)        # masthead red
MUTED = (90, 86, 78)       # grey for dates and the footer
BODY_GREY = (58, 56, 51)   # summary text
HAIRLINE = (180, 174, 162)
WHITE = (255, 255, 255)

DATE_LINE = "Sunday, 6 December 2026  ·  Six stories that defined the day"
FOOTER = ("Compiled from wire and press digests of 6 December 2026  ·  "
          "Sources: see README.md")


@dataclass(frozen=True)
class Story:
    """One news item: region tag, tag colour, headline, summary."""

    tag: str
    colour: tuple
    headline: str
    summary: str


# tag, tag colour, headline, summary -- copy is fixed, do not edit.
STORIES = [
    Story("GAZA", RED,
          "Israel says it killed Hamas military chief",
          "Israel announced the killing of Hamas's military leader in Gaza "
          "as pressure on the territory continued."),
    Story("STRAIT OF HORMUZ", (120, 72, 10),
          "Iran says five tankers caught fire near Hormuz",
          "Iran's Revolutionary Guard said five tankers exploded and "
          "burned east of the strait; the claim is unverified."),
    Story("UKRAINE", (31, 68, 120),
          "Zaporizhzhia nuclear plant back on the grid",
          "The IAEA confirmed the plant was reconnected after repairs to "
          "a transmission line were completed."),
    Story("TECHNOLOGY", (18, 92, 66),
          "AI models found flaws in internet encryption",
          "OpenAI and Anthropic said their unreleased models independently "
          "found weaknesses in encryption's foundations."),
    Story("UNITED STATES", (18, 92, 66),
          "Schumer to retire in 2028",
          "The Senate's top Democrat will not seek another term, ending "
          "a congressional career of nearly 50 years."),
    Story("AUSTRALIA", (120, 72, 10),
          "Heatwave over 40°C brings bushfire warnings",
          "Australian states warned of severe fire risk as inland "
          "temperatures topped 40 degrees."),
]


@dataclass
class Fonts:
    """Every typeface the page uses, loaded once per render."""

    kicker: object
    masthead: object
    date: object
    chip: object
    lead_headline: object
    lead_summary: object
    tag: object
    headline: object
    summary: object
    footer: object


def _load_font(filename, size):
    here = os.path.dirname(os.path.abspath(__file__))
    return ImageFont.truetype(os.path.join(here, "fonts", filename), size)


def _load_fonts():
    bold = "DejaVuSans-Bold.ttf"
    return Fonts(
        kicker=_load_font(bold, 19),
        masthead=_load_font("DejaVuSerif-Bold.ttf", 64),
        date=_load_font("DejaVuSans.ttf", 21),
        chip=_load_font(bold, 16),
        lead_headline=_load_font(bold, 34),
        lead_summary=_load_font("DejaVuSans.ttf", 20),
        tag=_load_font(bold, 16),
        headline=_load_font(bold, 23),
        summary=_load_font("DejaVuSans.ttf", 17),
        footer=_load_font("DejaVuSans.ttf", 16),
    )


def wrap(draw, text, font, max_width, max_lines):
    """Greedy word wrap; raises if the text cannot fit in max_lines."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
            continue
        if not current:
            raise ValueError("single word too wide: %r" % word)
        lines.append(current)
        current = word
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        raise ValueError("text needs %d lines, max %d: %r"
                         % (len(lines), max_lines, text))
    return lines


def _stacked_text(draw, lines, x, y, font, fill, line_height):
    """Draw lines top to bottom; return the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_height
    return y


def _draw_masthead(draw, fonts):
    """Kicker, masthead, date line and the red rule. Returns next y."""
    y = 36
    draw.text((SIZE // 2, y), "THE WORLD IN ONE PAGE", font=fonts.kicker,
              fill=RED, anchor="ma")
    y += 22
    draw.text((SIZE // 2, y), "WORLD NEWS", font=fonts.masthead,
              fill=INK, anchor="ma")
    y += 78
    draw.text((SIZE // 2, y), DATE_LINE, font=fonts.date,
              fill=MUTED, anchor="ma")
    y += 26
    draw.rectangle([MARGIN, y, SIZE - MARGIN, y + 4], fill=RED)
    return y + 4 + 12


def _draw_lead(draw, fonts, story):
    """The top story: red chip, big headline, summary, black rule."""
    y = _draw_masthead(draw, fonts)
    chip_text = "TOP STORY  ·  " + story.tag
    chip_width = int(draw.textlength(chip_text, font=fonts.chip)) + 24
    draw.rounded_rectangle([MARGIN, y, MARGIN + chip_width, y + 26],
                           radius=4, fill=RED)
    draw.text((MARGIN + 12, y + 4), chip_text, font=fonts.chip, fill=WHITE)
    y += 26 + 8
    y = _stacked_text(draw,
                      wrap(draw, story.headline, fonts.lead_headline,
                           CONTENT_WIDTH, 2),
                      MARGIN, y, fonts.lead_headline, INK, 41)
    y += 5
    y = _stacked_text(draw,
                      wrap(draw, story.summary, fonts.lead_summary,
                           CONTENT_WIDTH, 2),
                      MARGIN, y, fonts.lead_summary, INK, 26)
    y += 12
    draw.rectangle([MARGIN, y, SIZE - MARGIN, y + 2], fill=INK)
    return y + 2 + 10


def _draw_story_row(draw, fonts, story, y):
    """One of the five smaller stories; returns the y below its rule."""
    text_x = MARGIN + TEXT_COLUMN + TAG_GUTTER
    text_width = SIZE - MARGIN - text_x
    tag_lines = wrap(draw, story.tag, fonts.tag, TEXT_COLUMN, 2)
    head_lines = wrap(draw, story.headline, fonts.headline, text_width, 2)
    sum_lines = wrap(draw, story.summary, fonts.summary, text_width, 2)
    row_height = max(len(tag_lines) * 21,
                     len(head_lines) * 29 + 3 + len(sum_lines) * 22)
    _stacked_text(draw, tag_lines, MARGIN, y, fonts.tag,
                  story.colour, 21)
    after_head = _stacked_text(draw, head_lines, text_x, y,
                               fonts.headline, INK, 29)
    _stacked_text(draw, sum_lines, text_x, after_head + 3,
                  fonts.summary, BODY_GREY, 22)
    y += row_height + 10
    draw.rectangle([MARGIN, y, SIZE - MARGIN, y + 1], fill=HAIRLINE)
    return y + 1 + 10


def render():
    fonts = _load_fonts()
    image = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(image)
    y = _draw_lead(draw, fonts, STORIES[0])
    for story in STORIES[1:]:
        y = _draw_story_row(draw, fonts, story, y)
    if y > SIZE - 60:
        raise ValueError("layout overflow: footer starts at y=%d" % y)
    draw.text((SIZE // 2, y), FOOTER, font=fonts.footer,
              fill=MUTED, anchor="ma")
    return image


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    render().save(out, format="PNG")
    with open(out, "rb") as handle:
        data = handle.read()
    print("wrote %s (%d bytes, sha256 %s)"
          % (out, len(data), hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

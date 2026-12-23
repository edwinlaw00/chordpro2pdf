# chordpro2pdf v4.0 (2026-12-20) — Edwin's converter, evolved from v3.9
# (chordpro2pdf_v3_9.py preserved; v1..v3.8 also preserved).
# New in v4.0 (Edwin, 2026-12-20; NOT default yet): output modes via
# --mode {normal,equal,lyrics} (command line only).
#   - equal: equal chord spacing, always 1-column. Each lyric line's
#     bars ([|X] barline chords) render as a theme-coloured chord strip
#     above the lyric, all bars equal width, chords split their bar
#     equally; lyric below with parentheses around the syllable every
#     chord lands on (chord before spaces/end -> ()).
#   - lyrics: lyrics-only, columns follow normal logic (auto/1/2),
#     normal layout/theme,
#     18pt lyrics with generous leading, red bold | at every first
#     beat ([|...] positions); mid-bar chords invisible.
#   - Fit-to-1-page is an input parameter (fit1page.py / sbp_to_pdf.py
#     --fit/--no-fit) applying to all PDF modes.
# Refactored 2026-12-20 (still v4.0, output unchanged, golden-tested):
# --scale parameter replaces fit1page regex source-scaling; per-mode
# line renderers; argparse CLI.
# chordpro2pdf v3.9 (2026-12-17) — Edwin's converter, evolved from v3.8
# (chordpro2pdf_v3_8.py preserved; v1..v3.7 also preserved).
# New in v3.9 (Edwin, 2026-12-17; NOT default yet):
#   - ASCPu melody segments (~/workspace/ascpu/SPEC.md v0.7: strict
#     grid, one token = one beat, 0 rest, - continuation slot) render
#     as drawn printed jianpu: digits as text, octave dots / joined
#     underlines / tie arcs / triplet 3 drawn as vector graphics at
#     exact positions. Packed continuations (1 -3, 4 -.32) get tie
#     arcs; lone - is the sustain dash. Curly apostrophe counts as '.
#   - Segments already in JianpuASCII syntax keep the v3.4 font path;
#     combining-mark segments keep the v3.3 Liberation path; invalid
#     ASCPu falls back to v3.8 behaviour with a one-time warning.
#   - Tradeoff: dots/underlines/arcs are graphics, so copy/paste of a
#     melody line yields digits without marks.
# chordpro2pdf v3.8 (2026-12-06) — Edwin's converter, evolved from v3.7
# (chordpro2pdf_v3_7.py preserved; v1..v3.6 also preserved).
# New in v3.8 (Edwin, 2026-12-06; DEFAULT since 2026-12-08):
#   - Measured vertical spacing: leftover page height is distributed
#     across inter-line spacers inside section boxes (cap +6pt each),
#     replacing v3.7's fixed bump (leading back to 16.5, spacer base 2).
#   - Horizontal character spacing (1-column only): when the widest
#     line uses <70% of the column width, +1.5pt between characters
#     (chord segments stretch with their characters).
#   - Chinese same-person credit label "詞／曲" (was "詞曲").
# Inherited from v3.7/v3.6:
#   - <...> spans render italic (brackets kept): whole-line <...> is an
#     in-box italic instruction line; inside (...) comments only the
#     <...> span is italic.
#   - Section names referenced in remark lines ("> Verse 1 > Chorus 1")
#     render as mini rounded boxes in their section colours; ▶ stays
#     cranberry. Pills: slim, fully rounded, top-aligned, left-justified,
#     labels at 0.8x, spaces stripped around arrows.
#   - Capo shown after Key as "Capo: N (shape key)"; chords transposed
#     down by the capo (sbp_to_pdf reads set-entry Capo in set mode).
#   - Original key shown as "Key: D (orig Eb)" when it differs from the
#     play key. Year shown after the title as "(1998)".
# Inherited from v3.5:
#   - Credits line: lyricist == composer collapses to one credit
#     ("Lyricist/composer: name" / "詞／曲：name").
#   - Credits language: Chinese labels (詞：/曲：) when the title OR
#     the artist name contains Chinese characters.
#   - Tighter gap between header rule and first section box (+6 -> +2).
# Inherited from v3.4:
#   - Jianpu segments render with the JianpuASCII font + HarfBuzz
#     shaping (Paragraph shaping=1, via uharfbuzz): octave dots
#     centred, double-octave dots stacked, underlines joined.
#     Edwin's token format (2'1') is translated to JianpuASCII
#     syntax (2'/1'/) at render time; segments already in
#     JianpuASCII syntax are used as-is. Combining-mark segments
#     (translate_numbers.py output) keep the v3.3 Liberation path.
#   - Shaped widths used for chord alignment over jianpu segments.
#   - Needs JianpuASCII.ttf next to this script (or in the working
#     directory) and the uharfbuzz package; without either, jianpu
#     segments fall back to v3.3 behaviour with a one-time warning.
#     No rlbidi needed (Paragraph shaping path only; verified
#     2026-12-01). fit1page.py copies JianpuASCII.ttf into its
#     temp dir via FONTS.
#   - Known tradeoffs: jianpu text extracts as private-use glyphs
#     (not searchable); segments ~15-20% wider (monospace advance);
#     triplets get underlines but no bracket mark.
# chordpro2pdf v3.3 (2026-12-01) — Edwin's converter, evolved from v3.2
# (chordpro2pdf_v3_2.py preserved; v1/v2/v3/v3.1 also preserved).
# New in v3.3 (Edwin, 2026-12-01; NOT default yet):
#   - Latin font (Liberation Sans) with combining-mark support for
#     jianpu / numbered-notation lyric segments (combining dot above
#     U+0307, dot below U+0323, low line U+0332, double low line
#     U+0333, as produced by translate_numbers.py). Previously such
#     segments used Helvetica, which has no combining glyphs, so the
#     marks were lost in PDF; Noto Sans TC also lacks U+0323/U+0332/
#     U+0333. Only segments containing combining marks (and no
#     Chinese) switch to the Latin font — all other segments keep
#     their v3.2 font, so non-jianpu songs render unchanged.
#     Font files: LiberationSans-Regular.ttf / -Bold.ttf next to
#     this script (or in the working directory, or system fonts);
#     if none is found, jianpu segments fall back to Helvetica
#     (v3.2 behaviour). Note: fit1page.py copies only the Noto
#     Sans TC fonts into its temp dir, so fit mode relies on the
#     system-font fallback until fit1page.py is updated at
#     default-flip time.
# chordpro2pdf v3.2 (2026-11-29) — Edwin's converter, evolved from v3.1
# (chordpro2pdf_v3_1.py preserved; v1/v2/v3 also preserved).
# New in v3.2:
#   - U+FE31 (presentation-form barline) mapped to ASCII |.
#   - Song subtitle ({subtitle:} tag) printed under the title in a
#     smaller font.
#   - Title clickable when a {url:} tag is present (invisible link
#     style), plus a QR code for the URL at the header top-right.
# chordpro2pdf v3.1 (2026-11-27) — Edwin's converter, evolved from v3
# (chordpro2pdf_v3.py, preserved untouched; v1/v2 also preserved).
# Fixes vs v3 (change list agreed 2026-11-26/27):
#   - Dynamic header height: long titles/subtitles wrap visibly instead
#     of being clipped under the first section box.
#   - Long Artist/Lyricist/Composer subtitle gets its own full-width
#     header row when too wide for the left header cell.
#   - Formal ChordPro section directives supported ({start_of_verse: X},
#     {start_of_chorus}, {soc}/{sov}/{sob}, {end_of_*}, {comment:}).
#   - Clear error (non-zero exit) when no sections are found.
#   - '>' inside <...> comment brackets stays literal (only navigation
#     '>' becomes the play triangle).
#   - Header right cell widens to fit Key/BPM/Time on one line (no
#     folded time signature); label/value pairs are non-breaking.
#   - Subtitle format: artist name bare + (Lyricist: .. / Composer: ..)
#     (no "Artist:" label). Long subtitles fold (wrap) in the left
#     header cell with Key/BPM/Time bottom-justified beside them;
#     with no subtitle, Key/BPM/Time moves up beside the title,
#     bottom-justified with the title row.
# chordpro2pdf v3 (2026-11-26) — Edwin's converter, evolved from v2
# (chordpro2pdf_v2.py, preserved untouched; v1 also preserved).
# Changes vs v2, all agreed with Edwin 2026-11-26 (mockup-approved):
#   - Balanced 2-column layout (split at section nearest half height)
#   - Section headers coloured to match their box border
#   - Chords 11pt, section headers 14pt
#   - Rounded box corners (6pt) + 1pt full border (thick left accent kept)
#   - Title spacing (5pt under the title row)
#   - Bridge section gets its own theme colour (winter ice blue)
#   - Trailing "(Last updated: ...)" remark (+ optional "(by ...)" line)
#     moved to header top-right (title row), italic grey
#   - '>' in comments rendered as play triangle (Noto glyph), italic kept
#   (Fill-the-page scaling lives in fit1page.py: larger factors first.)
# chordpro2pdf v2 (2026-11-25) — Edwin's converter, evolved from v1
# (chordpro2pdf.py, preserved untouched). Changes vs v1, all agreed with
# Edwin 2026-11-25:
#   Fix 1: header shows Key / BPM / Time only when a value exists (label
#          omitted entirely when missing); BPM displays as a clean number
#          (a {tempo:} tag with no number counts as missing).
#   Fix 2: auto columns (Option A) — measure total content height first;
#          if it fits in one column, render 1-column full width, else
#          2-column. Explicit 1 / 2 overrides auto.
#   Fix 3: folder mode removed — single .cho file in, one PDF out.
#          (Sets/combining live in sbp_to_pdf.py, reading .sbp directly.)
#   Fix 4: all colours externalized to theme.json next to this script
#          (ships with the v1 colours; missing/invalid values fall back
#          to the built-in defaults below).
# Usage: chordpro2pdf_v3_9.py song.cho [1|2|auto]   (default auto)
import os
import sys
import re
import json
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, FrameBreak, Paragraph, Spacer, Table, TableStyle, Flowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
try:
    # HarfBuzz shaping helpers (ReportLab >= 4.4, needs uharfbuzz).
    from reportlab.pdfbase.ttfonts import shapeStr, ShapedStr
except Exception:
    shapeStr = None
    ShapedStr = None

# Global font scale (fit-to-1-page): set by create_lead_sheet(scale=...)
# / --scale. _sz() multiplies every font size / leading the converter
# creates, exactly the set the old fit1page regex scaling rewrote.
SCALE = 1.0

def _sz(value):
    return value * SCALE

# ----------------------------------------------------------------------
# 1. Font Setup (Variable Font registration for Regular, Bold, Italic)
# ----------------------------------------------------------------------
regular_path = os.path.expanduser("NotoSansTC-Regular.ttf")
bold_path = os.path.expanduser("NotoSansTC-Bold.ttf")

FONT_NAME = "CJKFont"
if os.path.exists(regular_path) and os.path.exists(bold_path):
    pdfmetrics.registerFont(TTFont(FONT_NAME, regular_path))
    pdfmetrics.registerFont(TTFont(f"{FONT_NAME}-Bold", bold_path))
    
    pdfmetrics.registerFontFamily(
        FONT_NAME,
        normal=FONT_NAME,
        bold=f"{FONT_NAME}-Bold",
    )
else:
    FONT_NAME = "Helvetica"

# Latin font with combining-mark support (v3.3) — for jianpu segments.
# Liberation Sans is metric-compatible with Helvetica/Arial, so jianpu
# lines keep their previous size/spacing while gaining the combining
# dot/underline glyphs Helvetica and Noto Sans TC lack.
LATIN_FONT_NAME = "LatinFont"
LATIN_AVAILABLE = False

def _find_font_file(filename, system_candidates):
    _here = os.path.dirname(os.path.abspath(__file__))
    for _candidate in [filename, os.path.join(_here, filename)] + system_candidates:
        if _candidate and os.path.exists(_candidate):
            return _candidate
    return None

_latin_regular = _find_font_file(
    "LiberationSans-Regular.ttf",
    ["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"],
)
_latin_bold = _find_font_file(
    "LiberationSans-Bold.ttf",
    ["/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"],
)
if _latin_regular:
    try:
        pdfmetrics.registerFont(TTFont(LATIN_FONT_NAME, _latin_regular))
        pdfmetrics.registerFont(TTFont(f"{LATIN_FONT_NAME}-Bold", _latin_bold or _latin_regular))
        pdfmetrics.registerFontFamily(
            LATIN_FONT_NAME,
            normal=LATIN_FONT_NAME,
            bold=f"{LATIN_FONT_NAME}-Bold",
        )
        LATIN_AVAILABLE = True
    except Exception:
        LATIN_AVAILABLE = False

# JianpuASCII font + HarfBuzz shaping (v3.7) — for jianpu segments.
# The font (OFL, github.com/RobertWinslow/jianpu-ascii-font) forms
# centred dots / stacked double dots / joined underlines via GSUB
# ligatures on ASCII syntax (1', 2'/1'/, 7./6//); ReportLab applies
# them only when shaping is on (uharfbuzz). Paragraph shaping needs
# no rlbidi (verified 2026-12-01: rtlSupport False, ligatures still
# applied). If the font file or uharfbuzz is missing, JIANPU_SHAPING
# stays False and jianpu segments render exactly as in v3.3.
JIANPU_FONT_NAME = "JianpuASCII"
JIANPU_AVAILABLE = False
JIANPU_SHAPING = False

_jianpu_font_file = _find_font_file("JianpuASCII.ttf", [])
if _jianpu_font_file:
    try:
        pdfmetrics.registerFont(TTFont(JIANPU_FONT_NAME, _jianpu_font_file))
        pdfmetrics.registerFontFamily(
            JIANPU_FONT_NAME,
            normal=JIANPU_FONT_NAME,
            bold=JIANPU_FONT_NAME,
        )
        JIANPU_AVAILABLE = True
        JIANPU_SHAPING = bool(
            pdfmetrics.getFont(JIANPU_FONT_NAME).shapable
        ) and shapeStr is not None
    except Exception:
        JIANPU_AVAILABLE = False
        JIANPU_SHAPING = False

# ----------------------------------------------------------------------
# Colour theme (Fix 4): theme.json next to this script, v1 colours as
# built-in defaults. Any missing/invalid value falls back to the default.
# ----------------------------------------------------------------------
DEFAULT_THEME = {
    "sections": {
        "chorus":     {"background": "#fcf8e3", "border": "#f0ad4e"},
        "verse":      {"background": "#e8f4fd", "border": "#1a5fb4"},
        "intro":      {"background": "#f4f5f7", "border": "#6c757d"},
        "transition": {"background": "#f4f5f7", "border": "#6c757d"},
        "bridge":     {"background": "#e1f5fe", "border": "#0277bd"},
        "default":    {"background": "#eef9f0", "border": "#2ec4b6"},
    },
    "chord": "#b22222",
    "lyric": "#111111",
    "title": "#111111",
    "subtitle": "#555555",
    "meta": "#333333",
    "section_header": "#1a5fb4",
    "remark": "#333333",
    "header_rule": "#cccccc",
}

_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

def _valid_hex(value):
    return isinstance(value, str) and bool(_HEX_RE.match(value.strip()))

def load_theme():
    theme = json.loads(json.dumps(DEFAULT_THEME))  # deep copy
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            user = json.load(f)
    except (OSError, ValueError):
        return theme
    if isinstance(user, dict):
        for key, value in user.items():
            if key == "sections" and isinstance(value, dict):
                for sec, pair in value.items():
                    if sec in theme["sections"] and isinstance(pair, dict):
                        for part in ("background", "border"):
                            if _valid_hex(pair.get(part)):
                                theme["sections"][sec][part] = pair[part].strip()
            elif key in theme and _valid_hex(value):
                theme[key] = value.strip()
    return theme

THEME = load_theme()

def theme_color(name):
    return colors.HexColor(THEME[name])

def contains_chinese(text):
    """Checks if text contains actual Chinese (CJK) characters, ignoring ASCII/Latin and standard punctuation."""
    if not text:
        return False
    return any('\u4e00' <= char <= '\u9fff' for char in text)

def contains_combining_marks(text):
    """Checks for combining diacritical marks (jianpu dots/underlines)."""
    if not text:
        return False
    return any('\u0300' <= char <= '\u036f' for char in text)

def get_font_for_text(text, default_non_cjk='Helvetica', default_cjk=FONT_NAME):
    """Returns CJKFont for Chinese text, LatinFont for jianpu segments
    (combining marks, no Chinese), otherwise the non-CJK default.
    Mixed Chinese+combining segments keep the CJK font so Chinese
    lyrics never tofu; jianpu lines in practice contain no Chinese."""
    if contains_chinese(text):
        return default_cjk
    if LATIN_AVAILABLE and contains_combining_marks(text):
        return LATIN_FONT_NAME
    return default_non_cjk

# ----------------------------------------------------------------------
# Jianpu (numbered notation) detection + JianpuASCII translation (v3.7)
# Token rules mirror translate_numbers.py (Edwin's rules, 2026-12-01):
# a token is jianpu only if it fully matches optional leading "|",
# then one or more notes (accidental #/b?, digit 0-7, octave marks
# ' '' , ,,, optional dotted "."). Segments already in JianpuASCII
# syntax (timing suffixes / //) are recognised too and used as-is.
# Combining-mark segments are NOT handled here — they keep the v3.3
# Liberation path in get_font_for_text.
# ----------------------------------------------------------------------
_JIANPU_NOTE_RE = re.compile(r"(?P<acc>[#b])?(?P<digit>[0-7])(?P<oct>''|,,|'|,)?(?P<dot>\.)?")
_JA_NOTE_RE = re.compile(r"[#b^_=]?[0-7x](?:''|,,|'|,)?\.?(?://|/)?")
_jianpu_fallback_warned = False

def _parse_jianpu_token(token):
    """Return (leading_barline, [notes]) if token is pure jianpu, else None."""
    body = token
    barline = ""
    if body.startswith("|"):
        barline = "|"
        body = body[1:]
        if not body:
            return None  # barline-only token, leave as-is
    notes = []
    pos = 0
    while pos < len(body):
        m = _JIANPU_NOTE_RE.match(body, pos)
        if not m or m.end() == pos:
            return None
        notes.append(m.groupdict())
        pos = m.end()
    if not notes:
        return None
    return barline, notes

def _is_ja_token(token):
    """True if token is already JianpuASCII syntax (has / timing suffix)."""
    if '/' not in token:
        return False
    body = token
    if body.startswith('||'):
        body = body[2:]
    elif body.startswith('|'):
        body = body[1:]
    if not body:
        return False
    pos = 0
    while pos < len(body):
        m = _JA_NOTE_RE.match(body, pos)
        if not m or m.end() == pos:
            return False
        pos = m.end()
    return True

def is_jianpu_segment(text):
    """True if every token in the segment is jianpu (either syntax)."""
    if not text or not text.strip():
        return False
    if contains_combining_marks(text):
        return False  # combining-mark form keeps the v3.3 Latin path
    has_note = False
    for token in text.split():
        if token in ("-", "|", "||", "|-", "||-"):
            continue
        if _parse_jianpu_token(token) is not None or _is_ja_token(token):
            has_note = True
            continue
        return False
    return has_note

def _render_note_ja(note, slashes):
    parts = []
    if note["acc"]:
        parts.append(note["acc"])
    parts.append(note["digit"])
    if note["oct"]:
        parts.append(note["oct"])
    if note["dot"]:
        parts.append(".")
    parts.append(slashes)
    return "".join(parts)

def _convert_token_ja(token):
    """Edwin token -> JianpuASCII syntax (suffix style: / eighth, // 16th)."""
    if token in ("-", "|", "||", "|-", "||-"):
        return token
    parsed = _parse_jianpu_token(token)
    if parsed is None:
        return token  # already JianpuASCII syntax, or not jianpu
    barline, notes = parsed
    count = len(notes)
    dotted = [bool(n["dot"]) for n in notes]
    if count == 2 and dotted == [True, False]:
        out = _render_note_ja(notes[0], "/") + _render_note_ja(notes[1], "//")
    elif count == 1:
        out = _render_note_ja(notes[0], "")
    elif count in (2, 3):
        out = "".join(_render_note_ja(n, "/") for n in notes)
    else:
        out = "".join(_render_note_ja(n, "//") for n in notes)
    return barline + out

def translate_segment_ja(text):
    """Translate a jianpu segment to JianpuASCII syntax, keeping spacing."""
    return "".join(
        piece if (not piece or piece.isspace()) else _convert_token_ja(piece)
        for piece in re.split(r"(\s+)", text)
    )

def shaped_width(text, size):
    """Width of text after HarfBuzz shaping in the JianpuASCII font."""
    if shapeStr is not None:
        try:
            s = shapeStr(text, JIANPU_FONT_NAME, size)
            if isinstance(s, ShapedStr):
                return sum(_.x_advance for _ in s.__shapeData__) * size / 1000.0
        except Exception:
            pass
    return pdfmetrics.stringWidth(text, JIANPU_FONT_NAME, size)

def _warn_jianpu_fallback():
    global _jianpu_fallback_warned
    if not _jianpu_fallback_warned:
        _jianpu_fallback_warned = True
        print("Warning: jianpu segment found but JianpuASCII shaping is "
              "unavailable (JianpuASCII.ttf or uharfbuzz missing); "
              "rendering as v3.3.")


# ----------------------------------------------------------------------
# ASCPu drawn rendering (v3.9). Notation: ~/workspace/ascpu/SPEC.md v0.7
# ----------------------------------------------------------------------
_ascpu_last_pitch = None   # (accidental, digit, octave) across segments
_ascpu_warned = False
_ASCP_SLOT_RE = re.compile(r"(?P<acc>[#b])?(?P<digit>[0-7])(?P<oct>''|,,|'|,|\u2019\u2019|\u2019)?(?P<dot>\.)?")

def _parse_ascpu_token(token):
    """Return list of slot dicts if token is valid ASCPu, else None.
    Slot: {kind: note|rest|cont|bar, acc, digit, oct, dot, ul, triplet}"""
    slots = []
    body = token
    if body.startswith("||"):
        slots.append({"kind": "bar", "label": "||"})
        body = body[2:]
    elif body.startswith("|"):
        slots.append({"kind": "bar", "label": "|"})
        body = body[1:]
    trailing = []
    if body.endswith("||") and len(body) > 2:
        trailing = [{"kind": "bar", "label": "||"}]
        body = body[:-2]
    elif body.endswith("|") and len(body) > 1:
        trailing = [{"kind": "bar", "label": "|"}]
        body = body[:-1]
    if not body:
        return slots if slots else None
    if body == "-":
        return slots + [{"kind": "dash", "dur": 1.0}] + trailing
    notes = []
    pos = 0
    if body.startswith("-"):
        notes.append({"kind": "cont", "dot": False})
        pos = 1
        if pos < len(body) and body[pos] == ".":
            notes[0]["dot"] = True
            pos += 1
    while pos < len(body):
        m = _ASCP_SLOT_RE.match(body, pos)
        if not m or m.end() == pos:
            return None
        acc, digit, octv, dot = m.group("acc"), m.group("digit"), m.group("oct"), bool(m.group("dot"))
        octv = (octv or "").replace("\u2019", "'")
        if digit == "0" and (acc or octv):
            return None  # rest takes no accidental/octave
        notes.append({"kind": "rest" if digit == "0" else "note",
                      "acc": acc or "", "digit": digit, "oct": octv, "dot": dot})
        pos = m.end()
    count = len(notes)
    if count == 0 or count > 4:
        return None
    dots = [i for i, n in enumerate(notes) if n.get("dot")]
    # underline levels + triplet flag by packing form (ASCPu spec S3)
    if count == 1:
        if dots: return None            # dotted-alone invalid
        uls, triplet, durs = [0], False, [1.0]
    elif count == 2:
        if dots == []: uls, durs = [1, 1], [0.5, 0.5]
        elif dots == [0]: uls, durs = [1, 2], [0.75, 0.25]
        else: return None
        triplet = False
    elif count == 3:
        if dots == []: uls, triplet, durs = [1, 1, 1], True, [1/3]*3
        elif dots == [0]: uls, triplet, durs = [1, 2, 2], False, [0.5, 0.25, 0.25]
        elif dots == [1]: uls, triplet, durs = [2, 2, 1], False, [0.25, 0.25, 0.5]
        else: return None
    else:
        if dots: return None
        uls, triplet, durs = [2, 2, 2, 2], False, [0.25]*4
    digits = [n.get("digit") for n in notes]
    if digits in (["0", "0"], ["0", "0", "0", "0"]):
        return None  # 00 / 0000 not allowed, one spelling per sound
    for n, ul, dur in zip(notes, uls, durs):
        n["ul"] = ul
        n["triplet"] = triplet
        n["dur"] = dur
    return slots + notes + trailing

def parse_ascpu_segment(text, last_pitch):
    """Parse a segment as ASCPu. Returns (events, new_last_pitch) or None.
    Events include space/bar/dash/note/rest/cont slots in order."""
    if not text or not text.strip():
        return None
    # Normalize combining-mark jianpu (1 + U+0307 etc.) to ASCPu text so
    # it renders drawn with centred dots instead of font combining marks.
    text = (text.replace("\u0307\u0307", "''").replace("\u0307", "'")
                .replace("\u0323\u0323", ",,").replace("\u0323", ",")
                .replace("\u0332", "").replace("\u0333", ""))
    if contains_combining_marks(text):
        return None
    events = []
    has_note = False
    pitch = last_pitch
    for piece in re.split(r"(\s+)", text):
        if not piece:
            continue
        if piece.isspace():
            events.append({"kind": "space", "n": len(piece)})
            continue
        if _is_ja_token(piece):
            return None  # JianpuASCII syntax keeps the v3.4 font path
        slots = _parse_ascpu_token(piece)
        if slots is None:
            return None
        for slot in slots:
            if slot["kind"] == "cont":
                if pitch is None:
                    return None  # continuation needs a previous note
                slot = dict(slot, acc=pitch[0], digit=pitch[1], oct=pitch[2],
                            tie_from_prev=True)
                has_note = True
            elif slot["kind"] == "note":
                pitch = (slot["acc"], slot["digit"], slot["oct"])
                has_note = True
            elif slot["kind"] == "rest":
                pitch = None
                has_note = True
            elif slot["kind"] == "dash" and pitch is not None:
                slot = dict(slot, tie_from_prev=True)
                has_note = True
            events.append(slot)
    if not has_note:
        return None
    return events, pitch

class JianpuSegment(Flowable):
    """Drawn ASCPu segment: digit text + vector dots/underlines/arcs."""
    def __init__(self, events, size, leading):
        Flowable.__init__(self)
        self.events = events
        self.size = size
        self.leading = leading
        self.stretch = 1.0
        self.tie_out = False  # horizontal justification factor (v3.9)
        self.width = self._measure()
        # extra headroom for octave dots + tie arcs above the digits
        self.height = leading * 1.45
    def _slot_width(self, ev):
        dw = pdfmetrics.stringWidth("8", LATIN_FONT_NAME, self.size)
        k = ev["kind"]
        if k == "space": return dw * 0.5 * ev.get("n", 1)
        if k == "bar": return dw * 0.55 * len(ev["label"])
        return dw * (0.95 + 1.05 * ev.get("dur", 1.0))
    def _measure(self):
        return sum(self._slot_width(e) for e in self.events) * self.stretch
    def wrap(self, avail_width, avail_height):
        return self.width, self.height
    def draw(self):
        c = self.canv
        size = self.size
        dw = pdfmetrics.stringWidth("8", LATIN_FONT_NAME, size)
        base = self.leading * 0.42
        c.saveState()
        c.setFont(LATIN_FONT_NAME, size)
        c.setFillColor(theme_color("lyric"))
        c.setStrokeColor(theme_color("lyric"))
        pos = []
        x = 0.0
        for ev in self.events:
            w = self._slot_width(ev) * self.stretch
            pos.append((x, w))
            k = ev["kind"]
            if k == "bar":
                c.drawCentredString(x + w / 2, base, ev["label"])
            elif k == "dash":
                c.drawCentredString(x + min(w / 2, dw * 0.62), base, "-")
            elif k in ("note", "rest", "cont"):
                label = ev.get("acc", "") + ev["digit"]
                _cx = x + min(w / 2, dw * (0.95 if ev.get("acc") else 0.62))
                c.drawCentredString(_cx, base, label)
                octv = ev.get("oct", "")
                if octv:
                    level = len(octv)
                    r = max(0.55, size * 0.055)
                    for i in range(level):
                        if octv[0] == "'":
                            cy = base + size * (0.92 + 0.22 * i)
                        else:
                            cy = base - size * (0.48 + 0.22 * i)
                        c.circle(_cx, cy, r, stroke=0, fill=1)
                if ev.get("dot") and ev.get("ul") == 1:
                    # dotted-eighth dot after the digit
                    c.circle(x + w * 0.92, base + size * 0.06,
                             max(0.5, size * 0.05), stroke=0, fill=1)
            x += w
        # underlines: contiguous runs per level
        for level in (1, 2):
            i = 0
            while i < len(self.events):
                if self.events[i].get("ul", 0) >= level:
                    j = i
                    while j + 1 < len(self.events) and self.events[j + 1].get("ul", 0) >= level:
                        j += 1
                    x1 = pos[i][0] + min(pos[i][1] / 2, dw * 0.62) - dw * 0.55
                    x2 = pos[j][0] + min(pos[j][1] / 2, dw * 0.62) + dw * 0.55
                    yy = base - size * (0.16 if level == 1 else 0.30)
                    c.setLineWidth(max(0.6, size * 0.045))
                    c.line(x1, yy, x2, yy)
                    i = j + 1
                else:
                    i += 1
        # triplet 3 above each triplet group
        i = 0
        while i < len(self.events):
            if self.events[i].get("triplet"):
                j = i
                while j + 1 < len(self.events) and self.events[j + 1].get("triplet"):
                    j += 1
                cx = (pos[i][0] + pos[j][0] + pos[j][1]) / 2
                c.setFont(LATIN_FONT_NAME, size * 0.62)
                c.drawCentredString(cx, base + size * 0.98, "3")
                c.setFont(LATIN_FONT_NAME, size)
                i = j + 1
            else:
                i += 1
        # tie arcs into continuation slots
        for i, ev in enumerate(self.events):
            if ev.get("tie_from_prev"):
                if ev["kind"] == "dash":
                    _next = [e for e in self.events[i + 1:]
                             if e["kind"] not in ("space", "bar")]
                    if _next and _next[0]["kind"] in ("dash", "cont"):
                        continue  # wide arc drawn at run end / cont digit
                _prev_idx = [j for j in range(i)
                             if self.events[j]["kind"] in ("note", "cont")]
                if not _prev_idx:
                    x2 = pos[i][0] + pos[i][1]
                    arc_base = base + size * 0.86
                    pth = c.beginPath()
                    # arc crossing the barline: peak at cell edge, then
                    # descending unless it continues into the next cell
                    if self.tie_out:
                        x2 = self.width + 2
                    pth.moveTo(-2, arc_base + size * 0.30)
                    pth.curveTo(x2 * 0.4, arc_base + size * 0.30,
                                x2 * 0.7, arc_base + size * 0.30,
                                x2, arc_base + size * 0.30 if self.tie_out else arc_base)
                    c.setLineWidth(max(0.6, size * 0.045))
                    c.drawPath(pth, stroke=1, fill=0)
                    continue
                j = i - 1
                while j >= 0 and self.events[j]["kind"] in ("space", "dash", "bar"):
                    j -= 1
                if j < 0:
                    continue
                prev = self.events[j]
                if prev["kind"] not in ("note", "cont", "dash"):
                    continue
                x1 = pos[j][0] + min(pos[j][1] / 2, dw * 0.62)
                x2 = pos[i][0] + min(pos[i][1] / 2, dw * 0.62)
                _cross = self.tie_out and not [e for e in self.events[i + 1:]
                                               if e["kind"] not in ("space", "bar")]
                if _cross:
                    x2 = self.width + 2  # arc continues over the barline
                if prev["kind"] == "dash":
                    arc_base = base + size * 0.62
                elif prev.get("oct") or ev.get("oct"):
                    arc_base = base + size * 1.08
                else:
                    arc_base = base + size * 0.86
                pth = c.beginPath()
                pth.moveTo(x1, arc_base)
                pth.curveTo(x1 + (x2 - x1) * 0.3, arc_base + size * 0.30,
                            x2 - (x2 - x1) * 0.3, arc_base + size * 0.30,
                            x2, arc_base + size * 0.30 if _cross else arc_base)
                c.setLineWidth(max(0.6, size * 0.045))
                c.drawPath(pth, stroke=1, fill=0)
        # rising half: segment ends on a note tied into next segment's dash
        if self.tie_out:
            _m = [i for i, e in enumerate(self.events)
                  if e["kind"] not in ("space", "bar")]
            if _m and self.events[_m[-1]]["kind"] in ("note", "cont"):
                i = _m[-1]
                x1 = pos[i][0] + min(pos[i][1] / 2, dw * 0.62)
                arc_base = base + size * (1.08 if self.events[i].get("oct") else 0.86)
                pth = c.beginPath()
                pth.moveTo(x1, arc_base)
                pth.curveTo(x1 + (self.width - x1) * 0.3, arc_base + size * 0.30,
                            self.width - (self.width - x1) * 0.3,
                            arc_base + size * 0.30,
                            self.width + 2, arc_base + size * 0.30)
                c.setLineWidth(max(0.6, size * 0.045))
                c.drawPath(pth, stroke=1, fill=0)
        c.restoreState()

def _warn_ascpu_fallback():
    global _ascpu_warned
    if not _ascpu_warned:
        _ascpu_warned = True
        print("Warning: jianpu-like segment is not valid ASCPu; "
              "rendering with v3.8 behaviour.")

def parse_chordpro_segments(line):
    """Parses ChordPro markup into segments where chords span across text chunks."""
    tokens = re.split(r'(\[.*?\])', line)
    segments = []
    current_chord = ''
    current_text = ''
    
    for token in tokens:
        if not token:
            continue
        if token.startswith('[') and token.endswith(']'):
            if current_text or current_chord:
                segments.append((current_chord, current_text))
                current_text = ''
            current_chord = token[1:-1]
        else:
            current_text += token
            
    if current_text or current_chord:
        segments.append((current_chord, current_text))
        
    return segments

def _char_spaced(safe_text, font_name, font_size, char_space):
    """Insert a narrow space between characters (v3.8 horizontal spacing).

    ReportLab Paragraphs have no charSpace, so a real space glyph at a
    reduced font size stands in for it. Markup tags and &nbsp; entities
    are left intact; no spacer is inserted next to an existing space.
    Returns (new_text, n_insertions)."""
    if not safe_text or char_space <= 0:
        return safe_text, 0
    sp_w = pdfmetrics.stringWidth(' ', font_name, font_size)
    if sp_w <= 0:
        return safe_text, 0
    sp_size = char_space / sp_w * font_size
    spacer = f'<font size="{sp_size:.2f}"> </font>'
    parts = re.split(r'(<[^>]+>|&nbsp;)', safe_text)
    out, n = [], 0
    for part in parts:
        if not part or part.startswith('<') or part == '&nbsp;':
            out.append(part)
            continue
        buf = []
        for i, ch in enumerate(part):
            if i > 0 and ch != ' ' and part[i-1] != ' ':
                buf.append(spacer); n += 1
            buf.append(ch)
        out.append(''.join(buf))
    return ''.join(out), n


def build_chord_lyric_table(segments, styles, char_space=0.0, target_width=None):
    """Builds a tightly measured table where cells are as narrow as possible without splitting chords or lyrics."""
    if not segments:
        return Spacer(1, 0)
        
    # v3.9: a leading barline-only segment ("|[Gm]...") merges into the
    # next segment so the chord aligns over the barline/first note
    # instead of sitting in its own narrow column.
    if len(segments) > 1 and segments[0][0] == '' and segments[0][1].strip() in ('|', '||'):
        segments = [(segments[1][0], segments[0][1].strip() + segments[1][1])] + list(segments[2:])
    chord_cells = []
    lyric_cells = []
    col_widths = []
    
    chord_style = styles['ChordStyle']
    has_any_lyrics = any(text.strip() for _, text in segments)
    global _ascpu_last_pitch
    _line_has_ascpu = False
    _ascpu_cells = []  # (col index, JianpuSegment) for justification
    
    for _seg_i, (chord, text) in enumerate(segments):
        safe_chord = chord.replace(' ', '&nbsp;') if chord else ''
        w_chord = pdfmetrics.stringWidth(chord, 'Helvetica-Bold', chord_style.fontSize) if chord else 0
        if char_space > 0 and chord:
            safe_chord, _nsp = _char_spaced(safe_chord, 'Helvetica-Bold', chord_style.fontSize, char_space)
            w_chord += _nsp * char_space
        c_para = Paragraph(f"<b>{safe_chord}</b>", chord_style)
        chord_cells.append(c_para)
        
        if has_any_lyrics:
            lyric_font = get_font_for_text(text)
            ja_text = None
            ascp_events = None
            if text and not contains_chinese(text) and LATIN_AVAILABLE:
                _parsed = parse_ascpu_segment(text, _ascpu_last_pitch)
                if _parsed is not None:
                    ascp_events, _ascpu_last_pitch = _parsed
                    _line_has_ascpu = True
                    lyric_font = LATIN_FONT_NAME
                elif is_jianpu_segment(text) or any(
                        ch in text for ch in "-_") and any(
                        ch.isdigit() for ch in text):
                    _warn_ascpu_fallback()
            if ascp_events is None and text and not contains_chinese(text) and is_jianpu_segment(text):
                if JIANPU_SHAPING:
                    ja_text = translate_segment_ja(text)
                    lyric_font = JIANPU_FONT_NAME
                else:
                    _warn_jianpu_fallback()
            if lyric_font in ('Helvetica', LATIN_FONT_NAME, JIANPU_FONT_NAME):
                l_size = _sz(14) * 0.75  # 25% smaller (10.5 pt)
                if ascp_events is not None:
                    l_size = _sz(14) * 0.75 * 0.87  # drawn melody slightly smaller
                l_leading = _sz(12.5)
                stroke_w = 0
                stroke_c = None
            else:
                l_size = _sz(14)
                l_leading = _sz(16.5)
                stroke_w = 0.3  # Synthetic bold stroke for CJK text
                stroke_c = theme_color("lyric")

            lyric_style = ParagraphStyle(
                name='DynamicLyric',
                parent=styles['LyricStyle'],
                fontName=lyric_font,
                fontSize=l_size,
                leading=l_leading,
                strokeWidth=stroke_w,
                strokeColor=stroke_c,
                shaping=1 if ja_text is not None else 0
            )
            display_text = ja_text if ja_text is not None else text
            safe_text = display_text.replace(' ', '&nbsp;') if display_text else '&nbsp;'
            # v3.7: <...> spans in lyric text render italic (brackets kept);
            # escape first so the parser does not swallow them as markup.
            if ja_text is None and display_text and '<' in display_text:
                from xml.sax.saxutils import escape as _xesc
                _et = _xesc(display_text)
                _et = re.sub(r'&lt;.*?&gt;', lambda m: f"<i>{m.group(0)}</i>", _et)
                safe_text = _et.replace(' ', '&nbsp;')
            if ascp_events is not None:
                _seg = JianpuSegment(ascp_events, l_size, l_leading)
                _next_text = segments[_seg_i + 1][1].strip() if _seg_i + 1 < len(segments) else ""
                _meaningful = [e for e in ascp_events if e["kind"] not in ("space", "bar")]
                if (_meaningful and _meaningful[-1]["kind"] in ("dash", "cont", "note")
                        and re.match(r"^\|?-", _next_text)):
                    _seg.tie_out = True
                _beats = sum(1 for _t in text.split()
                             if _t not in ("|", "||"))
                _ascpu_cells.append((len(col_widths), _seg, max(_beats, 1), w_chord))
                w_text = _seg.width
                lyric_cells.append(_seg)
                tight_width = max(w_chord, w_text) + 2.0
                col_widths.append(tight_width)
                continue
            if ja_text is not None:
                w_text = shaped_width(ja_text, l_size) if ja_text else 0
            else:
                w_text = pdfmetrics.stringWidth(text, lyric_font, l_size) if text else 0
                if char_space > 0 and text:
                    safe_text, _nsp = _char_spaced(safe_text, lyric_font, l_size, char_space)
                    w_text += _nsp * char_space
            l_para = Paragraph(safe_text, lyric_style)
            lyric_cells.append(l_para)
        else:
            w_text = 0
            
        tight_width = max(w_chord, w_text) + 2.0
        col_widths.append(tight_width)
        
    if not _line_has_ascpu:
        _ascpu_last_pitch = None
    # v3.9: justify ASCPu melody lines so every beat gets equal width
    # across the line (bars of equal beats come out equal width), by
    # stretching slot advances; glyph size unchanged. Stretch is
    # capped at 1.6x and compression at 0.75x to avoid absurd spacing.
    if _ascpu_cells and target_width:
        _fixed = sum(w for i, w in enumerate(col_widths)
                     if i not in {ci for ci, _, _, _ in _ascpu_cells})
        _avail = target_width - _fixed - 2.0 * len(_ascpu_cells)
        _total_beats = sum(b for _, _, b, _ in _ascpu_cells)
        if _avail > 0 and _total_beats > 0:
            for _ci, _seg, _beats, _wchord in _ascpu_cells:
                _desired = _avail * _beats / _total_beats
                _factor = _desired / _seg.width if _seg.width else 1.0
                # never compress below natural spacing (numbers crunch);
                # short lines (one bar) stay natural, not spread out
                _factor = 1.0  # natural spacing; bars not forced equal
                _seg.stretch = _factor
                _seg.width = _seg._measure()
                col_widths[_ci] = max(_wchord, _seg.width) + 2.0
            # chord cells wider than their segment can push the line
            # past the target; scale all segments down together so
            # equal-beat spacing is preserved and the line fits.
            _excess = sum(col_widths) - target_width
            if _excess > 0:
                _ascpu_total = sum(seg.width for _, seg, _, _ in _ascpu_cells)
                if _ascpu_total > _excess:
                    _scale = (_ascpu_total - _excess) / _ascpu_total
                    for _ci, _seg, _, _wchord in _ascpu_cells:
                        _seg.stretch *= _scale
                        _seg.width = _seg._measure()
                        col_widths[_ci] = max(_wchord, _seg.width) + 2.0
    data = [chord_cells, lyric_cells] if has_any_lyrics else [chord_cells]
    
    t = Table(data, colWidths=col_widths, hAlign='LEFT')
    t.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
    ]))
    return t

def parse_chordpro_file(filepath):
    """Parses metadata and sections from the ChordPro text file. If multiple definitions exist, takes the first one."""
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        return {}, []

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Presentation-form barline (U+FE31) -> ASCII barline.
    content = content.replace("\uFE31", "|")

    # Formal ChordPro section directives -> {c: Label} sections.
    _sec_labels = {"verse": "Verse", "chorus": "Chorus", "bridge": "Bridge",
                   "intro": "Intro", "outro": "Outro", "prechorus": "Pre-Chorus",
                   "postchorus": "Post-Chorus", "interlude": "Interlude",
                   "tab": "Tab", "grid": "Grid"}
    def _start_sub(m):
        label = (m.group(2) or "").strip() or _sec_labels.get(m.group(1).lower(), m.group(1).capitalize())
        return "{c: " + label + "}"
    content = re.sub(r'\{start_of_(\w+)(?::\s*([^}]*))?\}', _start_sub, content, flags=re.IGNORECASE)
    _abbr = {"soc": "Chorus", "sov": "Verse", "sob": "Bridge", "sot": "Tab"}
    def _abbr_sub(m):
        label = (m.group(2) or "").strip() or _abbr[m.group(1).lower()]
        return "{c: " + label + "}"
    content = re.sub(r'\{(soc|sov|sob|sot)(?::\s*([^}]*))?\}', _abbr_sub, content, flags=re.IGNORECASE)
    content = re.sub(r'\{end_of_\w+\}', '', content, flags=re.IGNORECASE)
    content = re.sub(r'\{(eoc|eov|eob|eot)\}', '', content, flags=re.IGNORECASE)
    content = re.sub(r'\{comment:\s*([^}]*)\}', r'(\1)', content, flags=re.IGNORECASE)

    metadata = {}
    directives = re.findall(r'\{(.*?)\}', content)
    for d in directives:
        if ':' in d:
            k, v = d.split(':', 1)
            key = k.strip().lower()
            if key not in metadata:
                metadata[key] = v.strip()

    raw_sections = re.split(r'\{c:\s*([^}]+)\}', content)
    sections = []
    for i in range(1, len(raw_sections), 2):
        sec_name = raw_sections[i].strip()
        sec_body = raw_sections[i+1].strip()
        lines = [line.strip() for line in sec_body.split('\n') if line.strip() and not line.strip().startswith('{')]
        sections.append((sec_name, lines))

    return metadata, sections

def get_section_colors(sec_name):
    """Returns background color and thick left border accent color based on section type."""
    sec_upper = sec_name.upper()
    if "CHORUS" in sec_upper:
        pair = THEME["sections"]["chorus"]
    elif "VERSE" in sec_upper:
        pair = THEME["sections"]["verse"]
    elif "INTRO" in sec_upper:
        pair = THEME["sections"]["intro"]
    elif "TRANSITION" in sec_upper:
        pair = THEME["sections"]["transition"]
    elif "BRIDGE" in sec_upper:
        pair = THEME["sections"].get("bridge", THEME["sections"]["default"])
    else:
        pair = THEME["sections"]["default"]
    return colors.HexColor(pair["background"]), colors.HexColor(pair["border"])

_CHORD_TOKEN_RE = re.compile(r'\[(\|?)([^\]]*)\]')

def _line_tokens(line):
    tokens, pos = [], 0
    for m in _CHORD_TOKEN_RE.finditer(line):
        tokens.append(('text', line[pos:m.start()]))
        tokens.append(('chord', m.group(1) == '|', m.group(2)))
        pos = m.end()
    tokens.append(('text', line[pos:]))
    return tokens

def _equal_bars(line):
    """Bars of a lyric line: list of chord lists, split at [|X] barlines."""
    bars = []
    for t in _line_tokens(line):
        if t[0] == 'chord':
            if t[1] or not bars:
                bars.append([])
            bars[-1].append(t[2])
    return bars

def _equal_lyric(line):
    """Lyric with parentheses around the syllable every chord lands on."""
    from xml.sax.saxutils import escape as _esc
    tokens = _line_tokens(line)
    out = []
    for idx, t in enumerate(tokens):
        if t[0] == 'text':
            out.append(_esc(t[1]))
        else:
            nxt = tokens[idx + 1][1] if idx + 1 < len(tokens) else ''
            if nxt and not nxt[0].isspace():
                out.append('(' + _esc(nxt[0]) + ')')
                tokens[idx + 1] = ('text', nxt[1:])
            else:
                out.append('()')
    return re.sub(r'\s+', ' ', ''.join(out)).strip()

def _lyrics_only_text(line):
    """Lyric only, red bold | at every first beat ([|...] position)."""
    from xml.sax.saxutils import escape as _esc
    out = []
    for t in _line_tokens(line):
        if t[0] == 'text':
            out.append(_esc(t[1]))
        elif t[1]:
            out.append('<font color="#b91c1c"><b>|</b></font>')
    return re.sub(r'\s+', ' ', ''.join(out)).strip()

def _count_bars(lines):
    """Bar count: every | inside chord tokens, trailing barline
    (nothing after it) excluded."""
    n = 0
    for line in lines:
        for m in _CHORD_TOKEN_RE.finditer(line):
            inner = m.group(1) + m.group(2)
            rest = re.sub(r'\(x\d+\)', '', re.sub(r'\[[^\]]*\]', '', line[m.end():])).strip()
            for i, ch in enumerate(inner):
                if ch == '|' and (inner[i + 1:].strip() or rest):
                    n += 1
    return n

def create_lead_sheet(txt_filepath="song.txt", output_filename=None, num_cols="auto", mode="normal", scale=1.0):
    """num_cols: 1, 2, or "auto". mode: normal | equal | lyrics (equal
    forces 1 col). scale: font scale factor (fit-to-1-page)."""
    global SCALE
    SCALE = scale
    metadata, sections = parse_chordpro_file(txt_filepath)
    if not sections:
        print(f"Error: no sections found in '{txt_filepath}'. Sections must start "
              "with {c: Name} or a formal directive like {start_of_verse}.", file=sys.stderr)
        return None

    # Trailing "(Last updated: ...)" remark (+ optional "(by ...)" line)
    # at the very end of the song -> header top-right, italic grey.
    updated_text = ""
    last_lines = sections[-1][1]
    _upd = re.compile(r'^\(\s*Last updated:\s*(.*?)\)\s*$', re.IGNORECASE)
    _by = re.compile(r'^\(\s*by\s+(.*?)\)\s*$', re.IGNORECASE)
    _parts = []
    while last_lines:
        m_upd = _upd.match(last_lines[-1].strip())
        m_by = _by.match(last_lines[-1].strip())
        if m_upd:
            _parts.insert(0, "Last updated: " + m_upd.group(1).strip())
            last_lines.pop()
            break
        elif m_by and not _parts:
            _parts.insert(0, "by " + m_by.group(1).strip())
            last_lines.pop()
        else:
            break
    if _parts and _parts[0].startswith("Last updated"):
        updated_text = " ".join(_parts)
    elif _parts:
        last_lines.append("(" + _parts[0] + ")")

    margin = 16
    page_width = 612
    page_height = 792
    available_width = page_width - (margin * 2)
    column_gap = 8
    col_width_2 = (available_width - column_gap) / 2

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='SectionHeader', fontName='Helvetica-Bold', fontSize=_sz(14), leading=_sz(16), textColor=theme_color("section_header"), spaceBefore=2, spaceAfter=2, keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        name='ChordStyle', fontName='Helvetica-Bold', fontSize=_sz(11), leading=_sz(13), textColor=theme_color("chord"), alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='LyricStyle', fontName=FONT_NAME, fontSize=_sz(14), leading=_sz(16.5), textColor=theme_color("lyric"), alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='EqualChordStyle', fontName='Helvetica-Bold', fontSize=_sz(13), leading=_sz(17), textColor=colors.white, alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='EqualLyricStyle', fontName=FONT_NAME, fontSize=_sz(15), leading=_sz(22), textColor=theme_color("lyric"), alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='LyricsOnlyStyle', fontName=FONT_NAME, fontSize=_sz(18), leading=_sz(34), textColor=theme_color("lyric"), alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='LyricsBarsStyle', fontName='Helvetica-Oblique', fontSize=_sz(18), leading=_sz(34), textColor=colors.HexColor('#555555'), alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='RemarkStyle', fontName='Helvetica-BoldOblique', fontSize=_sz(13), leading=_sz(16), textColor=theme_color("remark"), alignment=0, spaceBefore=2, spaceAfter=2
    ))

    overflow = {"found": False}

    song_url = metadata.get('url', '').strip()
    song_subtitle = metadata.get('subtitle', '').strip()
    qr_size = 54 if song_url else 0
    qr_path = None
    if song_url:
        try:
            import segno
            qr_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_qr_tmp.png')
            segno.make(song_url, error='m').save(qr_path, scale=6, border=1)
        except Exception:
            qr_path = None
            qr_size = 0

    def build_header_table():
        title = metadata.get('title', 'Untitled')
        artist = metadata.get('artist', '')
        lyricist = metadata.get('lyricist', '')
        composer = metadata.get('composer', '')
        key = metadata.get('key', '')
        tempo = metadata.get('tempo', '')
        time_sig = metadata.get('time', '')

        title_font = get_font_for_text(title)
        sub_font = get_font_for_text(f"{artist}{lyricist}{composer}")

        title_stroke_w = 0.4 if contains_chinese(title) else 0
        title_stroke_c = theme_color("title") if contains_chinese(title) else None

        title_style = ParagraphStyle(
            name='HTitle', fontName=title_font, fontSize=_sz(20), leading=_sz(22),
            textColor=theme_color("title"), wordWrap=None,
            strokeWidth=title_stroke_w, strokeColor=title_stroke_c
        )
        sub_style = ParagraphStyle(name='HSub', fontName=sub_font, fontSize=_sz(11), leading=_sz(13), textColor=theme_color("subtitle"))
        songsub_style = ParagraphStyle(name='HSongSub', fontName=get_font_for_text(song_subtitle), fontSize=_sz(13), leading=_sz(15), textColor=theme_color("subtitle"))
        meta_style = ParagraphStyle(name='HMeta', fontName='Helvetica', fontSize=_sz(11), leading=_sz(13), alignment=2, textColor=theme_color("meta"))

        # v3.7: Chinese credits when title or artist has Chinese chars;
        # same lyricist+composer collapses to one combined credit.
        chinese_credits = contains_chinese(title) or contains_chinese(artist)
        if chinese_credits:
            lyr_label, comp_label, both_label = "詞：", "曲：", "詞/曲："
        else:
            lyr_label, comp_label, both_label = "Lyricist: ", "Composer: ", "Lyricist/composer: "
        credits = []
        if lyricist and composer and lyricist == composer:
            credits.append(f"{both_label}{lyricist}")
        else:
            if lyricist:
                credits.append(f"{lyr_label}{lyricist}")
            if composer:
                credits.append(f"{comp_label}{composer}")
        if artist and credits:
            sub_text = f"{artist} ({' / '.join(credits)})"
        elif artist:
            sub_text = artist
        elif credits:
            sub_text = " / ".join(credits)
        else:
            sub_text = "" 

        meta_parts = []
        meta_plain = []
        if key:
            origkey = metadata.get("origkey", "").strip()
            if origkey and origkey != key:
                meta_parts.append(f"<b>Key:</b>&nbsp;{key}&nbsp;(orig&nbsp;{origkey})")
                meta_plain.append(f"Key: {key} (orig {origkey})")
            else:
                meta_parts.append(f"<b>Key:</b>&nbsp;{key}")
                meta_plain.append(f"Key: {key}")
        capo = metadata.get("capo", "").strip()
        if capo and capo != "0":
            meta_parts.append(f"<b>Capo:</b>&nbsp;{capo}")
            meta_plain.append(f"Capo: {capo}")
        tempo_match = re.search(r'\d+(?:\.\d+)?', tempo or '')
        if tempo_match:
            bpm_value = float(tempo_match.group(0))
            bpm_text = str(int(bpm_value)) if bpm_value == int(bpm_value) else str(bpm_value)
            meta_parts.append(f"<b>BPM:</b>&nbsp;{bpm_text}")
            meta_plain.append(f"BPM: {bpm_text}")
        if time_sig:
            meta_parts.append(f"<b>Time:</b>&nbsp;{time_sig}")
            meta_plain.append(f"Time: {time_sig}")
        meta_text = " &nbsp;|&nbsp; ".join(meta_parts)
        _meta_plain_text = " | ".join(meta_plain)

        upd_style = ParagraphStyle(name='HUpd', fontName='Helvetica-Oblique', fontSize=_sz(9), leading=_sz(11), alignment=2, textColor=colors.HexColor('#888888'))

        def _one_line_width(text, style):
            if not text:
                return 0
            aw = 80
            while aw < available_width - 120:
                if Paragraph(text, style).wrap(aw, 1000)[1] <= style.leading + 1:
                    return aw
                aw += 4
            return aw
        _meta_w = _one_line_width(meta_text, meta_style)
        _upd_w = _one_line_width(f"<i>{updated_text}</i>", upd_style) if updated_text else 0
        right_w = max(200, _meta_w + 12, _upd_w + 12)
        left_w = available_width - right_w

        _title_html = f"<b>{title}</b>"
        year = metadata.get("year", "").strip()
        if year:
            _title_html += f'&nbsp;<font size="12" color="#555555">({year})</font>'
        if song_url:
            _title_html = f'<a href="{song_url}">{_title_html}</a>'
        title_p = Paragraph(_title_html, title_style)
        upd_p = Paragraph(f"<i>{updated_text}</i>", upd_style) if updated_text else ""
        meta_p = Paragraph(meta_text, meta_style)

        cmds = [
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('TOPPADDING', (0,0), (-1,-1), 0),
            ('LINEBELOW', (0,-1), (-1,-1), 0.5, theme_color("header_rule"))
        ]
        _sub_row = [[Paragraph(song_subtitle, songsub_style), ""]] if song_subtitle else []
        if sub_text:
            header_data = [[title_p, upd_p]] + _sub_row + [[Paragraph(sub_text, sub_style), meta_p]]
            cmds.append(('BOTTOMPADDING', (0,0), (-1,0), 2 if song_subtitle else 5))
            if song_subtitle:
                cmds.append(('BOTTOMPADDING', (0,1), (-1,1), 3))
            cmds.append(('BOTTOMPADDING', (0,-1), (-1,-1), 0))
            cmds.append(('VALIGN', (1,-1), (1,-1), 'BOTTOM'))
        else:
            if song_subtitle:
                header_data = [[title_p, upd_p],
                               [Paragraph(song_subtitle, songsub_style), meta_p]]
                cmds.append(('BOTTOMPADDING', (0,0), (-1,0), 2))
                cmds.append(('BOTTOMPADDING', (0,1), (-1,1), 0))
                cmds.append(('VALIGN', (1,1), (1,1), 'BOTTOM'))
            else:
                right_stack = [x for x in [upd_p, meta_p] if x != ""]
                header_data = [[title_p, right_stack]]
                cmds.append(('BOTTOMPADDING', (0,0), (-1,0), 0))
                cmds.append(('VALIGN', (1,0), (1,0), 'BOTTOM'))
        table = Table(header_data, colWidths=[left_w - qr_size, right_w]) if qr_size else Table(header_data, colWidths=[left_w, right_w])
        table.setStyle(TableStyle(cmds))
        return table

    _probe_w, _probe_h = build_header_table().wrap(available_width - qr_size, 1000)
    top_header_height = max(_probe_h, qr_size) + 2  # v3.7: tighter gap under header rule
    frame_height = page_height - (margin * 2) - top_header_height

    def build_story(col_width, extra_gap=0.0, char_space=0.0, measure=None):
        # --- per-mode line renderers (v4.0 refactor) -------------------
        # Each returns the flowables for one box line; the inter-line
        # spacer is added by the common loop in build_story below.
        def render_angle_line(line):
            """Whole-line <...> = in-box italic instruction line (v3.7)."""
            from xml.sax.saxutils import escape as _xesc2
            _it_text = _xesc2(line.strip()).replace(' ', '&nbsp;')
            _it_font = get_font_for_text(line, default_non_cjk='Helvetica-Oblique', default_cjk=FONT_NAME)
            _it_style = ParagraphStyle(
                name='AngleItalic', parent=styles['LyricStyle'],
                fontName=_it_font, fontSize=_sz(14), leading=_sz(16.5),
                textColor=theme_color("lyric"),
                strokeWidth=0.3 if contains_chinese(line) else 0,
                strokeColor=theme_color("lyric") if contains_chinese(line) else None)
            return [Paragraph(f"<i>{_it_text}</i>" if contains_chinese(line) else _it_text, _it_style)]

        def render_equal_line(line, border):
            """Equal chord spacing: equal-width bar strip + parenthesised lyric."""
            out = []
            _bars = _equal_bars(line)
            if _bars:
                _bw = (col_width - 10) / len(_bars)
                _cells = []
                for _chords in _bars:
                    _sub = Table([[Paragraph(('|' if _j == 0 else '') + _c, styles['EqualChordStyle'])
                                   for _j, _c in enumerate(_chords)]],
                                 colWidths=[_bw / len(_chords)] * len(_chords))
                    _sub.setStyle(TableStyle([
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ('LEFTPADDING', (0, 0), (-1, -1), 3), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                        ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
                    _cells.append(_sub)
                _strip = Table([_cells], colWidths=[_bw] * len(_bars))
                _strip.setStyle(TableStyle([
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('BACKGROUND', (0, 0), (-1, -1), border),
                    ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                    ('TOPPADDING', (0, 0), (-1, -1), 1), ('BOTTOMPADDING', (0, 0), (-1, -1), 1)]))
                out.append(_strip)
            _elyric = _equal_lyric(line)
            # Chord-only line (no lyric/comment): strip only, no () line.
            if _elyric and re.sub(r'[()\s]', '', _elyric):
                out.append(Paragraph(_elyric, styles['EqualLyricStyle']))
            return out

        def render_lyrics_line(line):
            """Lyrics-only: lyric with red | on first beats; chord-only
            lines (only first-beat bars) are dropped."""
            _ltext = _lyrics_only_text(line)
            if _ltext and re.sub(r'<[^>]+>', '', _ltext).replace('|', '').strip():
                return [Paragraph(_ltext, styles['LyricsOnlyStyle'])]
            return []

        def render_lyrics_bar_count(box_lines):
            """Lyrics-only chord-only section: '(N bars)' / '(N bars x2)',
            or None when the section box has lyrics."""
            _plain_lines = [re.sub(r'<[^>]+>', '', _lyrics_only_text(_l)).replace('|', '').strip()
                            for _l in box_lines]
            if not all(not re.sub(r'\(x\d+\)', '', _pl).strip() for _pl in _plain_lines):
                return None
            _nb = _count_bars(box_lines)
            _rep = ''
            for _pl in _plain_lines:
                _rm = re.search(r'\((x\d+)\)', _pl)
                if _rm:
                    _rep = ' ' + _rm.group(1)
            return Paragraph(f"({_nb} bar{'s' if _nb != 1 else ''}{_rep})",
                             styles['LyricsBarsStyle'])

        def render_normal_line(line):
            """Normal mode: chords over lyrics, measured table."""
            segments = parse_chordpro_segments(line)
            chord_table = build_chord_lyric_table(segments, styles, char_space=char_space, target_width=col_width - 12)
            try:
                _tw = chord_table.wrap(col_width, frame_height)[0]
                if _tw > col_width - 10:
                    overflow["found"] = True
                if measure is not None:
                    measure["max_line_width"] = max(measure.get("max_line_width", 0.0), _tw)
            except Exception:
                pass
            return [chord_table]

        story = []
        for idx, (sec_name, lines) in enumerate(sections):
            sec_label = sec_name.title()
            box_lines = []
            remark_elements = []

            for line in lines:
                stripped = line.strip()
                match = re.match(r'^\s*\((.*?)\)\s*$', stripped)
                if match:
                    remark_raw = match.group(1).strip()
                    from xml.sax.saxutils import escape as _xml_escape
                    # v3.7: referenced section names render as mini rounded
                    # boxes (section bg + border + coloured text); ▶ cranberry.
                    _sec_names = sorted({s[0].title() for s in sections if s[0].strip()},
                                        key=len, reverse=True)
                    _pill_done = False
                    if _sec_names:
                        _pat = re.compile('|'.join(re.escape(n) for n in _sec_names), re.IGNORECASE)
                        if _pat.search(remark_raw):
                            _tokens = []  # (is_pill, text)
                            _pos = 0
                            for _m in _pat.finditer(remark_raw):
                                if _m.start() > _pos:
                                    _tokens.append((False, remark_raw[_pos:_m.start()]))
                                _tokens.append((True, _m.group(0)))
                                _pos = _m.end()
                            if _pos < len(remark_raw):
                                _tokens.append((False, remark_raw[_pos:]))
                            _cells, _widths, _arrow_cols = [], [], []
                            _rfont = get_font_for_text(remark_raw, default_non_cjk='Helvetica-Bold', default_cjk=FONT_NAME)
                            _rsize = styles['RemarkStyle'].fontSize
                            for _ci, (_is_pill, _txt) in enumerate(_tokens):
                                if _is_pill:
                                    _bgc, _bdc = get_section_colors(_txt)
                                    _ps = ParagraphStyle(name='PillTxt', parent=styles['RemarkStyle'],
                                                         fontName=_rfont, textColor=_bdc, alignment=1, wordWrap=None,
                                                         fontSize=_rsize * 0.8, leading=_rsize * 0.8)
                                    # Nested 1-cell table so ROUNDEDCORNERS applies per pill.
                                    _inner = Table([[Paragraph(_xml_escape(_txt).replace(' ', '&nbsp;'), _ps)]])
                                    _inner.setStyle(TableStyle([
                                        ('BACKGROUND', (0, 0), (0, 0), _bgc),
                                        ('BOX', (0, 0), (0, 0), 1, _bdc),
                                        ('ROUNDEDCORNERS', [6, 6, 6, 6]),
                                        ('LEFTPADDING', (0, 0), (0, 0), 8),
                                        ('RIGHTPADDING', (0, 0), (0, 0), 8),
                                        ('TOPPADDING', (0, 0), (0, 0), 2),
                                        ('BOTTOMPADDING', (0, 0), (0, 0), 3)]))
                                    _cells.append(_inner)
                                    _widths.append(pdfmetrics.stringWidth(_txt, _rfont, _rsize * 0.8) + 22)
                                else:
                                    # Strip spaces around arrows to save space.
                                    _disp = re.sub(r'\s*>\s*', '\u25b6', _txt)
                                    _ts = ParagraphStyle(name='PillArrow', parent=styles['RemarkStyle'],
                                                         fontName=_rfont, wordWrap=None, leading=_rsize)
                                    _disp_esc = _xml_escape(_disp).replace(' ', '&nbsp;').replace('\u25b6', '<font name="' + FONT_NAME + '">\u25b6</font>')
                                    _cells.append(Paragraph(_disp_esc, _ts))
                                    # ▶ is drawn in FONT_NAME; measure it there too.
                                    _w_disp = sum(pdfmetrics.stringWidth(ch, FONT_NAME if ch == '\u25b6' else _rfont, _rsize) for ch in _disp)
                                    _widths.append(_w_disp + 8)
                                    _arrow_cols.append(_ci)
                            _pt = Table([_cells], colWidths=_widths, hAlign='LEFT')
                            _pt_style = [('VALIGN', (0, 0), (-1, -1), 'TOP'),
                                         ('LEFTPADDING', (0, 0), (-1, -1), 1),
                                         ('RIGHTPADDING', (0, 0), (-1, -1), 1),
                                         ('TOPPADDING', (0, 0), (-1, -1), 3),
                                         ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]
                            _pt.setStyle(TableStyle(_pt_style))
                            remark_elements.append(_pt)
                            _pill_done = True
                    if not _pill_done:
                        _esc = _xml_escape(remark_raw)
                        _protected = []
                        def _protect(m):
                            _protected.append(m.group(0))
                            return f"\x00{len(_protected)-1}\x00"
                        _esc = re.sub(r'&lt;.*?&gt;', _protect, _esc)
                        # Strip spaces around arrows to save space.
                        _esc = re.sub(r'\s*&gt;\s*', '<font name="' + FONT_NAME + '">\u25b6</font>', _esc)
                        # v3.7: inside a comment, only <...> spans are italic.
                        _has_angle = bool(_protected)
                        for _i, _span in enumerate(_protected):
                            _esc = _esc.replace(f"\x00{_i}\x00", f"<i>{_span}</i>" if _has_angle else _span)
                        remark_text = _esc
                        if _has_angle:
                            remark_font = get_font_for_text(remark_text, default_non_cjk='Helvetica-Bold', default_cjk=FONT_NAME)
                            remark_style = ParagraphStyle(
                                name='DynamicRemark', parent=styles['RemarkStyle'], fontName=remark_font,
                                strokeWidth=0.3 if contains_chinese(remark_text) else 0,
                                strokeColor=theme_color("remark") if contains_chinese(remark_text) else None)
                            remark_p = Paragraph(f"<b>{remark_text}</b>" if contains_chinese(remark_text) else remark_text, remark_style)
                        else:
                            remark_font = get_font_for_text(remark_text, default_non_cjk='Helvetica-BoldOblique', default_cjk=FONT_NAME)
                            remark_style = ParagraphStyle(
                                name='DynamicRemark', parent=styles['RemarkStyle'], fontName=remark_font,
                                strokeWidth=0.3 if contains_chinese(remark_text) else 0,
                                strokeColor=theme_color("remark") if contains_chinese(remark_text) else None)
                            remark_p = Paragraph(f"<b><i>{remark_text}</i></b>" if contains_chinese(remark_text) else remark_text, remark_style)
                        remark_elements.append(remark_p)
                else:
                    box_lines.append(line)

            if box_lines or remark_elements:
                section_content = []
                _bg, _border = get_section_colors(sec_name)
                _hdr_style = ParagraphStyle(name='DynSecHeader', parent=styles['SectionHeader'], textColor=_border)
                section_content.append(Paragraph(sec_label, _hdr_style))

                _bar_count = render_lyrics_bar_count(box_lines) if (mode == "lyrics" and box_lines) else None
                if _bar_count is not None:
                    # No lyrics in section box: show bar count (+ repeat).
                    section_content.append(_bar_count)
                elif box_lines:
                    for l_idx, line in enumerate(box_lines):
                        if re.match(r'^\s*<[^>]*>\s*$', line) and '[' not in line:
                            section_content.extend(render_angle_line(line))
                        elif mode == "equal":
                            section_content.extend(render_equal_line(line, _border))
                        elif mode == "lyrics":
                            section_content.extend(render_lyrics_line(line))
                        else:
                            section_content.extend(render_normal_line(line))
                        if l_idx < len(box_lines) - 1:
                            section_content.append(Spacer(1, 2 + extra_gap))
                            if measure is not None:
                                measure["spacers"] = measure.get("spacers", 0) + 1

                bg_color, border_color = get_section_colors(sec_name)

                box_table = Table([[section_content]], colWidths=[col_width - 4])
                box_table.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (0,0), bg_color),
                    ('ROUNDEDCORNERS', [6, 6, 6, 6]),
                    ('BOX', (0,0), (0,0), 1, border_color),
                    ('LINELEFT', (0,0), (0,0), 3.5, border_color),
                    ('TOPPADDING', (0,0), (0,0), 4),
                    ('BOTTOMPADDING', (0,0), (0,0), 4),
                    ('LEFTPADDING', (0,0), (0,0), 6),
                    ('RIGHTPADDING', (0,0), (0,0), 4),
                ]))

                story.append(box_table)

            for remark_p in remark_elements:
                story.append(Spacer(1, 2))
                story.append(remark_p)

            story.append(Spacer(1, 6))
        return story

    # Resolve columns (Fix 2, Option A): in auto mode, measure the total
    # content height at 2-column width; if it fits within one frame, the
    # second column would be empty, so render 1-column full width instead.
    if mode == "equal":
        resolved_cols = 1
    elif str(num_cols).lower() == "auto":
        measure_story = build_story(col_width_2)
        total_height = sum(f.wrap(col_width_2, frame_height)[1] for f in measure_story)
        resolved_cols = 1 if total_height <= frame_height else 2
    else:
        resolved_cols = int(num_cols)

    if output_filename is None:
        base_name = os.path.splitext(txt_filepath)[0]
        output_filename = f"{base_name}_{resolved_cols}col_lead_sheet.pdf"

    doc = BaseDocTemplate(
        output_filename,
        pagesize=letter,
        leftMargin=16,
        rightMargin=16,
        topMargin=16,
        bottomMargin=16
    )

    if resolved_cols == 1:
        col_width = available_width
        frame_left = Frame(margin, margin, col_width, frame_height, id='col1', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        frames = [frame_left]
        template_id = 'OneCol'
    else:
        col_width = col_width_2
        frame_left = Frame(margin, margin, col_width, frame_height, id='col1', leftPadding=0, rightPadding=4, topPadding=0, bottomPadding=0)
        frame_right = Frame(margin + col_width + column_gap, margin, col_width, frame_height, id='col2', leftPadding=4, rightPadding=0, topPadding=0, bottomPadding=0)
        frames = [frame_left, frame_right]
        template_id = 'TwoCol'

    def draw_header(canvas, doc):
        canvas.saveState()
        header_table = build_header_table()
        w, h = header_table.wrap(available_width - qr_size, top_header_height)
        header_table.drawOn(canvas, margin, page_height - margin - h)
        if qr_path and qr_size:
            canvas.drawImage(qr_path, page_width - margin - qr_size, page_height - margin - h, width=qr_size, height=qr_size, mask='auto')
        canvas.restoreState()

    template = PageTemplate(id=template_id, frames=frames, onPage=draw_header)
    doc.addPageTemplates([template])

    overflow["found"] = False  # ignore measurement builds (auto/balance)
    # v3.8: measure once at base spacing, then distribute leftover page
    # height across inter-line spacers (cap +6pt each). In 1-column mode,
    # if the widest line uses <70% of the column, add +1.5pt character
    # spacing (cap set by Edwin, 2026-12-04).
    _measure = {}
    _mstory = build_story(col_width, measure=_measure)
    _total_h = sum(f.wrap(col_width, frame_height)[1] for f in _mstory)
    _capacity = frame_height if resolved_cols == 1 else 2 * frame_height
    _leftover = _capacity - _total_h
    _n_spacers = _measure.get("spacers", 0)
    extra_gap = min(_leftover / _n_spacers, 6.0) if (_leftover > 0 and _n_spacers) else 0.0
    char_space = 1.5 if (mode == "normal" and resolved_cols == 1 and _measure.get("max_line_width", 0.0) < 0.70 * col_width) else 0.0
    overflow["found"] = False  # measurement build may flag; final build decides
    story = build_story(col_width, extra_gap=extra_gap, char_space=char_space)
    if resolved_cols == 2:
        heights = [f.wrap(col_width, frame_height)[1] for f in story]
        total = sum(heights)
        best_i, best_diff, cum = None, None, 0.0
        for i, (f, h) in enumerate(zip(story, heights)):
            if isinstance(f, Table) and i > 0:
                diff = abs(cum - total / 2)
                if best_diff is None or diff < best_diff:
                    best_i, best_diff = i, diff
            cum += h
        if best_i:
            story = story[:best_i] + [FrameBreak()] + story[best_i:]
    doc.build(story)
    if overflow["found"]:
        print("OVERFLOW: at least one line is wider than the column")
    print(f"Successfully generated lead sheet ({resolved_cols} column/s): {output_filename}")
    return output_filename

def process_target(target, second_param=None, mode="normal", scale=1.0):
    # Fix 3: folder mode removed in v2 — single .cho file only.
    # (Sets and combined PDFs are handled by sbp_to_pdf.py reading .sbp.)
    if os.path.isdir(target) or not os.path.splitext(target)[1]:
        print(f"Error: '{target}' is not a single .cho file. Folder mode was removed in v2; "
              "convert one .cho at a time, or use sbp_to_pdf.py for SongBook Pro sets.")
        return
    columns = second_param if second_param else "auto"
    if str(columns).lower() not in ("1", "2", "auto"):
        print(f"Error: columns must be 1, 2 or auto (got {columns!r}).")
        return
    result = create_lead_sheet(target, num_cols=columns, mode=mode, scale=scale)
    if result is None:
        sys.exit(1)

if __name__ == "__main__":
    import argparse
    _ap = argparse.ArgumentParser(
        prog="chordpro2pdf_v4_0.py",
        description="ChordPro (.cho) to lead-sheet PDF, v4.0.")
    _ap.add_argument("song", help="Path to the .cho file")
    _ap.add_argument("cols", nargs="?", default="auto", choices=["1", "2", "auto"],
                     help="Columns: 1, 2 or auto (default auto)")
    _ap.add_argument("--mode", choices=["normal", "equal", "lyrics"], default="normal",
                     help="Output mode (default normal; equal forces 1 column)")
    _ap.add_argument("--scale", type=float, default=1.0,
                     help="Font scale factor (default 1.0; used by fit-to-1-page)")
    _args = _ap.parse_args()
    process_target(_args.song, _args.cols, mode=_args.mode, scale=_args.scale)

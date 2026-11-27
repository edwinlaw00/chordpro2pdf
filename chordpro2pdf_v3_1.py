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
# Usage: chordpro2pdf_v3_1.py song.cho [1|2|auto]   (default auto)
import os
import sys
import re
import json
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, FrameBreak, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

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

def get_font_for_text(text, default_non_cjk='Helvetica', default_cjk=FONT_NAME):
    """Returns Helvetica if text is non-Chinese, otherwise returns CJKFont."""
    return default_cjk if contains_chinese(text) else default_non_cjk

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

def build_chord_lyric_table(segments, styles):
    """Builds a tightly measured table where cells are as narrow as possible without splitting chords or lyrics."""
    if not segments:
        return Spacer(1, 0)
        
    chord_cells = []
    lyric_cells = []
    col_widths = []
    
    chord_style = styles['ChordStyle']
    has_any_lyrics = any(text.strip() for _, text in segments)
    
    for chord, text in segments:
        safe_chord = chord.replace(' ', '&nbsp;') if chord else ''
        c_para = Paragraph(f"<b>{safe_chord}</b>", chord_style)
        chord_cells.append(c_para)
        
        w_chord = pdfmetrics.stringWidth(chord, 'Helvetica-Bold', chord_style.fontSize) if chord else 0
        
        if has_any_lyrics:
            lyric_font = get_font_for_text(text)
            if lyric_font == 'Helvetica':
                l_size = 14 * 0.75  # 25% smaller (10.5 pt)
                l_leading = 12.5
                stroke_w = 0
                stroke_c = None
            else:
                l_size = 14
                l_leading = 16.5
                stroke_w = 0.3  # Synthetic bold stroke for CJK text
                stroke_c = theme_color("lyric")
                
            lyric_style = ParagraphStyle(
                name='DynamicLyric',
                parent=styles['LyricStyle'],
                fontName=lyric_font,
                fontSize=l_size,
                leading=l_leading,
                strokeWidth=stroke_w,
                strokeColor=stroke_c
            )
            safe_text = text.replace(' ', '&nbsp;') if text else '&nbsp;'
            l_para = Paragraph(safe_text, lyric_style)
            lyric_cells.append(l_para)
            w_text = pdfmetrics.stringWidth(text, lyric_font, l_size) if text else 0
        else:
            w_text = 0
            
        tight_width = max(w_chord, w_text) + 2.0
        col_widths.append(tight_width)
        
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

def create_lead_sheet(txt_filepath="song.txt", output_filename=None, num_cols="auto"):
    """num_cols: 1, 2, or "auto" (Fix 2: fits-in-one-column -> 1 col)."""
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
        name='SectionHeader', fontName='Helvetica-Bold', fontSize=14, leading=16, textColor=theme_color("section_header"), spaceBefore=2, spaceAfter=2, keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        name='ChordStyle', fontName='Helvetica-Bold', fontSize=11, leading=13, textColor=theme_color("chord"), alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='LyricStyle', fontName=FONT_NAME, fontSize=14, leading=16.5, textColor=theme_color("lyric"), alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='RemarkStyle', fontName='Helvetica-BoldOblique', fontSize=13, leading=16, textColor=theme_color("remark"), alignment=0, spaceBefore=2, spaceAfter=2
    ))

    overflow = {"found": False}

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
            name='HTitle', fontName=title_font, fontSize=20, leading=22,
            textColor=theme_color("title"), wordWrap=None,
            strokeWidth=title_stroke_w, strokeColor=title_stroke_c
        )
        sub_style = ParagraphStyle(name='HSub', fontName=sub_font, fontSize=11, leading=13, textColor=theme_color("subtitle"))
        meta_style = ParagraphStyle(name='HMeta', fontName='Helvetica', fontSize=11, leading=13, alignment=2, textColor=theme_color("meta"))

        credits = []
        if lyricist:
            credits.append(f"Lyricist: {lyricist}")
        if composer:
            credits.append(f"Composer: {composer}")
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
            meta_parts.append(f"<b>Key:</b>&nbsp;{key}")
            meta_plain.append(f"Key: {key}")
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

        upd_style = ParagraphStyle(name='HUpd', fontName='Helvetica-Oblique', fontSize=9, leading=11, alignment=2, textColor=colors.HexColor('#888888'))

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

        title_p = Paragraph(f"<b>{title}</b>", title_style)
        upd_p = Paragraph(f"<i>{updated_text}</i>", upd_style) if updated_text else ""
        meta_p = Paragraph(meta_text, meta_style)

        cmds = [
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('TOPPADDING', (0,0), (-1,-1), 0),
            ('LINEBELOW', (0,-1), (-1,-1), 0.5, theme_color("header_rule"))
        ]
        if sub_text:
            header_data = [
                [title_p, upd_p],
                [Paragraph(sub_text, sub_style), meta_p]
            ]
            cmds.append(('BOTTOMPADDING', (0,0), (-1,0), 5))
            cmds.append(('BOTTOMPADDING', (0,1), (-1,1), 0))
            cmds.append(('VALIGN', (1,1), (1,1), 'BOTTOM'))
        else:
            right_stack = [x for x in [upd_p, meta_p] if x != ""]
            header_data = [[title_p, right_stack]]
            cmds.append(('BOTTOMPADDING', (0,0), (-1,0), 0))
            cmds.append(('VALIGN', (1,0), (1,0), 'BOTTOM'))
        table = Table(header_data, colWidths=[left_w, right_w])
        table.setStyle(TableStyle(cmds))
        return table

    _probe_w, _probe_h = build_header_table().wrap(available_width, 1000)
    top_header_height = _probe_h + 6
    frame_height = page_height - (margin * 2) - top_header_height

    def build_story(col_width):
        story = []
        for idx, (sec_name, lines) in enumerate(sections):
            sec_label = sec_name.title()
            box_lines = []
            remark_elements = []

            for line in lines:
                stripped = line.strip()
                match = re.match(r'^\s*\((.*?)\)\s*$', stripped)
                if match:
                    remark_text = match.group(1).strip()
                    from xml.sax.saxutils import escape as _xml_escape
                    _esc = _xml_escape(remark_text)
                    _protected = []
                    def _protect(m):
                        _protected.append(m.group(0))
                        return f"\x00{len(_protected)-1}\x00"
                    _esc = re.sub(r'&lt;.*?&gt;', _protect, _esc)
                    _esc = _esc.replace('&gt;', '<font name="' + FONT_NAME + '">\u25b6</font>')
                    for _i, _span in enumerate(_protected):
                        _esc = _esc.replace(f"\x00{_i}\x00", _span)
                    remark_text = _esc
                    remark_font = get_font_for_text(remark_text, default_non_cjk='Helvetica-BoldOblique', default_cjk=FONT_NAME)
                    remark_style = ParagraphStyle(
                        name='DynamicRemark',
                        parent=styles['RemarkStyle'],
                        fontName=remark_font,
                        strokeWidth=0.3 if contains_chinese(remark_text) else 0,
                        strokeColor=theme_color("remark") if contains_chinese(remark_text) else None
                    )
                    remark_p = Paragraph(f"<b><i>{remark_text}</i></b>" if contains_chinese(remark_text) else remark_text, remark_style)
                    remark_elements.append(remark_p)
                else:
                    box_lines.append(line)

            if box_lines or remark_elements:
                section_content = []
                _bg, _border = get_section_colors(sec_name)
                _hdr_style = ParagraphStyle(name='DynSecHeader', parent=styles['SectionHeader'], textColor=_border)
                section_content.append(Paragraph(sec_label, _hdr_style))

                if box_lines:
                    for l_idx, line in enumerate(box_lines):
                        segments = parse_chordpro_segments(line)
                        chord_table = build_chord_lyric_table(segments, styles)
                        try:
                            if chord_table.wrap(col_width, frame_height)[0] > col_width - 10:
                                overflow["found"] = True
                        except Exception:
                            pass
                        section_content.append(chord_table)
                        if l_idx < len(box_lines) - 1:
                            section_content.append(Spacer(1, 2))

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
    if str(num_cols).lower() == "auto":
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
        w, h = header_table.wrap(available_width, top_header_height)
        header_table.drawOn(canvas, margin, page_height - margin - h)
        canvas.restoreState()

    template = PageTemplate(id=template_id, frames=frames, onPage=draw_header)
    doc.addPageTemplates([template])

    overflow["found"] = False  # ignore measurement builds (auto/balance)
    story = build_story(col_width)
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

def process_target(target, second_param=None):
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
    result = create_lead_sheet(target, num_cols=columns)
    if result is None:
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: chordpro2pdf_v3_1.py song.cho [1|2|auto]   (default auto)")
        sys.exit(2)
    target = sys.argv[1]
    columns_param = sys.argv[2] if len(sys.argv) > 2 else None
    process_target(target, columns_param)

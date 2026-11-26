import os
import sys
import re
import glob
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle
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
                stroke_c = colors.HexColor('#111111')
                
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
        return colors.HexColor('#fcf8e3'), colors.HexColor('#f0ad4e')
    elif "VERSE" in sec_upper:
        return colors.HexColor('#e8f4fd'), colors.HexColor('#1a5fb4')
    elif "INTRO" in sec_upper or "TRANSITION" in sec_upper:
        return colors.HexColor('#f4f5f7'), colors.HexColor('#6c757d')
    else:
        return colors.HexColor('#eef9f0'), colors.HexColor('#2ec4b6')

def create_lead_sheet(txt_filepath="song.txt", output_filename=None, num_cols=2):
    if output_filename is None:
        base_name = os.path.splitext(txt_filepath)[0]
        output_filename = f"{base_name}_{num_cols}col_lead_sheet.pdf"

    metadata, sections = parse_chordpro_file(txt_filepath)
    if not sections:
        return None

    doc = BaseDocTemplate(
        output_filename,
        pagesize=letter,
        leftMargin=16,
        rightMargin=16,
        topMargin=16,
        bottomMargin=16
    )

    margin = 16
    top_header_height = 50
    page_width = 612
    page_height = 792
    available_width = page_width - (margin * 2)
    frame_height = page_height - (margin * 2) - top_header_height

    if num_cols == 1:
        col_width = available_width
        frame_left = Frame(margin, margin, col_width, frame_height, id='col1', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        frames = [frame_left]
        template_id = 'OneCol'
    else:
        column_gap = 8
        col_width = (available_width - column_gap) / 2
        frame_left = Frame(margin, margin, col_width, frame_height, id='col1', leftPadding=0, rightPadding=4, topPadding=0, bottomPadding=0)
        frame_right = Frame(margin + col_width + column_gap, margin, col_width, frame_height, id='col2', leftPadding=4, rightPadding=0, topPadding=0, bottomPadding=0)
        frames = [frame_left, frame_right]
        template_id = 'TwoCol'

    def draw_header(canvas, doc):
        canvas.saveState()
        styles = getSampleStyleSheet()
        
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
        title_stroke_c = colors.HexColor('#111111') if contains_chinese(title) else None

        title_style = ParagraphStyle(
            name='HTitle', fontName=title_font, fontSize=20, leading=22, 
            textColor=colors.HexColor('#111111'), wordWrap=None,
            strokeWidth=title_stroke_w, strokeColor=title_stroke_c
        )
        sub_style = ParagraphStyle(name='HSub', fontName=sub_font, fontSize=11, leading=13, textColor=colors.HexColor('#555555'))
        meta_style = ParagraphStyle(name='HMeta', fontName='Helvetica', fontSize=11, leading=13, alignment=2, textColor=colors.HexColor('#333333'))

        sub_parts = []
        if artist:
            sub_parts.append(f"Artist: {artist}")
        if lyricist:
            sub_parts.append(f"Lyricist: {lyricist}")
        if composer:
            sub_parts.append(f"Composer: {composer}")
        sub_text = " / ".join(sub_parts)

        header_data = [
            [
                Paragraph(f"<b>{title}</b>", title_style),
                ""
            ],
            [
                Paragraph(sub_text, sub_style),
                Paragraph(f"<b>Key:</b> {key} &nbsp;|&nbsp; <b>BPM:</b> {tempo} &nbsp;|&nbsp; <b>Time:</b> {time_sig}", meta_style)
            ]
        ]
        
        header_table = Table(header_data, colWidths=[available_width - 200, 200])
        header_table.setStyle(TableStyle([
            ('SPAN', (0,0), (1,0)),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
            ('LINEBELOW', (0,1), (-1,1), 0.5, colors.HexColor('#cccccc'))
        ]))
        
        w, h = header_table.wrap(available_width, top_header_height)
        header_table.drawOn(canvas, margin, page_height - margin - h)
        canvas.restoreState()

    template = PageTemplate(id=template_id, frames=frames, onPage=draw_header)
    doc.addPageTemplates([template])

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='SectionHeader', fontName='Helvetica-Bold', fontSize=13, leading=15, textColor=colors.HexColor('#1a5fb4'), spaceBefore=2, spaceAfter=2, keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        name='ChordStyle', fontName='Helvetica-Bold', fontSize=10, leading=12, textColor=colors.HexColor('#b22222'), alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='LyricStyle', fontName=FONT_NAME, fontSize=14, leading=16.5, textColor=colors.HexColor('#111111'), alignment=0, wordWrap=None
    ))
    styles.add(ParagraphStyle(
        name='RemarkStyle', fontName='Helvetica-BoldOblique', fontSize=13, leading=16, textColor=colors.HexColor('#333333'), alignment=0, spaceBefore=2, spaceAfter=2
    ))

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
                remark_font = get_font_for_text(remark_text, default_non_cjk='Helvetica-BoldOblique', default_cjk=FONT_NAME)
                remark_style = ParagraphStyle(
                    name='DynamicRemark',
                    parent=styles['RemarkStyle'],
                    fontName=remark_font,
                    strokeWidth=0.3 if contains_chinese(remark_text) else 0,
                    strokeColor=colors.HexColor('#333333') if contains_chinese(remark_text) else None
                )
                remark_p = Paragraph(f"<b><i>{remark_text}</i></b>" if contains_chinese(remark_text) else remark_text, remark_style)
                remark_elements.append(remark_p)
            else:
                box_lines.append(line)

        if box_lines or remark_elements:
            section_content = []
            section_content.append(Paragraph(sec_label, styles['SectionHeader']))
            
            if box_lines:
                for l_idx, line in enumerate(box_lines):
                    segments = parse_chordpro_segments(line)
                    chord_table = build_chord_lyric_table(segments, styles)
                    section_content.append(chord_table)
                    if l_idx < len(box_lines) - 1:
                        section_content.append(Spacer(1, 2))

            bg_color, border_color = get_section_colors(sec_name)
            
            box_table = Table([[section_content]], colWidths=[col_width - 4])
            box_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (0,0), bg_color),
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

    doc.build(story)
    print(f"Successfully generated lead sheet ({num_cols} column/s): {output_filename}")
    return output_filename

def process_target(target, second_param=None):
    # Check if target has an extension
    _, ext = os.path.splitext(target)
    has_extension = bool(ext)
    
    # Treat as folder if it doesn't have an extension OR if it's explicitly a directory
    is_dir = not has_extension or os.path.isdir(target)
    
    if is_dir:
        folder_path = target if os.path.isdir(target) else f"./{target}"
        if not os.path.exists(folder_path):
            print(f"Error: Folder '{folder_path}' does not exist.")
            return

        cho_files = sorted(glob.glob(os.path.join(folder_path, "*.cho")))
        if not cho_files:
            print(f"No .cho files found in folder '{folder_path}'.")
            return

        print(f"Found {len(cho_files)} .cho file(s) in '{folder_path}'")
        generated_pdfs = []

        for filepath in cho_files:
            base_name = os.path.splitext(filepath)[0]
            
            # Generate 1-column version
            out_1col = f"{base_name}_1col.pdf"
            pdf1 = create_lead_sheet(filepath, output_filename=out_1col, num_cols=1)
            if pdf1:
                generated_pdfs.append(pdf1)

            # Generate 2-column version
            out_2col = f"{base_name}_2col.pdf"
            pdf2 = create_lead_sheet(filepath, output_filename=out_2col, num_cols=2)
            if pdf2:
                generated_pdfs.append(pdf2)

            # Merge all output PDFs into one combined PDF using PdfWriter
            if generated_pdfs:
                combined_filename = os.path.join(folder_path, "combined_lead_sheets.pdf")
                try:
                    from pypdf import PdfWriter
                    merger = PdfWriter()
                    for pdf in generated_pdfs:
                        merger.append(pdf)
                    merger.write(combined_filename)
                    merger.close()
                    print(f"\nSuccessfully combined {len(generated_pdfs)} PDFs into: {combined_filename}")
                except Exception as e:
                    print(f"\nWarning: Could not combine PDFs due to error: {e}")
    else:
        # Single file execution with extension -> read 2nd param for columns
        columns = int(second_param) if second_param else 2
        create_lead_sheet(target, num_cols=columns)

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "song.cho"
    columns_param = sys.argv[2] if len(sys.argv) > 2 else None
    process_target(target, columns_param)
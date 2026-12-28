"""Helper pembuatan dokumen Word bergaya laporan akademik (mengikuti format
Laporan_SmartTrade_Zone_Bab1.docx: A4, margin 4/3/3/3 cm, Times New Roman 12, spasi 1,5)."""
import re
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = 'Times New Roman'


def _set_font(style_or_run, name=FONT):
    style_or_run.font.name = name
    el = style_or_run.element if hasattr(style_or_run, 'element') else style_or_run._element
    rpr = el.get_or_add_rPr() if hasattr(el, 'get_or_add_rPr') else el.rPr
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for att in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rfonts.set(qn(att), name)


def new_document():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(4.0), Cm(3.0)
    sec.top_margin, sec.bottom_margin = Cm(3.0), Cm(3.0)
    sec.different_first_page_header_footer = True

    normal = doc.styles['Normal']
    _set_font(normal)
    normal.font.size = Pt(12)
    normal.paragraph_format.space_after = Pt(0)

    for name, size, align in (('Heading 1', 14, WD_ALIGN_PARAGRAPH.CENTER), ('Heading 2', 12, WD_ALIGN_PARAGRAPH.LEFT),
                              ('Heading 3', 12, WD_ALIGN_PARAGRAPH.LEFT)):
        st = doc.styles[name]
        _set_font(st)
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.italic = (name == 'Heading 3')
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.alignment = align
        st.paragraph_format.space_before = Pt(14 if name == 'Heading 1' else 10)
        st.paragraph_format.space_after = Pt(8 if name == 'Heading 1' else 4)
        st.paragraph_format.keep_with_next = True

    cap = doc.styles['Caption']
    _set_font(cap)
    cap.font.size = Pt(11)
    cap.font.bold = True
    cap.font.italic = False
    cap.font.color.rgb = RGBColor(0, 0, 0)
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(4)

    _add_page_number_footer(sec)
    return doc


def _fld(paragraph, instr, cached='1', bold=None):
    run = paragraph.add_run()
    for kind, txt in (('begin', None), (None, instr), ('separate', None), (None, cached), ('end', None)):
        if kind:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), kind)
            run._r.append(el)
        elif txt is instr:
            it = OxmlElement('w:instrText')
            it.set(qn('xml:space'), 'preserve')
            it.text = f' {instr} '
            run._r.append(it)
        else:
            t = OxmlElement('w:t')
            t.text = cached
            run._r.append(t)
    if bold is not None:
        run.bold = bold
    return run


def _add_page_number_footer(section):
    for footer in (section.footer,):
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _fld(p, 'PAGE', '2')
        for r in p.runs:
            r.font.size = Pt(11)
            _set_font(r)


_TOKEN = re.compile(r'(\*\*.+?\*\*|\*[^*\n]+?\*|`.+?`|\[\[.+?\]\])')


def add_rich(p, text, size=None, bold=False, italic=False):
    for part in _TOKEN.split(text):
        if not part:
            continue
        if part.startswith('**') and part.endswith('**'):
            add_rich(p, part[2:-2], size=size, bold=True, italic=italic)
            continue
        elif part.startswith('*') and part.endswith('*') and len(part) > 2:
            add_rich(p, part[1:-1], size=size, bold=bold, italic=True)
            continue
        elif part.startswith('`') and part.endswith('`'):
            run = p.add_run(part[1:-1])
            run.font.name = 'Courier New'
            run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Courier New')
            run.font.size = Pt((size or 12) - 1.5)
            if bold:
                run.bold = True
            run.italic = italic
            continue
        elif part.startswith('[[') and part.endswith(']]'):
            run = p.add_run('[' + part[2:-2] + ']')
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            run.bold = bold
            run.italic = italic
        else:
            run = p.add_run(part)
            run.bold = bold
            run.italic = italic
        if size:
            run.font.size = Pt(size)
    return p


def body(doc, text, indent_first=False, after=0, keep=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing = 1.5
    pf.space_after = Pt(after)
    if indent_first:
        pf.first_line_indent = Cm(1.0)
    pf.keep_with_next = keep
    add_rich(p, text)
    return p


def numbered(doc, items, start=1, label='{n}.'):
    for i, txt in enumerate(items, start=start):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.line_spacing = 1.5
        pf.left_indent = Cm(0.9)
        pf.first_line_indent = Cm(-0.9)
        pf.tab_stops.add_tab_stop(Cm(0.9))
        add_rich(p, label.format(n=i) + '\t' + txt)


def bullets(doc, items):
    numbered(doc, items, label='\u2022')


def heading(doc, text, level=1, page_break=False):
    h = doc.add_heading(text, level=level)
    if page_break:
        h.paragraph_format.page_break_before = True
    return h


def spacer(doc, pts=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(pts)
    return p


class Counters:
    tabel = 0
    gambar = 0


def caption(doc, kind, title, keep_next=True):
    """kind: 'Tabel' atau 'Gambar'. Menggunakan field SEQ agar Daftar Tabel/Gambar dapat dibuat otomatis."""
    n = getattr(Counters, kind.lower()) + 1
    setattr(Counters, kind.lower(), n)
    p = doc.add_paragraph(style='Caption')
    p.paragraph_format.keep_with_next = keep_next
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if kind == 'Gambar' else WD_ALIGN_PARAGRAPH.LEFT
    p.add_run(f'{kind} ')
    _fld(p, f'SEQ {kind} \\* ARABIC', str(n), bold=True)
    add_rich(p, '. ' + title, size=11, bold=True)
    return p


def _shade(cell, hex_fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_fill)
    tcpr.append(shd)


def _cell_margins(table, top=40, bottom=40, left=70, right=70):
    tblpr = table._tbl.tblPr
    mar = OxmlElement('w:tblCellMar')
    for side, v in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:w'), str(v))
        el.set(qn('w:type'), 'dxa')
        mar.append(el)
    tblpr.append(mar)


def table(doc, title, headers, rows, widths, font=9.5, center_cols=(), status_cols=(), caption_kind='Tabel', trailing_space=True):
    """Tabel dengan judul di atas. status_cols: indeks kolom berisi PASS/FAIL untuk diberi warna."""
    caption(doc, caption_kind, title)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _cell_margins(t)
    hdr = t.rows[0]
    trpr = hdr._tr.get_or_add_trPr()
    th = OxmlElement('w:tblHeader')
    th.set(qn('w:val'), 'true')
    trpr.append(th)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        _shade(c, 'D9D9D9')
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        add_rich(p, h, size=font, bold=True)
    for row in rows:
        cells = t.add_row().cells
        trpr = t.rows[-1]._tr.get_or_add_trPr()
        cs = OxmlElement('w:cantSplit')
        cs.set(qn('w:val'), 'true')
        trpr.append(cs)
        for i, val in enumerate(row):
            c = cells[i]
            c.width = Cm(widths[i])
            p = c.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            text = '' if val is None else str(val)
            if i in center_cols or i in status_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            parts = text.split('\n')
            for k, part in enumerate(parts):
                if k:
                    p = c.add_paragraph()
                    p.paragraph_format.line_spacing = 1.0
                    if i in center_cols or i in status_cols:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_rich(p, part, size=font, bold=(i in status_cols))
            if i in status_cols:
                up = text.upper()
                if up.startswith('FAIL'):
                    _shade(c, 'F8D7DA')
                elif up.startswith('PASS') or up.startswith('LULUS'):
                    _shade(c, 'D4EDDA')
                elif up.startswith('N/A'):
                    _shade(c, 'EEEEEE')
    for r in t.rows:
        for i, c in enumerate(r.cells):
            c.width = Cm(widths[i])
    if trailing_space:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(2)
        r_sp = sp.add_run()
        r_sp.font.size = Pt(2)
    return t


def figure(doc, path, width_cm, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(doc, 'Gambar', title, keep_next=False)


def toc(doc, switches='\\o "1-3" \\h \\z \\u', cached='(klik kanan > Update Field untuk memperbarui daftar isi)'):
    p = doc.add_paragraph()
    _fld(p, f'TOC {switches}', cached)
    return p


def table_of(doc, kind):
    p = doc.add_paragraph()
    _fld(p, f'TOC \\h \\z \\c "{kind}"', '(klik kanan > Update Field)')
    return p


def center_block(doc, lines, size=12, bold=False, space_after=12):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    for i, ln in enumerate(lines):
        if i:
            p.add_run().add_break()
        add_rich(p, ln, size=size, bold=bold)
    return p

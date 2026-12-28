"""Membangkitkan Deck Presentasi Demo UAS PDV (12 Slide Widescreen 16:9 Modern)
dalam format PPTX, lalu diekspor identik ke PDF via PowerPoint COM atau fallback."""

import json
import shutil
import subprocess
from pathlib import Path
from PIL import Image as PILImage

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / 'UAS-PDV-Kelompok 3'
R = ROOT / 'reports'
CHARTS = R / 'charts'
SHOTS = PKG / '06_Bug_Report_dan_Bukti' / 'screenshots'


def load_json(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


# Palette — Modern Executive Slate Theme
BG_DARK = RGBColor(11, 17, 32)       # #0B1120
PANEL_BG = RGBColor(20, 30, 51)      # #141E33
PANEL_ALT = RGBColor(27, 40, 68)     # #1B2844
BORDER_SUB = RGBColor(44, 62, 95)    # #2C3E5F

TEAL = RGBColor(16, 185, 129)        # #10B981
SKY = RGBColor(56, 189, 248)         # #38BDF8
GOLD = RGBColor(245, 158, 11)        # #F59E0B
ROSE = RGBColor(244, 63, 94)         # #F43F5E
INDIGO = RGBColor(129, 140, 248)     # #818CF8

WHITE = RGBColor(248, 250, 252)      # #F8FAFC
SLATE_LT = RGBColor(203, 213, 225)   # #CBD5E1
MUTED = RGBColor(148, 163, 184)      # #94A3B8
DARK_TXT = RGBColor(15, 23, 42)      # #0F172A

FONT_MAIN = 'Segoe UI'


def set_cell_border(cell, hex_color='2C3E5F', sz='6350'):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
        ln = OxmlElement(tag)
        ln.set('w', sz)
        ln.set('cap', 'flat')
        ln.set('cmpd', 'sng')
        ln.set('algn', 'ctr')
        sf = OxmlElement('a:solidFill')
        srgb = OxmlElement('a:srgbClr')
        srgb.set('val', hex_color)
        sf.append(srgb)
        ln.append(sf)
        tcPr.append(ln)


def set_cell_margins(cell, l=0.08, r=0.08, t=0.04, b=0.04):
    cell.margin_left = Inches(l)
    cell.margin_right = Inches(r)
    cell.margin_top = Inches(t)
    cell.margin_bottom = Inches(b)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE


def add_pill(slide, left, top, w, h, text, fill_rgb, text_rgb=DARK_TXT, font_size=9.5, bold=True):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    shp.adjustments[0] = 0.45
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    shp.line.fill.background()
    tf = shp.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = text
    p.font.name = FONT_MAIN
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = text_rgb
    return shp


def new_slide(prs, title_text, subtitle_text, slide_num, tag='MODUL QA'):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_DARK

    # Top sleek dual bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    # Subtle header backdrop
    hdr_bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.08), Inches(13.333), Inches(1.12))
    hdr_bg.fill.solid()
    hdr_bg.fill.fore_color.rgb = RGBColor(15, 24, 43)
    hdr_bg.line.fill.background()

    # Bottom hairline under header
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.20), Inches(12.23), Inches(0.018))
    div.fill.solid()
    div.fill.fore_color.rgb = BORDER_SUB
    div.line.fill.background()

    # Title + Subtitle
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.18), Inches(10.2), Inches(0.95))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = FONT_MAIN
    p.font.size = Pt(21)
    p.font.bold = True
    p.font.color.rgb = WHITE
    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = SKY
        p2.space_before = Pt(3)

    # Top-right section badge
    add_pill(slide, 10.95, 0.34, 1.83, 0.34, tag, PANEL_ALT, TEAL, font_size=9.5)

    # Bottom footer divider + text
    fdiv = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(7.02), Inches(12.23), Inches(0.014))
    fdiv.fill.solid()
    fdiv.fill.fore_color.rgb = BORDER_SUB
    fdiv.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.07), Inches(10.2), Inches(0.32))
    fp = ft.text_frame.paragraphs[0]
    fp.text = 'SmartTrade Zone Signal v2.1.0  |  UAS Pengujian & Validasi Perangkat Lunak  |  TI Universitas Pancasila 2026'
    fp.font.name = FONT_MAIN
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = MUTED

    ft_r = slide.shapes.add_textbox(Inches(11.3), Inches(7.07), Inches(1.48), Inches(0.32))
    fp_r = ft_r.text_frame.paragraphs[0]
    fp_r.alignment = PP_ALIGN.RIGHT
    fp_r.text = f'Slide {slide_num} / 12'
    fp_r.font.name = FONT_MAIN
    fp_r.font.size = Pt(9.5)
    fp_r.font.bold = True
    fp_r.font.color.rgb = SKY
    return slide


def add_kpi_tile(slide, left, top, w, h, value_str, label_str, sub_str, accent=TEAL):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    card.adjustments[0] = 0.08
    card.fill.solid()
    card.fill.fore_color.rgb = PANEL_BG
    card.line.color.rgb = BORDER_SUB
    card.line.width = Pt(1.0)

    cap = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.08), Inches(top + 0.02), Inches(w - 0.16), Inches(0.055))
    cap.fill.solid()
    cap.fill.fore_color.rgb = accent
    cap.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.12), Inches(w - 0.32), Inches(h - 0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    pv = tf.paragraphs[0]
    pv.text = value_str
    pv.font.name = FONT_MAIN
    pv.font.size = Pt(22)
    pv.font.bold = True
    pv.font.color.rgb = accent

    pl = tf.add_paragraph()
    pl.text = label_str
    pl.font.name = FONT_MAIN
    pl.font.size = Pt(10.5)
    pl.font.bold = True
    pl.font.color.rgb = WHITE
    pl.space_before = Pt(2)

    if sub_str:
        ps = tf.add_paragraph()
        ps.text = sub_str
        ps.font.name = FONT_MAIN
        ps.font.size = Pt(9)
        ps.font.color.rgb = MUTED
        ps.space_before = Pt(1)


def add_panel(slide, left, top, w, h, heading, items, accent=TEAL, font_size=11, numbered=False):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    box.adjustments[0] = 0.05
    box.fill.solid()
    box.fill.fore_color.rgb = PANEL_BG
    box.line.color.rgb = BORDER_SUB
    box.line.width = Pt(1.0)

    # Colored top stripe inside card
    cap = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.06), Inches(top + 0.02), Inches(w - 0.12), Inches(0.055))
    cap.fill.solid()
    cap.fill.fore_color.rgb = accent
    cap.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(w - 0.36), Inches(h - 0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = FONT_MAIN
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(6)

    for idx, item in enumerate(items, start=1):
        p = tf.add_paragraph()
        prefix = f'{idx}. ' if numbered else '▪  '
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = prefix + lead
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = WHITE
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_MAIN
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = SLATE_LT
        else:
            p.text = prefix + str(item)
            p.font.name = FONT_MAIN
            p.font.size = Pt(font_size)
            p.font.color.rgb = SLATE_LT
        p.space_after = Pt(4.5 if font_size >= 11 else 3)


def add_framed_image(slide, img_path, left, top, w, h, title=None, accent=TEAL, light_canvas=True):
    frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    frame.adjustments[0] = 0.04
    frame.fill.solid()
    frame.fill.fore_color.rgb = RGBColor(255, 255, 255) if light_canvas else PANEL_BG
    frame.line.color.rgb = accent
    frame.line.width = Pt(1.2)

    pad_top = 0.36 if title else 0.10
    if title:
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.02), Inches(top + 0.02), Inches(w - 0.04), Inches(0.28))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = PANEL_ALT
        hdr.line.fill.background()
        tf = hdr.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.12)
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_MAIN
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = accent

    if not img_path.exists():
        return
    with PILImage.open(img_path) as im:
        iw, ih = im.size
    avail_w = w - 0.20
    avail_h = h - pad_top - 0.10
    ratio = ih / iw
    dw = avail_w
    dh = dw * ratio
    if dh > avail_h:
        dh = avail_h
        dw = dh / ratio
    px = left + (w - dw) / 2
    py = top + pad_top + (avail_h - dh) / 2
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(dw), height=Inches(dh))


def add_styled_table(slide, left, top, w, h, headers, rows, col_widths, font_size=9.5, badge_col=None):
    shape = slide.shapes.add_table(1 + len(rows), len(headers), Inches(left), Inches(top), Inches(w), Inches(h))
    tbl = shape.table
    for j, cw in enumerate(col_widths):
        tbl.columns[j].width = Inches(cw)

    # Header
    for j, htxt in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(15, 52, 96)
        set_cell_border(cell, '38BDF8', '9525')
        set_cell_margins(cell, l=0.07, r=0.07, t=0.04, b=0.04)
        p = cell.text_frame.paragraphs[0]
        p.text = htxt
        p.font.name = FONT_MAIN
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for i, rdata in enumerate(rows):
        row_bg = PANEL_BG if i % 2 == 0 else PANEL_ALT
        for j, val in enumerate(rdata):
            cell = tbl.cell(i + 1, j)
            txt = str(val)
            cell.fill.solid()
            t_color = SLATE_LT
            bold_cell = (j == 0)

            if badge_col is not None and j == badge_col:
                up = txt.upper()
                bold_cell = True
                if 'CRIT' in up or 'P0' in up or 'FAIL' in up or 'MELEBIHI' in up or '15' == up:
                    cell.fill.fore_color.rgb = RGBColor(127, 29, 29)
                    t_color = RGBColor(254, 202, 202)
                elif 'HIGH' in up or 'MAJ' in up:
                    cell.fill.fore_color.rgb = RGBColor(120, 53, 15)
                    t_color = RGBColor(253, 230, 138)
                elif 'PASS' in up or 'AMAN' in up or 'MEMENUHI' in up or 'CLOSED' in up:
                    cell.fill.fore_color.rgb = RGBColor(6, 78, 59)
                    t_color = RGBColor(167, 243, 208)
                else:
                    cell.fill.fore_color.rgb = RGBColor(30, 58, 138)
                    t_color = RGBColor(191, 219, 254)
            else:
                cell.fill.fore_color.rgb = row_bg
                if j == 0:
                    t_color = SKY

            set_cell_border(cell, '2C3E5F', '6350')
            set_cell_margins(cell, l=0.07, r=0.07, t=0.03, b=0.03)
            p = cell.text_frame.paragraphs[0]
            p.text = txt
            p.font.name = FONT_MAIN
            p.font.size = Pt(font_size)
            p.font.bold = bold_cell
            p.font.color.rgb = t_color


def build_slides():
    cov = load_json(R / 'coverage' / 'coverage-summary.json')['total']
    perf = load_json(R / 'perf' / 'perf-security-summary.json')
    vit = load_json(R / 'unit' / 'vitest-results.json')
    new_r2 = load_json(R / 'api' / 'newman-summary.json')
    ddt_r2 = load_json(R / 'api' / 'newman-datadriven-summary.json')
    bb_ev = load_json(R / 'evidence' / 'blackbox-evidence.json')['cases']

    p_rps = perf['performance']['throughputRps']
    p_avg = perf['performance']['overall']['avgMs']
    p_p95 = perf['performance']['overall']['p95Ms']
    stmts = cov['statements']['pct']
    branches = cov['branches']['pct']
    funcs = cov['functions']['pct']
    vit_pass = vit['numPassedTests']
    vit_tot = vit['numTotalTests']
    api_tot = new_r2['run']['stats']['assertions']['total'] + ddt_r2['run']['stats']['assertions']['total']
    api_f_avg = round(new_r2['run']['timings']['responseAverage'], 2)
    api_d_avg = round(ddt_r2['run']['timings']['responseAverage'], 2)
    bb_r1 = sum(1 for v in bb_ev.values() if v['run1'] == 'PASS')
    bb_r2 = sum(1 for v in bb_ev.values() if v['run2'] == 'PASS')

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # ================= SLIDE 1: COVER HERO =================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    s1.background.fill.solid()
    s1.background.fill.fore_color.rgb = BG_DARK

    left_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), Inches(7.5))
    left_bar.fill.solid()
    left_bar.fill.fore_color.rgb = TEAL
    left_bar.line.fill.background()

    top_glow = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.22), Inches(0), Inches(13.113), Inches(0.06))
    top_glow.fill.solid()
    top_glow.fill.fore_color.rgb = SKY
    top_glow.line.fill.background()

    add_pill(s1, 0.72, 0.36, 4.9, 0.34, 'PROYEK BESAR UAS · PENGUJIAN & VALIDASI PERANGKAT LUNAK', PANEL_ALT, TEAL, font_size=9.5)
    add_pill(s1, 8.25, 0.36, 4.5, 0.34, 'GitHub Live: Fikriadam38/smarttrade-zone-signal-qa', RGBColor(6, 78, 59), RGBColor(167, 243, 208), font_size=9.0)

    tb = s1.shapes.add_textbox(Inches(0.72), Inches(0.85), Inches(12.0), Inches(2.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p1 = tf.paragraphs[0]
    p1.text = 'PENGUJIAN DAN VALIDASI SISTEM PENDUKUNG KEPUTUSAN SINYAL TRADING REAL-TIME BERBASIS SMART MONEY CONCEPTS'
    p1.font.name = FONT_MAIN
    p1.font.size = Pt(23.5)
    p1.font.bold = True
    p1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = 'SmartTrade Zone Signal v2.1.0 — AI XAUUSD/BTCUSD PWA, 11 REST Endpoints & Bridge MetaTrader 5  |  Lingkungan: Staging Local (127.0.0.1:3100)'
    p2.font.name = FONT_MAIN
    p2.font.size = Pt(12.5)
    p2.font.color.rgb = SKY
    p2.space_before = Pt(8)

    # 4 Hero KPI Stat Tiles
    add_kpi_tile(s1, 0.72, 3.05, 2.85, 1.18, f'{bb_r2} / 50', 'Black-Box PASS', f'15 RTM · Run 1: {bb_r1}/50', SKY)
    add_kpi_tile(s1, 3.77, 3.05, 2.85, 1.18, f'{stmts}%', 'V8 Statement Cov', f'{vit_pass}/{vit_tot} Unit · Branch {branches}%', TEAL)
    add_kpi_tile(s1, 6.82, 3.05, 2.85, 1.18, f'{api_tot} / {api_tot}', 'Newman API PASS', f'11 Endpoints · CSV DDT 8 Rows', INDIGO)
    add_kpi_tile(s1, 9.87, 3.05, 2.88, 1.18, f'{p_rps} rps', f'Load P95 = {p_p95} ms', '12 Bug Closed · Sec 5/5 (+5 Bonus)', GOLD)

    # Team Table + Repo Summary Card
    add_styled_table(
        s1, 0.72, 4.45, 7.65, 2.50,
        ['Nama Mahasiswa (Kelompok 3)', 'NPM / NIM', 'Peran QA'],
        [
            ['Fikri Adam', '4523215001', 'Pemilik Aplikasi & Test Lead'],
            ['Havyzulhaq Aulia', '4523215002', 'Bug / Defect Management'],
            ['Audrey Rizki Khafila Wijaksono', '4523210025', 'Test Eng. (Black-Box & Defect)'],
            ['Aldi Deriansyah', '4523215005', 'System Test, UAT & Usability'],
            ['Arjuna Satria', '4523210021', 'Automation & White-Box Eng.'],
        ],
        [3.10, 1.55, 3.00], font_size=9.5
    )

    add_panel(s1, 8.60, 4.45, 4.15, 2.50, 'Ringkasan Integritas & Bukti', [
        ('Afiliasi: ', 'TI — Universitas Pancasila 2026'),
        ('CI 2 Fase: ', '1638ec1 (Fail) -> fa7e01c (Pass)'),
        ('Cloud CI: ', 'GitHub Actions Success (46s)'),
        ('Defect Density: ', '12 Bug / 4,221 LOC = 2.84/KLOC'),
        ('Protokol Asli: ', 'Instrumen UAT/SUS siap lapangan'),
    ], TEAL, font_size=10)

    # ================= SLIDE 2: SYSTEM OVERVIEW =================
    s2 = new_slide(prs, 'Arsitektur Sistem & Dekomposisi 3 Modul Uji (11 Endpoints)',
                   'Pengujian terisolasi di Local Staging http://127.0.0.1:3100 (STAGING_OFFLINE_MOCK=1) sesuai etika non-produksi', 2, 'MODUL SISTEM')

    add_panel(s2, 0.55, 1.40, 3.92, 3.45, 'Modul 1: Auth, Sesi & PWA UI', [
        ('GET /api/health: ', 'Liveness & active routes'),
        ('POST /api/auth/register: ', 'EP/BVA nama & pass'),
        ('POST /api/auth/login: ', 'HMAC JWT Bearer token'),
        ('GET /api/auth/profile: ', 'Guard 401 & RBAC 403'),
        ('UI Hygiene: ', 'Password mask, Settings & WA (BUG-03, 06, 09)'),
    ], SKY, font_size=10.5)

    add_panel(s2, 4.70, 1.40, 3.92, 3.45, 'Modul 2: AI SMC, Sinyal & Proxy', [
        ('POST /api/smc/analyze: ', 'Swing, BOS, CHoCH, OB'),
        ('GET /api/signal: ', 'MT5 Bridge XAUUSD & BTC'),
        ('GET /api/proxy: ', 'Whitelist ticker & SSRF guard'),
        ('State Cooldown: ', '10 ticks x 5s + saveState'),
        ('UI Guard: ', 'BTC progress bar & [] guard (BUG-01,02,05,07,08)'),
    ], TEAL, font_size=10.5)

    add_panel(s2, 8.85, 1.40, 3.93, 3.45, 'Modul 3: Risk, Pivot & Macro', [
        ('POST /api/risk/calculate: ', 'XAU, BTC & Forex lot'),
        ('Guard Risiko: ', 'Tolak >100% & clamp micro $10 -> 0.01'),
        ('GET /api/market/pivot: ', 'P, R1/R2, S1/S2 & Low<=High'),
        ('GET /api/calendar: ', 'GDP 4.3% SELL, PPI, PCE 0.3%'),
        ('TWA & Guard: ', 'assetlinks.json & 405 guard (BUG-04,10,11,12)'),
    ], GOLD, font_size=10.5)

    add_panel(s2, 0.55, 5.05, 5.95, 1.78, 'In-Scope Pengujian (Tercakup Penuh)', [
        ('Basis Kode Inti: ', '4.221 LOC teraudit across 17 berkas inti & 4 modul domain src/core/*.js'),
        ('Jenis Verifikasi: ', 'Unit White-Box (Vitest), API & CSV DDT (Newman), Black-Box (50), Perf & Security'),
    ], TEAL, font_size=10.5)

    add_panel(s2, 6.82, 5.05, 5.96, 1.78, 'Out-of-Scope & Batasan Etika', [
        ('Dilarang Tembak Produksi: ', 'Tidak melakukan load test ke Vercel publik maupun akun live broker MT5'),
        ('Privasi & Kredensial: ', 'Akun staging hanya *.local dummy tanpa API key atau password pribadi'),
    ], ROSE, font_size=10.5)

    # ================= SLIDE 3: TEST PLAN & RISK MATRIX =================
    s3 = new_slide(prs, 'Test Plan (ISO/IEC/IEEE 29119-3) & Matriks Analisis Risiko',
                   'Prioritisasi pengujian berbasis Probability x Impact dari risiko finansial dan keamanan trader', 3, 'TEST PLAN')

    add_styled_table(
        s3, 0.55, 1.40, 7.65, 5.42,
        ['ID', 'Area Risiko', 'Skor', 'Mitigasi & Cakupan Uji'],
        [
            ['RSK-01', 'Harga entry MT5 usang ($2,658 vs $3,569)', '25 CRIT', 'UT-NEWS-05, BB-31, API 02.1 (BUG-01 Fixed)'],
            ['RSK-02', 'Risiko >100% & micro $10 tercetak "0.00"', '20 HIGH', 'UT-RISK-03/04, CSV DDT, BB-45/46 (BUG-04 Fixed)'],
            ['RSK-03', 'Kompleksitas logika SMC (V(G)=15)', '20 HIGH', '100% Branch Coverage & Decision Table 8 Rule'],
            ['RSK-04', 'Proxy SSRF & crash tvData.data=[]', '16 HIGH', 'Whitelist ticker + SEC-03 HTTP 400 + Null Guard'],
            ['RSK-05', 'Pivot terima parameter ilegal Low > High', '12 MED', 'UT-SMC-10, BB-40, API 02.8 HTTP 400 (BUG-11)'],
            ['RSK-06', 'Bypass JWT / method ilegal POST & DELETE', '12 MED', 'Auth Guard 401/403 & Method 405 (BUG-10)'],
            ['RSK-07', 'Cooldown 2s vs 5s & selisih Core PCE UI', '12 MED', 'State Transition saveState() & #cell-fc-pce 0.3%'],
        ],
        [0.85, 2.75, 0.95, 3.10], font_size=9.5, badge_col=2
    )

    add_panel(s3, 8.42, 1.40, 4.36, 2.85, 'Kriteria Masuk & Keluar (Exit)', [
        ('Unit Test: ', 'Pass Rate 100%, Statement & Branch >= 70%'),
        ('API & CI: ', '>=8 endpoint, >=30 assert, Run 1 Fail -> Run 2 Pass'),
        ('Defect: ', 'Severity Critical/Major 100% Closed via retest'),
        ('Lapangan: ', '5 penguji UAT bertanda tangan & 10 SUS asli'),
    ], SKY, font_size=10.5)

    add_panel(s3, 8.42, 4.45, 4.36, 2.37, 'Struktur Peran Tim QA (Kelompok 3)', [
        ('Test Lead (Fikri): ', 'Test Plan, arsitektur, koordinasi bug & laporan'),
        ('Defect & Black-Box (Havyzulhaq & Audrey): ', 'Defect Log, 50 TC & RTM'),
        ('System, UAT & SUS (Aldi): ', '12 UAT end-to-end & 10 SUS'),
        ('Automation & White-Box (Arjuna): ', 'CFG V(G), Vitest, Newman & CI'),
    ], GOLD, font_size=9.8)

    # ================= SLIDE 4: ROI AUTOMATION =================
    s4 = new_slide(prs, 'Strategi Piramida & Break-Even ROI Otomasi (Pertemuan 5)',
                   'Otomatisasi Vitest + Newman mencapai titik impas (Break-Even Point) sebelum rilis ke-4', 4, 'STRATEGI & ROI')

    add_framed_image(s4, CHARTS / 'chart_roi_otomasi.png', 0.55, 1.40, 7.85, 5.42, 'Kurva Biaya Kumulatif: Regresi Manual vs Otomasi (12 Siklus Rilis)', TEAL)

    add_kpi_tile(s4, 8.62, 1.40, 2.00, 1.35, '3,76', 'Titik Impas', 'Siklus ke-3,76 (<4)', TEAL)
    add_kpi_tile(s4, 10.78, 1.40, 2.00, 1.35, '> 35 Jam', 'Net Penghematan', 'Pada 12 siklus CI', GOLD)

    add_panel(s4, 8.62, 2.95, 4.16, 3.87, 'Parameter Kalkulasi Ekonomi', [
        ('Manual Regression: ', '4,5 jam/siklus (54 jam / 12 rilis)'),
        ('Investasi Setup: ', '16 jam sekali penyiapan suite'),
        ('Biaya Eksekusi CI: ', '~0,25 jam/push otomatis'),
        ('Rumus BEP: ', '16 / (4,5 - 0,25) = 3,76 siklus'),
        ('Piramida Pengujian: ', '29 Unit (cepat) -> 37 API Req -> UAT selektif'),
    ], SKY, font_size=10.5)

    # ================= SLIDE 5: BLACK-BOX & RTM =================
    s5 = new_slide(prs, 'Pengujian Black-Box (50 Kasus) & Requirement Traceability Matrix',
                   'EP, BVA, State Transition & 8-Rule Decision Table AI SMC memetakan 100% dari REQ-01..REQ-15', 5, 'BLACK-BOX & RTM')

    add_panel(s5, 0.55, 1.40, 5.65, 2.65, 'EP & BVA Boundary Verification', [
        ('Password Auth: ', '7 (400), 8 (201), 20 (201), 21 (400) via CSV DDT'),
        ('Risk Calculator: ', '0% (400), 100% (200), 150% (400 — BUG-04a)'),
        ('Micro Account $10: ', 'Auto clamp ke 0.01 lot + warning (BUG-04b)'),
        ('Pivot & SMC Min: ', 'Low > High (400 — BUG-11); Candle 4 vs >= 5'),
    ], SKY, font_size=10.5)

    add_panel(s5, 0.55, 4.22, 5.65, 2.60, 'State Transition Cooldown & Hasil RTM', [
        ('Alur Status: ', 'WAITING -> ACTIVE -> COOLDOWN (10x5s) -> WAITING'),
        ('Persistensi UI: ', 'saveState() dieksekusi di app.js saat tick=0 (BUG-02)'),
        ('Cakupan RTM: ', '15/15 Requirements (REQ-01..15) teruji penuh'),
        ('Run 1 -> Run 2: ', f'{bb_r1}/50 PASS (16 Fail) -> {bb_r2}/50 PASS (100%)'),
    ], TEAL, font_size=10.5)

    add_styled_table(
        s5, 6.40, 1.40, 6.38, 5.42,
        ['Rule', 'Pola Swing & Kondisi Harga', 'Sinyal & Skor'],
        [
            ['R1', 'HH=T, HL=T & livePrice > lastSH', 'BOS BULLISH BUY (90% + OB)'],
            ['R2', 'HH=T, HL=T & livePrice <= lastSH', 'Wait BOS BUY (70%)'],
            ['R3', 'LL=T, LH=T & livePrice < lastSL', 'BOS BEARISH SELL (90% + OB)'],
            ['R4', 'LL=T, LH=T & livePrice >= lastSL', 'Wait BOS SELL (70%)'],
            ['R5', 'HH=T & LL=T (Swing melebar)', 'VOLATILE / NETRAL (50%)'],
            ['R6', 'HL=T & LH=T (Konsolidasi)', 'SIDEWAYS / WAIT (55%)'],
            ['R7', 'HH=T, HL=F & price < prevSL', 'CHoCH_BEAR SELL (85%)'],
            ['R8', 'LL=T, LH=F & price > prevSH', 'CHoCH_BULL BUY (85%)'],
        ],
        [0.65, 3.05, 2.68], font_size=9.5, badge_col=2
    )

    # ================= SLIDE 6: WHITE-BOX CFG =================
    s6 = new_slide(prs, 'Pengujian White-Box: Control Flow Graph & Kompleksitas V(G)',
                   'Identitas McCabe V(G) = E - N + 2 = P + 1 pada 5 fungsi domain kritis (Ambang Romeo, S.T.: V(G) <= 10)', 6, 'WHITE-BOX CFG')

    add_framed_image(s6, CHARTS / 'cfg_analyze_smc.png', 0.55, 1.40, 4.35, 5.42, 'CFG analyzeSMC() — V(G) = 15 (100% Branch)', GOLD)
    add_framed_image(s6, CHARTS / 'cfg_calculate_risk.png', 5.05, 1.40, 3.15, 5.42, 'CFG calculateRiskParams() — V(G) = 6', TEAL)

    add_styled_table(
        s6, 8.38, 1.40, 4.40, 3.35,
        ['Fungsi Core JS', 'N / E / P', 'V(G)', 'Status [<=10]'],
        [
            ['analyzeSMC()', '30 / 43 / 14', '15', 'MELEBIHI (>10)'],
            ['calculatePivotPoints()', '16 / 21 / 6', '7', 'AMAN (<=10)'],
            ['validateRegistration()', '14 / 18 / 5', '6', 'AMAN (<=10)'],
            ['calculateRiskParams()', '14 / 18 / 5', '6', 'AMAN (<=10)'],
            ['evaluateNewsRelease()', '9 / 11 / 3', '4', 'AMAN (<=10)'],
        ],
        [1.55, 0.95, 0.60, 1.30], font_size=9.0, badge_col=3
    )

    add_panel(s6, 8.38, 4.92, 4.40, 1.90, 'Temuan Kritis White-Box', [
        ('Refaktorisasi: ', 'analyzeSMC() memiliki V(G)=15 > 10 (kandidat pemecahan modular)'),
        ('Verifikasi: ', '11 unit test tetap menutup 100% Statement & 100% Branch smc.js'),
    ], GOLD, font_size=10)

    # ================= SLIDE 7: VITEST & V8 COVERAGE =================
    s7 = new_slide(prs, f'Unit Test Vitest ({vit_pass}/{vit_tot} PASS) & V8 Code Coverage ({stmts}%)',
                   'Bukti langsung instrumen V8 Coverage melampaui syarat minimal >= 70% setelah perbaikan komit fa7e01c', 7, 'UNIT & COVERAGE')

    add_framed_image(s7, SHOTS / '04_report_vitest_coverage.png', 0.55, 1.40, 7.75, 5.42, 'Tangkapan Layar Laporan Asli Vitest v3.2.7 + V8 Coverage HTML', TEAL, light_canvas=False)

    add_kpi_tile(s7, 8.50, 1.40, 2.05, 1.30, f'{stmts}%', 'Statements', '491 / 495 lines', TEAL)
    add_kpi_tile(s7, 10.73, 1.40, 2.05, 1.30, f'{branches}%', 'Branches', f'Funcs {funcs}%', SKY)

    add_styled_table(
        s7, 8.50, 2.88, 4.28, 2.60,
        ['Modul Core', 'Stmt %', 'Branch %', 'Unit'],
        [
            ['src/core/smc.js', '100%', '100%', '11 PASS'],
            ['src/core/risk.js', '100%', '100%', '5 PASS'],
            ['src/core/auth.js', '97.64%', '95.45%', '8 PASS'],
            ['src/core/news.js', '100%', '56.66%*', '5 PASS'],
        ],
        [1.50, 0.85, 0.98, 0.95], font_size=9.0, badge_col=3
    )

    add_panel(s7, 8.50, 5.62, 4.28, 1.20, 'Catatan Cabang news.js', [
        ('*56.66% Branches: ', 'Berasal dari percabangan pengikatan DOM browser di luar runtime Node.js'),
    ], GOLD, font_size=9.5)

    # ================= SLIDE 8: NEWMAN API AUTOMATION =================
    s8 = new_slide(prs, f'Otomatisasi API Postman / Newman ({api_tot}/{api_tot} Assertions PASS)',
                   f'11 REST Endpoints, Ajv JSON Schema, Bearer JWT Request Chaining & CSV Data-Driven 8 Iterasi', 8, 'API & CSV DDT')

    add_kpi_tile(s8, 0.55, 1.40, 2.15, 1.28, f'{api_tot}/{api_tot}', 'Assertions Lulus', '0 Failed Post-Fix', TEAL)
    add_kpi_tile(s8, 2.86, 1.40, 2.15, 1.28, f'{api_f_avg} ms', 'Avg Modul 01-03', f'DDT avg {api_d_avg} ms', SKY)

    add_panel(s8, 0.55, 2.86, 4.46, 3.96, 'Arsitektur Collection & CSV DDT', [
        ('Folder 01-03 (21 Req): ', '47 assertions positive & negative cases'),
        ('Request Chaining: ', 'Simpan authToken JWT dari /login ke /profile'),
        ('JSON Schema Ajv: ', 'Validasi tipe field /health, /login, /signal, /smc'),
        ('Folder 04 DDT (16 Req): ', 'Baca 8 baris ep_bva_dataset.csv (28 asserts)'),
        ('SLA & Security API: ', 'Respons < 500 ms & Method 405 enforcement'),
    ], SKY, font_size=10.5)

    add_framed_image(s8, SHOTS / '06_report_newman_run2_passed.png', 5.20, 1.40, 7.58, 5.42, 'Laporan Newman HTML Extra — Run 2 Verified (47/47 Functional + 28/28 CSV DDT)', TEAL)

    # ================= SLIDE 9: GITHUB ACTIONS CI =================
    s9 = new_slide(prs, 'Continuous Integration & GitHub Actions Cloud (Success 46s)',
                   'Transisi deterministik: Commit Baseline 1638ec1 (13 Gagal) -> Fix 12 Bug fa7e01c -> Push Cloud cc82339', 9, 'GITHUB CI/CD')

    add_framed_image(s9, CHARTS / 'chart_ci_comparison.png', 0.55, 1.40, 5.95, 4.05, 'Bukti Lokal CI: Run 1 Failed (1638ec1) vs Run 2 Passed (fa7e01c)', SKY)
    add_framed_image(s9, SHOTS / '08_github_actions_ci_passed.png', 6.68, 1.40, 6.10, 4.05, 'Bukti Live GitHub Actions Cloud (Fikriadam38/smarttrade-zone-signal-qa)', TEAL)

    add_panel(s9, 0.55, 5.62, 12.23, 1.22, 'Status Pipeline Aktif Online (.github/workflows/ci.yml)', [
        ('Repository Publik: ', 'https://github.com/Fikriadam38/smarttrade-zone-signal-qa (Branch main, 11+ commits)'),
        ('Eksekusi Cloud Run #1: ', 'Unit Tests & Coverage (18s) -> Automated API Newman (17s) | Total 46s | Status: Success | Artifacts: 2'),
    ], TEAL, font_size=10.5)

    # ================= SLIDE 10: DEFECT MANAGEMENT =================
    s10 = new_slide(prs, 'Manajemen Defect (12 Bug Nyata Closed) & Defect Density',
                    'Temuan murni dari audit & Run 1 tanpa rekayasa; Defect Density terukur = 2,84 Bugs / KLOC (4.221 LOC)', 10, 'DEFECT & METRIK')

    add_framed_image(s10, CHARTS / 'chart_defect_severity.png', 0.55, 1.40, 6.55, 4.00, 'Distribusi 12 Bug Riil per Severity & Modul Fungsional', GOLD)

    add_kpi_tile(s10, 0.55, 5.56, 2.08, 1.26, '12', 'Total Bug Nyata', '100% Closed/Verified', TEAL)
    add_kpi_tile(s10, 2.78, 5.56, 2.08, 1.26, '2.84', 'Bugs / KLOC', 'Basis 4.221 LOC', SKY)
    add_kpi_tile(s10, 5.01, 5.56, 2.09, 1.26, '1 / 7 / 4', 'Crit / Maj / Min', '8.3% / 58.3% / 33.3%', GOLD)

    add_styled_table(
        s10, 7.28, 1.40, 5.50, 5.42,
        ['Bug ID', 'Akar Masalah Utama', 'Sev'],
        [
            ['BUG-01', 'Harga XAU MT5 usang ($2,658 -> $3,569.40)', 'CRIT'],
            ['BUG-02', 'Cooldown *2s (bukan 5s) + hilang saveState()', 'MAJ'],
            ['BUG-04', 'Risk >100% lolos & micro $10 jadi "0.00"', 'MAJ'],
            ['BUG-05', '/api/proxy tanpa whitelist SSRF & guard', 'MAJ'],
            ['BUG-06', 'Input password login unmasked & lolos 1 char', 'MAJ'],
            ['BUG-08/11', 'Null array tvData & Pivot terima Low > High', 'MAJ'],
            ['BUG-10', 'Endpoint read-only tanpa guard HTTP 405', 'MAJ'],
            ['BUG-03,07,09,12', 'Duplikasi listener, bar BTC, WA & PCE 0.3%', 'MIN'],
        ],
        [1.15, 3.60, 0.75], font_size=9.0, badge_col=2
    )

    # ================= SLIDE 11: UAT/SUS PROTOCOL & FIXED UI =================
    s11 = new_slide(prs, 'Protokol Validasi Pengguna (UAT & SUS) & Bukti Perbaikan UI',
                    'Menjaga integritas akademik mutlak: NOL data fiktif, instrumen kolektor & rumus siap eksekusi lapangan', 11, 'UAT / SUS & UI')

    add_panel(s11, 0.55, 1.40, 5.85, 5.42, 'Instrumen Siap Lapangan (Tanpa Rekayasa)', [
        ('12 Skenario End-to-End: ', 'UAT-01..UAT-12 mencakup 7 faktor usabilitas Romeo, S.T.'),
        ('10 Butir Kuesioner SUS: ', 'Skala Likert 1-5 Brooke (1996) + interpretasi Bangor >= 68'),
        ('Form Kolektor Digital: ', 'tools/uat-sus-collector.html hitung otomatis & export CSV'),
        ('Rekap Excel Auto-Formula: ', 'Rekap_UAT_dan_SUS_Asli.xlsx siap terima skor asli'),
        ('Berita Acara Fisik/PDF: ', 'Berita_Acara_UAT_Siap_Tanda_Tangan.pdf (5 penguji)'),
        ('Status Jujur Saat Ini: ', 'Kolom penguji sengaja kosong menanti uji pengguna nyata'),
    ], TEAL, font_size=10.5)

    add_framed_image(s11, SHOTS / '01_ui_login_bug06_fixed.png', 6.60, 1.40, 6.18, 2.62, 'UI Staging Fix (BUG-06): Password type="password" & Validasi 8-20 Char', SKY, light_canvas=False)
    add_framed_image(s11, SHOTS / '03_ui_analysis_bug04_bug12_fixed.png', 6.60, 4.18, 6.18, 2.64, 'UI Fix (BUG-04 & BUG-12): Micro Clamp 0.01 Lot & Core PCE +0.3%', GOLD, light_canvas=False)

    # ================= SLIDE 12: BONUS PERF/SEC & LIVE DEMO =================
    s12 = new_slide(prs, 'Bonus (+5 Poin): Benchmark Performa, Keamanan & Panduan Demo',
                    f'Beban 1.500 Request Paralel ({p_rps} req/s, P95 = {p_p95} ms) & Baseline Keamanan 5/5 PASS', 12, 'BONUS & DEMO')

    add_framed_image(s12, CHARTS / 'chart_coverage_and_perf.png', 0.55, 1.40, 7.25, 3.65, f'Profil Cakupan V8 & Latensi 1.500 HTTP Req (20 VUs x 15 iterasi)', TEAL)

    add_kpi_tile(s12, 8.00, 1.40, 2.30, 1.18, f'{p_rps} rps', f'Avg {p_avg} ms', f'P95 = {p_p95} ms (<200)', TEAL)
    add_kpi_tile(s12, 10.48, 1.40, 2.30, 1.18, '5 / 5', 'Security PASS', '0% Error (1.500 Req)', SKY)

    add_panel(s12, 8.00, 2.74, 4.78, 2.31, 'Baseline Security Checks (SEC-01..05)', [
        ('SEC-01 / 02: ', 'Auth tanpa JWT 401 & Mutasi Ilegal 405'),
        ('SEC-03: ', 'Blokir SSRF & ticker liar /api/proxy (400)'),
        ('SEC-04 / 05: ', 'Error tanpa stack trace & header CORS strict'),
    ], GOLD, font_size=10)

    add_panel(s12, 0.55, 5.20, 12.23, 1.62, 'Alur Live Demo UAS (10 Menit Eksekusi + 5 Menit Tanya Jawab Anggota)', [
        ('Tahap 1 — Unit & Coverage: ', 'Jalankan npm test & npm run test:coverage -> tunjukkan 29/29 PASS dan 99.19% Stmts'),
        ('Tahap 2 — API & GitHub CI: ', 'Jalankan npm run test:api (75/75 Newman) + buka Fikriadam38/smarttrade-zone-signal-qa/actions'),
        ('Tahap 3 — App & Artefak: ', 'Jalankan npm start -> uji UI Staging BUG-06/BUG-04 & tunjukkan Excel, Test Report, Artikel PVAL'),
    ], SKY, font_size=10, numbered=False)

    out_pptx = PKG / '08_Slide_Demo_UAS_Kelompok 3.pptx'
    try:
        prs.save(str(out_pptx))
        print('Saved Executive PPTX:', out_pptx)
    except PermissionError:
        fb = PKG / '_UPDATE_SIAP_TIMPA'
        fb.mkdir(parents=True, exist_ok=True)
        out_pptx = fb / out_pptx.name
        prs.save(str(out_pptx))
        print('LOCKED -> Saved fallback PPTX:', out_pptx)

    # Convert PPTX -> PDF identically if LibreOffice is present (PowerPoint COM handled via export_pptx_to_pdf.ps1)
    out_pdf = PKG / '08_Slide_Demo_UAS_Kelompok 3.pdf'
    soffice = shutil.which('soffice') or shutil.which('libreoffice')
    if soffice:
        subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', str(PKG), str(out_pptx)], check=True)
        print('Converted PPTX -> PDF via LibreOffice:', out_pdf)
    else:
        print('READY_FOR_PPT_COM_EXPORT:', out_pptx)
    return out_pptx


if __name__ == '__main__':
    build_slides()

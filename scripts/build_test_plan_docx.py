"""Membuat versi Word (.docx) yang dapat diedit penuh dari Deliverable 2:
02_Test_Plan_dan_Risk_Analysis.docx agar identik rapi dengan 02_Test_Plan_dan_Risk_Analysis.pdf."""

from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / 'UAS-PDV-Kelompok 3'
CHARTS = ROOT / 'reports' / 'charts'

FONT = 'Arial'
NAVY_HEX = '0F172A'
LIGHT_HEX = 'F8FAFC'
BORDER_HEX = 'CBD5E1'
NAVY_RGB = RGBColor(15, 23, 42)
BLUE_RGB = RGBColor(30, 58, 138)
SLATE_RGB = RGBColor(51, 65, 85)
BODY_RGB = RGBColor(30, 41, 59)
AMBER_RGB = RGBColor(146, 64, 14)


def set_font(obj, name=FONT):
    obj.font.name = name
    el = obj.element if hasattr(obj, 'element') else obj._element
    rpr = el.get_or_add_rPr() if hasattr(el, 'get_or_add_rPr') else el.rPr
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for att in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rfonts.set(qn(att), name)


def add_field(p, instr, cached='1'):
    run = p.add_run()
    run.font.size = Pt(8)
    run.font.color.rgb = SLATE_RGB
    set_font(run)
    for kind, txt in (('begin', None), (None, instr), ('separate', None), (None, cached), ('end', None)):
        if kind:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), kind)
            run._r.append(el)
        elif txt == instr:
            it = OxmlElement('w:instrText')
            it.set(qn('xml:space'), 'preserve')
            it.text = f' {instr} '
            run._r.append(it)
        else:
            t = OxmlElement('w:t')
            t.text = cached
            run._r.append(t)


def add_p_border(paragraph, side, color_hex=BORDER_HEX, sz='6'):
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    el = OxmlElement(f'w:{side}')
    el.set(qn('w:val'), 'single')
    el.set(qn('w:sz'), sz)
    el.set(qn('w:space'), '4')
    el.set(qn('w:color'), color_hex)
    pbdr.append(el)
    ppr.append(pbdr)


def setup_header_footer(section, doc_label='Deliverable 2: Test Plan (ISO 29119-3)'):
    usable_w = Cm(21.0 - 1.6 - 1.6)
    section.header_distance = Cm(0.8)
    section.footer_distance = Cm(0.8)

    hp = section.header.paragraphs[0]
    hp.style.paragraph_format.tab_stops.clear_all()
    hp.paragraph_format.tab_stops.clear_all()
    hp.paragraph_format.tab_stops.add_tab_stop(usable_w, WD_ALIGN_PARAGRAPH.RIGHT)
    hp.paragraph_format.space_after = Pt(2)
    add_p_border(hp, 'bottom')
    r1 = hp.add_run(f'{doc_label}\tSmartTrade Zone Signal — UAS PDV')
    r1.font.size = Pt(8)
    r1.font.color.rgb = SLATE_RGB
    set_font(r1)

    fp = section.footer.paragraphs[0]
    fp.style.paragraph_format.tab_stops.clear_all()
    fp.paragraph_format.tab_stops.clear_all()
    fp.paragraph_format.tab_stops.add_tab_stop(usable_w, WD_ALIGN_PARAGRAPH.RIGHT)
    fp.paragraph_format.space_before = Pt(2)
    add_p_border(fp, 'top')
    rf1 = fp.add_run('Lingkungan Uji: Staging Local (http://127.0.0.1:3100) | Universitas Pancasila 2026\tHalaman ')
    rf1.font.size = Pt(8)
    rf1.font.color.rgb = SLATE_RGB
    set_font(rf1)
    add_field(fp, 'PAGE', '1')


def add_para(doc, runs, size=9.2, align=WD_ALIGN_PARAGRAPH.LEFT, before=0, after=5, bold=False, color=BODY_RGB, page_break=False, keep_with_next=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.25
    pf.page_break_before = page_break
    pf.keep_with_next = keep_with_next
    if isinstance(runs, str):
        runs = [(runs, bold, False, None)]
    for txt, is_b, is_i, font_name in runs:
        r = p.add_run(txt)
        r.bold = is_b
        r.italic = is_i
        r.font.size = Pt(size)
        r.font.color.rgb = color
        set_font(r, font_name or FONT)
    return p


def add_h1(doc, text, before=10, page_break=False):
    return add_para(
        doc, [(text, True, False, None)],
        size=12.5, before=before, after=5, color=BLUE_RGB,
        page_break=page_break, keep_with_next=True
    )


def shade_cell(cell, hex_fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_fill)
    tcpr.append(shd)


def set_cell_borders(cell, hex_color=BORDER_HEX, sz='4'):
    tcpr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for side in ('top', 'bottom', 'left', 'right'):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), sz)
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), hex_color)
        borders.append(el)
    tcpr.append(borders)


def set_cell_margins(cell, top=65, bottom=65, left=85, right=85):
    tcpr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement('w:tcMar')
    for side, v in (('top', top), ('bottom', bottom), ('left', left), ('right', right)):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:w'), str(v))
        el.set(qn('w:type'), 'dxa')
        mar.append(el)
    tcpr.append(mar)


def add_table(doc, data, col_widths_cm, zebra=True, highlight_col=None):
    tbl = doc.add_table(rows=len(data), cols=len(data[0]))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    for r_i, row in enumerate(data):
        tr = tbl.rows[r_i]
        trpr = tr._tr.get_or_add_trPr()
        trpr.append(OxmlElement('w:cantSplit'))
        if r_i == 0:
            th = OxmlElement('w:tblHeader')
            th.set(qn('w:val'), 'true')
            trpr.append(th)

        for c_i, val in enumerate(row):
            c = tr.cells[c_i]
            c.width = Cm(col_widths_cm[c_i])
            set_cell_borders(c)
            set_cell_margins(c)
            txt = str(val)

            bg = None
            t_color = BODY_RGB
            is_bold = (r_i == 0 or c_i == 0)
            if r_i == 0:
                bg = NAVY_HEX
                t_color = RGBColor(255, 255, 255)
            elif highlight_col is not None and c_i == highlight_col:
                up = txt.upper()
                is_bold = True
                if 'CRITICAL' in up:
                    bg = 'FEE2E2'
                    t_color = RGBColor(153, 27, 27)
                elif 'HIGH' in up:
                    bg = 'FEF3C7'
                    t_color = RGBColor(146, 64, 14)
                elif 'MEDIUM' in up:
                    bg = 'EFF6FF'
                    t_color = RGBColor(30, 64, 175)
                else:
                    bg = 'F1F5F9'
            elif zebra and r_i % 2 == 0:
                bg = LIGHT_HEX

            if bg:
                shade_cell(c, bg)

            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(txt)
            r.bold = is_bold
            r.font.size = Pt(8.3 if r_i == 0 else 8.0)
            r.font.color.rgb = NAVY_RGB if (r_i > 0 and c_i == 0) else t_color
            set_font(r)
    return tbl


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(1.6), Cm(1.6)
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.7)
    setup_header_footer(sec)

    normal = doc.styles['Normal']
    set_font(normal)
    normal.font.size = Pt(9.2)
    normal.font.color.rgb = BODY_RGB

    # Title + Subtitle
    add_para(doc, [('DOKUMEN RENCANA PENGUJIAN & ANALISIS RISIKO', True, False, None)],
             size=17, before=0, after=4, color=NAVY_RGB, keep_with_next=True)
    add_para(doc, [('Pengujian dan Validasi Sistem Pendukung Keputusan Sinyal Trading Real-Time Berbasis Smart Money Concepts — '
                    'Rencana Pengujian & Analisis Risiko (ISO/IEC/IEEE 29119-3), Aplikasi "SmartTrade Zone Signal"', False, False, None)],
             size=10, before=0, after=8, color=SLATE_RGB)

    meta = [
        ['Atribut Dokumen', 'Detail Resmi'],
        ['Identitas Sistem Uji', 'SmartTrade Zone Signal v2.1.0 (PWA Trading Decision Support & MetaTrader 5 EA Bridge)'],
        ['Mata Kuliah & Proyek', 'Proyek Besar UAS — Pengujian dan Validasi Perangkat Lunak Terintegrasi (Kelompok 3)'],
        ['Tim Penyusun Kelompok', 'Fikri Adam (4523215001), Havyzulhaq Aulia (4523215002), Audrey Rizki Khafila Wijaksono (4523210025), Aldi Deriansyah (4523215005), Arjuna Satria (4523210021) — Teknik Informatika, Universitas Pancasila (2026)'],
        ['Lingkungan Pengujian', 'Local Staging Server (http://127.0.0.1:3100, STAGING_OFFLINE_MOCK=1) — Tanpa Menyentuh Produksi'],
        ['Baseline & Verifikasi CI', 'Commit Pre-Fix 1638ec1 (Run 1 Failed) -> Commit Post-Fix fa7e01c (Run 2 Passed 100%)'],
    ]
    add_table(doc, meta, [4.8, 13.0], zebra=True)

    # 1. Scope
    add_h1(doc, '1. Tujuan dan Ruang Lingkup Pengujian (Scope)', before=12)
    add_para(doc, [
        ('Dokumen Test Plan ini merumuskan strategi, ruang lingkup, analisis risiko, jadwal STLC, kriteria masuk/keluar, serta alokasi peran tim QA untuk memastikan aplikasi ', False, False, None),
        ('SmartTrade Zone Signal', True, False, None),
        (' andal sebelum rilis. Mengacu pada panduan kuliah ', False, False, None),
        ('Pengujian & Validasi Pertemuan 1-2', False, True, None),
        (' dan ', False, False, None),
        ('Testing & Implementasi Sistem (Romeo, S.T.)', False, True, None),
        (', pengujian tidak hanya memverifikasi kebenaran komputasi algoritma AI Smart Money Concepts (SMC) dan manajemen risiko modal trader, tetapi juga memvalidasi ketahanan API REST terhadap input cacat serta kegunaan oleh pengguna nyata.', False, False, None),
    ], after=6)

    scope_tbl = [
        ['Kategori Ruang Lingkup', 'Modul / Komponen Tercakup', 'Justifikasi Pengujian'],
        ['In-Scope (Modul 1)', 'Autentikasi Staging, Validasi Registrasi (EP/BVA), JWT Profile Guard (401/403), Pengaturan Preferensi & Bantuan Support UI (/api/health, /api/auth/*)', 'Keamanan sesi trader & konsistensi validasi akun pada PWA lintas browser.'],
        ['In-Scope (Modul 2)', 'Engine AI Smart Money Concepts (BOS, CHoCH, Order Block), Cooldown State Timer, Market Feed Proxy, Signal UI & MT5 Bridge (/api/signal, /api/smc/analyze, /api/proxy)', 'Logika inti penentu keputusan sinyal BUY/SELL XAUUSD & BTCUSD. Kesalahan logika berdampak langsung pada keputusan transaksi.'],
        ['In-Scope (Modul 3)', 'Pivot Point Harian, Kalkulator Money Management Lot & Risiko, Sinkronisasi Kalender Ekonomi (GDP 4.3%, PPI, PCE), TWA AssetLinks (/api/risk/calculate, /api/market/pivot, /api/calendar)', 'Kesalahan perhitungan lot atau pembacaan berita berisiko menyebabkan over-leverage pada akun trader.'],
        ['In-Scope (Otomatisasi & CI)', 'Vitest Unit Testing + V8 Coverage (>=70%), Newman Automated API (75 assertions + CSV DDT), GitHub Actions CI, Performance Load Benchmark (Bonus), & UAT/SUS', 'Memenuhi standar pengujian terintegrasi otomatis dengan bukti gagal-perbaiki-lulus di Git CI.'],
        ['Out-of-Scope', 'Eksekusi Order Akun Riil Broker MetaTrader 5 Live, Stress Test pada Domain Produksi Vercel Publik, Payment Gateway (Tidak Ada di Sistem)', 'Etika QA melarang uji beban/destruktif di lingkungan produksi maupun dana riil pengguna.'],
    ]
    add_table(doc, scope_tbl, [3.6, 7.8, 6.4], zebra=True)

    # 2. Risk Analysis (Page 2)
    add_h1(doc, '2. Analisis Risiko per Fitur (Risk-Based Testing Matrix)', before=0, page_break=True)
    add_para(doc, [
        ('Penentuan prioritas pengujian didasarkan pada perkalian skor Kemungkinan Kegagalan (Probability: 1-5) dan Dampak Bisnis/Finansial (Impact: 1-5) sesuai prinsip ', False, False, None),
        ('Risk-Based Testing', False, True, None),
        (' pada ', False, False, None),
        ('Strategi Testing', False, True, None),
        (':', False, False, None),
    ], after=5)

    risk_tbl = [
        ['ID Risiko', 'Fitur / Area Uji', 'Dampak Jika Gagal', 'Prob (1-5)', 'Imp (1-5)', 'Skor & Tingkat', 'Strategi Mitigasi & Test Terkait'],
        ['RSK-01', 'Harga Sinyal MT5 (/api/signal)', 'EA MT5 mengeksekusi harga basi ($2,658 vs $3,569), slip/reject order', '5', '5', '25 (CRITICAL)', 'API JSON Schema + Range Assert >$3000 + Unit Test UT-NEWS-05 (BUG-01 terungkap).'],
        ['RSK-02', 'Kalkulator Lot & Risiko (/api/risk/calculate)', 'Lot "0.00" pada akun kecil atau risiko >100% meledakkan margin', '4', '5', '20 (HIGH)', 'BVA Min/Max + Negative Test 150% & Micro-lot $10 (UT-RISK-01..05, BUG-04).'],
        ['RSK-03', 'Logika SMC BOS/CHoCH (analyzeSMC)', 'Arah sinyal BUY/SELL salah pada fase konsolidasi atau reverse', '4', '5', '20 (HIGH)', 'CFG White-Box V(G)=15, Decision Table 8 aturan, 100% Branch Coverage (UT-SMC-01..08).'],
        ['RSK-04', 'Feed Proxy TradingView (/api/proxy)', 'SSRF / ticker sembarang tembus atau crash TypeError saat data kosong', '4', '4', '16 (HIGH)', 'Ticker Whitelist 400, SEC-03 Probe, Null-Array Guard app.js (BUG-05, BUG-08).'],
        ['RSK-05', 'Kalkulasi Pivot Point (/api/market/pivot)', 'Nilai Support/Resistance terbalik bila Low > High', '3', '4', '12 (MEDIUM)', 'CFG V(G)=7 + Negative API & Unit Test low > high (UT-SMC-10, BUG-11).'],
        ['RSK-06', 'Auth, Token JWT & Method HTTP Enforcement', 'Bypass autentikasi 401/403, mutasi endpoint GET via POST/DELETE', '3', '4', '12 (MEDIUM)', 'Chained Bearer Token Newman, RBAC 403, Guard 405 Method (BUG-06, BUG-10).'],
        ['RSK-07', 'Cooldown Timer & Data Kalender PCE/GDP', 'User tertipu estimasi cooldown 20s padahal 50s; selisih forecast PCE', '4', '3', '12 (MEDIUM)', 'State Transition Testing + Sync Check UI vs API (BUG-02, BUG-12).'],
        ['RSK-08', 'Layout Kartu UI, Settings & SW Lifecycle', 'Progress bar BTC rusak, preferensi hilang, timer DOMContentLoaded ganda', '3', '2', '6 (LOW)', 'Inspeksi DOM Lintas Halaman + Regression Screenshot Staging (BUG-03, BUG-07, BUG-09).'],
    ]
    add_table(doc, risk_tbl, [1.5, 3.3, 4.1, 1.3, 1.3, 2.2, 4.1], zebra=True, highlight_col=5)

    # 3. Testing Strategy & ROI
    add_h1(doc, '3. Strategi Pengujian & Analisis ROI Otomasi (Pertemuan 5)', before=12)
    add_para(doc, [
        ('Mengadopsi kerangka ', False, False, None),
        ('V-Model & Piramida Pengujian', True, False, None),
        (' serta analisis ', False, False, None),
        ('ROI Otomasi vs Manual', True, False, None),
        (' (Materi Kuliah ', False, False, None),
        ('Pertemuan 5 - PVal', False, True, None),
        ('), tim menyusun proporsi upaya bertingkat: (1) ', False, False, None),
        ('Unit & White-Box Layer (Dasar Piramida)', True, False, None),
        (' menggunakan Vitest + V8 Coverage langsung pada logika bisnis murni ', False, False, None),
        ('src/core/*.js', False, False, 'Courier New'),
        ('; (2) ', False, False, None),
        ('API & Integration Layer (Tengah)', True, False, None),
        (' menggunakan Newman CLI dengan request chaining & dataset CSV; serta (3) ', False, False, None),
        ('System, Usability & UAT Layer (Puncak)', True, False, None),
        (' menggunakan uji eksploratori browser dan kuesioner responden nyata.', False, False, None),
    ], after=5)

    add_para(doc, [
        ('Secara ekonomis, uji regresi manual penuh terhadap 50 skenario UI/API dan 8 variasi CSV memakan ', False, False, None),
        ('4,5 jam-orang per siklus', True, False, None),
        ('. Pengembangan suite otomatis Vitest + Newman membutuhkan investasi awal ', False, False, None),
        ('16 jam', True, False, None),
        (' dengan biaya eksekusi ulang hanya ', False, False, None),
        ('0,25 jam per push CI', True, False, None),
        ('. Dengan rumus ', False, False, None),
        ('Break-Even Cycles = Biaya Setup / (Biaya Manual - Biaya Otomatis) = 16 / (4,5 - 0,25) = 3,76 siklus', False, True, None),
        (', otomatisasi telah menghasilkan ROI bersih positif mulai siklus regresi ke-4 dan menghemat lebih dari ', False, False, None),
        ('35 jam kerja', True, False, None),
        (' dalam 12 rilis CI.', False, False, None),
    ], after=6)

    chart_roi = CHARTS / 'chart_roi_otomasi.png'
    if chart_roi.exists():
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.add_run().add_picture(str(chart_roi), width=Cm(14.8))

    # 4. Entry & Exit Criteria
    add_h1(doc, '4. Kriteria Masuk, Penangguhan, dan Keluar (Entry & Exit Criteria)', before=0, page_break=True)
    crit_tbl = [
        ['Fase / Gerbang Mutu', 'Entry Criteria (Syarat Mulai)', 'Suspension / Resumption', 'Exit Criteria (Syarat Lulus)'],
        ['Unit & White-Box Testing', 'Fungsi domain diekstrak ke ESM modul murni; Vitest & @vitest/coverage-v8 terpasang.', 'Tangguhkan bila syntax/module resolution error memblokir seluruh test runner; lanjutkan setelah build hijau.', '29/29 unit test PASS (100%); Statement & Branch Coverage >= 70%; seluruh fungsi V(G) memiliki basis path test.'],
        ['Automated API & CI', 'Server staging local 127.0.0.1:3100 aktif pada mode offline-safe (STAGING_OFFLINE_MOCK=1).', 'Tangguhkan bila port staging gagal bind atau health endpoint 500; ulangi setelah lingkungan bersih.', '>= 8 endpoint & >= 30 assertions tereksekusi; Run 1 mengungkap bug asli & Run 2 lulus 100% (0 failed) di CI.'],
        ['System, UAT & SUS', 'Seluruh bug Critical & Major (BUG-01..12) pada Run 2 berstatus Fixed & Verified.', 'Tangguhkan UAT jika tester menemukan blocker crash baru di UI; resume setelah hotfix terverifikasi.', 'Minimal 5 penguji UAT nyata menyelesaikan 12 skenario & >= 10 responden SUS mengisi data asli tanpa rekayasa.'],
    ]
    add_table(doc, crit_tbl, [3.2, 4.8, 4.9, 4.9], zebra=True)

    # 5. Environment & Team Roles
    add_h1(doc, '5. Kebutuhan Lingkungan, Perangkat Uji, dan Alokasi Peran QA', before=12)
    env_tbl = [
        ['Komponen', 'Spesifikasi Konfigurasi Lingkungan Staging'],
        ['Runtime & Server Staging', 'Node.js v20+ (ESM), server/staging-server.js pada http://127.0.0.1:3100, STAGING_OFFLINE_MOCK=1'],
        ['Test Automation Stack', 'Vitest v3.2.7 + V8 Coverage, Newman v6.2.1 + htmlextra Reporter + Ajv JSON Schema Validator'],
        ['CI/CD & Performance', 'GitHub Actions (.github/workflows/ci.yml), Script tests/perf/k6-load-test.js & Node Concurrent Runner'],
        ['Peramban & Kolektor Lapangan', 'Desktop Chromium/Edge, Firefox (verifikasi BUG-06), serta tools/uat-sus-collector.html untuk data asli'],
    ]
    add_table(doc, env_tbl, [4.6, 13.2], zebra=True)

    add_para(doc, [(' ', False, False, None)], size=4, after=4)

    role_tbl = [
        ['Peran Tim QA', 'Penanggung Jawab Tim', 'Tanggung Jawab Utama dalam Proyek UAS'],
        ['Pemilik Aplikasi & Test Lead', 'Fikri Adam (4523215001)', 'Penyusunan Test Plan ISO 29119-3, arsitektur SmartTrade, koordinasi perbaikan bug & Laporan Akhir.'],
        ['Bug / Defect Management', 'Havyzulhaq Aulia (4523215002)', 'Mencatat bug, menetapkan severity & priority, memantau perbaikan developer, dan retesting pasca-fix via Defect_Tracker_SmartTrade.xlsx & GitHub.'],
        ['Test Engineer (Black-Box & Defect)', 'Audrey Rizki Khafila Wijaksono (4523210025)', 'Merancang 50 test case EP/BVA/Decision Table/State Transition, RTM 15 kebutuhan, serta verifikasi bug (BUG-01..12).'],
        ['System Test, UAT & Usability', 'Aldi Deriansyah (4523215005)', 'Menyusun skenario UAT end-to-end, Berita Acara UAT 5 pengguna, kuesioner SUS 10 responden beserta perhitungan skor & interpretasi.'],
        ['Automation & White-Box Engineer', 'Arjuna Satria (4523210021)', 'Analisis White-Box (5 CFG & V(G)), 29 Vitest unit tests (99,19% coverage), Postman/Newman (75 assertions + CSV DDT), & GitHub Actions CI.'],
    ]
    add_table(doc, role_tbl, [4.2, 4.4, 9.2], zebra=True)

    # 6. Timeline
    add_h1(doc, '6. Jadwal Pelaksanaan Pengujian Terintegrasi (STLC Timeline)', before=0, page_break=True)
    sched_tbl = [
        ['Tahap STLC', 'Aktivitas Utama', 'Deliverable Output', 'Target / Status'],
        ['Fase 1: Requirement & Risk Analysis', 'Audit codebase app.js, index.html, api/*; pemetaan 15 Requirements & 8 Risk Items.', 'Risk Matrix & RTM Draft', 'Selesai (Terverifikasi)'],
        ['Fase 2: Test Planning & Environment', 'Penyusunan Test Plan ISO 29119-3, inisialisasi staging server offline-safe & package QA.', '02_Test_Plan_dan_Risk_Analysis.docx/.pdf', 'Selesai'],
        ['Fase 3: Test Case & White-Box Design', 'Desain 50 Black-Box cases, 5 CFG V(G), 29 Vitest unit tests, Postman collection & CSV.', '03_Test_Case_RTM_Eksekusi.xlsx', 'Selesai'],
        ['Fase 4: Baseline CI Run 1 (Defect Discovery)', 'Commit baseline pre-fix (1638ec1); eksekusi Vitest (5 Fail) & Newman (8 Assertion Fail).', 'Log Run 1 Failed & 12 Bug Reports', 'Selesai (Terbukti Fail)'],
        ['Fase 5: Bug Fixing & CI Run 2 (Verification)', 'Perbaikan menyeluruh BUG-01..BUG-12; Commit fa7e01c; retest 100% Pass & Load/Sec Bonus.', '05_HTML_Reports & 06_Defect_Tracker', 'Selesai (100% Pass)'],
        ['Fase 6: Field UAT, SUS Asli & Demo', 'Pengisian lapangan oleh 5 penguji UAT & 10 responden SUS nyata, tanda tangan & presentasi UAS.', '07_Data_UAT_SUS & 08_Slide_Demo', 'Siap Eksekusi Lapangan'],
    ]
    add_table(doc, sched_tbl, [3.6, 5.9, 5.3, 3.0], zebra=True)

    add_para(doc, [
        ('Catatan Persetujuan Rencana Pengujian: ', True, False, None),
        ('Dokumen Test Plan ini disahkan sebagai pedoman resmi pengujian pada lingkungan staging. Pengujian langsung ke server produksi maupun pemalsuan data responden lapangan dilarang keras.', True, False, None),
    ], size=8.6, before=10, after=0, color=AMBER_RGB)

    out_docx = PKG / '02_Test_Plan_dan_Risk_Analysis.docx'
    try:
        doc.save(str(out_docx))
        print('Saved Word Test Plan:', out_docx)
        return out_docx
    except PermissionError:
        fb = PKG / '_UPDATE_SIAP_TIMPA'
        fb.mkdir(parents=True, exist_ok=True)
        fb_docx = fb / out_docx.name
        doc.save(str(fb_docx))
        print('LOCKED -> Saved fallback Word Test Plan:', fb_docx)
        return fb_docx


if __name__ == '__main__':
    main()

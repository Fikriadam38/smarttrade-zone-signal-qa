import json
import subprocess
import shutil
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas as rl_canvas

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / 'UAS-PDV-Kelompok'
CHARTS = ROOT / 'reports' / 'charts'
SHOTS = PKG / '06_Bug_Report_dan_Bukti' / 'screenshots'
PERF = json.loads((ROOT / 'reports' / 'perf' / 'perf-security-summary.json').read_text(encoding='utf-8'))
PERF_RPS = PERF['performance']['throughputRps']
PERF_AVG = PERF['performance']['overall']['avgMs']
PERF_P95 = PERF['performance']['overall']['p95Ms']

BG_DARK = RGBColor(15, 23, 42)
CARD_BG = RGBColor(30, 41, 59)
ACCENT_TEAL = RGBColor(16, 185, 129)
ACCENT_BLUE = RGBColor(56, 189, 248)
ACCENT_GOLD = RGBColor(245, 158, 11)
TEXT_WHITE = RGBColor(248, 250, 252)
TEXT_MUTED = RGBColor(148, 163, 184)


def new_slide(prs, title_text, subtitle_text, slide_num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK

    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_TEAL
    bar.line.fill.background()

    # Header text
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(11.5), Inches(0.95))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = TEXT_WHITE
    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.size = Pt(13)
        p2.font.color.rgb = ACCENT_BLUE

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(12.1), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f'SmartTrade Zone Signal — Proyek Besar UAS PDV (Universitas Pancasila 2026)   |   Slide {slide_num} / 12'
    fp.font.size = Pt(10)
    fp.font.color.rgb = TEXT_MUTED
    return slide


def add_card(slide, left, top, w, h, heading, bullets, accent=ACCENT_TEAL, bullet_size=12):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = CARD_BG
    box.line.color.rgb = accent
    box.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.14), Inches(w - 0.4), Inches(h - 0.25))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.size = Pt(14.5)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(4 if bullet_size < 12 else 6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f'• {b}'
        p.font.size = Pt(bullet_size)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(2 if bullet_size < 12 else 4)


def add_picture_fit(slide, img_path, left, top, max_w, max_h):
    if not img_path.exists():
        return
    from PIL import Image as PILImage
    with PILImage.open(img_path) as im:
        iw, ih = im.size
    ratio = ih / iw
    w = max_w
    h = w * ratio
    if h > max_h:
        h = max_h
        w = h / ratio
    slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), width=Inches(w), height=Inches(h))


def build_slides():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Cover
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    s1.background.fill.solid()
    s1.background.fill.fore_color.rgb = BG_DARK
    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT_TEAL
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.2), Inches(11.6), Inches(3.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = 'PROYEK BESAR UAS — PENGUJIAN & VALIDASI PERANGKAT LUNAK TERINTEGRASI'
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = ACCENT_TEAL
    p1 = tf.add_paragraph()
    p1.text = 'PENGUJIAN DAN VALIDASI SISTEM PENDUKUNG KEPUTUSAN SINYAL TRADING REAL-TIME BERBASIS SMART MONEY CONCEPTS'
    p1.font.size = Pt(26)
    p1.font.bold = True
    p1.font.color.rgb = TEXT_WHITE
    p1.space_before = Pt(12)
    p2 = tf.add_paragraph()
    p2.text = 'AI Smart Money Concepts XAUUSD/BTCUSD PWA, REST API Staging (11 Endpoints) & MetaTrader 5 Auto-Entry Bridge'
    p2.font.size = Pt(17)
    p2.font.color.rgb = ACCENT_BLUE
    p2.space_before = Pt(12)

    add_card(s1, 0.6, 4.35, 4.75, 2.45, 'Identitas Kelompok ([No Kelompok])', [
        'Fikri Adam (4523215001) — Owner & Test Lead',
        'Havyzulhaq Aulia (4523215002)',
        'Audrey Rizki Khafila Wijaksono (4523210025)',
        'Aldi Deriansyah (4523215005)',
        'Arjuna Satria (4523210021)',
        'Teknik Informatika — Universitas Pancasila (2026)'
    ], ACCENT_BLUE, bullet_size=10)
    add_card(s1, 5.55, 4.35, 3.6, 2.45, 'Cakupan Pengujian Real', [
        '3 Modul & 11 REST Endpoints',
        '50 Black-Box + 15 RTM',
        '29 Unit (99.19% Stmt) + 75 API Asserts'
    ], ACCENT_TEAL)
    add_card(s1, 9.35, 4.35, 3.4, 2.45, 'Jejak CI & Bonus (+5)', [
        'Fail (1638ec1) -> Pass (fa7e01c)',
        '12 Bug Riil Fixed & Verified',
        f'Perf {PERF_RPS} req/s | Sec 5/5 Pass'
    ], ACCENT_GOLD)

    # Slide 2: System Overview & 3 Modules
    s2 = new_slide(prs, 'Arsitektur Sistem & Dekomposisi 3 Modul Uji', 'Lingkungan Pengujian: Local Staging http://127.0.0.1:3100 (Offline-Safe Mock, Tanpa Menyentuh Produksi)', 2)
    add_card(s2, 0.6, 1.5, 3.85, 5.1, 'Modul 1: Auth, Sesi & PWA UI', [
        'GET /api/health (status & route count)',
        'POST /api/auth/register (EP & BVA rules)',
        'POST /api/auth/login (HMAC JWT chaining)',
        'GET /api/auth/profile (401 & RBAC 403)',
        'Frontend login masking, settings persist & WhatsApp link'
    ], ACCENT_BLUE)
    add_card(s2, 4.75, 1.5, 3.85, 5.1, 'Modul 2: AI SMC, Sinyal & Proxy', [
        'POST /api/smc/analyze (BOS, CHoCH, OB)',
        'GET /api/signal (MT5 Bridge XAU/BTC)',
        'GET /api/proxy (TradingView ticker guard)',
        'State Machine Cooldown 5 detik per siklus',
        'Layout konsisten #btc-card & #xau-card'
    ], ACCENT_TEAL)
    add_card(s2, 8.9, 1.5, 3.85, 5.1, 'Modul 3: Risk, Pivot & News', [
        'POST /api/risk/calculate (XAU/BTC/FX)',
        'Guard risk >100% & micro-lot clamp 0.01',
        'GET /api/market/pivot (R1/R2/S1/S2)',
        'GET /api/calendar (GDP 4.3% SELL, PPI, PCE)',
        'GET /.well-known/assetlinks.json & Edukasi'
    ], ACCENT_GOLD)

    # Slide 3: Test Plan & Risk Matrix
    s3 = new_slide(prs, 'Test Plan (ISO/IEC/IEEE 29119-3) & Analisis Risiko', 'Prioritas pengujian berbasis Probability x Impact dari dampak finansial dan teknis', 3)
    add_card(s3, 0.6, 1.5, 5.9, 5.1, 'Top Risk Items (Skor Tertinggi)', [
        'RSK-01 [25 - CRITICAL]: Harga sinyal MT5 usang ($2,658 vs $3,569)',
        'RSK-02 [20 - HIGH]: Risiko >100% & lot $10 = "0.00"',
        'RSK-03 [20 - HIGH]: Kompleksitas AI SMC (V(G)=15, 15 basis path)',
        'RSK-04 [16 - HIGH]: Proxy SSRF / crash null array tvData.data',
        'RSK-05..07 [12 - MED]: Pivot Low>High, Guard 405, Timer Cooldown'
    ], ACCENT_GOLD)
    add_card(s3, 6.8, 1.5, 5.9, 5.1, 'Entry, Exit & Peran Tim QA', [
        'Entry: Staging aktif offline-safe + fungsi inti di src/core/',
        'Exit Unit: 100% Pass & Stmt/Branch Coverage >= 70%',
        'Exit API/CI: >=8 endpoint, >=30 assert, Run 1 Fail -> Run 2 Pass',
        'Exit UAT/SUS: >=5 user UAT bertanda tangan & >=10 SUS asli',
        'Peran: Test Lead, Test Engineer (BB/UAT), Automation Eng (WB/CI)'
    ], ACCENT_BLUE)

    # Slide 4: Strategi Testing & ROI Otomasi
    s4 = new_slide(prs, 'Strategi Piramida & Analisis ROI Otomasi Testing', 'Mengacu Materi Kuliah Pertemuan 5: Break-Even pada siklus regresi ke-3,8', 4)
    add_picture_fit(s4, CHARTS / 'chart_roi_otomasi.png', 0.6, 1.5, 7.6, 5.1)
    add_card(s4, 8.5, 1.5, 4.2, 5.1, 'Kalkulasi ROI Otomasi', [
        'Regresi Manual: 4.5 jam/siklus x 12 = 54 jam',
        'Setup Vitest + Newman: 16 jam (sekali)',
        'Biaya per Run CI: ~0.25 jam/siklus',
        'Break-Even: 16 / (4.5 - 0.25) = 3.76 siklus',
        'Net Hemat (12 rilis): ~35 jam-orang'
    ], ACCENT_TEAL)

    # Slide 5: Black-Box & RTM
    s5 = new_slide(prs, 'Pengujian Black-Box (50 Cases) & Traceability Matrix', 'Teknik EP, BVA, 8-Rule Decision Table SMC & State Transition WAITING -> ACTIVE -> COOLDOWN', 5)
    add_card(s5, 0.6, 1.5, 6.0, 2.5, 'Equivalence Partitioning & BVA', [
        'Password: 7 (400), 8 (201), 20 (201), 21 (400) via CSV DDT',
        'Risk %: 0 (400), 100 (200), 150 (400 - BUG-04a Fix)',
        'Candle SMC: 4 (422), 5 (200); Micro Balance $10 -> 0.01 lot'
    ], ACCENT_BLUE)
    add_card(s5, 0.6, 4.2, 6.0, 2.5, 'State Transition Cooldown & RTM', [
        'WAITING -> ACTIVE -> COOLDOWN (10 ticks x 5s = 50s) -> WAITING',
        '15 Requirements (REQ-01..15) terpetakan 100% ke BB/UT/API/UAT',
        'Run 1: 34/50 PASS (16 temuan) -> Run 2: 50/50 PASS (100%)'
    ], ACCENT_TEAL)
    add_card(s5, 6.9, 1.5, 5.8, 5.2, 'Decision Table Logika AI SMC (8 Aturan)', [
        'R1: HH & HL & price > lastSH -> BOS BULLISH BUY (90% + OB)',
        'R2: HH & HL & price <= lastSH -> Wait BOS BUY (70%)',
        'R3: LL & LH & price < lastSL -> BOS BEARISH SELL (90% + OB)',
        'R4: LL & LH & price >= lastSL -> Wait BOS SELL (70%)',
        'R5: HH & LL -> VOLATILE (50%) | R6: HL & LH -> SIDEWAYS (55%)',
        'R7: CHoCH_BEAR SELL (85%) | R8: CHoCH_BULL BUY (85%)'
    ], ACCENT_GOLD)

    # Slide 6: White-Box CFG
    s6 = new_slide(prs, 'Pengujian White-Box & Control Flow Graph (5 Fungsi Kritis)', 'Verifikasi identik V(G) = E - N + 2 = P + 1 across Auth, Risk, Pivot, SMC, dan News', 6)
    add_picture_fit(s6, CHARTS / 'cfg_analyze_smc.png', 0.6, 1.45, 5.6, 5.3)
    add_picture_fit(s6, CHARTS / 'cfg_calculate_risk.png', 6.4, 1.45, 3.6, 5.3)
    add_card(s6, 10.2, 1.45, 2.55, 5.3, 'Rekap V(G)', [
        'analyzeSMC: N=30, E=43, P=14 -> V(G)=15',
        'calculatePivotPoints: N=16, E=21, P=6 -> V(G)=7',
        'validateReg: N=14, E=18, P=5 -> V(G)=6',
        'calculateRisk: N=14, E=18, P=5 -> V(G)=6',
        'evaluateNews: N=9, E=11, P=3 -> V(G)=4'
    ], ACCENT_TEAL)

    # Slide 7: Unit Testing & Coverage
    s7 = new_slide(prs, 'Hasil Unit Test Vitest (29/29 PASS) & V8 Code Coverage', 'Seluruh metrik coverage melampaui target minimum 70% tanpa menonaktifkan test', 7)
    add_picture_fit(s7, CHARTS / 'chart_coverage_and_perf.png', 0.6, 1.5, 8.2, 4.9)
    add_card(s7, 9.0, 1.5, 3.75, 4.9, 'Metrik Coverage V8 Riil', [
        'All Files Statements: 99.19%',
        'All Files Branches: 90.19%',
        'All Files Functions: 100.0%',
        'risk.js & smc.js: 100% / 100%',
        'auth.js: 97.64% / 95.45%',
        '29/29 Unit Tests PASS (0 Fail)'
    ], ACCENT_TEAL)

    # Slide 8: Automated API Testing (Newman)
    s8 = new_slide(prs, 'Otomatisasi API Postman/Newman (75/75 Assertions PASS)', '11 Endpoints, JSON Schema Ajv, Bearer Token Request Chaining, & 8-Row CSV Data-Driven', 8)
    add_card(s8, 0.6, 1.5, 4.2, 5.1, 'Arsitektur Collection & CSV DDT', [
        'Folder 01-03: 21 requests, 47 assertions (avg 3 ms)',
        'Chaining: Token JWT /login -> Header /profile',
        'JSON Schema: /health, /login, /signal, /smc',
        'Folder 04 DDT: ep_bva_dataset.csv (8 iterasi x 2 EP)',
        'Total Gabungan: 37 requests, 75 assertions'
    ], ACCENT_BLUE)
    add_picture_fit(s8, SHOTS / '06_report_newman_run2_passed.png', 5.0, 1.5, 7.7, 5.1)

    # Slide 9: CI Run 1 Failed -> Run 2 Passed
    s9 = new_slide(prs, 'GitHub Actions CI: Bukti Otentik Fail -> Fix -> Pass', 'Commit baseline 1638ec1 menangkap 13 kegagalan riil lalu terverifikasi 100% pass pada fa7e01c', 9)
    add_picture_fit(s9, CHARTS / 'chart_ci_comparison.png', 0.6, 1.5, 7.8, 5.0)
    add_card(s9, 8.6, 1.5, 4.1, 5.0, 'Riwayat Git & Pipeline', [
        'Workflow: .github/workflows/ci.yml',
        'Run 1 (1638ec1): 5 Unit Fail + 6 API Fail + 2 DDT Fail',
        'Bug Terungkap: BUG-01, 02, 04, 05, 10, 11',
        'Run 2 (fa7e01c): 29/29 Unit + 75/75 API = 0 Fail',
        'Bukti HTML & log tersimpan lengkap'
    ], ACCENT_TEAL)

    # Slide 10: Bug Tracker & Metrics
    s10 = new_slide(prs, 'Manajemen Defect (12 Bug Riil Closed) & Metrik Kualitas', 'Audit kode & CI Run 1 mengungkap 12 bug otentik; Defect Density = 2.84 Bugs/KLOC', 10)
    add_picture_fit(s10, CHARTS / 'chart_defect_severity.png', 0.6, 1.5, 7.6, 4.9)
    add_card(s10, 8.4, 1.5, 4.35, 4.9, 'Sorotan Bug Utama (Closed)', [
        'BUG-01 (Critical): XAU $2,658 -> $3,569.40',
        'BUG-04 (Major): Risk >100% & $10 lot 0.00 -> 0.01',
        'BUG-02/11 (Major): Cooldown *5s & Low>High 400',
        'BUG-05/10 (Major): Proxy whitelist & HTTP 405',
        'BUG-06/07/08/09/12: UI Password, BTC Bar, Guard & PCE 0.3%'
    ], ACCENT_GOLD)

    # Slide 11: Field UAT & SUS Integrity Protocol
    s11 = new_slide(prs, 'Protokol Pengumpulan Data Asli UAT (5 User) & SUS (10 Resp)', 'Menjaga kejujuran akademik mutlak: NOL data fiktif, seluruh instrumen & rumus siap lapangan', 11)
    add_card(s11, 0.6, 1.5, 5.9, 5.0, 'Instrumen Siap Pakai (Tanpa Rekayasa)', [
        '12 Skenario End-to-End (UAT-01..UAT-12) + 7 Faktor Romeo, S.T.',
        '10 Pernyataan Resmi SUS (Brooke, 1996) Skala Likert 1-5',
        'HTML Collector (tools/uat-sus-collector.html) ekspor langsung CSV',
        'Excel Auto-Formula (Rekap_UAT_dan_SUS_Asli.xlsx)',
        'Berita Acara UAT & Kuesioner PDF siap tanda tangan fisik'
    ], ACCENT_TEAL)
    add_picture_fit(s11, SHOTS / '01_ui_login_bug06_fixed.png', 6.8, 1.5, 5.9, 4.9)

    # Slide 12: Bonus Performance, Security & Demo Plan
    s12 = new_slide(prs, 'Bonus (+5 Poin): Load Test, Security Baseline & Demo Plan', f'1,500 Request Konkuren ({PERF_RPS} req/s, p95 = {PERF_P95} ms) & 5/5 Guard Keamanan Staging', 12)
    add_card(s12, 0.6, 1.5, 5.9, 5.0, 'Hasil Bonus & Keamanan Staging', [
        'Load Benchmark (20 VUs x 15 x 5 endpoints): 1,500 reqs, 0% Error',
        f'Throughput: {PERF_RPS} req/s | Avg: {PERF_AVG} ms | P95: {PERF_P95} ms (<200ms)',
        'SEC-01..05 PASS: Auth 401, Method 405, Proxy SSRF 400, SQLi Guard',
        'Lampiran Transparansi AI disertakan pada Bab 10 Laporan'
    ], ACCENT_BLUE)
    add_card(s12, 6.8, 1.5, 5.9, 5.0, 'Skenario Live Demo UAS (Saat Presentasi)', [
        '1. Jalankan npm test & npm run test:coverage (29/29 hijau)',
        '2. Jalankan npm run test:api (Newman + CSV DDT + htmlextra)',
        '3. Tunjukkan UI Staging: Login validation (BUG-06) & Risk $10 (BUG-04)',
        '4. Tunjukkan Git log 1638ec1 vs fa7e01c & Berita Acara UAT/SUS asli'
    ], ACCENT_GOLD)

    out_pptx = PKG / '08_Slide_Demo_UAS.pptx'
    prs.save(str(out_pptx))
    print('Saved PPTX:', out_pptx)

    # Also build companion crisp 12-slide PDF directly via ReportLab (in case LibreOffice isn't installed)
    soffice = shutil.which('soffice') or shutil.which('libreoffice')
    out_pdf = PKG / '08_Slide_Demo_UAS.pdf'
    if soffice:
        subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', str(PKG), str(out_pptx)], check=True)
        print('Converted PPTX -> PDF via LibreOffice:', out_pdf)
    else:
        build_companion_slides_pdf(out_pdf)


def build_companion_slides_pdf(out_pdf):
    pagesize = landscape(A4)
    w, h = pagesize
    c = rl_canvas.Canvas(str(out_pdf), pagesize=pagesize)

    slides_content = [
        ('1. Pengujian & Validasi SPK Sinyal Trading Real-Time Berbasis SMC',
         'SmartTrade Zone Signal v2.1.0 — AI DSS XAUUSD/BTCUSD PWA, 11 REST Endpoints & MT5 Bridge',
         ['Kelompok [No Kelompok] (TI Univ. Pancasila 2026): Fikri Adam (4523215001) & Havyzulhaq Aulia (4523215002)',
          'Anggota: Audrey Rizki Khafila Wijaksono (4523210025), Aldi Deriansyah (4523215005), Arjuna Satria (4523210021)',
          'Cakupan: 3 Modul Utama | 50 Black-Box + 15 RTM | 5 Fungsi CFG | 29/29 Unit PASS (99.19% Stmts)',
          'API & CI: 75/75 Newman Assertions PASS | Run 1 Fail (1638ec1) -> Run 2 Pass (fa7e01c)',
          f'Bonus: 1,500 Req Load Test ({PERF_RPS} rps, p95 {PERF_P95} ms, 0% err) & 5/5 Security Checks'], None),
        ('2. Arsitektur Sistem & Dekomposisi 3 Modul Uji (Staging Local)',
         'Seluruh pengujian berjalan terisolasi di http://127.0.0.1:3100 (STAGING_OFFLINE_MOCK=1)',
         ['Modul 1 (Auth & UI PWA): /api/health, /api/auth/register, /api/auth/login, /api/auth/profile, Settings & WA',
          'Modul 2 (AI SMC & Sinyal): /api/smc/analyze, /api/signal, /api/proxy, Cooldown 5s State Machine',
          'Modul 3 (Risk, Pivot & News): /api/risk/calculate, /api/market/pivot, /api/calendar, /.well-known/assetlinks.json'], None),
        ('3. Test Plan (ISO/IEC/IEEE 29119-3) & Matriks Analisis Risiko',
         'Prioritisasi pengujian berbasis Probability x Impact dari dampak finansial trader',
         ['RSK-01 [25 Critical]: Harga sinyal MT5 statis $2,658 vs $3,569 -> Unit & API schema guard (BUG-01)',
          'RSK-02 [20 High]: Risk >100% & micro-lot $10 tercetak "0.00" -> BVA & Clamp 0.01 (BUG-04)',
          'RSK-03 [20 High]: Logika AI SMC (V(G)=15) -> 100% Branch Coverage & Decision Table 8 Rule',
          'RSK-04..07 [12-16]: Proxy SSRF whitelist (BUG-05), Pivot Low>High (BUG-11), Cooldown (BUG-02), Method 405 (BUG-10)'], None),
        ('4. Strategi Piramida & Analisis Break-Even ROI Otomasi (Pertemuan 5)',
         'Otomatisasi Vitest + Newman mencapai titik impas (break-even) pada siklus regresi ke-3,8',
         ['Manual Regression: 4.5 jam/siklus | Automated Setup: 16 jam + 0.25 jam/run -> Net hemat >35 jam / 12 rilis'],
         CHARTS / 'chart_roi_otomasi.png'),
        ('5. Pengujian Black-Box (50 Cases: EP, BVA, Decision Table & ST) + RTM',
         'Pemetaan 100% dari REQ-01..REQ-15 ke 50 test case Black-Box (Run 1: 34/50 -> Run 2: 50/50 PASS)',
         ['EP & BVA: Password 7/8/20/21, Risk 0/100/150%, Candle <5 vs >=5, Micro balance $10 -> 0.01 lot',
          'Decision Table 8 Rules: BOS Bullish/Bearish (+ OB loop), Waiting BOS, VOLATILE, SIDEWAYS, CHoCH Bear/Bull',
          'State Transition: WAITING -> ACTIVE -> COOLDOWN (10 ticks x 5s = 50s + saveState) -> WAITING'], None),
        ('6. Pengujian White-Box & Control Flow Graph (5 Fungsi Kritis)',
         'Verifikasi identitas ganda V(G) = E - N + 2 = P + 1 pada core modules src/core/*.js',
         ['analyzeSMC(): V(G)=15 | calculatePivotPoints(): V(G)=7 | validateRegistrationInput(): V(G)=6 | calculateRiskParams(): V(G)=6'],
         CHARTS / 'cfg_analyze_smc.png'),
        ('7. Unit Test Vitest (29/29 PASS) & V8 Code Coverage (99.19% Stmts)',
         'Melampaui batas minimum 70% Statements dan Branches pada keseluruhan core engine',
         ['All Files: 99.19% Statements | 90.19% Branches | 100% Functions (risk.js & smc.js: 100%/100%)'],
         CHARTS / 'chart_coverage_and_perf.png'),
        ('8. Otomatisasi API Postman/Newman + JSON Schema + Request Chaining + CSV DDT',
         '47 Assertions Modul 01-03 (avg 3ms) + 28 Assertions Data-Driven CSV 8 Iterasi (avg 1ms) = 75/75 PASS',
         ['Request Chaining: JWT token POST /api/auth/login -> Header Authorization GET /api/auth/profile'],
         SHOTS / '06_report_newman_run2_passed.png'),
        ('9. Continuous Integration (.github/workflows/ci.yml): Fail -> Fix -> Pass',
         'Commit 1638ec1 (Run 1: 5 Unit Fail + 8 API Fail) -> Perbaikan 12 Bug -> Commit fa7e01c (Run 2: 0 Fail)',
         ['Seluruh log Run 1 Failed & Run 2 Passed beserta HTML Coverage/Newman tersimpan terarsip'],
         CHARTS / 'chart_ci_comparison.png'),
        ('10. Manajemen Defect (12 Bug Riil Closed) & Metrik Kualitas',
         'Defect Density terukur = 2.84 Bugs/KLOC (12 bug / 4,221 LOC teraudit); 100% Fixed & Verified',
         ['1 Critical (BUG-01), 7 Major (BUG-02,04,05,06,08,10,11), 4 Minor (BUG-03,07,09,12) — 100% Closed'],
         CHARTS / 'chart_defect_severity.png'),
        ('11. Protokol Data Asli UAT (5 Penguji) & SUS (10 Responden)',
         'Prinsip Etika Mutlak: NOL data fiktif; seluruh kalkulator & form cetak siap pengisian responden manusia nyata',
         ['Instrumen siap pakai: tools/uat-sus-collector.html, Rekap_UAT_dan_SUS_Asli.xlsx, Berita_Acara_UAT.pdf'],
         SHOTS / '01_ui_login_bug06_fixed.png'),
        ('12. Bonus Performance Load Test, Security Baseline & Panduan Live Demo',
         f'Load Benchmark 1,500 Requests @ 20 VUs: {PERF_RPS} req/s | 0% Error | Avg {PERF_AVG} ms | P95 {PERF_P95} ms (<200ms)',
         ['Security Scan (SEC-01..05): Auth 401, Method 405, Proxy SSRF 400, SQLi/Stack-Trace Guard, Headers — 5/5 PASS',
          'Live Demo: npm test -> npm run test:coverage -> npm run test:api -> Uji UI Staging & Git Log 1638ec1..fa7e01c'], None),
    ]

    for idx, (title, sub, bullets, img_path) in enumerate(slides_content, start=1):
        c.setFillColor(colors.HexColor('#0F172A'))
        c.rect(0, 0, w, h, stroke=0, fill=1)
        c.setFillColor(colors.HexColor('#10B981'))
        c.rect(0, h - 0.25*cm, w, 0.25*cm, stroke=0, fill=1)

        c.setFillColor(colors.white)
        c.setFont('Helvetica-Bold', 18)
        c.drawString(1.4*cm, h - 1.6*cm, title)
        c.setFillColor(colors.HexColor('#38BDF8'))
        c.setFont('Helvetica', 11.5)
        c.drawString(1.4*cm, h - 2.3*cm, sub)

        y_top = h - 3.3*cm
        for b in bullets:
            c.setFillColor(colors.HexColor('#1E293B'))
            c.roundRect(1.4*cm, y_top - 0.55*cm, w - 2.8*cm, 0.9*cm, 6, stroke=1, fill=1)
            c.setFillColor(colors.white)
            c.setFont('Helvetica', 9.5 if len(b) > 95 else 10.5)
            c.drawString(1.8*cm, y_top - 0.22*cm, f'• {b}')
            y_top -= 1.25*cm

        if img_path and img_path.exists():
            from PIL import Image as PILImage
            with PILImage.open(img_path) as im:
                iw, ih = im.size
            max_w = w - 3.6*cm
            max_h = y_top - 1.6*cm
            if max_h > 4.0*cm:
                draw_w = max_w
                draw_h = draw_w * (ih / iw)
                if draw_h > max_h:
                    draw_h = max_h
                    draw_w = draw_h * (iw / ih)
                c.drawImage(str(img_path), (w - draw_w) / 2, 1.3*cm, width=draw_w, height=draw_h)

        c.setFillColor(colors.HexColor('#94A3B8'))
        c.setFont('Helvetica', 9)
        c.drawString(1.4*cm, 0.7*cm, 'SmartTrade Zone Signal — Proyek Besar UAS Pengujian & Validasi Perangkat Lunak')
        c.drawRightString(w - 1.4*cm, 0.7*cm, f'Slide {idx} / 12')
        c.showPage()

    c.save()
    print('Saved companion PDF slides:', out_pdf)


if __name__ == '__main__':
    build_slides()

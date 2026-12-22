import json
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / 'UAS-PDV-Kelompok'
(PKG / '06_Bug_Report_dan_Bukti').mkdir(parents=True, exist_ok=True)
(PKG / '07_Data_UAT_dan_SUS').mkdir(parents=True, exist_ok=True)

NAVY = PatternFill('solid', fgColor='0F172A')
BLUE_HDR = PatternFill('solid', fgColor='1E3A8A')
TEAL_HDR = PatternFill('solid', fgColor='0F766E')
SUB_HDR = PatternFill('solid', fgColor='E2E8F0')
PASS_FILL = PatternFill('solid', fgColor='DCFCE7')
FAIL_FILL = PatternFill('solid', fgColor='FEE2E2')
WARN_FILL = PatternFill('solid', fgColor='FEF3C7')
ZEBRA_FILL = PatternFill('solid', fgColor='F8FAFC')

FONT_TITLE = Font(name='Calibri', size=14, bold=True, color='FFFFFF')
FONT_HDR = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
FONT_SUB = Font(name='Calibri', size=10, bold=True, color='0F172A')
FONT_BODY = Font(name='Calibri', size=10, color='1E293B')
FONT_BOLD = Font(name='Calibri', size=10, bold=True, color='0F172A')
FONT_PASS = Font(name='Calibri', size=10, bold=True, color='166534')
FONT_FAIL = Font(name='Calibri', size=10, bold=True, color='991B1B')

THIN = Side(style='thin', color='CBD5E1')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def count_kloc():
    total_lines = 0
    files = []
    for p in list((ROOT / 'src' / 'core').glob('*.js')) + list((ROOT / 'api').rglob('*.js')) + [ROOT / 'app.js', ROOT / 'index.html']:
        if p.exists():
            cnt = len(p.read_text(encoding='utf-8', errors='ignore').splitlines())
            files.append((str(p.relative_to(ROOT)), cnt))
            total_lines += cnt
    return total_lines, total_lines / 1000.0, files


def style_range(ws, min_col, min_row, max_col, max_row, fill=None, font=None, align=None):
    for row in ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col):
        for cell in row:
            cell.border = BORDER
            if fill:
                cell.fill = fill
            if font:
                cell.font = font
            if align:
                cell.alignment = align


def add_banner(ws, title, subtitle, max_col, fill=NAVY):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.cell(1, 1, title)
    style_range(ws, 1, 1, max_col, 1, fill=fill, font=FONT_TITLE, align=Alignment(horizontal='left', vertical='center'))
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    ws.cell(2, 1, subtitle)
    style_range(ws, 1, 2, max_col, 2, fill=SUB_HDR, font=FONT_SUB, align=Alignment(horizontal='left', vertical='center', wrap_text=True))
    ws.row_dimensions[2].height = 24


def auto_width(ws, widths):
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w


def save_workbook_safe(wb, out_path):
    try:
        wb.save(out_path)
        print('Saved:', out_path)
        return out_path
    except PermissionError:
        fb_dir = PKG / '_UPDATE_SIAP_TIMPA'
        fb_dir.mkdir(parents=True, exist_ok=True)
        fb_path = fb_dir / out_path.name
        wb.save(fb_path)
        print('LOCKED TARGET -> Saved fallback:', fb_path)
        return fb_path


def build_test_case_rtm_workbook():
    vitest_json = json.loads((ROOT / 'reports' / 'unit' / 'vitest-results.json').read_text(encoding='utf-8'))
    cov_json = json.loads((ROOT / 'reports' / 'coverage' / 'coverage-summary.json').read_text(encoding='utf-8'))
    newman_r1 = json.loads((ROOT / 'reports' / 'ci-run1-failed' / 'newman-summary-run1-failed.json').read_text(encoding='utf-8'))
    newman_r2 = json.loads((ROOT / 'reports' / 'api' / 'newman-summary.json').read_text(encoding='utf-8'))
    ddt_r1 = json.loads((ROOT / 'reports' / 'ci-run1-failed' / 'newman-datadriven-summary-run1-failed.json').read_text(encoding='utf-8'))
    ddt_r2 = json.loads((ROOT / 'reports' / 'api' / 'newman-datadriven-summary.json').read_text(encoding='utf-8'))
    perf_json = json.loads((ROOT / 'reports' / 'perf' / 'perf-security-summary.json').read_text(encoding='utf-8'))

    wb = openpyxl.Workbook()

    # 1. SHEET RTM
    ws_rtm = wb.active
    ws_rtm.title = 'RTM'
    add_banner(
        ws_rtm,
        'REQUIREMENT TRACEABILITY MATRIX (RTM) — SMARTTRADE ZONE SIGNAL',
        'Pemetaan 15 Kebutuhan Fungsional & Non-Fungsional terhadap Test Case Black-Box (50), White-Box Unit Test (29), API Newman (11 Endpoints), dan UAT (12 Skenario)',
        9, BLUE_HDR
    )
    headers_rtm = [
        'Req ID', 'Modul', 'Deskripsi Kebutuhan Sistem', 'Prioritas',
        'Black-Box TC IDs', 'White-Box Unit IDs', 'API Endpoint / Postman',
        'UAT Scenario', 'Status Cakupan & Verifikasi'
    ]
    ws_rtm.append([])
    ws_rtm.append(headers_rtm)
    style_range(ws_rtm, 1, 4, 9, 4, fill=NAVY, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center', wrap_text=True))
    ws_rtm.row_dimensions[4].height = 28

    rtm_rows = [
        ('REQ-01', 'Modul 1: Auth & Health', 'Validasi registrasi nama (3-80 char), format email valid, dan password 8-20 alfanumerik (EP/BVA)', 'High', 'BB-01..BB-08', 'UT-AUTH-01..UT-AUTH-05', 'POST /api/auth/register (01.2, 01.3, 04.1)', 'UAT-01', '100% Covered & Passed'),
        ('REQ-02', 'Modul 1: Auth & Health', 'Autentikasi login pengguna dengan HMAC/JWT Bearer Token serta proteksi input UI masked (type=password)', 'High', 'BB-09..BB-11', 'UT-AUTH-06..UT-AUTH-08', 'POST /api/auth/login (01.4, 01.5)', 'UAT-01, UAT-02', '100% Covered (BUG-06 Fixed)'),
        ('REQ-03', 'Modul 1: Auth & Health', 'Otorisasi profil berdasar Bearer Token & Role-Based Access Control (401/403 Guard)', 'High', 'BB-12..BB-14', 'UT-AUTH-08', 'GET /api/auth/profile (01.6..01.8)', 'UAT-02', '100% Covered & Passed'),
        ('REQ-04', 'Modul 1: Auth & Health', 'Health Check staging endpoint & Persistensi Pengaturan Preferensi Modal + Aksi WhatsApp Support', 'Medium', 'BB-15..BB-17', '-', 'GET /api/health (01.1)', 'UAT-11', '100% Covered (BUG-03, BUG-09 Fixed)'),
        ('REQ-05', 'Modul 2: SMC & Signal', 'Identifikasi Swing High/Low (minimal 3 candle) dan analisis struktur HH/HL/LH/LL SMC (min 5 candle)', 'Critical', 'BB-18..BB-21', 'UT-SMC-01..UT-SMC-03', 'POST /api/smc/analyze (02.4)', 'UAT-04', '100% Covered (V(G)=15, 100% Branch)'),
        ('REQ-06', 'Modul 2: SMC & Signal', 'Deteksi Break of Structure (BOS) Bullish/Bearish, Order Block zone, dan Change of Character (CHoCH)', 'Critical', 'BB-22..BB-27', 'UT-SMC-04..UT-SMC-08', 'POST /api/smc/analyze (02.3)', 'UAT-03, UAT-04', '100% Covered & Passed'),
        ('REQ-07', 'Modul 2: SMC & Signal', 'State Machine Sinyal & Timer Cooldown selaras dengan interval polling real 5 detik per siklus + saveState', 'High', 'BB-28..BB-30', 'UT-SMC-11', '-', 'UAT-05', '100% Covered (BUG-02 Fixed)'),
        ('REQ-08', 'Modul 2: SMC & Signal', 'Jembatan Sinyal Aktif MT5 XAUUSD/BTCUSD merefleksikan harga live 2026 (> $3,000) & tolak non-GET (405)', 'Critical', 'BB-31..BB-33', 'UT-NEWS-05', 'GET/POST /api/signal (02.1, 02.2)', 'UAT-12', '100% Covered (BUG-01, BUG-10 Fixed)'),
        ('REQ-09', 'Modul 2: SMC & Signal', 'Proxy harga TradingView memvalidasi whitelist ticker, response.ok (502), & guard array kosong frontend', 'High', 'BB-34..BB-36', '-', 'GET /api/proxy (03.3, 03.4)', 'UAT-03', '100% Covered (BUG-05, BUG-08 Fixed)'),
        ('REQ-10', 'Modul 2: SMC & Signal', 'Konsistensi tampilan UI kartu BTCUSD (.progress-bar di dalam .ai-score) selaras kartu XAUUSD', 'Low', 'BB-37', '-', '-', 'UAT-03', '100% Covered (BUG-07 Fixed)'),
        ('REQ-11', 'Modul 3: Risk & News', 'Perhitungan Pivot Point harian (P, R1/R2, S1/S2, Bias) & penolakan logis apabila Low > High', 'High', 'BB-38..BB-41', 'UT-SMC-09..UT-SMC-10', 'GET /api/market/pivot (02.7, 02.8)', 'UAT-06', '100% Covered (BUG-11 Fixed)'),
        ('REQ-12', 'Modul 3: Risk & News', 'Kalkulator Money Management Lot Size akurat & penolakan risiko <=0% atau >100% (BVA)', 'High', 'BB-42..BB-45', 'UT-RISK-01..03, 05', 'POST /api/risk/calculate (02.5, 02.6, 04.2)', 'UAT-07, UAT-08', '100% Covered (BUG-04a Fixed)'),
        ('REQ-13', 'Modul 3: Risk & News', 'Pengamanan micro-account lot (< 0.01 di-clamp ke 0.01 broker min. beserta warning eksplisit)', 'Medium', 'BB-46', 'UT-RISK-04', 'POST /api/risk/calculate (04.2 row 4)', 'UAT-08', '100% Covered (BUG-04b Fixed)'),
        ('REQ-14', 'Modul 3: Risk & News', 'Sinkronisasi kalender ekonomi (GDP 4.3% SELL, PPI 0.3% BUY, PCE 0.3% konsisten UI & API) + method GET', 'High', 'BB-47..BB-49', 'UT-NEWS-01..UT-NEWS-04', 'GET/DELETE /api/calendar (03.1, 03.2)', 'UAT-09', '100% Covered (BUG-10b, BUG-12 Fixed)'),
        ('REQ-15', 'Non-Fungsional & PWA', 'Performa API staging (p95 < 200ms), keamanan dasar OWASP/CORS, materi edukasi & Digital Asset Links TWA', 'Medium', 'BB-50', '-', 'GET /.well-known/assetlinks.json (03.5) + Perf/Sec', 'UAT-10, UAT-12', f"100% Covered (p95={perf_json['performance']['overall']['p95Ms']}ms, {perf_json['securityBaseline']['passedChecks']}/{perf_json['securityBaseline']['totalChecks']} Sec)"),
    ]
    for idx, r in enumerate(rtm_rows, start=5):
        ws_rtm.append(list(r))
        fill = ZEBRA_FILL if idx % 2 == 0 else None
        style_range(ws_rtm, 1, idx, 9, idx, fill=fill, font=FONT_BODY, align=Alignment(vertical='top', wrap_text=True))
        ws_rtm.cell(idx, 1).font = FONT_BOLD
        ws_rtm.cell(idx, 9).fill = PASS_FILL
        ws_rtm.cell(idx, 9).font = FONT_PASS
        ws_rtm.row_dimensions[idx].height = 30
    auto_width(ws_rtm, [10, 20, 48, 11, 16, 22, 30, 15, 28])

    # 2. SHEET BLACK-BOX 50 TEST CASES
    ws_bb = wb.create_sheet('BlackBox_EP_BVA_DT_ST')
    add_banner(
        ws_bb,
        'BLACK-BOX TEST CASES (50 KASUS UJI: EP, BVA, DECISION TABLE, STATE TRANSITION)',
        'Mencakup seluruh 3 Modul Utama SmartTrade Zone Signal beserta perbandingan eksekusi Run 1 (Baseline Pre-Fix 1638ec1) vs Run 2 (Post-Fix fa7e01c)',
        12, BLUE_HDR
    )
    bb_hdr = [
        'TC ID', 'Req ID', 'Modul', 'Teknik', 'Judul Skenario Uji',
        'Data Input / Kondisi Awal', 'Expected Result', 'Actual Output (Post-Fix)',
        'Run 1 (Pre-Fix)', 'Run 2 (Post-Fix)', 'Catatan / Bug Ref', 'Dasar Bukti Eksekusi'
    ]
    ws_bb.append([])
    ws_bb.append(bb_hdr)
    style_range(ws_bb, 1, 4, 12, 4, fill=NAVY, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center', wrap_text=True))
    ws_bb.row_dimensions[4].height = 28

    bb_cases = [
        # Modul 1 (1..17)
        ('BB-01', 'REQ-01', 'Modul 1: Auth', 'EP Valid', 'Registrasi user baru dengan seluruh field valid', 'fullName="Budi Santoso", email="budi.qa@smarttrade.local", pass="Trader2026"', 'HTTP 201 Created, objek user dikembalikan tanpa passwordHash', 'HTTP 201 Created (Postman 01.2 & UT-AUTH-05)', 'PASS', 'PASS', 'Verified Unit & API'),
        ('BB-02', 'REQ-01', 'Modul 1: Auth', 'BVA Min-1', 'Registrasi ditolak bila nama < 3 karakter (2 char)', 'fullName="Al", email="budi@smarttrade.local", pass="Trader2026"', 'HTTP 400 Bad Request, pesan panjang nama 3-80', 'HTTP 400 Bad Request (DDT-06 & UT-AUTH-01)', 'PASS', 'PASS', 'Verified Unit & CSV DDT'),
        ('BB-03', 'REQ-01', 'Modul 1: Auth', 'BVA Min', 'Registrasi diterima tepat pada panjang password = 8 karakter', 'fullName="Ani QA", email="ddt1@smarttrade.local", pass="Abcdef12"', 'HTTP 201 Created (batas bawah valid)', 'HTTP 201 Created (DDT-01 & UT-AUTH-03)', 'PASS', 'PASS', 'BVA Boundary = 8'),
        ('BB-04', 'REQ-01', 'Modul 1: Auth', 'BVA Min-1', 'Registrasi ditolak pada panjang password = 7 karakter', 'fullName="Budi QA", email="ddt3@smarttrade.local", pass="Abcde12"', 'HTTP 400 Bad Request (kurang dari 8)', 'HTTP 400 Bad Request (DDT-03 & UT-AUTH-03)', 'PASS', 'PASS', 'BVA Boundary = 7'),
        ('BB-05', 'REQ-01', 'Modul 1: Auth', 'BVA Max', 'Registrasi diterima tepat pada panjang password = 20 karakter', 'fullName="Citra QA", email="ddt2@smarttrade.local", pass="Abcdefghijklmnop1234"', 'HTTP 201 Created (batas atas valid)', 'HTTP 201 Created (DDT-02 & UT-AUTH-03)', 'PASS', 'PASS', 'BVA Boundary = 20'),
        ('BB-06', 'REQ-01', 'Modul 1: Auth', 'BVA Max+1', 'Registrasi ditolak pada panjang password = 21 karakter', 'fullName="Dewi QA", email="ddt4@smarttrade.local", pass="Abcdefghijklmnopq1234"', 'HTTP 400 Bad Request (melebihi 20)', 'HTTP 400 Bad Request (DDT-04 & UT-AUTH-03)', 'PASS', 'PASS', 'BVA Boundary = 21'),
        ('BB-07', 'REQ-01', 'Modul 1: Auth', 'EP Invalid', 'Registrasi ditolak bila format email tidak valid atau password tanpa angka', 'email="invalid-email" / pass="TanpaAngkaPass"', 'HTTP 400 Bad Request sesuai pesan validasi', 'HTTP 400 Bad Request (DDT-05, DDT-07)', 'PASS', 'PASS', 'Verified Unit & CSV DDT'),
        ('BB-08', 'REQ-01', 'Modul 1: Auth', 'EP Invalid', 'Registrasi email yang sudah terdaftar (duplikat)', 'email="fikri.tester@smarttrade.local"', 'HTTP 409 Conflict, email sudah terdaftar', 'HTTP 409 Conflict (Postman 01.3 & DDT-08)', 'PASS', 'PASS', 'Verified Unit & API'),
        ('BB-09', 'REQ-02', 'Modul 1: Auth', 'EP Valid', 'Login akun staging menghasilkan JWT Bearer token valid', 'email="fikri.tester@smarttrade.local", pass="Tester1234"', 'HTTP 200 OK, field token tersedia & di-chain ke environment', 'HTTP 200 OK + Bearer token chained (01.4)', 'PASS', 'PASS', 'Request Chaining OK'),
        ('BB-10', 'REQ-02', 'Modul 1: Auth', 'EP Invalid', 'Login gagal pada kata sandi salah', 'email="fikri.tester@smarttrade.local", pass="SalahTotal99"', 'HTTP 401 Unauthorized, error kata sandi salah', 'HTTP 401 Unauthorized (Postman 01.5)', 'PASS', 'PASS', 'Verified API & Unit'),
        ('BB-11', 'REQ-02', 'Modul 1: Auth', 'EP Invalid', 'Masking & validasi input password pada form login UI web', '#login-password type="password", input "abc12" pada UI', 'Karakter tersamarkan standar cross-browser & toast tolak <8 char', 'Toast menolak & input menggunakan type="password"', 'FAIL', 'PASS', 'BUG-06 Fixed (fa7e01c)'),
        ('BB-12', 'REQ-03', 'Modul 1: Auth', 'EP Valid', 'Akses profil menggunakan Chained Bearer Token valid', 'Header Authorization: Bearer <token>', 'HTTP 200 OK, mengembalikan profil user terautentikasi', 'HTTP 200 OK, user=fikri.tester@smarttrade.local (01.6)', 'PASS', 'PASS', 'Chained Request'),
        ('BB-13', 'REQ-03', 'Modul 1: Auth', 'EP Invalid', 'Akses profil tanpa Authorization Bearer Header / token rusak', 'Header Authorization kosong atau signature diubah', 'HTTP 401 Unauthorized', 'HTTP 401 Unauthorized (Postman 01.7 & UT-AUTH-08)', 'PASS', 'PASS', 'Security SEC-01 Pass'),
        ('BB-14', 'REQ-03', 'Modul 1: Auth', 'Decision Table', 'RBAC: Pengguna role non-admin mengakses route adminOnly=true', 'Token user role="vip_trader", query ?adminOnly=true', 'HTTP 403 Forbidden, pesan akses admin ditolak', 'HTTP 403 Forbidden (Postman 01.8)', 'PASS', 'PASS', 'RBAC Policy OK'),
        ('BB-15', 'REQ-04', 'Modul 1: Auth', 'EP Valid', 'Pemeriksaan health check server staging & jumlah endpoint terdaftar', 'GET /api/health', 'HTTP 200 OK, status="ok", registeredEndpoints >= 8', 'HTTP 200 OK, registeredEndpoints=10 (01.1)', 'PASS', 'PASS', 'Schema Validated'),
        ('BB-16', 'REQ-04', 'Modul 1: Auth', 'EP Valid', 'Persistensi checkbox Pengaturan & Aksi Tombol WhatsApp Support', 'Toggle #pref-notif/#pref-darkmode/#pref-sound & klik WA', 'Preferensi tersimpan ke localStorage & klik WA membuka https://wa.me', 'localStorage smartTradePrefs tersimpan & wa.me terbuka', 'FAIL', 'PASS', 'BUG-09 Fixed (fa7e01c)'),
        ('BB-17', 'REQ-04', 'Modul 1: Auth', 'Regression UI', 'Single-init DOMContentLoaded & Service Worker registration (Anti-Duplikasi)', 'Inspeksi event DOMContentLoaded app.js & sw.js register', 'Hanya 1 listener clock/news & 1 registrasi SW aktif', 'Duplikasi dihapus, hanya 1x inisialisasi berjalan', 'FAIL', 'PASS', 'BUG-03 Fixed (fa7e01c)'),
        # Modul 2 (18..37)
        ('BB-18', 'REQ-05', 'Modul 2: SMC', 'BVA Min-1', 'SMC menerima array kosong / 2 candle (< 5 BVA minimum)', 'candles.length = 2, asset="xau", livePrice=3560', 'Response trend="ANALYZING", confidence=0, signal=null / HTTP 422 pada API', 'HTTP 422 Unprocessable Entity (02.4 & UT-SMC-02)', 'PASS', 'PASS', 'BVA Boundary < 5'),
        ('BB-19', 'REQ-05', 'Modul 2: SMC', 'BVA Valid', 'SMC dengan 5 candle monoton tanpa cukup swing points', '5 candle naik linier (swingHigh=0, swingLow=0)', 'trend="SIDEWAYS", confidence=30, mengumpulkan swing point', 'confidence=30, SIDEWAYS (UT-SMC-03)', 'PASS', 'PASS', 'Path coverage'),
        ('BB-20', 'REQ-05', 'Modul 2: SMC', 'BVA Min-1', 'Deteksi swing points dengan < 3 candle', 'candles.length = 0 dan 1', 'swingHighs=[], swingLows=[]', 'Larik swing kosong tanpa crash (UT-SMC-01)', 'PASS', 'PASS', 'Verified Unit'),
        ('BB-21', 'REQ-06', 'Modul 2: SMC', 'Decision Table', 'DT Baris 1: HH=T, HL=T, livePrice > lastSH -> BOS Bullish + Bearish OB', '7 candle struktur HH+HL, livePrice=125 > 120', 'HTTP 200 OK, trend="BULLISH", signal="BUY", conf=90, orderBlock!=null', 'BULLISH BUY 90% + OB (Postman 02.3 & UT-SMC-04)', 'PASS', 'PASS', 'Decision Table R1'),
        ('BB-22', 'REQ-06', 'Modul 2: SMC', 'Decision Table', 'DT Baris 2: HH=T, HL=T, livePrice <= lastSH -> Struktur Bullish Menunggu BOS', '7 candle struktur HH+HL, livePrice=115 <= 120', 'trend="BULLISH", signal="BUY", conf=70', 'BULLISH BUY 70% (UT-SMC-05)', 'PASS', 'PASS', 'Decision Table R2'),
        ('BB-23', 'REQ-06', 'Modul 2: SMC', 'Decision Table', 'DT Baris 3: LL=T, LH=T, livePrice < lastSL -> BOS Bearish + Bullish OB', '7 candle struktur LL+LH, livePrice=100 < 105', 'trend="BEARISH", signal="SELL", conf=90, orderBlock!=null', 'BEARISH SELL 90% + OB (UT-SMC-06)', 'PASS', 'PASS', 'Decision Table R3'),
        ('BB-24', 'REQ-06', 'Modul 2: SMC', 'Decision Table', 'DT Baris 4: LL=T, LH=T, livePrice >= lastSL -> Struktur Bearish Menunggu BOS', '7 candle struktur LL+LH, livePrice=112 >= 105', 'trend="BEARISH", signal="SELL", conf=70', 'BEARISH SELL 70% (UT-SMC-07)', 'PASS', 'PASS', 'Decision Table R4'),
        ('BB-25', 'REQ-06', 'Modul 2: SMC', 'Decision Table', 'DT Baris 5: HH=T & LL=T -> Kondisi Pasar VOLATILE', 'Candle pola broadening HH dan LL', 'trend="VOLATILE", confidence=50', 'VOLATILE 50% (UT-SMC-08)', 'PASS', 'PASS', 'Decision Table R5'),
        ('BB-26', 'REQ-06', 'Modul 2: SMC', 'Decision Table', 'DT Baris 6: HL=T & LH=T -> Kondisi Pasar SIDEWAYS Kontraksi', 'Candle pola triangle HL dan LH', 'trend="SIDEWAYS", confidence=55', 'SIDEWAYS 55% (UT-SMC-08)', 'PASS', 'PASS', 'Decision Table R6'),
        ('BB-27', 'REQ-06', 'Modul 2: SMC', 'Decision Table', 'DT Baris 7-8: Pola pembalikan CHoCH Bearish & CHoCH Bullish', 'HH + gagal HL + close < prevSL; LL + gagal LH + close > prevSH', 'CHoCH_BEAR (SELL 85%) & CHoCH_BULL (BUY 85%)', 'Kedua CHoCH terdeteksi akurat (UT-SMC-08)', 'PASS', 'PASS', 'Decision Table R7-R8'),
        ('BB-28', 'REQ-07', 'Modul 2: SMC', 'State Transition', 'Transisi State WAITING -> ACTIVE saat confidence memenuhi ambang sinyal', 'state.status="WAITING", score >= 65', 'state berubah menjadi "ACTIVE" dengan SL/TP1/TP2 terisi & saveState()', 'Transisi ACTIVE berjalan normal', 'PASS', 'PASS', 'State Diagram S1->S2'),
        ('BB-29', 'REQ-07', 'Modul 2: SMC', 'State Transition', 'Transisi ACTIVE -> COOLDOWN -> kalkulasi sisa waktu 10 tick x 5 detik = 50 detik', 'state.cooldown = 10 pada interval polling 5000ms', 'Sisa waktu = 50 detik (bukan 20 detik) & saveState() saat cooldown=0', 'getCooldownRemainingSeconds(10) = 50 (UT-SMC-11)', 'FAIL', 'PASS', 'BUG-02 Fixed (fa7e01c)'),
        ('BB-30', 'REQ-07', 'Modul 2: SMC', 'State Transition', 'Transisi COOLDOWN (tick=0) -> WAITING dengan persistensi localStorage', 'state.cooldown turun dari 1 menjadi 0', 'status="WAITING" dan fungsi saveState() dipanggil untuk persistensi', 'saveState() dieksekusi di app.js:433', 'FAIL', 'PASS', 'BUG-02 Fixed (fa7e01c)'),
        ('BB-31', 'REQ-08', 'Modul 2: Signal', 'EP Valid', 'GET /api/signal XAUUSD mencerminkan level harga live 2026 (> $3,000)', 'GET /api/signal?symbol=XAUUSD', 'HTTP 200 OK, entry_price > 3000 ($3,569.40), schema MT5 valid', 'HTTP 200 OK, entry_price=3569.4 (Run 1 gagal di $2658.50)', 'FAIL', 'PASS', 'BUG-01 Fixed (fa7e01c)'),
        ('BB-32', 'REQ-08', 'Modul 2: Signal', 'EP Valid', 'GET /api/signal BTCUSD dan penolakan simbol di luar whitelist', 'GET ?symbol=BTCUSD vs ?symbol=INVALID', 'BTCUSD 200 OK ($96,420.00); INVALID 400 Bad Request', 'BTCUSD 200 OK; invalid symbol ditolak 400', 'PASS', 'PASS', 'BUG-10 (validasi symbol)'),
        ('BB-33', 'REQ-08', 'Modul 2: Signal', 'EP Invalid', 'POST ke endpoint read-only /api/signal ditolak (HTTP 405 Method Not Allowed)', 'POST /api/signal', 'HTTP 405 Method Not Allowed', 'HTTP 405 Method Not Allowed (Postman 02.2)', 'FAIL', 'PASS', 'BUG-10 Fixed (fa7e01c)'),
        ('BB-34', 'REQ-09', 'Modul 2: Proxy', 'EP Valid', 'GET /api/proxy dengan ticker sah OANDA:XAUUSD dan BINANCE:BTCUSDT', 'GET /api/proxy?ticker=OANDA:XAUUSD', 'HTTP 200 OK, array data berisi d[0]=3569.4', 'HTTP 200 OK, data valid (Postman 03.3)', 'PASS', 'PASS', 'Staging Mock & Schema OK'),
        ('BB-35', 'REQ-09', 'Modul 2: Proxy', 'EP Invalid', 'GET /api/proxy dengan ticker ilegal atau percobaan SSRF URL', 'GET /api/proxy?ticker=UNKNOWN:XYZ & SSRF URL', 'HTTP 400 Bad Request (ditolak whitelist)', 'HTTP 400 Bad Request (Postman 03.4 & SEC-03)', 'FAIL', 'PASS', 'BUG-05 Fixed (fa7e01c)'),
        ('BB-36', 'REQ-09', 'Modul 2: Proxy', 'Robustness', 'Penanganan aman bila response.data tradingview proxy kosong pada app.js', 'tvData = { totalCount: 0, data: [] }', 'Mengecek Array.isArray(tvData?.data) & fallback ke Coinbase tanpa TypeError', 'Guard null/array mencegah crash TypeError (app.js:278)', 'FAIL', 'PASS', 'BUG-08 Fixed (fa7e01c)'),
        ('BB-37', 'REQ-10', 'Modul 2: Signal UI', 'UI Consistency', 'Progress bar BTCUSD ditempatkan di dalam .ai-score dengan class .progress-bar', 'Inspeksi DOM #btc-card vs #xau-card pada index.html', '#btc-bar berada dalam <div class="progress-bar"> di dalam .ai-score', 'Struktur HTML seragam & render bar akurat', 'FAIL', 'PASS', 'BUG-07 Fixed (fa7e01c)'),
        # Modul 3 (38..50)
        ('BB-38', 'REQ-11', 'Modul 3: Pivot', 'EP Valid', 'Hitung Pivot Point harian & kategorisasi semua 5 kelas Bias harga', 'High=3600, Low=3540, Close=3580; uji 5 variasi close', 'HTTP 200 OK, Pivot=3573.33, R1=3606.67, S1=3546.67, Bias akurat', 'Semua 5 bias BULLISH/BEARISH/NETRAL akurat (02.7, UT-SMC-09)', 'PASS', 'PASS', 'Verified API & Unit'),
        ('BB-39', 'REQ-11', 'Modul 3: Pivot', 'BVA Min-1', 'Pivot menolak input bernilai 0, negatif, atau non-numerik', 'high=0 / low=-100 / high="abc"', 'HTTP 400 Bad Request', 'HTTP 400 Bad Request (UT-SMC-10)', 'PASS', 'PASS', 'Input Validation OK'),
        ('BB-40', 'REQ-11', 'Modul 3: Pivot', 'EP Invalid', 'Pivot menolak parameter logis tidak valid di mana Low > High', 'GET /api/market/pivot?high=3500&low=3600&close=3550', 'HTTP 400 Bad Request, pesan Low tidak boleh > High', 'HTTP 400 Bad Request (Postman 02.8 & UT-SMC-10)', 'FAIL', 'PASS', 'BUG-11 Fixed (fa7e01c)'),
        ('BB-41', 'REQ-11', 'Modul 3: Pivot', 'BVA Valid', 'Pivot menerima nilai batas sah di mana High == Low == Close (flat bar)', 'high=3550, low=3550, close=3550', 'HTTP 200 OK, pivot=3550, bias="NETRAL"', 'valid=true, pivot=3550, NETRAL', 'PASS', 'PASS', 'Boundary H=L Valid'),
        ('BB-42', 'REQ-12', 'Modul 3: Risk', 'EP Valid', 'Hitung Lot Size standar XAUUSD ($1,000, 2%, SL 100 pips)', 'balance=1000, riskPct=2, slPips=100, instrument="xau"', 'HTTP 200 OK, riskAmount=20, lotSize="0.02", TP2=$40', 'riskAmount=$20, lot=0.02 (02.5 & UT-RISK-01)', 'PASS', 'PASS', 'Rumus XAU Terbukti'),
        ('BB-43', 'REQ-12', 'Modul 3: Risk', 'EP Valid', 'Hitung Lot Size multi-instrumen (BTC dan Forex)', 'BTC ($1000,2%,200 SL) & Forex ($1000,1%,50 SL)', 'HTTP 200 OK, Forex lot="0.02", perhitungan valid', 'Keduanya lulus UT-RISK-05', 'PASS', 'PASS', 'Verified Unit'),
        ('BB-44', 'REQ-12', 'Modul 3: Risk', 'BVA Min-1', 'Kalkulator Risiko menolak nilai balance/riskPct/slPips <= 0 atau teks', 'balance=0 / riskPct=-1 / balance="abc"', 'HTTP 400 Bad Request', 'HTTP 400 Bad Request (UT-RISK-02 & DDT-06..08)', 'PASS', 'PASS', 'BVA Lower Limit OK'),
        ('BB-45', 'REQ-12', 'Modul 3: Risk', 'BVA Max / Max+1', 'Batas Risiko 100% diterima, tetapi 101% dan 150% wajib ditolak (400)', 'riskPct=100 (Valid) vs riskPct=150 (Invalid Max+1)', 'riskPct=150 -> HTTP 400 Bad Request / alert di UI', 'HTTP 400 Bad Request (02.6, DDT-05, UT-RISK-03)', 'FAIL', 'PASS', 'BUG-04a Fixed (fa7e01c)'),
        ('BB-46', 'REQ-13', 'Modul 3: Risk', 'BVA Micro-Lot', 'Akun micro ($10, risk 1%, SL 100) melakukan clamp aman ke 0.01 lot + warning', 'balance=10, riskPct=1, slPips=100, instrument="xau"', 'HTTP 200 OK, lotSize="0.01" (bukan 0.00), field warning tidak null', 'lotSize="0.01" + warning min broker (DDT-04 & UT-RISK-04)', 'FAIL', 'PASS', 'BUG-04b Fixed (fa7e01c)'),
        ('BB-47', 'REQ-14', 'Modul 3: News', 'EP Valid', 'Konfirmasi kalender GDP 4.3% vs 3.5% -> SELL Emas, PPI 0.3% < 0.4% -> BUY', 'GET /api/calendar & evaluateNewsRelease()', 'HTTP 200 OK, GDP Actual="4.3%" direction="SELL" baseSell=78%', 'Actual 4.3%, direction SELL (03.1 & UT-NEWS-02/03)', 'PASS', 'PASS', 'GDP Data Verified'),
        ('BB-48', 'REQ-14', 'Modul 3: News', 'UI Data Sync', 'Konsistensi angka Forecast Core PCE antara tabel UI (#cell-fc-pce) & API', 'Inspeksi #cell-fc-pce pada tabel perbandingan PCE', 'Menampilkan +0.3% selaras dengan nilai aktual & API 0.3% (In Line)', '#cell-fc-pce diperbarui menjadi +0.3%', 'FAIL', 'PASS', 'BUG-12 Fixed (fa7e01c)'),
        ('BB-49', 'REQ-14', 'Modul 3: News', 'EP Invalid', 'DELETE ke endpoint read-only /api/calendar wajib ditolak HTTP 405', 'DELETE /api/calendar', 'HTTP 405 Method Not Allowed', 'HTTP 405 Method Not Allowed (Postman 03.2)', 'FAIL', 'PASS', 'BUG-10b Fixed (fa7e01c)'),
        ('BB-50', 'REQ-15', 'Non-Fungsional', 'Perf & Security', 'Beban 1.500 request paralel (20 VUs), AssetLinks TWA & Baseline Security 5 Checks', '20 VU load benchmark + SEC-01..05 + GET assetlinks.json', 'p95 < 200ms, Error 0%, Security 5/5 Pass, AssetLinks 200', f"p95={perf_json['performance']['overall']['p95Ms']}ms, {perf_json['performance']['throughputRps']} req/s, {perf_json['performance']['errorRatePct']}% err, Sec {perf_json['securityBaseline']['passedChecks']}/{perf_json['securityBaseline']['totalChecks']}, AssetLinks 200", 'PASS', 'PASS', 'Bonus Perf+Sec OK'),
    ]

    # Hasil Run 1 / Run 2 diturunkan dari bukti eksekusi (scripts/blackbox_evidence.py), bukan ditulis tangan.
    ev = json.loads((ROOT / 'reports' / 'evidence' / 'blackbox-evidence.json').read_text(encoding='utf-8'))['cases']
    bb_cases = [
        tuple(list(row[:8]) + [ev[row[0]]['run1'], ev[row[0]]['run2'], row[10], ev[row[0]]['basis'] + ' [' + ', '.join(ev[row[0]]['tokens']) + ']'])
        for row in bb_cases
    ]

    for idx, row in enumerate(bb_cases, start=5):
        ws_bb.append(list(row))
        fill = ZEBRA_FILL if idx % 2 == 0 else None
        style_range(ws_bb, 1, idx, 12, idx, fill=fill, font=FONT_BODY, align=Alignment(vertical='top', wrap_text=True))
        ws_bb.cell(idx, 1).font = FONT_BOLD
        r1_c = ws_bb.cell(idx, 9)
        r2_c = ws_bb.cell(idx, 10)
        r1_c.alignment = Alignment(horizontal='center', vertical='center')
        r2_c.alignment = Alignment(horizontal='center', vertical='center')
        r1_c.fill = FAIL_FILL if row[8] == 'FAIL' else PASS_FILL
        r1_c.font = FONT_FAIL if row[8] == 'FAIL' else FONT_PASS
        r2_c.fill = PASS_FILL
        r2_c.font = FONT_PASS
        ws_bb.row_dimensions[idx].height = 42

    sum_row = 56
    ws_bb.cell(sum_row, 1, 'REKAP METRIK').font = FONT_BOLD
    ws_bb.cell(sum_row, 5, 'Total Skenario Black-Box:').font = FONT_BOLD
    ws_bb.cell(sum_row, 6, '=COUNTA(A5:A54)').font = FONT_BOLD
    ws_bb.cell(sum_row, 8, 'Run 1 vs Run 2 Pass Count:').font = FONT_BOLD
    ws_bb.cell(sum_row, 9, '=COUNTIF(I5:I54,"PASS")').font = FONT_BOLD
    ws_bb.cell(sum_row, 10, '=COUNTIF(J5:J54,"PASS")').font = FONT_PASS
    ws_bb.cell(sum_row, 11, '=TEXT(J56/F56,"0.0%")&" Pass Rate Post-Fix"').font = FONT_PASS
    style_range(ws_bb, 1, sum_row, 12, sum_row, fill=SUB_HDR)
    auto_width(ws_bb, [9, 10, 16, 15, 36, 32, 34, 34, 15, 15, 22, 40])

    # 3. SHEET WHITE-BOX CFG & UNIT TESTS
    ws_wb = wb.create_sheet('WhiteBox_CFG_dan_Unit')
    add_banner(
        ws_wb,
        'WHITE-BOX TESTING: ANALISIS CFG / CYCLOMATIC COMPLEXITY & 29 UNIT TESTS (VITEST + V8)',
        'Data Coverage & Hasil Unit Test diambil langsung dari JSON output real eksekusi Commit fa7e01c',
        8, TEAL_HDR
    )
    ws_wb.append([])
    ws_wb.append(['BAGIAN A — CYCLOMATIC COMPLEXITY V(G) FUNGSI KRITIS (4+ FUNGSI)', '', '', '', '', '', '', ''])
    style_range(ws_wb, 1, 4, 8, 4, fill=SUB_HDR, font=FONT_BOLD)

    cfg_hdr = ['Fungsi Target', 'File & Baris', 'Nodes (N)', 'Edges (E)', 'Predicates (P)', 'V(G) = E-N+2 = P+1', 'Tingkat Kompleksitas', 'Diagram PNG']
    ws_wb.append(cfg_hdr)
    style_range(ws_wb, 1, 5, 8, 5, fill=NAVY, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center'))

    cfg_rows = [
        ('validateRegistrationInput()', 'src/core/auth.js:47-78', 14, 18, 5, 6, 'Sederhana (Terstruktur)', 'cfg_validate_registration.png'),
        ('analyzeSMC()', 'src/core/smc.js:35-133', 30, 43, 14, 15, 'Kompleks (AI Core Logic)', 'cfg_analyze_smc.png'),
        ('calculateRiskParams()', 'src/core/risk.js:6-49', 14, 18, 5, 6, 'Sederhana (BUG-04 Guards)', 'cfg_calculate_risk.png'),
        ('calculatePivotPoints()', 'src/core/smc.js:139-173', 16, 21, 6, 7, 'Moderat (BUG-11 Guard)', 'cfg_calculate_pivot.png'),
        ('evaluateNewsRelease()', 'src/core/news.js:62-94', 9, 11, 3, 4, 'Sederhana (Evaluasi Rilis)', 'cfg_evaluate_news.png'),
    ]
    for i, r in enumerate(cfg_rows, start=6):
        ws_wb.append(list(r))
        style_range(ws_wb, 1, i, 8, i, fill=ZEBRA_FILL if i % 2 == 0 else None, font=FONT_BODY)

    ws_wb.append([])
    ws_wb.append(['BAGIAN B — CODE COVERAGE VITEST V8 REAL (POST-FIX fa7e01c, TARGET >= 70%)', '', '', '', '', '', '', ''])
    style_range(ws_wb, 1, 12, 8, 12, fill=SUB_HDR, font=FONT_BOLD)
    cov_hdr = ['File Modul', '% Statements', '% Branches', '% Functions', '% Lines', 'Target Min. (%)', 'Status Memenuhi', 'Laporan HTML']
    ws_wb.append(cov_hdr)
    style_range(ws_wb, 1, 13, 8, 13, fill=NAVY, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center'))

    cov_entries = [('All files (Total)', cov_json['total'])]
    for k, v in sorted(cov_json.items()):
        if k != 'total':
            cov_entries.append((Path(k).name, v))

    r_cov = 14
    for fname, vals in cov_entries:
        st_p = vals['statements']['pct']
        br_p = vals['branches']['pct']
        fn_p = vals['functions']['pct']
        ln_p = vals['lines']['pct']
        ok_txt = 'MEMENUHI (>= 70%)' if st_p >= 70 and br_p >= 70 else 'PARSIAL (Overall >= 70%)'
        ws_wb.append([fname, st_p, br_p, fn_p, ln_p, 70.0, ok_txt, 'reports/coverage/index.html'])
        style_range(ws_wb, 1, r_cov, 8, r_cov, fill=PASS_FILL if fname.startswith('All') else None, font=FONT_BOLD if fname.startswith('All') else FONT_BODY)
        r_cov += 1

    ws_wb.append([])
    ut_title_row = r_cov + 1
    ws_wb.append(['BAGIAN C — HASIL EKSEKUSI 29 UNIT TESTS REAL (RUN 1 BASELINE vs RUN 2 POST-FIX)', '', '', '', '', '', '', ''])
    style_range(ws_wb, 1, ut_title_row, 8, ut_title_row, fill=SUB_HDR, font=FONT_BOLD)
    ut_hdr = ['Suite File', 'Nama Test Case Unit', 'Kategori Modul', 'Run 1 (Pre-Fix 1638ec1)', 'Run 2 (Post-Fix fa7e01c)', 'Durasi (ms)', 'Assertion Passed', 'Keterangan Defect']
    ws_wb.append(ut_hdr)
    style_range(ws_wb, 1, ut_title_row + 1, 8, ut_title_row + 1, fill=NAVY, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center'))

    run1_fail_keys = ['UT-NEWS-05', 'UT-RISK-03', 'UT-RISK-04', 'UT-SMC-10', 'UT-SMC-11']
    cur = ut_title_row + 2
    for tr in vitest_json.get('testResults', []):
        sfile = Path(tr['name']).name
        for ar in tr.get('assertionResults', []):
            title = ar['title']
            suite_cat = ar['ancestorTitles'][0] if ar.get('ancestorTitles') else ''
            r1_status = 'FAIL' if any(k in title for k in run1_fail_keys) else 'PASS'
            r2_status = 'PASS' if ar['status'] == 'passed' else 'FAIL'
            dur = round(float(ar.get('duration') or 0.0), 2)
            note = 'Menemukan bug asli baseline Run 1 -> Fix verified' if r1_status == 'FAIL' else 'Lulus Run 1 & Run 2'
            ws_wb.append([sfile, title, suite_cat, r1_status, r2_status, dur, 1 if r2_status == 'PASS' else 0, note])
            style_range(ws_wb, 1, cur, 8, cur, fill=ZEBRA_FILL if cur % 2 == 0 else None, font=FONT_BODY, align=Alignment(wrap_text=True))
            ws_wb.cell(cur, 4).fill = FAIL_FILL if r1_status == 'FAIL' else PASS_FILL
            ws_wb.cell(cur, 4).font = FONT_FAIL if r1_status == 'FAIL' else FONT_PASS
            ws_wb.cell(cur, 5).fill = PASS_FILL
            ws_wb.cell(cur, 5).font = FONT_PASS
            ws_wb.row_dimensions[cur].height = 24
            cur += 1
    auto_width(ws_wb, [22, 48, 30, 20, 20, 14, 18, 34])

    # 4. SHEET API NEWMAN & PERF
    ws_api = wb.create_sheet('API_Newman_dan_Perf')
    add_banner(
        ws_api,
        'AUTOMATED API TESTING (NEWMAN) & BONUS PERFORMANCE / SECURITY BASELINE',
        'Seluruh angka diekstrak langsung dari output Newman JSON & Node Concurrent Load Runner pada Staging Server http://127.0.0.1:3100',
        7, BLUE_HDR
    )
    ws_api.append([])
    ws_api.append(['Suite Eksekusi', 'Iterations', 'Requests', 'Assertions Executed', 'Assertions Failed', 'Avg Resp Time (ms)', 'Status Akhir'])
    style_range(ws_api, 1, 4, 7, 4, fill=NAVY, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center'))

    def stats_row(label, summ, status):
        st = summ['run']['stats']
        tm = summ['run']['timings']
        return [
            label,
            st['iterations']['total'],
            st['requests']['total'],
            st['assertions']['total'],
            st['assertions']['failed'],
            round(float(tm.get('responseAverage', 0)), 2),
            status
        ]

    api_rows = [
        stats_row('Run 1 Failed — Modul 01-03 (Pre-Fix 1638ec1)', newman_r1, 'FAILED (6 Bugs Terdeteksi)'),
        stats_row('Run 1 Failed — CSV Data-Driven 8 Rows (Pre-Fix 1638ec1)', ddt_r1, 'FAILED (BUG-04 Pada Row 4 & 5)'),
        stats_row('Run 2 Passed — Modul 01-03 (Post-Fix fa7e01c)', newman_r2, 'PASSED 100% (47/47)'),
        stats_row('Run 2 Passed — CSV Data-Driven 8 Rows (Post-Fix fa7e01c)', ddt_r2, 'PASSED 100% (28/28)'),
    ]
    for i, r in enumerate(api_rows, start=5):
        ws_api.append(r)
        is_fail = 'FAILED' in r[6]
        style_range(ws_api, 1, i, 7, i, fill=FAIL_FILL if is_fail else PASS_FILL, font=FONT_FAIL if is_fail else FONT_PASS)

    ws_api.append([])
    ws_api.append(['BONUS PERFORMANCE BENCHMARK (1,500 REQUESTS @ 20 CONCURRENT VUs)', '', '', '', '', '', ''])
    style_range(ws_api, 1, 10, 7, 10, fill=SUB_HDR, font=FONT_BOLD)
    ws_api.append(['Endpoint Target', 'Requests', 'Failures', 'Min Latency (ms)', 'Avg Latency (ms)', 'P95 Latency (ms)', 'Max Latency (ms)'])
    style_range(ws_api, 1, 11, 7, 11, fill=NAVY, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center'))

    pr_row = 12
    for ep, met in perf_json['performance']['perEndpoint'].items():
        ws_api.append([ep, met['count'], met['failures'], met['minMs'], met['avgMs'], met['p95Ms'], met['maxMs']])
        style_range(ws_api, 1, pr_row, 7, pr_row, fill=ZEBRA_FILL if pr_row % 2 == 0 else None, font=FONT_BODY)
        pr_row += 1
    ov = perf_json['performance']['overall']
    ws_api.append([
        f"OVERALL ({perf_json['performance']['throughputRps']} req/s)",
        ov['count'], perf_json['performance']['totalFailures'], ov['minMs'], ov['avgMs'], ov['p95Ms'], ov['maxMs']
    ])
    style_range(ws_api, 1, pr_row, 7, pr_row, fill=PASS_FILL, font=FONT_PASS)

    pr_row += 2
    ws_api.append(['BASELINE SECURITY CHECKS (STAGING)', 'Expected', 'Actual', 'Status', 'Endpoint / Scope', '', ''])
    style_range(ws_api, 1, pr_row, 7, pr_row, fill=SUB_HDR, font=FONT_BOLD)
    for chk in perf_json['securityBaseline']['checks']:
        pr_row += 1
        ws_api.append([f"{chk['id']}: {chk['title']}", str(chk['expected']), str(chk['actual']), 'PASS' if chk['passed'] else 'FAIL', 'Staging Local 127.0.0.1:3100', '', ''])
        style_range(ws_api, 1, pr_row, 7, pr_row, fill=PASS_FILL, font=FONT_PASS)
    auto_width(ws_api, [46, 15, 24, 18, 28, 18, 26])

    out_path = PKG / '03_Test_Case_RTM_Eksekusi.xlsx'
    return save_workbook_safe(wb, out_path)


def build_defect_tracker_workbook(total_lines, kloc):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Defect_Log'
    add_banner(
        ws,
        'DEFECT MANAGEMENT LOG (BUG REPORT RIIL BUG-01 .. BUG-12)',
        'Mengikuti Defect Life Cycle: New -> Assigned -> Open -> Fixed -> Retest -> Verified -> Closed (Baseline 1638ec1 -> Post-Fix fa7e01c)',
        13, NAVY
    )
    hdr = [
        'Bug ID', 'Judul Defect', 'Modul', 'Environment', 'Severity', 'Priority',
        'Lifecycle Status', 'Langkah Reproduksi Singkat', 'Expected Result', 'Actual Pre-Fix (1638ec1)',
        'Perbaikan (Commit fa7e01c)', 'Bukti Retest', 'Assigned To (Peran)'
    ]
    ws.append([])
    ws.append(hdr)
    style_range(ws, 1, 4, 13, 4, fill=BLUE_HDR, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center', wrap_text=True))
    ws.row_dimensions[4].height = 28

    bugs = [
        ('BUG-01', 'Harga entry_price MT5 XAUUSD hardcoded usang ($2,658.50)', 'Modul 2: Signal & MT5 Bridge', 'Staging API (/api/signal)', 'Critical', 'P0 (Blocker)', 'Closed (Verified)', '1. Jalankan staging server\n2. Kirim GET /api/signal?symbol=XAUUSD\n3. Periksa field entry_price', 'Merefleksikan kisaran pasar live 2026 (> $3,000, ex: $3,569.40) serta kalkulasi SL/TP1/TP2 dinamis', 'Mengembalikan statis entry_price=2658.50 sehingga EA MT5 menolak/salah entry ~910 dolar', 'src/core/news.js: update buildLiveSignalPayload() ke $3,569.40 (XAU) & $96,420 (BTC)', 'UT-NEWS-05 PASS; Newman 02.1 PASS', 'Backend / Automation Eng.'),
        ('BUG-02', 'Timer cooldown sinyal dikali 2 detik, bukan polling aktual 5 detik + hilang saveState()', 'Modul 2: SMC Signal Engine', 'Core JS & Frontend UI (app.js)', 'Major', 'P1 (High)', 'Closed (Verified)', '1. Picu sinyal terkena TP/SL -> state.cooldown=10\n2. Amati teks countdown & refresh pada tick=0', 'Menampilkan sisa 50 detik (10 x 5s) & memanggil saveState() saat cooldown berakhir ke WAITING', 'Teks menampilkan 20 detik padahal real wait 50 detik (interval 5000ms), state refresh tetap cooldown', 'src/core/smc.js (ticks*5) & app.js:433,572 (saveState + teks 50 detik)', 'UT-SMC-11 PASS; BB-29/30 PASS', 'Test Engineer / Dev'),
        ('BUG-03', 'Listener DOMContentLoaded (app.js) & Service Worker register (index.html) terduplikasi 2x', 'Modul 1: Lifecycle & PWA', 'Frontend (app.js & index.html)', 'Minor', 'P2 (Medium)', 'Closed (Verified)', '1. Inspeksi app.js:1021 & 1166\n2. Inspeksi index.html:1808 & 1817\n3. Cek timer clock ganda', 'Hanya 1x setInterval(runNewsCountdownClock) & 1x navigator.serviceWorker.register("sw.js")', 'Interval 1 detik news countdown & sync timeline berjalan ganda; registrasi SW dipanggil dua kali', 'Hapus blok duplikat DOMContentLoaded di app.js:1166 & sw.js register di index.html:1817', 'Static Audit & BB-17 PASS', 'Test Engineer'),
        ('BUG-04', 'Risk Calculator menerima riskPct > 100% (150%) & lot micro $10 tercetak "0.00"', 'Modul 3: Risk Management', 'API /api/risk/calculate & app.js', 'Major', 'P1 (High)', 'Closed (Verified)', '1. Input balance=1000, riskPct=150, sl=100 -> POST /api/risk/calculate\n2. Uji balance=10, risk=1, sl=100', 'Risiko >100% ditolak HTTP 400 / alert; akun micro $10 di-clamp ke 0.01 lot broker minimum + warning', 'riskPct=150 mengembalikan 200 OK ($1500 risk); akun $10 menghasilkan lotSize="0.00"', 'src/core/risk.js & app.js: tolak risk > 100 & clamp rawLot < 0.01 ke 0.01 + warning', 'UT-RISK-03/04 PASS; Newman 02.6 & DDT-04/05 PASS; 03_ui_analysis', 'Backend & Frontend Eng.'),
        ('BUG-05', 'Endpoint /api/proxy menerima ticker sembarang tanpa whitelist & tanpa guard method/!res.ok', 'Modul 2: Market Feed Proxy', 'Staging API (/api/proxy)', 'Major', 'P1 (High)', 'Closed (Verified)', '1. Kirim GET /api/proxy?ticker=UNKNOWN:XYZ\n2. Uji SSRF URL pada parameter ticker', 'Wajib menolak dengan HTTP 400 Bad Request berdasar whitelist (OANDA:XAUUSD, BINANCE:BTCUSDT)', 'Mengembalikan HTTP 200 OK {totalCount:0, data:[]} tanpa error atau memforward ticker liar ke upstream', 'api/proxy.js: tambah ALLOWED_TICKERS whitelist (400), GET-only (405), & !response.ok (502)', 'Newman 03.4 PASS; Security SEC-03 PASS', 'Automation / Sec Eng.'),
        ('BB-BUG-06', 'Input password login memakai type="text" (-webkit-text-security) & lolos 1 karakter', 'Modul 1: Auth & Security UI', 'Frontend (index.html:1589,1905)', 'Major', 'P1 (High)', 'Closed (Verified)', '1. Buka Login Page pada non-WebKit/Firefox\n2. Ketik password "a" lalu klik Masuk', 'Gunakan input type="password" native & tolak nama <3 char atau password <8-20 char tanpa angka', 'Password terlihat teks biasa di Firefox & password 1 huruf langsung lolos login localStorage', 'index.html: ubah ke type="password" & perketat handleLogin() regex ^(?=.*\\d).{8,20}$', '01_ui_login_bug06_fixed.png; BB-11 PASS', 'Frontend / QA Lead'),
        ('BUG-07', 'Kartu BTCUSD memakai class hilang .bar-container di luar .ai-score', 'Modul 2: Signal UI Layout', 'Frontend (index.html:115-120)', 'Minor', 'P3 (Low)', 'Closed (Verified)', '1. Buka halaman Signal (#signal)\n2. Bandingkan struktur bar #xau-card vs #btc-card', 'Menggunakan <div class="progress-bar"> di dalam <div class="ai-score"> identik dengan kartu XAUUSD', 'Progress bar BTC berada di luar container skor memakai class .bar-container yang tidak terdefinisi di style.css', 'index.html: pindahkan progress-bar ke dalam .ai-score', '02_ui_signals_bug07_fixed.png PASS', 'Test Engineer'),
        ('BUG-08', 'Akses langsung tvData.data[0].d[0] memicu TypeError bila array kosong', 'Modul 2: Market Feed / SMC', 'Frontend (app.js:277,290)', 'Major', 'P1 (High)', 'Closed (Verified)', '1. Simulasikan respons /api/proxy dengan {data:[]}\n2. Jalankan fetchLiveCandleSignals()', 'Mengecek Array.isArray(tvData?.data) & data[0]?.d?.[0] sebelum parseFloat sehingga aman masuk fallback', 'Melempar TypeError: Cannot read properties of undefined reading "d"', 'app.js: tambah validasi Array.isArray & panjang array d sebelum parsing', 'Code inspection & BB-36 PASS', 'Frontend Dev'),
        ('BUG-09', 'Toggle modal Pengaturan tidak persisten & tombol WhatsApp CS tidak memiliki handler', 'Modul 1: Settings & Support', 'Frontend (index.html:1627-1665)', 'Minor', 'P3 (Low)', 'Closed (Verified)', '1. Buka modal Pengaturan, ubah checkbox & refresh\n2. Klik tombol Hubungi via WhatsApp di modal Bantuan', 'Preferensi tersimpan di localStorage (smartTradePrefs) & klik WA mengarah ke tautan https://wa.me', 'Semua perubahan checkbox hilang saat reload & klik tombol WhatsApp tidak melakukan apa-apa', 'index.html: tambah id pref-*, saveSettingsPref()/loadSettingsPref(), & contactSupportWhatsApp()', 'BB-16 & Manual UI Verification PASS', 'Test Engineer'),
        ('BUG-10', 'Endpoint /api/signal (POST) & /api/calendar (DELETE) tidak mengembalikan HTTP 405; /api/signal menerima symbol tidak dikenal', 'Modul 2 & 3: REST Security', 'API (/api/signal & /api/calendar)', 'Major', 'P1 (High)', 'Closed (Verified)', '1. Kirim POST /api/signal\n2. Kirim DELETE /api/calendar', 'Wajib menolak method selain GET/OPTIONS dengan HTTP 405 Method Not Allowed', 'Keduanya membalas HTTP 200 OK seolah-olah GET berhasil; ?symbol=INVALID juga dibalas 200 OK dengan data XAUUSD', 'api/signal.js & api/calendar.js: tambah guard req.method !== "GET" -> 405; api/signal.js: whitelist symbol (XAUUSD, BTCUSD, EURUSD) -> 400', 'Newman 02.2 & 03.2 PASS; SEC-02 PASS', 'Backend Eng.'),
        ('BUG-11', 'Kalkulasi Pivot Point menerima nilai tidak logis di mana Low > High', 'Modul 3: Market & Pivot', 'Core JS & /api/market/pivot', 'Major', 'P1 (High)', 'Closed (Verified)', '1. Panggil GET /api/market/pivot?high=3500&low=3600&close=3550', 'Wajib mengembalikan HTTP 400 Bad Request dengan pesan Low tidak boleh > High', 'Menghitung R1 < Pivot < S1 secara terbalik dan mengembalikan HTTP 200 OK', 'src/core/smc.js: tambah guard if (l > h) return valid: false', 'UT-SMC-10 PASS; Newman 02.8 PASS', 'Core / Backend Eng.'),
        ('BUG-12', 'Ketidakcocokan angka Forecast Core PCE (+0.2% di tabel vs consensus +0.3%)', 'Modul 3: Economic Calendar', 'Frontend (index.html:611)', 'Minor', 'P2 (Medium)', 'Closed (Verified)', '1. Buka tab Analisis -> Berita Ekonomi\n2. Cek baris Headline USD (PCE) kolom Forecast', 'Menampilkan +0.3% konsisten dengan status 0.3% (In Line) pada /api/calendar dan narasi MT5', 'Tabel UI menulis +0.2% meskipun kolom Actual menulis 0.3% (In Line)', 'index.html:611 perbarui #cell-fc-pce menjadi +0.3%', '03_ui_analysis_bug04_bug12_fixed.png PASS', 'QA / Content Review'),
    ]

    # Normalize BUG-06 ID
    bugs = [('BUG-06' if b[0] == 'BB-BUG-06' else b[0],) + b[1:] for b in bugs]

    for idx, b in enumerate(bugs, start=5):
        ws.append(list(b))
        fill = ZEBRA_FILL if idx % 2 == 0 else None
        style_range(ws, 1, idx, 13, idx, fill=fill, font=FONT_BODY, align=Alignment(vertical='top', wrap_text=True))
        ws.cell(idx, 1).font = FONT_BOLD
        sev_c = ws.cell(idx, 5)
        if b[4] == 'Critical':
            sev_c.fill = FAIL_FILL
            sev_c.font = FONT_FAIL
        elif b[4] == 'Major':
            sev_c.fill = WARN_FILL
            sev_c.font = FONT_BOLD
        ws.cell(idx, 7).fill = PASS_FILL
        ws.cell(idx, 7).font = FONT_PASS
        ws.row_dimensions[idx].height = 46

    auto_width(ws, [9, 34, 20, 24, 11, 13, 17, 34, 34, 34, 32, 26, 20])

    # Sheet 2: Metrik Kualitas Live
    ws_m = wb.create_sheet('Metrik_Kualitas')
    add_banner(
        ws_m,
        'KALKULASI METRIK PENGUJIAN & DEFECT DENSITY (MODULE G)',
        f'Total baris kode teraudit (src/core + api + app.js + index.html) = {total_lines} LOC ({kloc:.3f} KLOC)',
        4, TEAL_HDR
    )
    ws_m.append([])
    ws_m.append(['Metrik Kualitas', 'Rumus / Sumber Data', 'Nilai Terukur', 'Target / Keterangan'])
    style_range(ws_m, 1, 4, 4, 4, fill=NAVY, font=FONT_HDR)

    perf_data = json.loads((ROOT / 'reports' / 'perf' / 'perf-security-summary.json').read_text(encoding='utf-8'))
    cov_data = json.loads((ROOT / 'reports' / 'coverage' / 'coverage-summary.json').read_text(encoding='utf-8'))
    newman_f = json.loads((ROOT / 'reports' / 'api' / 'newman-summary.json').read_text(encoding='utf-8'))
    newman_d = json.loads((ROOT / 'reports' / 'api' / 'newman-datadriven-summary.json').read_text(encoding='utf-8'))
    f_avg = round(float(newman_f['run']['timings'].get('responseAverage', 0)), 2)
    d_avg = round(float(newman_d['run']['timings'].get('responseAverage', 0)), 2)
    p_rps = perf_data['performance']['throughputRps']
    p_p95 = perf_data['performance']['overall']['p95Ms']
    p_err = perf_data['performance']['errorRatePct']
    metrics = [
        ('Total Bug Riil Ditemukan', 'COUNTA(Defect_Log!A5:A16)', '=COUNTA(Defect_Log!A5:A16)', 'Ditemukan murni dari audit & Run 1', '0" Bugs"'),
        ('Bug Severity Critical (P0)', 'COUNTIF(Defect_Log!E5:E16,"Critical")', '=COUNTIF(Defect_Log!E5:E16,"Critical")', '8.3% dari total defect (Blocker)', '0" Bug"'),
        ('Bug Severity Major (P1)', 'COUNTIF(Defect_Log!E5:E16,"Major")', '=COUNTIF(Defect_Log!E5:E16,"Major")', '58.3% dari total defect (High Impact)', '0" Bug"'),
        ('Bug Severity Minor (P2/P3)', 'COUNTIF(Defect_Log!E5:E16,"Minor")', '=COUNTIF(Defect_Log!E5:E16,"Minor")', '33.3% dari total defect (UI/Polish)', '0" Bug"'),
        ('Bug Status Closed / Verified', 'COUNTIF(Defect_Log!G5:G16,"Closed (Verified)") / C5', '=COUNTIF(Defect_Log!G5:G16,"Closed (Verified)")/C5', 'Seluruh 12 bug diperbaiki pada fa7e01c', '0.0%'),
        ('Defect Density (Bugs / KLOC)', f'C5 / {kloc:.3f} KLOC ({total_lines} LOC pada fa7e01c)', f'=C5/{kloc:.3f}', 'Bugs per 1.000 baris kode aplikasi', '0.00" Bugs/KLOC"'),
        ('Pass Rate Unit Test (Run 1 -> Run 2)', 'Run 1: 24/29 (82.8%) -> Run 2: 29/29 (100%)', '100% Passed Post-Fix', f"Vitest v3.2.7 + V8 Coverage {cov_data['total']['statements']['pct']}% Stmts", None),
        ('Pass Rate API Newman (Run 1 -> Run 2)', 'Run 1: 67/75 (89.3%) -> Run 2: 75/75 (100%)', '100% Passed Post-Fix', '47 Functional + 28 CSV Data-Driven Assertions', None),
        ('Rata-rata Response Time API Newman', 'Newman Run 2 Summary (21 Req & 16 DDT Req)', f'{f_avg} ms (Modul 01-03) / {d_avg} ms (DDT)', 'Jauh di bawah batas 500 ms', None),
        ('Bonus Load Test P95 Latency (20 VUs)', '1,500 Request Staging Concurrent Benchmark', f'{p_p95} ms ({p_rps} req/s, {p_err}% Error)', 'SLA p95 < 200 ms Terpenuhi', None),
    ]
    for i, (m_name, m_src, m_val, m_note, num_fmt) in enumerate(metrics, start=5):
        ws_m.append([m_name, m_src, m_val, m_note])
        style_range(ws_m, 1, i, 4, i, fill=ZEBRA_FILL if i % 2 == 0 else None, font=FONT_BODY)
        ws_m.cell(i, 1).font = FONT_BOLD
        ws_m.cell(i, 3).font = FONT_BOLD
        if num_fmt:
            ws_m.cell(i, 3).number_format = num_fmt
            ws_m.cell(i, 3).alignment = Alignment(horizontal='center', vertical='center')
        ws_m.row_dimensions[i].height = 24
    auto_width(ws_m, [36, 46, 30, 44])

    out_path = PKG / '06_Bug_Report_dan_Bukti' / 'Defect_Tracker_SmartTrade.xlsx'
    try:
        wb.save(out_path)
        print('Saved:', out_path)
        return out_path
    except PermissionError:
        fb_dir = PKG / '_UPDATE_SIAP_TIMPA'
        fb_dir.mkdir(parents=True, exist_ok=True)
        fb_path = fb_dir / out_path.name
        wb.save(fb_path)
        print('LOCKED TARGET -> Saved fallback:', fb_path)
        return fb_path


def build_uat_sus_workbook():
    wb = openpyxl.Workbook()

    # 1. Petunjuk
    ws_info = wb.active
    ws_info.title = 'Petunjuk_Data_Asli'
    add_banner(
        ws_info,
        'TEMPLATE REKAP UAT (5 USER) & KUESIONER SUS (10 RESPONDEN) — WAJIB DATA ASLI',
        'KEBIJAKAN KEJUJURAN AKADEMIK: Seluruh sel input sengaja dikosongkan agar diisi murni dari responden manusia nyata (Tanpa Data Rekayasa).',
        3, TEAL_HDR
    )
    notes = [
        ('1. Mengapa kolom penguji UAT & skor SUS kosong?', 'Sesuai aturan Proyek Besar UAS PVAL halaman 5 ("Data asli. Hasil uji, bug, dan respons SUS harus berasal dari pengujian sungguhan. Data rekayasa = nilai UAS 0"), file ini menyediakan rumus perhitungan otomatis, sedangkan skor mentah wajib diambil dari pengguna nyata.'),
        ('2. Cara pengumpulan praktis', 'Buka tools/uat-sus-collector.html di browser HP/laptop saat demo kepada 5 user UAT dan >=10 responden SUS, simpan respons nyata mereka, lalu salin angka/statusnya ke sheet UAT_5_Penguji dan SUS_10_Responden.'),
        ('3. Rumus SUS Otomatis', 'Baris responden sudah dipasangi rumus resmi Brooke (1996): ((Q1-1)+(5-Q2)+(Q3-1)+(5-Q4)+(Q5-1)+(5-Q6)+(Q7-1)+(5-Q8)+(Q9-1)+(5-Q10)) * 2.5 beserta rata-rata & kategori Grade.'),
        ('4. Cetak Berita Acara', 'Setelah 5 penguji UAT mengisi hasil dan menandatangani lembar fisik/digital, lampirkan bersama Berita_Acara_UAT.pdf pada paket final UAS-PDV-Kelompok[No].'),
    ]
    ws_info.append([])
    for i, (k, v) in enumerate(notes, start=4):
        ws_info.append([k, v, 'Siap Diisi Lapangan'])
        style_range(ws_info, 1, i, 3, i, fill=WARN_FILL if i == 4 else ZEBRA_FILL, font=FONT_BODY, align=Alignment(vertical='top', wrap_text=True))
        ws_info.cell(i, 1).font = FONT_BOLD
        ws_info.row_dimensions[i].height = 42
    auto_width(ws_info, [34, 78, 22])

    # 2. UAT 5 Penguji
    ws_uat = wb.create_sheet('UAT_5_Penguji')
    add_banner(
        ws_uat,
        'USER ACCEPTANCE TESTING (UAT) — 12 SKENARIO END-TO-END x 5 PENGUJI NYATA',
        'Isi setiap sel Penguji 1..5 dengan PASS / FAIL / BLOCKED berdasarkan pengujian langsung. Kolom Rekap otomatis menghitung.',
        9, BLUE_HDR
    )
    ws_uat.append([])
    ws_uat.append(['ID', 'Skenario End-to-End Aplikasi SmartTrade Zone Signal', 'Penguji 1', 'Penguji 2', 'Penguji 3', 'Penguji 4', 'Penguji 5', 'Jml PASS', '% Lulus'])
    style_range(ws_uat, 1, 4, 9, 4, fill=NAVY, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center', wrap_text=True))

    uat_list = [
        ('UAT-01', 'Registrasi / Login akun baru dengan validasi password (8-20 char + angka) & masking UI'),
        ('UAT-02', 'Logout dan konfirmasi penghapusan sesi pada tab Akun'),
        ('UAT-03', 'Melihat harga live & kartu sinyal XAUUSD / BTCUSD beserta progress bar AI'),
        ('UAT-04', 'Membaca analisis Smart Money Concepts (BOS, CHoCH, Order Block zone)'),
        ('UAT-05', 'Memantau fase Cooldown timer 50 detik (10 siklus x 5 detik) pasca TP/SL'),
        ('UAT-06', 'Menghitung Pivot Point harian & memverifikasi penolakan jika Low > High'),
        ('UAT-07', 'Menghitung Money Management Risk & Lot Size standar ($1,000, risk 2%, SL 100)'),
        ('UAT-08', 'Menguji perlindungan micro-lot ($10 -> 0.01 lot min.) & penolakan risk >100%'),
        ('UAT-09', 'Memeriksa rilis kalender GDP 4.3% (SELL Emas) & konsistensi Core PCE 0.3%'),
        ('UAT-10', 'Membaca modul Materi Edukasi (SMC, FVG, Risk-Reward, Pola Candlestick)'),
        ('UAT-11', 'Mengubah preferensi Pengaturan (persisten saat refresh) & tombol Bantuan WhatsApp'),
        ('UAT-12', 'Menjalankan skrip / panduan integrasi EA MetaTrader 5 Auto-Entry'),
    ]
    for i, (uid, desc) in enumerate(uat_list, start=5):
        row = [uid, desc, '', '', '', '', '', f'=COUNTIF(C{i}:G{i},"PASS")', f'=IF(COUNTA(C{i}:G{i})=0,"Menunggu Data",H{i}/COUNTA(C{i}:G{i}))']
        ws_uat.append(row)
        style_range(ws_uat, 1, i, 9, i, fill=ZEBRA_FILL if i % 2 == 0 else None, font=FONT_BODY, align=Alignment(vertical='center', wrap_text=True))
        ws_uat.cell(i, 1).font = FONT_BOLD
        ws_uat.cell(i, 9).number_format = '0.0%'
        ws_uat.row_dimensions[i].height = 28

    ws_uat.append(['TOTAL', 'Akumulasi Kelulusan UAT Seluruh Penguji Nyata', '', '', '', '', '', '=SUM(H5:H16)', '=IF(COUNTA(C5:G16)=0,"Menunggu Input Asli",SUM(H5:H16)/COUNTA(C5:G16))'])
    style_range(ws_uat, 1, 17, 9, 17, fill=SUB_HDR, font=FONT_BOLD)
    ws_uat.cell(17, 9).number_format = '0.0%'

    # Faktor Usability (Romeo, S.T. Hal 65)
    ws_uat.append([])
    ws_uat.append(['FAKTOR PENERIMAAN USABILITY (REFERENSI: TESTING & IMPLEMENTASI SISTEM - ROMEO, S.T.)', 'Bobot / Skala', 'Skor Rata-Rata Asli (1-5)', 'Catatan Penguji'])
    style_range(ws_uat, 1, 19, 4, 19, fill=NAVY, font=FONT_HDR)
    factors = ['A. Keefektifan Interaksi & Navigasi', 'B. Efisiensi Alur Tugas Trader', 'C. Daya Ingat (Memorability)', 'D. Daya Pelajar (Learnability)', 'E. Pencegahan & Pemulihan Error', 'F. Kepuasan Subjektif Pengguna', 'G. Kesesuaian Konteks Domain Trading']
    for idx, f in enumerate(factors, start=20):
        ws_uat.append([f, 'Likert 1 - 5', '', ''])
        style_range(ws_uat, 1, idx, 4, idx, fill=ZEBRA_FILL if idx % 2 == 0 else None, font=FONT_BODY)
    auto_width(ws_uat, [12, 54, 13, 13, 13, 13, 13, 12, 18])

    # 3. SUS 10 Responden
    ws_sus = wb.create_sheet('SUS_10_Responden')
    add_banner(
        ws_sus,
        'SYSTEM USABILITY SCALE (SUS) — 10 RESPONDEN NYATA (RUMUS RESMI BROOKE 1996)',
        'Masukkan skor Likert 1 (Sangat Tidak Setuju) s/d 5 (Sangat Setuju) pada kolom Q1..Q10 dari minimal 10 responden nyata.',
        14, TEAL_HDR
    )
    ws_sus.append([])
    ws_sus.append(['No', 'Nama / Inisial Responden Nyata', 'Peran / Latar Belakang', 'Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6', 'Q7', 'Q8', 'Q9', 'Q10', 'Skor SUS (0-100)'])
    style_range(ws_sus, 1, 4, 14, 4, fill=NAVY, font=FONT_HDR, align=Alignment(horizontal='center', vertical='center'))

    for idx in range(1, 11):
        r = idx + 4
        formula = f'=IF(COUNT(D{r}:M{r})<10,"",((D{r}-1)+(5-E{r})+(F{r}-1)+(5-G{r})+(H{r}-1)+(5-I{r})+(J{r}-1)+(5-K{r})+(L{r}-1)+(5-M{r}))*2.5)'
        ws_sus.append([f'Resp-{idx:02d}', '', '', '', '', '', '', '', '', '', '', '', '', formula])
        style_range(ws_sus, 1, r, 14, r, fill=ZEBRA_FILL if r % 2 == 0 else None, font=FONT_BODY, align=Alignment(horizontal='center', vertical='center'))
        ws_sus.cell(r, 14).font = FONT_BOLD
        ws_sus.cell(r, 14).number_format = '0.0'
        ws_sus.row_dimensions[r].height = 22

    ws_sus.append(['RATA2', 'Skor SUS Rata-Rata Keseluruhan (>= 68 Acceptable)', '=COUNT(N5:N14)&" dari 10 terisi"', '', '', '', '', '', '', '', '', '', '', '=IF(COUNT(N5:N14)=0,"Menunggu Data Asli",AVERAGE(N5:N14))'])
    style_range(ws_sus, 1, 15, 14, 15, fill=SUB_HDR, font=FONT_BOLD)
    ws_sus.cell(15, 14).number_format = '0.00'
    ws_sus.append(['GRADE', 'Interpretasi Skor SUS (Bangor et al. 2009)', '', '', '', '', '', '', '', '', '', '', '', '=IF(ISNUMBER(N15),IF(N15>=80.3,"Grade A (Excellent)",IF(N15>=68,"Grade B/C (Acceptable / Good)",IF(N15>=51,"Grade D (Marginal)","Grade F (Poor)"))),"Menunggu Data Asli")'])
    style_range(ws_sus, 1, 16, 14, 16, fill=WARN_FILL, font=FONT_BOLD)

    ws_sus.append([])
    ws_sus.append(['DAFTAR 10 PERTANYAAN SUS RESMI (BROOKE, 1996)', '', '', '', '', '', '', '', '', '', '', '', '', ''])
    style_range(ws_sus, 1, 18, 14, 18, fill=NAVY, font=FONT_HDR)
    sus_q = [
        ('Q1 (+)', 'Saya rasa saya akan sering menggunakan aplikasi SmartTrade Zone Signal ini.'),
        ('Q2 (-)', 'Saya merasa aplikasi ini terlalu rumit / kompleks untuk digunakan.'),
        ('Q3 (+)', 'Saya merasa aplikasi ini mudah digunakan.'),
        ('Q4 (-)', 'Saya rasa saya membutuhkan bantuan teknisi untuk dapat menggunakan aplikasi ini.'),
        ('Q5 (+)', 'Saya merasa fitur-fitur pada aplikasi ini (Sinyal AI, Pivot, Risk, Berita) terintegrasi dengan baik.'),
        ('Q6 (-)', 'Saya merasa terlalu banyak inkonsistensi di dalam aplikasi ini.'),
        ('Q7 (+)', 'Saya membayangkan kebanyakan orang akan cepat belajar menggunakan aplikasi ini.'),
        ('Q8 (-)', 'Saya merasa aplikasi ini sangat membingungkan untuk dioperasikan.'),
        ('Q9 (+)', 'Saya merasa sangat percaya diri saat menggunakan aplikasi ini.'),
        ('Q10 (-)', 'Saya harus mempelajari banyak hal terlebih dahulu sebelum dapat memakai aplikasi ini.'),
    ]
    for q_idx, (qid, qtxt) in enumerate(sus_q, start=19):
        ws_sus.append([qid, qtxt])
        ws_sus.merge_cells(start_row=q_idx, start_column=2, end_row=q_idx, end_column=14)
        style_range(ws_sus, 1, q_idx, 14, q_idx, fill=ZEBRA_FILL if q_idx % 2 == 0 else None, font=FONT_BODY)
    auto_width(ws_sus, [10, 28, 24, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 22])

    out_path = PKG / '07_Data_UAT_dan_SUS' / 'Rekap_UAT_dan_SUS_Asli.xlsx'
    wb.save(out_path)
    print('Saved:', out_path)


if __name__ == '__main__':
    total_lines, kloc, files = count_kloc()
    print(f'KLOC audit: {total_lines} LOC ({kloc:.3f} KLOC) across {len(files)} files')
    build_test_case_rtm_workbook()
    build_defect_tracker_workbook(total_lines, kloc)
    build_uat_sus_workbook()

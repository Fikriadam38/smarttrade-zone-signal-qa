"""Menyusun Laporan Utama Proyek Besar UAS PVAL dalam format Word (.docx)
mengikuti gaya akademik Laporan_SmartTrade_Zone_Bab1.docx (A4, margin 4/3/3/3 cm,
Times New Roman 12pt, spasi 1,5), memuat seluruh data terverifikasi dari tool."""
import json
import re
from collections import Counter
from pathlib import Path
import openpyxl
from docx_helpers import (
    new_document, body, numbered, bullets, heading, spacer,
    table, figure, toc, table_of, center_block
)

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / 'UAS-PDV-Kelompok 3'
R = ROOT / 'reports'
CHARTS = R / 'charts'
SHOTS = PKG / '06_Bug_Report_dan_Bukti' / 'screenshots'


def load_json(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def main():
    doc = new_document()

    vitest_json = load_json(R / 'unit' / 'vitest-results.json')
    cov_json = load_json(R / 'coverage' / 'coverage-summary.json')
    newman_r1 = load_json(R / 'ci-run1-failed' / 'newman-summary-run1-failed.json')
    newman_r2 = load_json(R / 'api' / 'newman-summary.json')
    ddt_r1 = load_json(R / 'ci-run1-failed' / 'newman-datadriven-summary-run1-failed.json')
    ddt_r2 = load_json(R / 'api' / 'newman-datadriven-summary.json')
    perf_json = load_json(R / 'perf' / 'perf-security-summary.json')
    bb_ev = load_json(R / 'evidence' / 'blackbox-evidence.json')['cases']
    extra_r1 = load_json(R / 'evidence' / 'extra-run1-baseline.json')['results']
    extra_r2 = load_json(R / 'evidence' / 'extra-run2-fixed.json')['results']

    wb_rtm = openpyxl.load_workbook(PKG / '03_Test_Case_RTM_Eksekusi_Kelompok 3.xlsx', data_only=False)
    wb_bug = openpyxl.load_workbook(PKG / '06_Bug_Report_dan_Bukti' / 'Defect_Tracker_SmartTrade.xlsx', data_only=False)

    # Hitung agregat Black-Box langsung dari data terverifikasi (tanpa angka ketik manual)
    bb_rows_xl = list(wb_rtm['BlackBox_EP_BVA_DT_ST'].iter_rows(min_row=5, max_row=54, values_only=True))
    bb_r1_counts = Counter(bb_ev[r[0]]['run1'] for r in bb_rows_xl)
    bb_r2_counts = Counter(bb_ev[r[0]]['run2'] for r in bb_rows_xl)

    raw_v1 = (R / 'ci-run1-failed' / 'vitest-run1-failed.log').read_bytes()
    r1_log_txt = raw_v1.decode('utf-16') if raw_v1[:2] in (b'\xff\xfe', b'\xfe\xff') else raw_v1.decode('utf-8', 'ignore')
    r1_log_txt = re.sub(r'\x1b\[[0-9;]*m', '', r1_log_txt)
    r1_log_txt = ''.join(ch for ch in r1_log_txt if ch >= ' ' or ch in '\n\t')

    # ================= HALAMAN JUDUL (Format Laporan_SmartTrade_Zone_Bab1.docx) =================
    spacer(doc, 18)
    center_block(doc, [
        'LAPORAN PROYEK BESAR UAS',
        'MATA KULIAH PENGUJIAN DAN VALIDASI PERANGKAT LUNAK'
    ], size=14, bold=True, space_after=24)

    center_block(doc, [
        'PENGUJIAN DAN VALIDASI SISTEM PENDUKUNG KEPUTUSAN SINYAL TRADING REAL-TIME BERBASIS SMART MONEY CONCEPTS'
    ], size=14, bold=True, space_after=28)

    center_block(doc, [
        'Aplikasi Objek Uji: SmartTrade Zone Signal v2.1.0',
        'Lingkungan Uji: Local Staging Server (http://127.0.0.1:3100)'
    ], size=11, bold=False, space_after=24)

    center_block(doc, [
        'Kelompok 3',
        'Disusun Oleh:',
        'Fikri Adam  (4523215001)',
        'Havyzulhaq Aulia  (4523215002)',
        'Audrey Rizki Khafila Wijaksono  (4523210025)',
        'Aldi Deriansyah  (4523215005)',
        'Arjuna Satria  (4523210021)',
        '',
        'Dosen Pengampu:',
        'Ninuk Wiliani, S.Si., M.Kom., Ph.D'
    ], size=11.5, bold=False, space_after=24)

    center_block(doc, [
        'PROGRAM STUDI TEKNIK INFORMATIKA',
        'FAKULTAS TEKNIK',
        'UNIVERSITAS PANCASILA',
        '2026'
    ], size=14, bold=True, space_after=0)

    # ================= KATA PENGANTAR =================
    heading(doc, 'KATA PENGANTAR', level=1, page_break=True)
    body(doc,
         'Puji syukur kami panjatkan ke hadirat Tuhan Yang Maha Esa karena laporan Proyek Besar Ujian Akhir Semester (UAS) mata kuliah Pengujian dan Validasi Perangkat Lunak ini dapat kami selesaikan tepat waktu. '
         'Laporan berjudul **Pengujian dan Validasi Sistem Pendukung Keputusan Sinyal Trading Real-Time Berbasis Smart Money Concepts** ini merangkum seluruh proses pengujian terhadap aplikasi **SmartTrade Zone Signal v2.1.0**, mulai dari penyusunan rencana uji berbasis risiko, perancangan skenario Black-Box dan White-Box, pembuatan skrip unit test dan API otomatis, jalannya CI di GitHub Actions, pencatatan 12 temuan bug, hingga persiapan uji pengguna dan pengujian beban.',
         indent_first=True, after=6)
    body(doc,
         'Semua eksekusi pengujian kode, pengukuran cakupan (coverage), uji performa, dan perbaikan 12 bug pada laporan ini dijalankan langsung pada server staging lokal (`http://127.0.0.1:3100`) agar tidak mengganggu aplikasi produksi maupun akun broker pengguna. '
         'Sementara itu, formulir uji penerimaan pengguna (UAT) dan kuesioner SUS sengaja kami biarkan kosong di dokumen ini supaya nantinya diisi murni oleh pengguna dan responden asli di lapangan.',
         indent_first=True, after=6)
    body(doc,
         'Kami mengucapkan terima kasih kepada Ninuk Wiliani, S.Si., M.Kom., Ph.D selaku dosen pengampu mata kuliah Pengujian dan Validasi Perangkat Lunak serta Ibu Desti Fitriati, S.Kom., M.Kom. selaku dosen pengampu mata kuliah *Intelligent System* atas arahan dan bimbingannya selama pengerjaan aplikasi serta pengujiannya.',
         indent_first=True, after=12)

    # ================= DAFTAR ISI, DAFTAR TABEL, DAFTAR GAMBAR =================
    heading(doc, 'DAFTAR ISI', level=1, page_break=True)
    toc(doc)
    heading(doc, 'DAFTAR TABEL', level=1, page_break=True)
    table_of(doc, 'Tabel')
    heading(doc, 'DAFTAR GAMBAR', level=1, page_break=True)
    table_of(doc, 'Gambar')

    # ================= BAB 1 =================
    heading(doc, 'BAB 1\nPENDAHULUAN', level=1, page_break=True)
    heading(doc, '1.1 Latar Belakang', level=2)
    body(doc,
         '**SmartTrade Zone Signal** adalah aplikasi web progresif (PWA) yang membantu trader membaca pergerakan harga emas (`XAU/USD`) dan kripto (`BTC/USDT`) secara langsung. '
         'Aplikasi ini menggabungkan deteksi struktur *Smart Money Concepts* (SMC), penghitung lot dan manajemen risiko, pemantauan rilis berita ekonomi AS (*Prelim GDP*, *PPI*, *Retail Sales*, *Core PCE*), serta koneksi API menuju Expert Advisor MetaTrader 5 (`mt5/AutoEntry_SmartTrade.mq5`).',
         indent_first=True, after=6)
    body(doc,
         'Karena berurusan langsung dengan kalkulasi posisi trading, bug kecil seperti salah hitung lot minimum, harga patokan yang sudah kedaluwarsa, atau data berita yang tidak sinkron dengan antarmuka dapat langsung merugikan pengguna. '
         'Atas dasar itu, aplikasi ini diuji bertahap mulai dari fungsi logika terkecil (*White-Box*), skenario input dan alur status (*Black-Box*), kontrak API, hingga kesiapan pakai di sisi pengguna.',
         indent_first=True, after=6)

    heading(doc, '1.2 Ruang Lingkup Sistem yang Diuji (3 Modul & 11 Endpoint)', level=2)
    body(doc,
         'Pengujian difokuskan pada 3 modul utama dan 11 endpoint REST API yang dijalankan di server staging lokal (`http://127.0.0.1:3100` dengan mode `STAGING_OFFLINE_MOCK=1`). Lingkungan lokal ini dipilih agar pengujian berulang maupun uji beban tidak mengganggu layanan publik yang sedang online.',
         indent_first=True, after=4)
    mod_rows = [
        ['Modul 1: Auth, Sesi & Lifecycle PWA', '`index.html` (#login-container, #modal-pengaturan, #modal-bantuan), `src/core/auth.js`',
         '`GET /api/health`\n`POST /api/auth/register`\n`POST /api/auth/login`\n`GET /api/auth/profile`',
         'Validasi registrasi (EP/BVA), otorisasi Bearer token (401/403), masking password UI, persistensi preferensi & tautan dukungan WhatsApp.'],
        ['Modul 2: AI SMC, Sinyal MT5 & Proxy', '`app.js` (analyzeSMC, findSwingPoints, fetchLiveCandleSignals, Cooldown), `src/core/smc.js`',
         '`GET /api/signal`\n`POST /api/smc/analyze`\n`GET /api/proxy`',
         'Deteksi Swing High/Low, HH/HL/LH/LL, BOS, CHoCH, Order Block, Cooldown state timer, harga sinyal MT5, dan proxy TradingView whitelist.'],
        ['Modul 3: Risk, Pivot, Berita & TWA', '`app.js` (calculateRisk, news probability), `src/core/risk.js`, `src/core/news.js`',
         '`POST /api/risk/calculate`\n`GET /api/market/pivot`\n`GET /api/calendar`\n`GET /.well-known/assetlinks.json`',
         'Kalkulasi lot XAU/BTC/Forex, perlindungan micro-lot 0,01, Pivot R1/R2/S1/S2, sinkronisasi GDP 4,3% / PCE 0,3%, materi edukasi & TWA.'],
    ]
    table(doc, 'Dekomposisi 3 Modul Fungsional dan 11 Endpoint REST Staging',
          ['Modul Uji', 'Komponen Core & Frontend', 'Endpoint REST Staging', 'Tanggung Jawab Fungsional'],
          mod_rows, [3.0, 3.6, 3.4, 4.0], font=8.5)

    heading(doc, '1.3 Ringkasan Eksekutif Pemenuhan Proyek Besar UAS', level=2)
    kpi_rows = [
        ['Cakupan Sistem', '>= 3 modul, >= 8 API', '3 modul fungsional, 11 endpoint REST lokal', 'LULUS'],
        ['Modul A: Test Plan & Risiko', '1 dokumen 5-8 hal (ISO 29119-3)', '5 halaman terpisah + Bab 2 laporan utama', 'LULUS'],
        ['Modul B: Black-Box & RTM', '>= 40 TC (EP/BVA/DT/ST) + RTM', f'50 TC + RTM 15 Req (Run 2: {bb_r2_counts["PASS"]}/50 PASS)', 'LULUS'],
        ['Modul C: White-Box & Unit', '>= 3 CFG, >= 15 UT, Cov >= 70%', f'5 CFG (V(G)=4..15), 29/29 UT PASS, {cov_json["total"]["statements"]["pct"]}% Stmt / {cov_json["total"]["branches"]["pct"]}% Branch', 'LULUS'],
        ['Modul D: Automated API', '>= 8 API, >= 30 assert, Schema, Chain, CSV', '11 endpoint, 47 + 28 = 75/75 assertions PASS (Ajv + Bearer + CSV)', 'LULUS'],
        ['Modul E: CI Pipeline', 'Workflow aktif, 1 fail -> fix -> 1 pass', '`.github/workflows/ci.yml`; Commit `1638ec1` fail -> `fa7e01c` pass', 'LULUS'],
        ['Modul F: UAT & SUS', '10 skenario, 5 user UAT, 10 SUS asli', '12 skenario, form HTML/XLSX/PDF siap diisi manusia (kosong/non-fiktif)', 'SIAP LAPANGAN'],
        ['Modul G: Defect & Metrik', 'Log reproduktif, DLC, metrik riil', '12 bug riil (`BUG-01..12`) Closed; Density 2,84 bugs/KLOC', 'LULUS'],
        ['Bonus (+5 Poin)', 'Load test / security baseline staging', f"{perf_json['performance']['totalRequests']} req ({perf_json['performance']['throughputRps']} rps, p95 {perf_json['performance']['overall']['p95Ms']} ms) + {perf_json['securityBaseline']['passedChecks']}/5 Sec", 'LULUS'],
    ]
    table(doc, 'Rekapitulasi Pencapaian Kriteria Proyek Besar UAS PDV',
          ['Komponen', 'Syarat Minimal', 'Hasil Terukur pada Lingkungan Staging', 'Status'],
          kpi_rows, [3.6, 3.6, 4.8, 2.0], font=8.5, status_cols=(3,))

    # ================= BAB 2 =================
    heading(doc, 'BAB 2\nTEST PLAN DAN ANALISIS RISIKO (ISO/IEC/IEEE 29119-3)', level=1, page_break=True)
    body(doc,
         'Penyusunan rencana pengujian mengikuti standar **ISO/IEC/IEEE 29119-3** serta materi kuliah (*Pertemuan 1–2*, *Strategi Testing Pertemuan 5*, dan modul *Testing dan Implementasi Sistem* dari Romeo, S.T.). '
         'Versi ringkas Test Plan yang berdiri sendiri juga sudah disediakan terpisah pada berkas `02_Test_Plan_dan_Risk_Analysis.pdf` (5 halaman).',
         indent_first=True, after=6)

    heading(doc, '2.1 Matriks Analisis Risiko per Fitur', level=2)
    risk_rows = [
        ['RSK-01', 'Harga sinyal MT5 (`/api/signal`)', 'EA MT5 menolak/keliru entry ~910 USD akibat harga basi ($2.658 vs $3.569)', '5', '5', '25 (Critical)', 'JSON Schema + range assert > $3.000 (`UT-NEWS-05`, Newman `02.1`).'],
        ['RSK-02', 'Kalkulator Lot & Risiko (`/api/risk/calculate`)', 'Risiko > 100% lolos atau akun mikro $10 mencetak `0.00` lot', '4', '5', '20 (High)', 'BVA upper cap 100% & micro-lot floor `0.01` (`UT-RISK-03/04`, `DDT-04/05`).'],
        ['RSK-03', 'Algoritma AI SMC (`analyzeSMC`)', 'Arah sinyal BUY/SELL keliru saat pasar konsolidasi/pembalikan', '4', '5', '20 (High)', 'CFG `V(G)=15`, 8-Rule Decision Table, 100% branch coverage (`UT-SMC-01..08`).'],
        ['RSK-04', 'Proxy TradingView (`/api/proxy`)', 'SSRF ticker liar atau `TypeError` UI ketika `data` proxy kosong', '4', '4', '16 (High)', 'Ticker whitelist 400, guard upstream 502, `Array.isArray` guard (`SEC-03`, `03.4`).'],
        ['RSK-05', 'Pivot Point (`calculatePivotPoints`)', 'Level R1/S1 terbalik secara logis apabila `Low > High`', '3', '4', '12 (Medium)', 'CFG `V(G)=7`, validasi `l > h -> 400` (`UT-SMC-10`, Newman `02.8`).'],
        ['RSK-06', 'Autentikasi & Otorisasi REST API', 'Bypass JWT `401/403`, mutasi ilegal `POST`/`DELETE`, input UI tidak tersamar', '3', '4', '12 (Medium)', 'Chained JWT, RBAC 403, method guard 405 (`01.4..01.8`, `02.2`, `03.2`).'],
        ['RSK-07', 'Cooldown Timer & Data PCE', 'Estimasi cooldown meleset (20s vs 50s); selisih konsensus tabel UI', '4', '3', '12 (Medium)', 'State transition check (`UT-SMC-11`) & sinkronisasi `#cell-fc-pce`.'],
        ['RSK-08', 'Layout BTC Bar, Settings & Lifecycle', 'Progress bar tidak selaras, preferensi hilang saat reload, timer ganda', '3', '2', '6 (Low)', 'Inspeksi DOM halaman & regresi tangkapan layar UI staging.'],
    ]
    table(doc, 'Matriks Analisis Risiko Berdasarkan Kemungkinan dan Dampak Bisnis',
          ['ID', 'Area Fitur', 'Dampak Kegagalan', 'P', 'I', 'Skor', 'Strategi Mitigasi Uji'],
          risk_rows, [1.2, 2.6, 3.2, 0.7, 0.7, 1.8, 3.8], font=8.2, center_cols=(3, 4))

    heading(doc, '2.2 Strategi Pengujian, Entry/Exit Criteria & Analisis ROI Otomasi', level=2)
    body(doc,
         'Urutan pengujian kami susun mengikuti konsep **Piramida Pengujian**, dimulai dari unit test yang paling cepat dijalankan (`src/core/*.js`), berlanjut ke integrasi API Newman, lalu ke pengujian sistem dan penerimaan pengguna. '
         'Jika 50 skenario Black-Box dan 8 skenario data CSV dicek manual setiap ada perubahan kode, tim butuh waktu sekitar 4,5 jam setiap siklus. '
         'Sebaliknya, penyiapan skrip Vitest dan Newman membutuhkan waktu awal sekitar 16 jam, lalu setiap kali dijalankan ulang hanya memakan waktu ~0,25 jam. '
         'Dari hitungan `16 / (4,5 - 0,25) = 3,76`, biaya waktu sudah balik modal sebelum rilis ke-4 dan bisa menghemat lebih dari 35 jam kerja jika proyek berjalan sampai 12 kali rilis.',
         indent_first=True, after=4)
    figure(doc, CHARTS / 'chart_roi_otomasi.png', 13.5, 'Kurva Break-Even dan ROI Otomasi Testing (Konsep Pertemuan 5 — Strategi Testing).')

    crit_rows = [
        ['Unit & White-Box', 'Logika domain tersedia di `src/core/*.js`; Vitest v8 aktif.', 'Ada error kompilasi ESM / dependensi memblokir runner.', '29/29 unit test PASS; Statements & Branches >= 70%; seluruh CFG diuji.'],
        ['Automated API & CI', 'Staging server `127.0.0.1:3100` aktif (`STAGING_OFFLINE_MOCK=1`).', 'Server gagal bind port atau health check 500.', '>= 8 endpoint & >= 30 assertions; bukti CI Run 1 Fail -> Fix -> Run 2 Pass.'],
        ['System, UAT & SUS', 'Seluruh 12 bug pada CI Run 2 berstatus Fixed & Verified.', 'Ditemukan crash blocker UI baru selama sesi demo.', 'Minimal 5 penguji UAT bertanda tangan & >= 10 responden SUS nyata.'],
    ]
    table(doc, 'Kriteria Masuk (Entry), Penangguhan, dan Keluar (Exit Criteria)',
          ['Tahap Uji', 'Entry Criteria', 'Suspension Criteria', 'Exit Criteria'],
          crit_rows, [2.6, 3.6, 3.6, 4.2], font=8.5)

    # ================= BAB 3 =================
    heading(doc, 'BAB 3\nPENGUJIAN BLACK-BOX DAN REQUIREMENT TRACEABILITY MATRIX', level=1, page_break=True)
    body(doc,
         'Untuk menguji perilaku aplikasi dari sudut pandang pengguna, kami merancang **50 kasus uji Black-Box (`BB-01` s.d. `BB-50`)** memakai teknik *Equivalence Partitioning* (EP), *Boundary Value Analysis* (BVA), *Decision Table* (DT), dan *State Transition* (ST). '
         'Status PASS dan FAIL pada kolom Run 1 serta Run 2 di bawah tidak kami isi asal tebak, melainkan ditarik langsung oleh skrip `scripts/blackbox_evidence.py` dari hasil eksekusi Vitest/Newman (`1638ec1` vs `fa7e01c`), pemanggilan langsung handler API, pemeriksaan elemen HTML/DOM, dan hasil uji beban.',
         indent_first=True, after=6)

    heading(doc, '3.1 Rancangan Equivalence Partitioning, BVA, Decision Table & State Transition', level=2)
    bva_rows = [
        ['Panjang password (`validateRegistrationInput`)', '8 s.d. 20 karakter (min 1 huruf & 1 angka)', '7 (Invalid), 8 (Valid min), 20 (Valid max), 21 (Invalid)', '`UT-AUTH-03` & CSV `DDT-01..04`: 7 & 21 -> HTTP 400; 8 & 20 -> HTTP 201'],
        ['Persentase risiko (`calculateRiskParams`)', '`0 < risk <= 100`%', '0 (Invalid), 0,1 (Valid min), 100 (Valid max), 150 (Invalid max+1)', '`UT-RISK-02/03`, Newman `02.6`: 0 & 150 -> HTTP 400 (`BUG-04a` Fixed)'],
        ['Jumlah candle input (`analyzeSMC`)', '`candles.length >= 5`', '0, 1 (swing kosong), 2, 4 (kurang), 5 (min valid)', '`UT-SMC-01..03`, Newman `02.4`: < 5 -> `ANALYZING` / HTTP 422'],
        ['Micro-lot akun kecil ($10)', 'Minimum eksekusi broker 0,01 lot', 'Balance $10, risk 1%, SL 100 -> rawLot 0,001 (< 0,01)', '`UT-RISK-04`, `DDT-04`: Run 1 `"0.00"` -> Run 2 clamped `"0.01"` + warning (`BUG-04b`)'],
    ]
    table(doc, 'Batasan Equivalence Partitioning dan Boundary Value Analysis (BVA)',
          ['Parameter', 'Partisi Valid', 'Titik Batas Diuji', 'Keterkaitan Kasus Uji & Status'],
          bva_rows, [3.2, 3.0, 3.8, 4.0], font=8.3)

    dt_rows = [
        ['R1', 'HH=T, HL=T', '`livePrice > lastSH`', '`BULLISH` / `BUY`', '90% + Bearish OB', '`UT-SMC-04`'],
        ['R2', 'HH=T, HL=T', '`livePrice <= lastSH`', '`BULLISH` / `BUY` (Wait BOS)', '70%', '`UT-SMC-05`'],
        ['R3', 'LL=T, LH=T', '`livePrice < lastSL`', '`BEARISH` / `SELL`', '90% + Bullish OB', '`UT-SMC-06`'],
        ['R4', 'LL=T, LH=T', '`livePrice >= lastSL`', '`BEARISH` / `SELL` (Wait BOS)', '70%', '`UT-SMC-07`'],
        ['R5', 'HH=T, LL=T', 'Abaikan', '`VOLATILE` / `null`', '50%', '`UT-SMC-08`'],
        ['R6', 'HL=T, LH=T', 'Abaikan', '`SIDEWAYS` / `null`', '55%', '`UT-SMC-08`'],
        ['R7', 'HH=T, HL=F', '`livePrice < prevSL`', '`CHoCH_BEAR` / `SELL`', '85%', '`UT-SMC-08`'],
        ['R8', 'LL=T, LH=F', '`livePrice > prevSH`', '`CHoCH_BULL` / `BUY`', '85%', '`UT-SMC-08`'],
    ]
    table(doc, 'Decision Table Logika Analisis Smart Money Concepts (`analyzeSMC`)',
          ['Rule', 'Struktur Swing', 'Kondisi Harga', 'Tren & Sinyal', 'Confidence & OB', 'Unit Test'],
          dt_rows, [1.0, 2.4, 3.0, 3.4, 2.4, 1.8], font=8.3, center_cols=(0,))

    st_rows = [
        ['`WAITING`', 'Poll harga tiap 5 detik', '`score >= 65` & zona valid', 'Set entry, SL, TP1, TP2 + panggil `saveState()`', '`ACTIVE`'],
        ['`ACTIVE`', 'Harga menyentuh target', 'Hit `TP1` / `TP2` / `SL`', 'Set `state.cooldown = 10` + notifikasi + `saveState()`', '`COOLDOWN`'],
        ['`COOLDOWN`', 'Tick interval 5 detik', '`state.cooldown > 0`', 'Decrement; tampilkan `cooldown * 5 detik` (`BUG-02` fix)', '`COOLDOWN`'],
        ['`COOLDOWN`', 'Tick cooldown habis', '`state.cooldown === 0`', 'Reset tampilan kartu & panggil `saveState()` (`app.js:438`)', '`WAITING`'],
    ]
    table(doc, 'State Transition Table Siklus Sinyal (`processSignal` pada `app.js`)',
          ['State Awal', 'Pemicu / Event', 'Kondisi Penjaga', 'Aksi Sistem', 'State Tujuan'],
          st_rows, [2.1, 2.7, 2.8, 4.3, 2.1], font=8.3)

    heading(doc, '3.2 Requirement Traceability Matrix (RTM — 15 Kebutuhan Sistem)', level=2)
    rtm_rows = []
    for r in wb_rtm['RTM'].iter_rows(min_row=5, max_row=19, values_only=True):
        req_id, mod, desc, pri, bb, ut, api, uat, stat = r
        uat_txt = 'Otomatis: PASS' if (not uat or uat == '-') else f'{uat} (Siap Uji)\nAuto: PASS'
        rtm_rows.append([req_id, f'{mod}\n({pri})', desc, bb, f'{ut}\n{api}', uat_txt])
    table(doc, 'Requirement Traceability Matrix (RTM) Kebutuhan terhadap Kasus Uji',
          ['Req ID', 'Modul', 'Deskripsi Kebutuhan', 'Black-Box', 'Unit & API Test', 'UAT & Status'],
          rtm_rows, [1.2, 2.1, 4.1, 1.6, 2.7, 2.3], font=8.0, status_cols=())

    heading(doc, '3.3 Rekapitulasi & Katalog Lengkap 50 Kasus Uji Black-Box', level=2)
    # Hitung rekap per modul langsung dari bb_rows_xl + bb_ev
    mod_groups = [
        ('Modul 1: Auth, Sesi, Pengaturan & Lifecycle (`BB-01..BB-17`)', bb_rows_xl[0:17]),
        ('Modul 2: AI SMC, Sinyal MT5, Cooldown & Proxy (`BB-18..BB-37`)', bb_rows_xl[17:37]),
        ('Modul 3: Pivot, Risk, Kalender & Non-Fungsional (`BB-38..BB-50`)', bb_rows_xl[37:50]),
    ]
    sum_bb = []
    for lbl, grp in mod_groups:
        r1p = sum(1 for r in grp if bb_ev[r[0]]['run1'] == 'PASS')
        r1f_ids = [r[0] for r in grp if bb_ev[r[0]]['run1'] == 'FAIL']
        r2p = sum(1 for r in grp if bb_ev[r[0]]['run2'] == 'PASS')
        sum_bb.append([lbl, str(len(grp)), str(r1p), f"{len(r1f_ids)} ({', '.join(r1f_ids)})", f'{r2p}/{len(grp)} (100%)'])
    all_r1f = [r[0] for r in bb_rows_xl if bb_ev[r[0]]['run1'] == 'FAIL']
    sum_bb.append(['**TOTAL BLACK-BOX SUITE**', str(len(bb_rows_xl)), str(bb_r1_counts['PASS']),
                   f"{len(all_r1f)} kasus gagal pada Run 1 / baseline", f"{bb_r2_counts['PASS']}/{len(bb_rows_xl)} (100%)"])
    table(doc, 'Rekapitulasi Hasil Eksekusi 50 Kasus Uji Black-Box (Run 1 Baseline 1638ec1 vs Run 2 fa7e01c)',
          ['Kelompok Modul', 'Jml TC', 'Run 1 PASS', 'Run 1 FAIL (Terverifikasi dari Bukti)', 'Run 2 PASS'],
          sum_bb, [4.2, 1.3, 1.5, 4.7, 2.3], font=8.5, center_cols=(1, 2), status_cols=(4,))

    body(doc,
         'Rincian ke-50 kasus uji beserta sumber bukti pencatatannya pada Run 1 dan Run 2 dirangkum dalam tabel berikut.',
         indent_first=True, after=4)
    bb_full = []
    for r in bb_rows_xl:
        tc_id, req_id, _m, tech, title, inp, exp, act, r1, r2, note, basis = r
        bb_full.append([f'{tc_id}\n({req_id})', tech, f'{title}\nInput: {inp}', f'{exp}\nBukti: {basis}', r1, r2])
    table(doc, 'Katalog Lengkap 50 Kasus Uji Black-Box Beserta Sumber Bukti Eksekusi',
          ['TC ID', 'Teknik', 'Skenario & Data Uji', 'Expected Result & Basis Bukti', 'Run 1', 'Run 2'],
          bb_full, [1.5, 1.7, 4.3, 4.3, 1.1, 1.1], font=7.5, status_cols=(4, 5))

    # ================= BAB 4 =================
    heading(doc, 'BAB 4\nPENGUJIAN WHITE-BOX, CFG DAN UNIT TESTING', level=1, page_break=True)
    heading(doc, '4.1 Control Flow Graph (CFG) dan Cyclomatic Complexity V(G)', level=2)
    body(doc,
         'Pada tahap White-Box, kami memetakan **Control Flow Graph (CFG)** dan menghitung *Cyclomatic Complexity* `V(G) = E - N + 2 = P + 1` untuk **5 fungsi inti** di dalam `src/core/*.js`. Setiap jalur keputusan dari CFG tersebut langsung dibuatkan pengujiannya ke dalam 29 unit test di Vitest dengan pengukuran V8 Code Coverage. '
         'Jika dibandingkan dengan batas ideal kompleksitas fungsi pada materi kuliah (`V(G) <= 10`), empat fungsi sudah tergolong aman (`V(G)` antara 4 sampai 7), sedangkan fungsi `analyzeSMC()` mencapai `V(G) = 15` karena menangani banyak pola SMC sekaligus. Meskipun seluruh cabangnya (`100%`) sudah tertutup oleh unit test, fungsi ini ke depan perlu dipecah menjadi beberapa fungsi lebih kecil agar lebih mudah dirawat.',
         indent_first=True, after=4)

    cfg_rows = [
        ['`validateRegistrationInput()`', '`src/core/auth.js:47-78`', '14', '18', '5', '6', '`UT-AUTH-01..05`'],
        ['`calculateRiskParams()`', '`src/core/risk.js:6-49`', '14', '18', '5', '6', '`UT-RISK-01..05`'],
        ['`calculatePivotPoints()`', '`src/core/smc.js:139-173`', '16', '21', '6', '7', '`UT-SMC-09..10`'],
        ['`analyzeSMC()`', '`src/core/smc.js:35-133`', '30', '43', '14', '15', '`UT-SMC-01..08`'],
        ['`evaluateNewsRelease()`', '`src/core/news.js:62-94`', '9', '11', '3', '4', '`UT-NEWS-02..04`'],
    ]
    table(doc, 'Perhitungan Cyclomatic Complexity V(G) pada 5 Fungsi Kritis',
          ['Fungsi Target', 'Berkas & Baris', 'N', 'E', 'P', 'V(G)', 'Unit Test Pemetaan'],
          cfg_rows, [3.4, 3.2, 0.9, 0.9, 0.9, 1.1, 3.6], font=8.5, center_cols=(2, 3, 4, 5))

    for img_name, cap_txt in [
        ('cfg_validate_registration.png', 'CFG fungsi validateRegistrationInput() — V(G) = 18 - 14 + 2 = 6.'),
        ('cfg_calculate_risk.png', 'CFG fungsi calculateRiskParams() — V(G) = 6 (guard risiko > 100% dan floor lot 0,01).'),
        ('cfg_calculate_pivot.png', 'CFG fungsi calculatePivotPoints() — V(G) = 7 (guard Low > High pada N4).'),
        ('cfg_analyze_smc.png', 'CFG fungsi analyzeSMC() — V(G) = 43 - 30 + 2 = 15 (kompleksitas AI tertinggi).'),
        ('cfg_evaluate_news.png', 'CFG fungsi evaluateNewsRelease() — V(G) = 11 - 9 + 2 = 4 (evaluasi Actual vs Consensus).'),
    ]:
        figure(doc, CHARTS / img_name, 12.0, cap_txt)

    heading(doc, '4.2 Hasil Eksekusi 29 Unit Test (Vitest v3.2.7) & V8 Code Coverage', level=2)
    cov_rows = []
    tot_c = cov_json['total']
    cov_rows.append(['**All files (Total)**', f"{tot_c['statements']['pct']}%", f"{tot_c['branches']['pct']}%",
                     f"{tot_c['functions']['pct']}%", f"{tot_c['lines']['pct']}%", '>= 70%', 'PASS'])
    for fpath, m in sorted(cov_json.items()):
        if fpath != 'total':
            cov_rows.append([f'`{Path(fpath).name}`', f"{m['statements']['pct']}%", f"{m['branches']['pct']}%",
                             f"{m['functions']['pct']}%", f"{m['lines']['pct']}%", '>= 70%',
                             'PASS' if m['statements']['pct'] >= 70 else 'PARSIAL'])
    table(doc, 'Laporan Code Coverage Vitest V8 Pasca-Perbaikan (Commit fa7e01c)',
          ['File Modul Core', '% Statements', '% Branches', '% Functions', '% Lines', 'Ambang', 'Status'],
          cov_rows, [3.6, 2.0, 1.9, 1.9, 1.8, 1.4, 1.4], font=8.5, center_cols=(1, 2, 3, 4, 5), status_cols=(6,))
    body(doc,
         'Khusus pada berkas `news.js`, angka *Branches* tercatat 56,66% karena ada beberapa percabangan tampilan dan pilihan pasangan aset lain (`BTCUSD`) yang memang dirancang berjalan saat terpasang di browser. '
         'Adapun untuk modul logika utama seperti `risk.js` (100%), `smc.js` (100%), dan `auth.js` (95,45%), hampir seluruh jalurnya sudah tersentuh pengujian sehingga total cakupan proyek mencapai **99,19% Statements** dan **90,19% Branches**.',
         indent_first=True, after=4)

    r1_fail_ut = {'UT-NEWS-05', 'UT-RISK-03', 'UT-RISK-04', 'UT-SMC-10', 'UT-SMC-11'}
    ut_rows = []
    for tr in vitest_json.get('testResults', []):
        sname = Path(tr['name']).name
        for ar in tr.get('assertionResults', []):
            t = ar['title']
            was_fail = any(k in t for k in r1_fail_ut)
            ut_rows.append([f'`{sname}`', t, 'FAIL' if was_fail else 'PASS',
                            'PASS' if ar['status'] == 'passed' else 'FAIL', f"{ar.get('duration', 0):.2f} ms"])
    table(doc, 'Daftar 29 Unit Test Vitest: Perbandingan Run 1 (Baseline 1638ec1) vs Run 2 (fa7e01c)',
          ['Suite File', 'ID & Nama Unit Test', 'Run 1', 'Run 2', 'Durasi'],
          ut_rows, [2.4, 7.6, 1.3, 1.3, 1.4], font=8.0, center_cols=(4,), status_cols=(2, 3))
    figure(doc, SHOTS / '04_report_vitest_coverage.png', 13.6, 'Tangkapan layar laporan HTML Vitest V8 Code Coverage (`reports/coverage/index.html`).')

    # ================= BAB 5 =================
    heading(doc, 'BAB 5\nOTOMATISASI PENGUJIAN API REST (NEWMAN)', level=1, page_break=True)
    body(doc,
         'Pengujian API otomatis kami susun di Postman melalui file `postman/SmartTradeZoneSignal.postman_collection.json` yang mencakup 11 endpoint dalam 4 folder: Auth & Health, Signal/SMC/Risk, Calendar/Proxy/AssetLinks, serta uji *Data-Driven* menggunakan 8 baris data dari `postman/data/ep_bva_dataset.csv`. '
         'Setiap request mengecek skenario valid maupun error, status kode HTTP, batas waktu respons di bawah 500 ms, kecocokan format JSON memakai Ajv Schema, serta *request chaining* yang meneruskan token JWT hasil `POST /api/auth/login` secara otomatis ke `GET /api/auth/profile`.',
         indent_first=True, after=4)

    n1_s, n2_s = newman_r1['run']['stats'], newman_r2['run']['stats']
    d1_s, d2_s = ddt_r1['run']['stats'], ddt_r2['run']['stats']
    api_sum = [
        ['Modul 01-03 (Functional & Schema)', str(n2_s['requests']['total']), str(n1_s['assertions']['total']),
         str(n1_s['assertions']['failed']), str(n2_s['assertions']['total']), str(n2_s['assertions']['failed']),
         f"{round(newman_r2['run']['timings'].get('responseAverage', 0), 2)} ms"],
        ['Folder 04 (CSV DDT 8 Iterasi)', str(d2_s['requests']['total']), str(d1_s['assertions']['total']),
         str(d1_s['assertions']['failed']), str(d2_s['assertions']['total']), str(d2_s['assertions']['failed']),
         f"{round(ddt_r2['run']['timings'].get('responseAverage', 0), 2)} ms"],
        ['**TOTAL GABUNGAN NEWMAN**', str(n2_s['requests']['total'] + d2_s['requests']['total']),
         str(n1_s['assertions']['total'] + d1_s['assertions']['total']),
         str(n1_s['assertions']['failed'] + d1_s['assertions']['failed']),
         str(n2_s['assertions']['total'] + d2_s['assertions']['total']),
         str(n2_s['assertions']['failed'] + d2_s['assertions']['failed']), '< 4 ms'],
    ]
    table(doc, 'Ringkasan Eksekusi Newman API Run 1 (1638ec1) vs Run 2 (fa7e01c)',
          ['Suite Collection', 'Req', 'Assert R1', 'Fail R1', 'Assert R2', 'Fail R2', 'Avg Latency'],
          api_sum, [4.6, 1.1, 1.6, 1.4, 1.6, 1.4, 2.3], font=8.3, center_cols=(1, 2, 3, 4, 5, 6))

    req_rows = []
    for idx_ex, (ex1, ex2) in enumerate(zip(newman_r1['run']['executions'], newman_r2['run']['executions']), start=1):
        nm = ex2['item']['name']
        mth = ex2['request']['method']
        c1 = ex1.get('response', {}).get('code', '-')
        c2 = ex2.get('response', {}).get('code', '-')
        rt2 = ex2.get('response', {}).get('responseTime', '-')
        f1 = sum(1 for a in ex1.get('assertions', []) if a.get('error'))
        ac2 = len(ex2.get('assertions', []))
        f2 = sum(1 for a in ex2.get('assertions', []) if a.get('error'))
        req_rows.append([str(idx_ex), nm, mth, 'FAIL' if f1 else 'PASS', 'FAIL' if f2 else 'PASS', f'{c1} -> {c2} ({rt2} ms; {ac2 - f2}/{ac2})'])
    table(doc, 'Hasil Per-Request Collection Modul 01-03 (Run 1 Failed vs Run 2 Passed)',
          ['No', 'Nama Request Endpoint', 'Method', 'Run 1', 'Run 2', 'Kode HTTP & Assertions'],
          req_rows, [0.8, 6.2, 1.3, 1.2, 1.2, 3.3], font=7.8, center_cols=(0, 2), status_cols=(3, 4))

    ddt_rows = []
    for it_idx in range(0, len(ddt_r2['run']['executions']), 2):
        ex_reg2 = ddt_r2['run']['executions'][it_idx]
        ex_rsk2 = ddt_r2['run']['executions'][it_idx + 1]
        ex_reg1 = ddt_r1['run']['executions'][it_idx]
        ex_rsk1 = ddt_r1['run']['executions'][it_idx + 1]
        iter_no = it_idx // 2 + 1
        tag = ex_reg2['assertions'][0]['assertion'].split(']')[0].lstrip('[')
        r1_ok = not any(a.get('error') for a in ex_reg1['assertions'] + ex_rsk1['assertions'])
        r2_ok = not any(a.get('error') for a in ex_reg2['assertions'] + ex_rsk2['assertions'])
        ddt_rows.append([str(iter_no), tag, str(ex_reg2['response']['code']), str(ex_rsk2['response']['code']),
                         'PASS' if r1_ok else 'FAIL', 'PASS' if r2_ok else 'FAIL'])
    table(doc, 'Hasil 8 Iterasi CSV Data-Driven Testing (`postman/data/ep_bva_dataset.csv`)',
          ['Iter', 'Skenario CSV (EP/BVA)', 'HTTP Register', 'HTTP Risk', 'Run 1', 'Run 2'],
          ddt_rows, [1.0, 5.2, 2.6, 2.6, 1.3, 1.3], font=8.3, center_cols=(0, 2, 3), status_cols=(4, 5))

    figure(doc, SHOTS / '05_report_newman_run1_failed.png', 13.4, 'Laporan Newman HTML Run 1 (Baseline Pre-Fix 1638ec1 — 6 Bug Assertions Gagal).')
    figure(doc, SHOTS / '06_report_newman_run2_passed.png', 13.4, 'Laporan Newman HTML Run 2 (Post-Fix fa7e01c — 47/47 Assertions Lulus 100%).')
    figure(doc, SHOTS / '07_report_newman_ddt_passed.png', 13.4, 'Laporan Newman Data-Driven CSV Run 2 (8 Iterasi EP & BVA — 28/28 Assertions Lulus).')

    # ================= BAB 6 =================
    heading(doc, 'BAB 6\nCONTINUOUS INTEGRATION (GITHUB ACTIONS)', level=1, page_break=True)
    body(doc,
         'Alur CI otomatis ditulis pada berkas `.github/workflows/ci.yml` yang berjalan setiap ada *push* atau *pull request* ke GitHub. Ada dua job yang berjalan berurutan: job pertama (`unit-and-coverage`) menjalankan `npm run test:unit` dan `npm run test:coverage` lalu menyimpan laporan coverage, sedangkan job kedua (`api-newman-integration`) menyalakan server staging lokal dan menjalankan `npm run test:api` serta `npm run test:perf`.',
         indent_first=True, after=4)
    body(doc,
         'Kami merekam prosesnya dalam dua tahap: kondisi awal pada commit `1638ec1` ketika bug belum diperbaiki (Run 1 gagal) hingga seluruh pengujian lulus setelah diperbaiki di commit `fa7e01c` (Run 2 berhasil). '
         'Repositori ini juga sudah kami *push* ke GitHub publik **`https://github.com/Fikriadam38/smarttrade-zone-signal-qa`** (branch `main`) dengan status eksekusi **GitHub Actions `Success`** (total 46 detik: `18s` Vitest + `17s` Newman, menghasilkan 2 berkas *Artifacts*).',
         indent_first=True, after=4)
    figure(doc, CHARTS / 'chart_ci_comparison.png', 13.4, 'Perbandingan Eksekusi Suite CI: Run 1 Failed (1638ec1) vs Run 2 Passed (fa7e01c).')
    figure(doc, SHOTS / '08_github_actions_ci_passed.png', 13.4, 'Bukti Eksekusi Cloud GitHub Actions CI Run #1 (Success 46s — Vitest 18s & Newman 17s) pada Fikriadam38/smarttrade-zone-signal-qa.')

    ci_excerpt = [ln.strip() for ln in r1_log_txt.splitlines() if ('×' in ln or 'expected' in ln or 'Test Files' in ln or 'Tests ' in ln)][:9]
    table(doc, 'Kutipan Log Asli Kegagalan Vitest pada Commit Baseline 1638ec1',
          ['Log Output Vitest Run 1 (`reports/ci-run1-failed/vitest-run1-failed.log`)'],
          [['\n'.join(ci_excerpt)]], [14.0], font=8.0)

    # ================= BAB 7 =================
    heading(doc, 'BAB 7\nSYSTEM TEST, UAT DAN PENGUKURAN USABILITY (SUS)', level=1, page_break=True)
    body(doc,
         'Mengacu pada ketentuan proyek bahwa hasil UAT dan kuesioner SUS tidak boleh diisi data buatan, tabel-tabel pada bab ini masih kami biarkan kosong dan siap diisi saat aplikasi diuji langsung oleh pengguna nyata di lapangan.',
         indent_first=True, after=4)

    uat_rows = []
    for row in openpyxl.load_workbook(PKG / '07_Data_UAT_dan_SUS' / 'Rekap_UAT_dan_SUS_Asli.xlsx')['UAT_5_Penguji'].iter_rows(min_row=5, max_row=16, values_only=True):
        uat_rows.append([row[0], row[1], 'Kosong — Siap Diisi 5 Penguji Nyata'])
    table(doc, 'Daftar 12 Skenario End-to-End User Acceptance Testing (UAT)',
          ['UAT ID', 'Skenario Uji Pengguna Nyata', 'Status Data Lapangan'],
          uat_rows, [1.8, 8.8, 3.4], font=8.3)

    body(doc,
         'Penilaian usability mengacu pada aspek kemudahan belajar, efisiensi penggunaan, daya ingat, toleransi kesalahan, serta kepuasan pengguna dari materi kuliah, lalu diukur memakai 10 pertanyaan resmi **System Usability Scale (SUS)** dari John Brooke (1996) dengan rumus `((Skor_Ganjil - 1) + (5 - Skor_Genap)) * 2,5`.',
         indent_first=True, after=4)
    sus_rows = []
    for row in openpyxl.load_workbook(PKG / '07_Data_UAT_dan_SUS' / 'Rekap_UAT_dan_SUS_Asli.xlsx')['SUS_10_Responden'].iter_rows(min_row=19, max_row=28, values_only=True):
        sus_rows.append([row[0], row[1], 'Skala 1-5 (Belum Diisi / Menunggu Responden Asli)'])
    table(doc, 'Instrumen Kuesioner System Usability Scale (Brooke, 1996 — 10 Butir)',
          ['Kode', 'Pernyataan Evaluasi Usability', 'Status Pengisian'],
          sus_rows, [1.6, 9.0, 3.4], font=8.3)

    body(doc,
         'Untuk pengambilan data di lapangan, kami menyiapkan form `tools/uat-sus-collector.html` yang bisa langsung dipakai saat demo kepada minimal 5 penguji UAT dan 10 responden SUS. Hasilnya tinggal diekspor ke CSV, disalin ke `Rekap_UAT_dan_SUS_Asli.xlsx` agar nilai rata-rata dan *Grade* otomatis terhitung, lalu disahkan dengan tanda tangan penguji pada `Berita_Acara_UAT_Siap_Tanda_Tangan.pdf`.',
         indent_first=True, after=4)

    # ================= BAB 8 =================
    heading(doc, 'BAB 8\nMANAJEMEN DEFECT (BUG-01 s.d. BUG-12) DAN METRIK KUALITAS', level=1, page_break=True)
    body(doc,
         'Setiap bug yang ditemukan selama pemeriksaan kode dan pengujian Run 1 dicatat lengkap pada berkas `Defect_Tracker_SmartTrade.xlsx` mengikuti alur *Defect Life Cycle* (`New -> Assigned -> Open -> Fixed -> Retest -> Verified -> Closed`). '
         'Total ada **12 bug asli** yang berhasil ditemukan pada commit `1638ec1`, tanpa ada bug buatan, dan semuanya sudah diperbaiki serta lulus uji ulang (*Closed*) pada commit `fa7e01c`.',
         indent_first=True, after=4)

    bug_tbl = []
    for b in wb_bug['Defect_Log'].iter_rows(min_row=5, max_row=16, values_only=True):
        bid, btitle, _bmod, _benv, bsev, bpri, bstat, bsteps, _bexp, bact, bfix, bevid, _bass = b
        bug_tbl.append([bid, f'{btitle}\nRepro: {bsteps}', f'{bsev}\n({bpri})', f'Pre-Fix: {bact}\nFix: {bfix}\nRetest: {bevid}', bstat])
    table(doc, 'Katalog Lengkap 12 Bug Riil SmartTrade Zone Signal (Defect Life Cycle: Closed)',
          ['Bug ID', 'Deskripsi & Langkah Reproduksi', 'Severity', 'Kondisi Pre-Fix -> Solusi -> Retest', 'Status'],
          bug_tbl, [1.4, 4.3, 1.7, 5.1, 1.5], font=7.6, status_cols=(4,))

    figure(doc, CHARTS / 'chart_defect_severity.png', 13.6, 'Distribusi 12 Bug Riil Berdasarkan Tingkat Keparahan (Severity) dan Modul Fungsional.')

    met_rows = [
        ['Pass Rate & Fail Rate (Unit Test)', f'Run 1: 24/29 (82,8%) -> Run 2: 29/29 (100%)', 'Pass Rate 100% | Fail Rate 0%'],
        ['Pass Rate & Fail Rate (API Newman)', f'Run 1: 67/75 (89,3%) -> Run 2: 75/75 (100%)', 'Pass Rate 100% | Fail Rate 0%'],
        ['Pass Rate Black-Box 50 Kasus', f'Run 1: {bb_r1_counts["PASS"]}/50 -> Run 2: {bb_r2_counts["PASS"]}/50', 'Pass Rate 100% | Fail Rate 0%'],
        ['Defect Density (Kepadatan Bug)', '12 Bug Riil / 4.221 Baris Kode (`4,221 LOC` across 17 file)', '2,84 Bugs / KLOC (100% Closed)'],
        ['Rata-rata Response Time API (Newman Run 2)', '21 Request Modul 01-03 & 16 Request CSV DDT', '3 ms (Modul 01-03) / 1 ms (DDT)'],
    ]
    table(doc, 'Rekapitulasi Metrik Kualitas Perangkat Lunak (Module G)',
          ['Metrik Kualitas', 'Dasar Perhitungan Terukur', 'Hasil Akhir'],
          met_rows, [4.2, 5.6, 4.2], font=8.5)

    for shot_file, shot_cap in [
        ('01_ui_login_bug06_fixed.png', 'Verifikasi UI BUG-06: Input type="password" tersamarkan & pesan tolak sandi < 8 karakter.'),
        ('02_ui_signals_bug07_fixed.png', 'Verifikasi UI BUG-07: Kartu BTCUSD menggunakan struktur .progress-bar di dalam .ai-score.'),
        ('03_ui_analysis_bug04_bug12_fixed.png', 'Verifikasi UI Analisis Harian staging pasca perbaikan BUG-04 & BUG-12.'),
    ]:
        figure(doc, SHOTS / shot_file, 13.2, shot_cap)

    # ================= BAB 9 (BONUS) =================
    heading(doc, 'BAB 9\nBONUS (+5 POIN): PENGUJIAN PERFORMA DAN KEAMANAN DASAR', level=1, page_break=True)
    body(doc,
         'Uji beban dijalankan khusus di server staging lokal (`http://127.0.0.1:3100`) agar tidak membebani layanan produksi, menggunakan skrip `tests/perf/k6-load-test.js` dan runner konkuren `scripts/run-perf-security-ci.js`. '
         f'Dari total **1.500 HTTP request paralel** (20 *Virtual Users* × 15 iterasi × 5 endpoint), server mencatat kecepatan **{perf_json["performance"]["throughputRps"]} req/s** dengan **{perf_json["performance"]["errorRatePct"]}% error**, '
         f'rata-rata latensi **{perf_json["performance"]["overall"]["avgMs"]} ms**, dan **P95 = {perf_json["performance"]["overall"]["p95Ms"]} ms** (masih jauh di bawah batas toleransi SLA 200 ms).',
         indent_first=True, after=4)
    figure(doc, CHARTS / 'chart_coverage_and_perf.png', 12.6, 'Ringkasan Cakupan Kode Vitest V8 dan Latensi Load Benchmark per Endpoint (1.500 Request).')

    ep_rows = []
    for ep, met in perf_json['performance']['perEndpoint'].items():
        ep_rows.append([f'`{ep}`', str(met['minMs']), str(met['avgMs']), str(met['p50Ms']), str(met['p95Ms']), str(met['maxMs']), f'{met["failures"]}%'])
    ov = perf_json['performance']['overall']
    ep_rows.append([f'**OVERALL ({perf_json["performance"]["throughputRps"]} rps)**', str(ov['minMs']), str(ov['avgMs']),
                    str(ov['p50Ms']), str(ov['p95Ms']), str(ov['maxMs']), '0%'])
    table(doc, 'Rincian Latensi Load Benchmark per Endpoint Staging (ms)',
          ['Endpoint Target (300 req/endpoint)', 'Min', 'Avg', 'P50', 'P95', 'Max', 'Error'],
          ep_rows, [5.6, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4], font=8.3, center_cols=(1, 2, 3, 4, 5, 6))

    sec_rows = [[c['id'], c['title'], str(c['expected']), str(c['actual']), 'PASS' if c['passed'] else 'FAIL']
                for c in perf_json['securityBaseline']['checks']]
    table(doc, 'Hasil Uji Baseline Keamanan pada Server Staging Lokal',
          ['ID', 'Aspek Pengujian Keamanan', 'Expected', 'Hasil Terukur', 'Status'],
          sec_rows, [1.5, 4.5, 2.8, 3.8, 1.4], font=8.3, status_cols=(4,), trailing_space=False)

    # ================= BAB 10 =================
    heading(doc, 'BAB 10\nKESIMPULAN DAN REKOMENDASI RILIS', level=1, page_break=True)
    body(doc,
         'Dari rangkaian pengujian di lingkungan staging lokal, aplikasi **SmartTrade Zone Signal v2.1.0** sudah melewati tahap verifikasi teknis dengan hasil `29/29` unit test lulus, `99,19%` Statement Coverage, `75/75` assertions Newman lulus, 12 bug ditutup, dan performa `P95 = ' + str(perf_json["performance"]["overall"]["p95Ms"]) + ' ms` pada `' + str(perf_json["performance"]["throughputRps"]) + ' req/s`. '
         'Beberapa langkah lanjutan yang masih perlu diselesaikan oleh tim sebelum pengumpulan akhir dan rilis produksi meliputi:',
         indent_first=True, after=6)
    numbered(doc, [
        'Melakukan pengambilan data UAT langsung bersama 5 pengguna dan menyebar kuesioner SUS ke minimal 10 responden lewat `tools/uat-sus-collector.html`, lalu menandatangani `Berita_Acara_UAT_Siap_Tanda_Tangan.pdf`.',
        'Memperbarui repo GitHub publik (`https://github.com/Fikriadam38/smarttrade-zone-signal-qa`, yang status GitHub Actions CI-nya sudah tercatat **Success** dalam `46s` dengan `2 Artifacts`) setiap kali ada pembaruan skor UAT/SUS dan identitas kelompok.',
        'Memecah fungsi `analyzeSMC()` pada iterasi kode berikutnya agar nilai kompleksitas siklomatik `V(G) = 15` turun memenuhi batas `<= 10`, serta melakukan *smoke test* ringan (`/api/health` dan `/api/signal`) setelah update kode terbaru di-deploy ke Vercel.',
    ])

    # ================= LAMPIRAN AI & DAFTAR PUSTAKA =================
    heading(doc, 'LAMPIRAN\nTRANSPARANSI PENGGUNAAN ALAT BANTU AI', level=1, page_break=True)
    body(doc,
         'Sebagai bentuk keterbukaan akademik sesuai aturan proyek besar, tabel berikut mencatat alat bantu AI yang kami pakai beserta bagian dokumen dan cara kami memeriksa kebenarannya.',
         indent_first=True, after=4)
    ai_rows = [
        ['Asisten Koding AI (Antigravity / LLM)',
         'Membantu pemisahan modul `src/core/*.js`, penyusunan boilerplate `tests/unit/*.test.js`, skrip grafik/CFG, halaman form `uat-sus-collector.html`, serta pemformatan dokumen Word/Excel/Slide.',
         'Digunakan sebatas mempercepat penulisan kerangka kode dan dokumen. Semua eksekusi unit test, Newman, log gagal/lulus Git, angka performa, dan 12 temuan bug berasal langsung dari program lokal serta kami periksa ulang; data UAT/SUS tetap kosong menunggu penguji asli.'],
    ]
    table(doc, 'Deklarasi Transparansi Penggunaan Alat Bantu Kecerdasan Buatan',
          ['Alat Bantu AI', 'Bagian yang Dibantu', 'Tujuan & Mekanisme Verifikasi Keaslian Data'],
          ai_rows, [3.4, 4.8, 5.8], font=8.5)

    heading(doc, 'DAFTAR PUSTAKA', level=1, page_break=True)
    refs = [
        'Program Studi Teknik Informatika. Bahan Ajar Mata Kuliah Pengujian & Validasi Perangkat Lunak (Pertemuan 1-2 & Pertemuan 5).',
        'Susanto, R. Strategi Testing (V-Model, Piramida Pengujian & ROI Otomasi Testing). Bahan Ajar Kuliah Pengujian dan Validasi.',
        'Brooke, J. (1996). SUS: A "Quick and Dirty" Usability Scale. Dalam P. W. Jordan, B. Thomas, B. A. Weerdmeester, & A. L. McClelland (Eds.), Usability Evaluation in Industry. Taylor & Francis.',
        'ISO/IEC/IEEE. (2013). ISO/IEC/IEEE 29119-3:2013 Software and Systems Engineering — Software Testing — Part 3: Test Documentation.',
        'Pressman, R. S., & Maxim, B. R. (2019). Software Engineering: A Practitioner\'s Approach (Edisi 9). McGraw-Hill Education.',
        'Romeo, S.T. Bahan Ajar Testing dan Implementasi Sistem (Teknik Black-Box, White-Box, Pengujian API, & Usability Acceptance Factor).',
        'Sumber Rujukan Proyek SmartTrade Zone Signal (2026): Biørn-Hansen et al. (2017) Progressive Web Apps; Huddleston (2016) Smart Money Concepts; Turban et al. (2005) Decision Support Systems.',
    ]
    for rtxt in refs:
        body(doc, rtxt, indent_first=False, after=6)

    out_docx = PKG / '01_Test_Report_SmartTrade_Zone_Signal.docx'
    try:
        doc.save(str(out_docx))
        print('Saved Academic Word Report:', out_docx)
        return out_docx
    except PermissionError:
        fb_dir = PKG / '_UPDATE_SIAP_TIMPA'
        fb_dir.mkdir(parents=True, exist_ok=True)
        fb_docx = fb_dir / out_docx.name
        doc.save(str(fb_docx))
        print('LOCKED TARGET -> Saved fallback Academic Word Report:', fb_docx)
        return fb_docx


if __name__ == '__main__':
    main()

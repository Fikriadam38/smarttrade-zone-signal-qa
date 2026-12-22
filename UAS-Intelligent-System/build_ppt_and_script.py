import json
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

BASE = Path(r'C:\Users\USER\.gemini\antigravity\scratch\SmartTradeZoneSignal\UAS-Intelligent-System')
CHARTS = BASE / 'charts'
METRICS = json.loads((BASE / 'metrics_summary.json').read_text(encoding='utf-8'))

PPTX_OUT = BASE / 'Presentasi_SmartTrade_Zone_Intelligent_System.pptx'
PDF_SLIDES_OUT = BASE / 'Presentasi_SmartTrade_Zone_Intelligent_System.pdf'
SCRIPT_OUT = BASE / 'Naskah_Presentasi_Tanggal_17.md'

BG_DARK = RGBColor(15, 23, 42)
CARD_BG = RGBColor(30, 41, 59)
TEAL = RGBColor(16, 185, 129)
BLUE = RGBColor(56, 189, 248)
GOLD = RGBColor(245, 158, 11)
WHITE = RGBColor(248, 250, 252)
MUTED = RGBColor(148, 163, 184)

RF = METRICS['models']['Random Forest']
DT = METRICS['models']['Decision Tree (CART)']
KNN = METRICS['models']['K-NN (k=7)']


def new_slide(prs, title_text, subtitle_text, num, total=8):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(12.1), Inches(0.95))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE
    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.size = Pt(13)
        p2.font.color.rgb = BLUE

    ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(12.1), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f"Intelligent System (Kelas C) — Fikri Adam | Dosen: Desti Fitriati, S.Kom., M.Kom.   |   Slide {num} / {total}"
    fp.font.size = Pt(10)
    fp.font.color.rgb = MUTED
    return slide


def add_card(slide, left, top, w, h, heading, bullets, accent=TEAL, font_size=12.5):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = CARD_BG
    box.line.color.rgb = accent
    box.line.width = Pt(1.4)

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.16), Inches(w - 0.44), Inches(h - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"• {b}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = WHITE
        p.space_after = Pt(6)


def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # SLIDE 1: COVER
    s1 = new_slide(prs, "", "", 1)
    add_card(
        s1, 0.9, 1.0, 11.53, 5.4,
        "PRESENTASI PROYEK MATA KULIAH INTELLIGENT SYSTEM (17 DESEMBER 2026)",
        [
            "Judul Proyek: SmartTrade Zone Signal — Klasifikasi Sinyal Trading Real-Time XAU/USD (Timeframe M5) Berbasis SMC & Random Forest Classifier",
            "Pembuat / Mahasiswa: Fikri Adam (NPM: [Isi NPM Anda])",
            "Mata Kuliah: Intelligent System (Kelas C) — Prodi Teknik Informatika",
            "Dosen Pengampu: Desti Fitriati, S.Kom., M.Kom.",
            "Institusi: Fakultas Teknik, Universitas Pancasila (2026)",
        ],
        accent=GOLD,
        font_size=14.5,
    )

    # SLIDE 2: APA YANG DIBUAT & MASALAH
    s2 = new_slide(prs, "1. Apa yang Dibuat & Masalah yang Diselesaikan", "Tujuan Presentasi Singkat & Konteks Aplikasi SmartTrade Zone Signal", 2)
    add_card(
        s2, 0.6, 1.5, 5.9, 5.1,
        "Masalah di Pasar XAU/USD Timeframe M5",
        [
            "Pergerakan candlestick XAU/USD M5 sangat cepat (berubah per detik).",
            "Trader ritel sering rugi karena indikator lagging & keputusan emosional (FOMO).",
            "Terjebak 'late entry': tetap open posisi saat harga sudah terlalu jauh dari Order Block.",
            "Membaca struktur Smart Money Concepts (SMC) manual tidak konsisten.",
        ],
        accent=GOLD,
    )
    add_card(
        s2, 6.8, 1.5, 5.9, 5.1,
        "Solusi: SmartTrade Zone Signal",
        [
            "Aplikasi web PWA Sistem Pendukung Keputusan (DSS) real-time untuk XAU/USD.",
            "Mengklasifikasikan kondisi market M5 ke 3 kelas jelas: BUY, SELL, atau WAIT.",
            "Memberikan level Entry, Stop Loss (SL), Take Profit 1 & 2 otomatis.",
            "Fitur penahan WAIT mencegah trader masuk saat pasar sideways atau terlambat.",
        ],
        accent=TEAL,
    )

    # SLIDE 3: PENYELESAIAN INTELLIGENT SYSTEM
    s3 = new_slide(prs, "2. Penyelesaian Arsitektur Intelligent System", "Implementasi 3 Komponen Utama Sistem Intelijen (Turban & Russell-Norvig)", 3)
    add_card(
        s3, 0.6, 1.6, 3.85, 4.9,
        "A. Basis Data & Fitur M5",
        [
            "Mengambil data candle M5 & harga live (OANDA / TradingView).",
            "Mengekstrak 8 fitur numerik & struktur: Trend, Pola SMC, Pivot, RSI-14, Body Ratio, Volume, Sentimen Makro, & Jarak Entry.",
        ],
        accent=BLUE,
    )
    add_card(
        s3, 4.74, 1.6, 3.85, 4.9,
        "B. Mesin Inferensi AI",
        [
            "Model klasifikasi Random Forest Classifier (200 Decision Trees).",
            "Mempelajari 100 data historis berlabel untuk mengenali pola non-linier antar fitur.",
            "Menghasilkan prediksi kelas (BUY / SELL / WAIT) + probabilitas kepercayaan (%).",
        ],
        accent=TEAL,
    )
    add_card(
        s3, 8.88, 1.6, 3.85, 4.9,
        "C. Antarmuka & Umpan Balik",
        [
            "Menampilkan kartu sinyal real-time, radar makro, dan parameter MT5.",
            "Mencatat status riwayat sinyal (Kena TP1 / TP2 / Kena SL) sebagai umpan balik evaluasi nyata.",
        ],
        accent=GOLD,
    )

    # SLIDE 4: DATASET 100 DATA M5 GOOGLE COLAB
    s4 = new_slide(prs, "3. Dataset: 100 Data Klasifikasi XAU/USD Timeframe M5", "Diolah & Dijalankan di Google Colab (dataset_klasifikasi_sinyal_xauusd_m5_100.csv)", 4)
    add_card(
        s4, 0.6, 1.45, 5.7, 5.25,
        "Struktur 100 Data M5 (8 Fitur + 1 Label)",
        [
            "Total Sampel: 100 observasi M5 (BUY: 36, SELL: 34, WAIT: 30).",
            "Fitur SMC & Tren: Trend_Struktur (-1/0/1), Pola_SMC (-2 s/d +2).",
            "Fitur Posisi & Momentum: Jarak_Pivot_Pips, RSI_14, Rasio_Body_Candle, Rasio_Volume_Spike.",
            "Fitur Makro & Risiko: Sentimen_Makro_USD, Jarak_Entry_Pips (filter late entry >= 9,8 pips di M5).",
            "Split Validasi: 80 Data Latih : 20 Data Uji (Stratified) + 5-Fold CV.",
        ],
        accent=BLUE,
        font_size=12,
    )
    s4.shapes.add_picture(str(CHARTS / 'chart_distribusi_kelas_dark.png'), Inches(6.55), Inches(1.55), width=Inches(6.2))

    # SLIDE 5: ALGORITMA YANG DIPAKAI
    s5 = new_slide(prs, "4. Algoritma yang Dipakai: Random Forest Classifier", "Ensemble Learning Mengungguli Decision Tree Tunggal & K-NN", 5)
    add_card(
        s5, 0.6, 1.45, 5.6, 5.25,
        "Mengapa Random Forest?",
        [
            "Menggabungkan 200 pohon keputusan (n_estimators=200, max_depth=8) via bagging.",
            "Decision Tree CART tunggal rentan overfitting terhadap noise candle M5 (Test Acc: 75,00%).",
            "K-NN (k=7) meraih Test Acc 85,00% namun bersifat jarak statis tanpa Feature Importance.",
            f"Random Forest unggul di data uji unseen: Accuracy {RF['test_accuracy']:.2f}%, F1-Score {RF['f1_weighted']:.2f}%.",
        ],
        accent=TEAL,
        font_size=12,
    )
    s5.shapes.add_picture(str(CHARTS / 'chart_perbandingan_model_dark.png'), Inches(6.45), Inches(1.55), width=Inches(6.3))

    # SLIDE 6: HASIL EKSPERIMEN & FEATURE IMPORTANCE
    s6 = new_slide(prs, "5. Hasil Eksperimen & Fitur Paling Berpengaruh", "Output Pengujian Model pada Google Colab (80:20 Split)", 6)
    add_card(
        s6, 0.6, 1.45, 5.5, 5.25,
        "3 Fitur Penentu Teratas di M5",
        [
            f"1. Jarak_Pivot_Pips ({METRICS['feature_importance_pct']['Jarak_Pivot_Pips']:.2f}%): Menentukan posisi harga relatif terhadap Pivot harian.",
            f"2. Jarak_Entry_Pips ({METRICS['feature_importance_pct']['Jarak_Entry_Pips']:.2f}%): Mendeteksi keterlambatan masuk (late entry).",
            f"3. RSI_14 ({METRICS['feature_importance_pct']['RSI_14']:.2f}%): Mengukur kekuatan momentum jenuh beli/jual.",
            f"4. Rasio_Volume_Spike ({METRICS['feature_importance_pct']['Rasio_Volume_Spike']:.2f}%) & Trend_Struktur ({METRICS['feature_importance_pct']['Trend_Struktur']:.2f}%).",
        ],
        accent=GOLD,
        font_size=12,
    )
    s6.shapes.add_picture(str(CHARTS / 'chart_feature_importance_dark.png'), Inches(6.35), Inches(1.55), width=Inches(6.4))

    # SLIDE 7: EVALUASI AKHIR YANG DIPAKAI
    s7 = new_slide(prs, "6. Evaluasi Akhir yang Dipakai", "Validasi Statistik Model Klasifikasi (Colab) & Performa Riil Aplikasi", 7)
    add_card(
        s7, 0.6, 1.45, 5.7, 5.25,
        "2 Lapisan Evaluasi Akhir",
        [
            f"Lapis 1 (Model ML): Confusion Matrix (20 data uji) & Stratified 5-Fold CV ({RF['cv_mean_accuracy']:.2f}%).",
            f"Accuracy: {RF['test_accuracy']:.2f}% | Precision: {RF['precision_weighted']:.2f}% | Recall: {RF['recall_weighted']:.2f}% | F1-Score: {RF['f1_weighted']:.2f}%.",
            "Recall kelas WAIT = 100% (6/6 tepat): model sukses mencegah sinyal palsu saat pasar ragu.",
            "Lapis 2 (Aplikasi Live): Pemantauan status transaksi KENA TP1 / TP2 vs KENA SL di Riwayat Signal SmartTrade Zone.",
        ],
        accent=TEAL,
        font_size=12,
    )
    s7.shapes.add_picture(str(CHARTS / 'chart_confusion_matrix_dark.png'), Inches(6.55), Inches(1.55), width=Inches(6.15))

    # SLIDE 8: PENUTUP & KESIMPULAN
    s8 = new_slide(prs, "7. Kesimpulan & Rencana Demo Tanggal 17", "Ringkasan Siap Jawab untuk Presentasi Mata Kuliah Intelligent System", 8)
    add_card(
        s8, 0.8, 1.65, 11.73, 4.7,
        "Intisari Proyek (Fikri Adam — Dosen: Desti Fitriati, S.Kom., M.Kom.)",
        [
            "Aplikasi yang dibuat: SmartTrade Zone Signal — SPK klasifikasi sinyal trading XAU/USD real-time (BUY/SELL/WAIT).",
            "Data yang digunakan: 100 data klasifikasi XAU/USD Timeframe M5 dengan 8 fitur SMC, momentum, volume, dan makro.",
            "Algoritma yang dipakai: Random Forest Classifier (200 trees) — Akurasi Uji 90,00% (unggul dari CART 75% & K-NN 85%).",
            "Evaluasi akhir: Confusion Matrix, Accuracy/Precision/Recall/F1-Score, 5-Fold CV (Colab) + tracking Kena TP vs SL di aplikasi.",
        ],
        accent=BLUE,
        font_size=14,
    )

    prs.save(PPTX_OUT)
    print("Saved PPTX:", PPTX_OUT)


def build_pdf_slides():
    """Render PDF versi slide presentasi agar siap dibuka di perangkat apa pun."""
    c = rl_canvas.Canvas(str(PDF_SLIDES_OUT), pagesize=landscape(A4))
    W, H = landscape(A4)

    def header(title, sub, idx):
        c.setFillColor(colors.HexColor('#0F172A'))
        c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColor(colors.HexColor('#10B981'))
        c.rect(0, H - 0.35 * cm, W, 0.35 * cm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont('Helvetica-Bold', 19)
        c.drawString(1.4 * cm, H - 1.5 * cm, title)
        c.setFillColor(colors.HexColor('#38BDF8'))
        c.setFont('Helvetica', 11)
        c.drawString(1.4 * cm, H - 2.15 * cm, sub)
        c.setFillColor(colors.HexColor('#94A3B8'))
        c.setFont('Helvetica', 8.5)
        c.drawString(1.4 * cm, 0.75 * cm, f"Intelligent System (Kelas C) — Fikri Adam | Dosen: Desti Fitriati, S.Kom., M.Kom. | Slide {idx} / 8")

    def draw_box(x, y, w, h, title, items, hex_accent='#10B981'):
        c.setFillColor(colors.HexColor('#1E293B'))
        c.setStrokeColor(colors.HexColor(hex_accent))
        c.setLineWidth(1.5)
        c.roundRect(x, y, w, h, 8, fill=1, stroke=1)
        c.setFillColor(colors.HexColor(hex_accent))
        c.setFont('Helvetica-Bold', 13)
        c.drawString(x + 0.5 * cm, y + h - 0.85 * cm, title)
        c.setFillColor(colors.white)
        c.setFont('Helvetica', 10.5)
        cur_y = y + h - 1.65 * cm
        max_chars = int((w / cm) * 4.4)
        for it in items:
            words = ("• " + it).split()
            line = ""
            for wd in words:
                if len(line) + len(wd) + 1 <= max_chars:
                    line = (line + " " + wd).strip()
                else:
                    c.drawString(x + 0.5 * cm, cur_y, line)
                    cur_y -= 0.52 * cm
                    line = "  " + wd
            if line:
                c.drawString(x + 0.5 * cm, cur_y, line)
                cur_y -= 0.72 * cm

    # Slide 1
    header("PRESENTASI PROYEK INTELLIGENT SYSTEM", "Persiapan Presentasi Tanggal 17 Desember 2026", 1)
    draw_box(2.0 * cm, 3.5 * cm, W - 4.0 * cm, 12.2 * cm, "SmartTrade Zone Signal — Klasifikasi Sinyal XAU/USD (Timeframe M5)", [
        "Judul: Klasifikasi Sinyal Trading Real-Time XAU/USD Timeframe M5 Berbasis SMC & Random Forest Classifier",
        "Pembuat / Mahasiswa: Fikri Adam (NPM: [Isi NPM Anda])",
        "Mata Kuliah: Intelligent System (Kelas C) — Program Studi Teknik Informatika",
        "Dosen Pengampu: Desti Fitriati, S.Kom., M.Kom.",
        "Institusi: Fakultas Teknik, Universitas Pancasila (2026)",
    ], '#F59E0B')
    c.showPage()

    # Slide 2
    header("1. Apa yang Dibuat & Masalah yang Diselesaikan", "Tujuan SmartTrade Zone Signal untuk Mengatasi Bias Trading M5", 2)
    draw_box(1.4 * cm, 2.2 * cm, 12.8 * cm, 14.0 * cm, "Masalah pada Pasar XAU/USD M5", [
        "Pergerakan harga M5 sangat cepat sehingga trader ritel sering FOMO.",
        "Indikator konvensional bersifat lagging dan tidak mendeteksi late entry.",
        "Analisis struktur SMC secara manual sulit dilakukan konsisten real-time.",
    ], '#F59E0B')
    draw_box(15.2 * cm, 2.2 * cm, 12.8 * cm, 14.0 * cm, "Solusi: SmartTrade Zone Signal", [
        "Sistem Pendukung Keputusan berbasis web PWA untuk sinyal XAU/USD.",
        "Mengklasifikasikan kondisi pasar menjadi 3 kelas: BUY, SELL, atau WAIT.",
        "Menyediakan level Entry, Stop Loss, TP1, TP2 dan filter anti late-entry.",
    ], '#10B981')
    c.showPage()

    # Slide 3
    header("2. Penyelesaian Arsitektur Intelligent System", "Integrasi 3 Komponen Sistem Intelijen", 3)
    draw_box(1.4 * cm, 2.5 * cm, 8.3 * cm, 13.5 * cm, "A. Data & Fitur M5", [
        "Candle M5 & live feed harga.",
        "Ekstraksi 8 fitur SMC, Pivot, RSI-14, Body Ratio, Volume, Makro, Jarak Entry.",
    ], '#38BDF8')
    draw_box(10.5 * cm, 2.5 * cm, 8.3 * cm, 13.5 * cm, "B. Mesin Inferensi AI", [
        "Algoritma Random Forest Classifier (200 trees).",
        "Klasifikasi otomatis BUY / SELL / WAIT + skor kepercayaan.",
    ], '#10B981')
    draw_box(19.6 * cm, 2.5 * cm, 8.3 * cm, 13.5 * cm, "C. Antarmuka & Evaluasi", [
        "Dashboard sinyal real-time + parameter MT5.",
        "Riwayat Signal mencatat hasil Kena TP vs Kena SL.",
    ], '#F59E0B')
    c.showPage()

    # Slide 4
    header("3. Dataset: 100 Data Klasifikasi XAU/USD (Timeframe M5)", "Eksperimen Google Colab — BUY (36), SELL (34), WAIT (30)", 4)
    draw_box(1.4 * cm, 2.2 * cm, 12.2 * cm, 14.0 * cm, "Spesifikasi Dataset M5", [
        "Jumlah: 100 observasi sesi trading M5 (M5-001 s/d M5-100).",
        "8 Fitur: Trend_Struktur, Pola_SMC, Jarak_Pivot_Pips, RSI_14, Rasio_Body_Candle, Rasio_Volume_Spike, Sentimen_Makro_USD, Jarak_Entry_Pips.",
        "Split 80 Data Latih : 20 Data Uji + 5-Fold Cross-Validation.",
    ], '#38BDF8')
    c.drawImage(str(CHARTS / 'chart_distribusi_kelas_dark.png'), 14.1 * cm, 3.0 * cm, width=14.0 * cm, height=9.2 * cm)
    c.showPage()

    # Slide 5
    header("4. Algoritma yang Dipakai: Random Forest Classifier", "Unggul atas Decision Tree (CART) & K-NN (k=7)", 5)
    draw_box(1.4 * cm, 2.2 * cm, 12.2 * cm, 14.0 * cm, "Perbandingan Algoritma", [
        f"Random Forest (200 trees): Test Acc {RF['test_accuracy']:.2f}%, F1 {RF['f1_weighted']:.2f}%.",
        f"K-NN (k=7): Test Acc {KNN['test_accuracy']:.2f}%, F1 {KNN['f1_weighted']:.2f}%.",
        f"Decision Tree (CART): Test Acc {DT['test_accuracy']:.2f}%, F1 {DT['f1_weighted']:.2f}%.",
        "Ensemble mengurangi overfitting akibat noise timeframe M5.",
    ], '#10B981')
    c.drawImage(str(CHARTS / 'chart_perbandingan_model_dark.png'), 14.1 * cm, 3.0 * cm, width=14.0 * cm, height=9.2 * cm)
    c.showPage()

    # Slide 6
    header("5. Fitur Penentu Utama pada Random Forest", "Interpretasi Domain XAU/USD Timeframe M5", 6)
    draw_box(1.4 * cm, 2.2 * cm, 12.2 * cm, 14.0 * cm, "Top Feature Importance", [
        f"1. Jarak_Pivot_Pips ({METRICS['feature_importance_pct']['Jarak_Pivot_Pips']:.2f}%).",
        f"2. Jarak_Entry_Pips ({METRICS['feature_importance_pct']['Jarak_Entry_Pips']:.2f}%) — filter anti late-entry.",
        f"3. RSI_14 ({METRICS['feature_importance_pct']['RSI_14']:.2f}%).",
        f"4. Rasio_Volume_Spike ({METRICS['feature_importance_pct']['Rasio_Volume_Spike']:.2f}%).",
    ], '#F59E0B')
    c.drawImage(str(CHARTS / 'chart_feature_importance_dark.png'), 14.1 * cm, 3.0 * cm, width=14.0 * cm, height=9.2 * cm)
    c.showPage()

    # Slide 7
    header("6. Evaluasi Akhir yang Dipakai", "Metrik Google Colab & Validasi Riwayat Sinyal Aplikasi", 7)
    draw_box(1.4 * cm, 2.2 * cm, 12.2 * cm, 14.0 * cm, "Metrik Evaluasi Akhir", [
        f"Confusion Matrix & Accuracy ({RF['test_accuracy']:.2f}%), Precision ({RF['precision_weighted']:.2f}%), Recall ({RF['recall_weighted']:.2f}%), F1 ({RF['f1_weighted']:.2f}%).",
        f"5-Fold Cross-Validation Mean: {RF['cv_mean_accuracy']:.2f}%.",
        "Recall kelas WAIT = 100% (6/6 tepat) pada data uji M5.",
        "Evaluasi aplikasi nyata: Tracking Kena TP1/TP2 vs Kena SL.",
    ], '#10B981')
    c.drawImage(str(CHARTS / 'chart_confusion_matrix_dark.png'), 14.1 * cm, 3.0 * cm, width=14.0 * cm, height=9.2 * cm)
    c.showPage()

    # Slide 8
    header("7. Kesimpulan & Poin Cerita Presentasi 17 Desember", "Ringkasan Lengkap untuk Ibu Desti Fitriati, S.Kom., M.Kom.", 8)
    draw_box(2.0 * cm, 3.0 * cm, W - 4.0 * cm, 12.8 * cm, "Kesimpulan Proyek", [
        "Produk: Aplikasi SmartTrade Zone Signal (Klasifikasi BUY / SELL / WAIT real-time).",
        "Dataset: 100 data klasifikasi XAU/USD Timeframe M5 di Google Colab.",
        "Algoritma: Random Forest Classifier (Test Accuracy 90,00%, F1-Score 90,00%).",
        "Evaluasi Akhir: Confusion Matrix, Precision/Recall/F1, 5-Fold CV & Rasio TP/SL aplikasi.",
    ], '#38BDF8')
    c.showPage()

    c.save()
    print("Saved Slide PDF:", PDF_SLIDES_OUT)


def build_script_md():
    text = f"""# Naskah Presentasi Singkat (Tanggal 17 Desember 2026)
**Mata Kuliah:** Intelligent System (Kelas C)  
**Dosen Pengampu:** Desti Fitriati, S.Kom., M.Kom.  
**Pembuat:** Fikri Adam  

---

## Panduan Bicara (± 2–3 Menit di Depan Dosen)

### 1. Buat File PPT Ini Untuk Apa & Apa yang Mau Dibuat? (Slide 1–2)
> *"Selamat pagi/siang Ibu Desti dan teman-teman. Saya Fikri Adam mempresentasikan proyek Intelligent System saya bernama **SmartTrade Zone Signal**.*  
> *File PPT ini saya buat untuk memaparkan rancangan dan pengujian awal sistem kecerdasan buatan yang membantu trader membaca pergerakan harga **Emas (XAU/USD)** pada **timeframe M5 (5 menit)**.*  
> *Masalah utamanya, pergerakan candle M5 sangat cepat dalam hitungan detik sehingga trader ritel sering terlambat entry atau ikut-ikutan emosi (FOMO). Jadi sistem yang saya buat mengklasifikasikan kondisi market secara objektif ke dalam 3 kelas sinyal: **BUY**, **SELL**, atau **WAIT**."*

### 2. Bagaimana Cara Menyelesaikan Intelligent System-nya? (Slide 3)
> *"Untuk menyelesaikan sistem intelijennya, saya membagi arsitektur menjadi 3 komponen sesuai konsep Intelligent System:*  
> *Pertama, **Basis Data & Fitur**, yang mengambil data candle M5 dan mengekstrak 8 parameter teknikal dan makro.*  
> *Kedua, **Mesin Inferensi Machine Learning**, yang mempelajari pola dari 100 data tersebut untuk memutuskan kelas BUY, SELL, atau WAIT.*  
> *Ketiga, **Antarmuka Aplikasi Web**, yang menampilkan rekomendasi lengkap dengan titik Entry, Stop Loss, Take Profit, serta mencatat riwayat sinyal."*

### 3. Datanya Apa & Diolah di Mana? (Slide 4)
> *"Datanya berupa **100 sampel observasi klasifikasi sinyal XAU/USD pada Timeframe M5** (`dataset_klasifikasi_sinyal_xauusd_m5_100.csv`) yang saya latih dan uji di **Google Colab**.*  
> *Distribusinya seimbang: **36 kelas BUY**, **34 kelas SELL**, dan **30 kelas WAIT**. Setiap baris memiliki **8 fitur**: arah tren struktur, pola Smart Money Concepts (BOS/CHoCH), jarak harga ke Pivot Point, RSI-14, kekuatan body candle, lonjakan volume, sentimen makro USD, dan jarak entry dari zona Order Block untuk mendeteksi keterlambatan masuk (late entry)."*

### 4. Algoritma yang Dipakai Apa? (Slide 5–6)
> *"Algoritma utama yang saya pakai adalah **Random Forest Classifier** dengan 200 pohon keputusan (`n_estimators=200`), dan saya bandingkan di Google Colab dengan **Decision Tree (CART)** serta **K-NN (k=7)**.*  
> *Saya memilih Random Forest karena candle M5 punya banyak noise; pohon keputusan tunggal (CART) hanya mencapai akurasi uji **75,00%**, K-NN mencapai **85,00%**, sedangkan **Random Forest mencapai akurasi uji tertinggi 90,00%** serta mampu menunjukkan 3 fitur paling berpengaruh yaitu **Jarak Pivot (21,26%)**, **Jarak Entry (19,92%)**, dan **RSI-14 (15,58%)**."*

### 5. Evaluasi Akhir yang Mau Dipakai Apa? (Slide 7–8)
> *"Evaluasi akhir yang saya pakai ada dua lapis:*  
> *Pertama, **evaluasi model machine learning di Google Colab** menggunakan **Confusion Matrix**, **Accuracy ({RF['test_accuracy']:.2f}%)**, **Precision ({RF['precision_weighted']:.2f}%)**, **Recall ({RF['recall_weighted']:.2f}%)**, **F1-Score ({RF['f1_weighted']:.2f}%)**, dan **5-Fold Cross-Validation ({RF['cv_mean_accuracy']:.2f}%)**. Pada data uji, kelas WAIT terdeteksi 100% (6/6 tepat) sehingga efektif mencegah sinyal terlambat.*  
> *Kedua, **evaluasi langsung di aplikasi SmartTrade Zone**, yaitu mengukur performa sinyal live berdasarkan status **Kena TP (Take Profit)** dibanding **Kena SL (Stop Loss)** pada Riwayat Signal. Terima kasih Bu."*
"""
    SCRIPT_OUT.write_text(text, encoding='utf-8')
    print("Saved Script:", SCRIPT_OUT)


if __name__ == '__main__':
    build_pptx()
    build_pdf_slides()
    build_script_md()

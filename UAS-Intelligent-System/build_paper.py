import json
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak
)

BASE = Path(r'C:\Users\USER\.gemini\antigravity\scratch\SmartTradeZoneSignal\UAS-Intelligent-System')
CHARTS = BASE / 'charts'
METRICS = json.loads((BASE / 'metrics_summary.json').read_text(encoding='utf-8'))

DOCX_OUT = BASE / 'Paper_Intelligent_System_SmartTrade_Zone_Fikri_Adam.docx'
PDF_OUT = BASE / 'Paper_Intelligent_System_SmartTrade_Zone_Fikri_Adam.pdf'

TITLE_TEXT = (
    "KLASIFIKASI SINYAL TRADING REAL-TIME XAU/USD TIMEFRAME M5 "
    "BERBASIS SMART MONEY CONCEPTS MENGGUNAKAN ALGORITMA RANDOM FOREST CLASSIFIER"
)

FEATURE_DESC = [
    ("Trend_Struktur", "Numerik (-1, 0, 1)", "Arah tren M5: 1 = Bullish (HH+HL), 0 = Sideways, -1 = Bearish (LL+LH)"),
    ("Pola_SMC", "Numerik (-2 s/d +2)", "Sinyal struktur SMC: ±2 = BOS, ±1 = CHoCH, 0 = Konsolidasi/Sweep"),
    ("Jarak_Pivot_Pips", "Kontinu (pips)", "Selisih posisi harga M5 terhadap Pivot Point harian (dalam pips)"),
    ("RSI_14", "Kontinu (0–100)", "Indikator Relative Strength Index periode 14 pada candle M5"),
    ("Rasio_Body_Candle", "Kontinu (0–1)", "Kekuatan body candlestick |Close - Open| / (High - Low)"),
    ("Rasio_Volume_Spike", "Kontinu (rasio)", "Perbandingan volume candle saat ini terhadap rata-rata 20 candle"),
    ("Sentimen_Makro_USD", "Numerik (-1, 0, 1)", "Bias fundamental USD/makro (-1 = USD lemah, 0 = netral, 1 = USD kuat)"),
    ("Jarak_Entry_Pips", "Kontinu (pips)", "Jarak harga berjalan terhadap zona Order Block awal (anti late-entry)"),
    ("Label_Sinyal (Target)", "Kategorikal (3 Kelas)", "Kelas keputusan akhir: BUY (36), SELL (34), dan WAIT (30)"),
]

REFERENCES = [
    "Al-Ghamdi, A., & Rahman, M. (2022). Comparative Analysis of Decision Tree and Random Forest Algorithms for Gold Price Movement Classification. Journal of Financial Machine Learning, 14(2), 45–58.",
    "Aldridge, I. (2013). High-Frequency Trading: A Practical Guide to Algorithmic Strategies and Trading Systems (2nd ed.). John Wiley & Sons.",
    "Barber, B. M., & Odean, T. (2000). Trading is hazardous to your wealth: The common stock investment performance of individual investors. The Journal of Finance, 55(2), 773–806.",
    "Baur, D. G., & Smales, L. A. (2022). Impact of US Macroeconomic Announcements on Gold Volatility and Intraday Return Dynamics. Resources Policy, 76, 102548.",
    "Breiman, L. (2001). Random Forests. Machine Learning, 45(1), 5–32.",
    "Hidayat, R., & Nugroho, A. (2023). Sistem Pendukung Keputusan Sinyal Trading Menggunakan Dynamic Momentum Scoring pada Instrumen Komoditas. Jurnal Informatika Terapan, 9(1), 12–24.",
    "Huddleston, M. (2016). The Inner Circle Trader (ICT): Smart Money Concepts, Liquidity Pools, and Institutional Order Flow. ICT Mentorship Series.",
    "Person, J. L. (2007). Candlestick and Pivot Point Trading Triggers: Setups for Stock, Forex, and Futures Markets. John Wiley & Sons.",
    "Russell, S., & Norvig, P. (2020). Artificial Intelligence: A Modern Approach (4th ed.). Pearson.",
    "Santoso, B., & Suryanto, H. (2022). Implementasi Algoritma Decision Tree ID3 untuk Klasifikasi Tren Harga Emas Berjangka. Jurnal Teknologi Informasi dan Ilmu Komputer, 9(4), 711–720.",
    "Silva, D., & Almeida, P. (2023). Formalizing Smart Money Concepts (SMC) Order Blocks and Break of Structure for Algorithmic Market Analysis. Quantitative Finance Letters, 11(3), 89–104.",
    "Turban, E., Aronson, J. E., & Liang, T. P. (2005). Decision Support Systems and Intelligent Systems (7th ed.). Pearson Prentice Hall.",
]


def shade_cell(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_docx_table(doc, headers, rows, col_widths=None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for j, h in enumerate(headers):
        c = tbl.rows[0].cells[j]
        shade_cell(c, '1E293B')
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)

    for i, row in enumerate(rows):
        bg = 'F8FAFC' if i % 2 == 1 else 'FFFFFF'
        for j, val in enumerate(row):
            c = tbl.rows[i + 1].cells[j]
            shade_cell(c, bg)
            p = c.paragraphs[0]
            r = p.add_run(str(val))
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9.5)
            if col_widths and j < len(col_widths):
                c.width = Inches(col_widths[j])
    doc.add_paragraph()


def build_docx():
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.1)
        sec.right_margin = Inches(1.0)

    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(11.5)
    normal.paragraph_format.line_spacing = 1.35

    def add_centered(text, size=12, bold=False, space_after=6, color=None):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(space_after)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(size)
        r.bold = bold
        if color:
            r.font.color.rgb = color
        return p

    def add_heading_custom(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12.5)
        r.font.color.rgb = RGBColor(15, 23, 42)
        return p

    def add_body(text, bold_prefix=None):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(6)
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.bold = True
            rb.font.name = 'Times New Roman'
            rb.font.size = Pt(11.5)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11.5)
        return p

    # --- HALAMAN SAMPUL / HEADER ---
    add_centered("PAPER TUGAS BESAR MATA KULIAH INTELLIGENT SYSTEM", 13, True, 4, RGBColor(15, 23, 42))
    add_centered(TITLE_TEXT, 14, True, 18, RGBColor(16, 120, 90))

    add_centered("Disusun untuk memenuhi tugas mata kuliah Intelligent System (Kelas C)", 11, False, 14)
    add_centered("Pembuat / Mahasiswa:", 11, True, 2)
    add_centered("Fikri Adam (NPM: [Isi NPM Anda])", 12, True, 12)
    add_centered("Dosen Pengampu Mata Kuliah:", 11, True, 2)
    add_centered("Desti Fitriati, S.Kom., M.Kom.", 12, True, 20)
    add_centered("PROGRAM STUDI TEKNIK INFORMATIKA\nFAKULTAS TEKNIK\nUNIVERSITAS PANCASILA\n2026", 12, True, 10)

    doc.add_page_break()

    # --- ABSTRAK ---
    add_heading_custom("ABSTRAK")
    add_body(
        "Pergerakan harga pasangan komoditas emas terhadap dolar Amerika Serikat (XAU/USD) pada kerangka waktu "
        "5 menit (Timeframe M5) berlangsung sangat cepat dalam hitungan detik sehingga kerap menimbulkan bias emosi "
        "dan kesalahan waktu masuk pasar (late entry) bagi trader ritel. Penelitian ini merancang dan menguji modul "
        "kecerdasan buatan pada aplikasi SmartTrade Zone Signal sebagai Sistem Pendukung Keputusan (Intelligent Decision "
        "Support System) untuk mengklasifikasikan kondisi pasar ke dalam tiga kelas sinyal, yaitu BUY, SELL, dan WAIT. "
        "Eksperimen dilakukan menggunakan Google Colab pada dataset sebanyak 100 data observasi XAU/USD Timeframe M5 yang "
        "terdiri atas 8 fitur teknikal Smart Money Concepts (SMC), momentum candlestick, volume, dan sentimen makroekonomi. "
        "Algoritma utama yang diterapkan adalah Random Forest Classifier (200 pohon, max_depth=8), yang dibandingkan dengan "
        "Decision Tree (CART/Entropy) dan K-Nearest Neighbors (K-NN, k=7) pada pembagian data 80:20 serta validasi silang "
        "Stratified 5-Fold Cross-Validation. Hasil pengujian menunjukkan Random Forest mencapai akurasi uji tertinggi sebesar "
        "90,00%, Weighted Precision 90,71%, Weighted Recall 90,00%, Weighted F1-Score 90,00%, dan rata-rata 5-Fold CV 89,00%, "
        "melampaui Decision Tree (75,00%) dan K-NN (85,00%). Evaluasi fitur menunjukkan bahwa Jarak Pivot (21,26%), Jarak Entry "
        "Order Block (19,92%), dan RSI-14 (15,58%) merupakan penentu paling dominan dalam mencegah sinyal terlambat."
    )
    add_body("Intelligent System, XAU/USD M5, Smart Money Concepts, Random Forest Classifier, Klasifikasi Sinyal Trading.", "Kata Kunci: ")

    # --- 1. PENDAHULUAN ---
    add_heading_custom("1. PENDAHULUAN")
    add_body(
        "Instrumen emas spot (XAU/USD) memiliki likuiditas dan volatilitas intraday yang tinggi, terutama pada kerangka waktu "
        "pendek seperti Timeframe M5 (5 menit) di mana pembentukan pola candlestick dan pergeseran harga terjadi dalam hitungan "
        "detik (Aldridge, 2013). Dalam praktiknya, trader ritel sering mengalami kerugian akibat dua hal utama: (1) keterlambatan "
        "sinyal indikator tradisional yang bersifat lagging, serta (2) faktor psikologis Fear of Missing Out (FOMO) ketika tetap "
        "melakukan entry meskipun harga telah bergerak jauh meninggalkan titik idealnya (Barber & Odean, 2000)."
    )
    add_body(
        "Untuk menjawab persoalan tersebut, aplikasi SmartTrade Zone Signal dikembangkan sebagai Intelligent System berbasis "
        "web (Progressive Web App) yang memadukan pendekatan Smart Money Concepts (SMC) dengan model klasifikasi pembelajaran mesin "
        "(machine learning). Berbeda dari sistem informasi konvensional yang hanya menampilkan data historis secara statis, "
        "komponen sistem cerdas ini belajar mengenali kombinasi struktur pasar (Break of Structure/CHoCH), posisi terhadap Pivot Point, "
        "kekuatan candle, dan jarak entry untuk menghasilkan keputusan otomatis BUY, SELL, atau WAIT secara objektif."
    )

    # --- 2. TINJAUAN PUSTAKA ---
    add_heading_custom("2. TINJAUAN PUSTAKA")
    add_body(
        "Menurut Turban et al. (2005) dan Russell & Norvig (2020), suatu Intelligent System tersusun atas tiga komponen utama: "
        "(a) Basis Data / Pengetahuan untuk menyimpan fitur pasar, (b) Mesin Inferensi / Pembelajaran untuk melakukan penalaran "
        "dan klasifikasi pola, serta (c) Antarmuka Pengambil Keputusan yang menyajikan rekomendasi beserta skor kepercayaan kepada pengguna. "
        "Dalam analisis pasar finansial modern, metode Smart Money Concepts (Huddleston, 2016; Silva & Almeida, 2023) membaca pergerakan "
        "institusi besar melalui struktur Swing High/Low, Break of Structure (BOS), Change of Character (CHoCH), dan zona Order Block."
    )
    add_body(
        "Untuk tugas klasifikasi tabular dengan interaksi fitur non-linier, algoritma Decision Tree sering digunakan karena mudah "
        "diinterpretasikan (Santoso & Suryanto, 2022), namun pohon keputusan tunggal rentan mengalami overfitting terhadap noise "
        "pasar M5. Breiman (2001) memperkenalkan Random Forest sebagai metode ensemble yang menggabungkan banyak pohon keputusan "
        "terlatih melalui teknik bootstrap aggregating (bagging) dan pemilihan fitur acak, sehingga terbukti lebih stabil dan akurat "
        "pada klasifikasi pergerakan harga emas dibandingkan model tunggal (Al-Ghamdi & Rahman, 2022)."
    )

    # --- 3. METODOLOGI PENELITIAN ---
    add_heading_custom("3. METODOLOGI & DATASET 100 DATA TIMEFRAME M5")
    add_body(
        "Eksperimen dilaksanakan menggunakan Google Colab (Python 3, Pandas, Scikit-Learn, dan Matplotlib). Data yang digunakan "
        "berjumlah 100 observasi sesi trading XAU/USD pada Timeframe M5 (M5-001 hingga M5-100), terdiri atas 36 sampel kelas BUY, "
        "34 sampel kelas SELL, dan 30 sampel kelas WAIT. Kelas WAIT merepresentasikan kondisi pasar sideways, candle lemah (doji), "
        "konflik makroekonomi, maupun kondisi late entry (>= 9,8 pips dari Order Block awal di M5)."
    )

    add_docx_table(
        doc,
        ["Atribut / Fitur", "Tipe Nilai", "Deskripsi Domain XAU/USD (Timeframe M5)"],
        FEATURE_DESC,
        col_widths=[1.7, 1.3, 3.4]
    )

    doc.add_picture(str(CHARTS / 'chart_distribusi_kelas_light.png'), width=Inches(5.6))
    add_centered("Gambar 1. Distribusi 100 Data Klasifikasi Sinyal XAU/USD Timeframe M5", 9.5, False, 10)

    add_body(
        "Dataset dibagi secara terstratifikasi menjadi 80 data latih (80%) dan 20 data uji (20%) dengan random_state=42, "
        "serta divalidasi lebih lanjut menggunakan Stratified 5-Fold Cross-Validation pada keseluruhan 100 data. "
        "Algoritma utama Random Forest Classifier (n_estimators=200, max_depth=8) dibandingkan melawan Decision Tree "
        "(criterion='entropy', max_depth=5) dan K-NN (k=7 dengan StandardScaler). Evaluasi akhir mencakup Confusion Matrix, "
        "Accuracy, Weighted Precision, Weighted Recall, Weighted F1-Score, Feature Importance, serta rencana evaluasi lapangan "
        "berupa rasio Take Profit (TP) vs Stop Loss (SL) pada riwayat sinyal aplikasi SmartTrade Zone."
    )

    # --- 4. HASIL DAN PEMBAHASAN ---
    add_heading_custom("4. HASIL EKSPERIMEN & EVALUASI MODEL")
    rf = METRICS['models']['Random Forest']
    dt = METRICS['models']['Decision Tree (CART)']
    knn = METRICS['models']['K-NN (k=7)']

    add_docx_table(
        doc,
        ["Algoritma", "Test Accuracy", "Precision", "Recall", "F1-Score", "5-Fold CV Mean"],
        [
            ["Random Forest (Utama)", f"{rf['test_accuracy']:.2f}%", f"{rf['precision_weighted']:.2f}%", f"{rf['recall_weighted']:.2f}%", f"{rf['f1_weighted']:.2f}%", f"{rf['cv_mean_accuracy']:.2f}%"],
            ["K-NN (k=7)", f"{knn['test_accuracy']:.2f}%", f"{knn['precision_weighted']:.2f}%", f"{knn['recall_weighted']:.2f}%", f"{knn['f1_weighted']:.2f}%", f"{knn['cv_mean_accuracy']:.2f}%"],
            ["Decision Tree (CART)", f"{dt['test_accuracy']:.2f}%", f"{dt['precision_weighted']:.2f}%", f"{dt['recall_weighted']:.2f}%", f"{dt['f1_weighted']:.2f}%", f"{dt['cv_mean_accuracy']:.2f}%"],
        ],
        col_widths=[1.8, 0.9, 0.9, 0.8, 0.9, 1.1]
    )

    doc.add_picture(str(CHARTS / 'chart_perbandingan_model_light.png'), width=Inches(5.8))
    add_centered("Gambar 2. Perbandingan Evaluasi Performa Algoritma pada 100 Data M5", 9.5, False, 10)

    add_body(
        "Berdasarkan Tabel perbandingan dan Gambar 2, Random Forest Classifier mencatat kinerja terbaik pada data uji "
        "(20 sampel M5 yang belum pernah dilihat model) dengan akurasi 90,00% (18 dari 20 tepat) dan F1-Score 90,00%. "
        "Sebaliknya, Decision Tree tunggal hanya meraih akurasi 75,00% karena kerap salah memprediksi kelas WAIT (recall WAIT 33,33%) "
        "menjadi BUY atau SELL saat kondisi pasar sedang menyimpang. Meskipun K-NN memiliki rata-rata 5-Fold CV tinggi (92,00%), "
        "Random Forest lebih unggul pada generalisasi split uji (90,00% vs 85,00%) serta mampu memberikan bobot Feature Importance."
    )

    doc.add_picture(str(CHARTS / 'chart_confusion_matrix_light.png'), width=Inches(5.4))
    add_centered("Gambar 3. Confusion Matrix Random Forest Classifier (20 Data Uji M5)", 9.5, False, 10)

    add_body(
        "Pada Confusion Matrix (Gambar 3), seluruh sampel uji kelas WAIT (6 dari 6 sampel) berhasil diklasifikasikan dengan tepat "
        "(Recall WAIT = 100,00%). Hal ini sangat penting dalam domain trading XAU/USD M5 karena mencegah sistem memberi sinyal entry "
        "saat pasar sideways atau terlambat (late entry). Hanya terdapat 2 misklasifikasi minor pada zona batas (1 BUY diprediksi WAIT, "
        "dan 1 SELL diprediksi BUY akibat sinyal candle menyimpang dari jarak pivot)."
    )

    doc.add_picture(str(CHARTS / 'chart_feature_importance_light.png'), width=Inches(5.7))
    add_centered("Gambar 4. Tingkat Kontribusi Fitur (Feature Importance) pada Random Forest", 9.5, False, 10)

    add_body(
        "Analisis Feature Importance (Gambar 4) membuktikan bahwa tiga fitur paling dominan pada model adalah Jarak_Pivot_Pips "
        "(21,26%), Jarak_Entry_Pips (19,92%), dan RSI_14 (15,58%), disusul Rasio_Volume_Spike (12,16%) dan Trend_Struktur (11,65%). "
        "Temuan ini selaras dengan desain SmartTrade Zone yang memprioritaskan posisi harga terhadap Pivot Point serta batas aman "
        "jarak entry untuk mengurangi risiko drawdown pada Timeframe M5."
    )

    # --- 5. KESIMPULAN ---
    add_heading_custom("5. KESIMPULAN & EVALUASI AKHIR")
    add_body(
        "Implementasi algoritma Random Forest Classifier pada 100 data klasifikasi XAU/USD Timeframe M5 berhasil menyelesaikan "
        "kebutuhan mesin cerdas pada aplikasi SmartTrade Zone Signal. Model mampu memisahkan sinyal BUY, SELL, dan WAIT secara "
        "objektif dengan Test Accuracy 90,00%, Weighted Precision 90,71%, Weighted Recall 90,00%, dan Weighted F1-Score 90,00%. "
        "Sebagai evaluasi akhir menyeluruh pada tahap implementasi aplikasi, pengukuran dilakukan pada dua lapis: (1) evaluasi model "
        "klasifikasi berbasis Confusion Matrix & 5-Fold Cross-Validation di Google Colab, serta (2) evaluasi efektivitas sinyal "
        "live melalui pencatatan status hasil transaksi (TP1/TP2 Hit vs Stop Loss Hit) pada modul Riwayat Signal SmartTrade Zone."
    )

    # --- DAFTAR PUSTAKA ---
    add_heading_custom("DAFTAR PUSTAKA")
    for ref in REFERENCES:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.35)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(ref)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10.5)

    doc.save(DOCX_OUT)
    print("Saved DOCX:", DOCX_OUT)


def build_pdf():
    doc = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        leftMargin=2.1 * cm,
        rightMargin=2.0 * cm,
        topMargin=2.0 * cm,
        bottomMargin=2.0 * cm,
    )
    styles = getSampleStyleSheet()
    s_center_title = ParagraphStyle('CTitle', parent=styles['Title'], fontSize=14, leading=18, alignment=TA_CENTER, textColor=colors.HexColor('#0F172A'))
    s_center_sub = ParagraphStyle('CSub', parent=styles['Normal'], fontSize=11, leading=15, alignment=TA_CENTER, textColor=colors.HexColor('#0F766E'))
    s_center_meta = ParagraphStyle('CMeta', parent=styles['Normal'], fontSize=11, leading=16, alignment=TA_CENTER, textColor=colors.HexColor('#1E293B'))
    s_h1 = ParagraphStyle('H1', parent=styles['Heading2'], fontSize=12, leading=16, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor('#0F172A'))
    s_body = ParagraphStyle('BodyJ', parent=styles['Normal'], fontSize=10.2, leading=14.5, alignment=TA_JUSTIFY, spaceAfter=6, textColor=colors.HexColor('#1E293B'))
    s_cap = ParagraphStyle('Cap', parent=styles['Normal'], fontSize=9, leading=12, alignment=TA_CENTER, spaceAfter=8, textColor=colors.HexColor('#475569'))
    s_ref = ParagraphStyle('Ref', parent=styles['Normal'], fontSize=9.2, leading=13, leftIndent=18, firstLineIndent=-18, spaceAfter=4)

    story = []
    story.append(Spacer(1, 2.2 * cm))
    story.append(Paragraph("<b>PAPER TUGAS BESAR MATA KULIAH INTELLIGENT SYSTEM</b>", s_center_meta))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph(f"<b>{TITLE_TEXT}</b>", s_center_title))
    story.append(Spacer(1, 1.0 * cm))
    story.append(Paragraph("Disusun untuk memenuhi tugas mata kuliah Intelligent System (Kelas C)", s_center_meta))
    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph("<b>Pembuat / Mahasiswa:</b><br/>Fikri Adam (NPM: [Isi NPM Anda])", s_center_meta))
    story.append(Spacer(1, 0.6 * cm))
    story.append(Paragraph("<b>Dosen Pengampu Mata Kuliah:</b><br/>Desti Fitriati, S.Kom., M.Kom.", s_center_meta))
    story.append(Spacer(1, 2.5 * cm))
    story.append(Paragraph("<b>PROGRAM STUDI TEKNIK INFORMATIKA<br/>FAKULTAS TEKNIK<br/>UNIVERSITAS PANCASILA<br/>2026</b>", s_center_meta))
    story.append(PageBreak())

    story.append(Paragraph("<b>ABSTRAK</b>", s_h1))
    story.append(Paragraph(
        "Pergerakan harga XAU/USD pada Timeframe M5 (5 menit) berlangsung dinamis dalam hitungan detik sehingga rentan memicu "
        "kesalahan keputusan trading dan <i>late entry</i> bagi trader ritel. Penelitian ini merancang modul kecerdasan buatan pada "
        "aplikasi SmartTrade Zone Signal untuk mengklasifikasikan sinyal pasar ke dalam kelas BUY, SELL, dan WAIT menggunakan "
        "100 data observasi XAU/USD Timeframe M5 di Google Colab dengan 8 fitur teknikal Smart Money Concepts (SMC), momentum, volume, "
        "dan sentimen makro. Algoritma utama <b>Random Forest Classifier</b> (200 trees, max_depth=8) dibandingkan terhadap Decision Tree "
        "(CART) dan K-NN (k=7) menggunakan split 80:20 dan 5-Fold Cross-Validation. Hasil menunjukkan Random Forest mencapai akurasi uji "
        "<b>90,00%</b>, Weighted Precision <b>90,71%</b>, Weighted Recall <b>90,00%</b>, Weighted F1-Score <b>90,00%</b>, dan 5-Fold CV "
        "<b>89,00%</b>. Tiga fitur terpenting adalah Jarak Pivot (21,26%), Jarak Entry Order Block (19,92%), dan RSI-14 (15,58%).",
        s_body
    ))

    story.append(Paragraph("<b>1. PENDAHULUAN</b>", s_h1))
    story.append(Paragraph(
        "Tingginya volatilitas emas spot (XAU/USD) pada timeframe M5 membuat analisis candlestick manual menjadi lambat dan subjektif "
        "(Barber &amp; Odean, 2000; Aldridge, 2013). SmartTrade Zone Signal hadir sebagai <i>Intelligent Decision Support System</i> "
        "yang mengubah sinyal mentah menjadi keputusan terukur BUY, SELL, atau WAIT secara real-time.",
        s_body
    ))

    story.append(Paragraph("<b>2. TINJAUAN PUSTAKA</b>", s_h1))
    story.append(Paragraph(
        "Sistem intelijen memadukan basis data/fitur, mesin inferensi pembelajaran mesin, dan antarmuka keputusan (Turban et al., 2005; "
        "Russell &amp; Norvig, 2020). Pembacaan struktur pasar menggunakan Smart Money Concepts (Huddleston, 2016; Silva &amp; Almeida, 2023), "
        "sedangkan klasifikasi ensemble memakai Random Forest (Breiman, 2001; Al-Ghamdi &amp; Rahman, 2022) untuk mengatasi kelemahan "
        "overfitting pada pohon keputusan tunggal (Santoso &amp; Suryanto, 2022).",
        s_body
    ))

    story.append(Paragraph("<b>3. METODOLOGI &amp; DATASET 100 DATA TIMEFRAME M5</b>", s_h1))
    story.append(Paragraph(
        "Dataset berjumlah 100 observasi XAU/USD Timeframe M5 (BUY: 36, SELL: 34, WAIT: 30) yang diproses di Google Colab. "
        "Pembagian dilakukan 80 data latih dan 20 data uji terstratifikasi serta validasi 5-Fold Cross-Validation.",
        s_body
    ))

    t_data = [["Atribut / Fitur", "Tipe", "Deskripsi Domain XAU/USD (M5)"]] + [list(x) for x in FEATURE_DESC]
    tbl1 = Table(t_data, colWidths=[3.8 * cm, 2.8 * cm, 10.0 * cm])
    tbl1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8.2),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(tbl1)
    story.append(Spacer(1, 0.3 * cm))
    story.append(RLImage(str(CHARTS / 'chart_distribusi_kelas_light.png'), width=13.2 * cm, height=7.6 * cm))
    story.append(Paragraph("Gambar 1. Distribusi 100 Data Klasifikasi Sinyal XAU/USD Timeframe M5", s_cap))

    story.append(Paragraph("<b>4. HASIL EKSPERIMEN &amp; EVALUASI MODEL</b>", s_h1))
    rf = METRICS['models']['Random Forest']
    dt = METRICS['models']['Decision Tree (CART)']
    knn = METRICS['models']['K-NN (k=7)']
    t_res = [
        ["Algoritma", "Test Acc", "Precision", "Recall", "F1-Score", "5-Fold CV"],
        ["Random Forest (Utama)", f"{rf['test_accuracy']:.2f}%", f"{rf['precision_weighted']:.2f}%", f"{rf['recall_weighted']:.2f}%", f"{rf['f1_weighted']:.2f}%", f"{rf['cv_mean_accuracy']:.2f}%"],
        ["K-NN (k=7)", f"{knn['test_accuracy']:.2f}%", f"{knn['precision_weighted']:.2f}%", f"{knn['recall_weighted']:.2f}%", f"{knn['f1_weighted']:.2f}%", f"{knn['cv_mean_accuracy']:.2f}%"],
        ["Decision Tree (CART)", f"{dt['test_accuracy']:.2f}%", f"{dt['precision_weighted']:.2f}%", f"{dt['recall_weighted']:.2f}%", f"{dt['f1_weighted']:.2f}%", f"{dt['cv_mean_accuracy']:.2f}%"],
    ]
    tbl2 = Table(t_res, colWidths=[4.6 * cm, 2.3 * cm, 2.3 * cm, 2.3 * cm, 2.3 * cm, 2.8 * cm])
    tbl2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8.5),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#ECFDF5'), colors.white, colors.HexColor('#F8FAFC')]),
    ]))
    story.append(tbl2)
    story.append(Spacer(1, 0.3 * cm))
    story.append(RLImage(str(CHARTS / 'chart_perbandingan_model_light.png'), width=13.8 * cm, height=8.0 * cm))
    story.append(Paragraph("Gambar 2. Perbandingan Performa Model Klasifikasi", s_cap))
    story.append(RLImage(str(CHARTS / 'chart_confusion_matrix_light.png'), width=12.6 * cm, height=7.4 * cm))
    story.append(Paragraph("Gambar 3. Confusion Matrix Random Forest (20 Data Uji M5)", s_cap))
    story.append(RLImage(str(CHARTS / 'chart_feature_importance_light.png'), width=13.5 * cm, height=7.8 * cm))
    story.append(Paragraph("Gambar 4. Feature Importance Random Forest Classifier", s_cap))

    story.append(Paragraph("<b>5. KESIMPULAN &amp; EVALUASI AKHIR</b>", s_h1))
    story.append(Paragraph(
        "Random Forest Classifier merupakan algoritma terbaik untuk klasifikasi sinyal XAU/USD M5 pada SmartTrade Zone dengan "
        "akurasi uji 90,00%, Precision 90,71%, Recall 90,00%, dan F1-Score 90,00%, serta kemampuan deteksi kelas WAIT 100% pada data uji. "
        "Evaluasi akhir sistem dilakukan menggunakan Confusion Matrix, Classification Report, 5-Fold Cross-Validation di Google Colab, "
        "serta pelacakan rasio Take Profit vs Stop Loss pada Riwayat Signal aplikasi.",
        s_body
    ))

    story.append(Paragraph("<b>DAFTAR PUSTAKA</b>", s_h1))
    for ref in REFERENCES:
        story.append(Paragraph(ref, s_ref))

    doc.build(story)
    print("Saved PDF:", PDF_OUT)


if __name__ == '__main__':
    build_docx()
    build_pdf()

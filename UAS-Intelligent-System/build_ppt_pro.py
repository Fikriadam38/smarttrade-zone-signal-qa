import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas as rl_canvas

BASE = Path(r'C:\Users\USER\.gemini\antigravity\scratch\SmartTradeZoneSignal\UAS-Intelligent-System')
CHARTS = BASE / 'charts'
METRICS = json.loads((BASE / 'metrics_summary.json').read_text(encoding='utf-8'))

PPTX_OUT = BASE / 'Presentasi_SmartTrade_Zone_Intelligent_System_Modern.pptx'
PDF_SLIDES_OUT = BASE / 'Presentasi_SmartTrade_Zone_Intelligent_System_Modern.pdf'
RF_DIAG_PATH = CHARTS / 'random_forest_diagram_dark.png'

RF = METRICS['models']['Random Forest']
DT = METRICS['models']['Decision Tree (CART)']
KNN = METRICS['models']['K-NN (k=7)']
FI = METRICS['feature_importance_pct']

# Palette Obsidian Fintech
BG_OBSIDIAN = RGBColor(11, 17, 32)
CARD_SLATE = RGBColor(22, 32, 50)
CARD_DARK = RGBColor(15, 23, 42)
EMERALD = RGBColor(16, 185, 129)
CYAN = RGBColor(56, 189, 248)
GOLD = RGBColor(245, 158, 11)
ROSE = RGBColor(244, 63, 94)
WHITE = RGBColor(248, 250, 252)
SLATE_TXT = RGBColor(148, 163, 184)
BORDER_SUBTLE = RGBColor(51, 65, 85)


def generate_rf_diagram():
    """Buat diagram visual arsitektur Random Forest (200 Trees -> Majority Voting)."""
    fig, ax = plt.subplots(figsize=(6.4, 4.3), dpi=180)
    fig.patch.set_facecolor('#0B1120')
    ax.set_facecolor('#0B1120')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis('off')

    def box(x, y, w, h, title, sub, ec, fc='#162032', title_c='#F8FAFC', sub_c='#94A3B8', ts=10, ss=8.5):
        r = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.12,rounding_size=0.25",
                                   linewidth=1.6, edgecolor=ec, facecolor=fc)
        ax.add_patch(r)
        ax.text(x + w / 2, y + h * 0.62, title, ha='center', va='center', color=title_c, fontsize=ts, fontweight='bold')
        if sub:
            ax.text(x + w / 2, y + h * 0.28, sub, ha='center', va='center', color=sub_c, fontsize=ss)

    def arrow(x1, y1, x2, y2, c='#38BDF8'):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='->', color=c, lw=1.8, shrinkA=2, shrinkB=2))

    # Top Title
    ax.text(5.0, 6.65, "Cara Kerja Random Forest Classifier (Ensemble 200 Pohon)",
            ha='center', va='center', color='#F8FAFC', fontsize=11.5, fontweight='bold')

    # Input Data
    box(0.3, 2.7, 2.1, 1.5, "100 Data M5", "8 Fitur SMC &\nMomentum", '#38BDF8', ts=10.5)

    # 3 Trees representing 200 trees
    box(3.35, 4.65, 2.7, 1.25, "Tree #1 (CART)", "Prediksi: BUY", '#10B981', ts=9.5, sub_c='#10B981')
    box(3.35, 2.85, 2.7, 1.25, "Tree #2 ... #199", "Prediksi: BUY", '#10B981', ts=9.5, sub_c='#10B981')
    box(3.35, 1.05, 2.7, 1.25, "Tree #200 (CART)", "Prediksi: WAIT", '#F59E0B', ts=9.5, sub_c='#F59E0B')

    # Arrows Input -> Trees
    arrow(2.55, 3.65, 3.2, 5.25, '#38BDF8')
    arrow(2.55, 3.45, 3.2, 3.45, '#38BDF8')
    arrow(2.55, 3.25, 3.2, 1.65, '#38BDF8')
    ax.text(2.45, 5.25, "Bootstrap", color='#94A3B8', fontsize=8, ha='center')

    # Majority Voting -> Final Class
    box(6.95, 2.5, 2.7, 1.9, "Majority Voting", "Final: BUY\n(Confidence 90%)", '#10B981', fc='#064E3B', ts=10.5, sub_c='#A7F3D0')
    arrow(6.2, 5.25, 6.8, 3.75, '#10B981')
    arrow(6.2, 3.45, 6.8, 3.45, '#10B981')
    arrow(6.2, 1.65, 6.8, 3.15, '#F59E0B')

    ax.text(5.0, 0.35, "Mengurangi overfitting pohon tunggal terhadap noise timeframe M5",
            ha='center', va='center', color='#F59E0B', fontsize=9, fontweight='bold')

    fig.savefig(RF_DIAG_PATH, dpi=180, bbox_inches='tight', facecolor='#0B1120')
    plt.close(fig)


def add_rect(slide, left, top, w, h, fill_rgb, border_rgb=None, border_w=1.2, rounded=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_rgb
    if border_rgb:
        sh.line.color.rgb = border_rgb
        sh.line.width = Pt(border_w)
    else:
        sh.line.fill.background()
    if rounded:
        try:
            sh.adjustments[0] = 0.06
        except Exception:
            pass
    return sh


def add_text(slide, left, top, w, h, text, size=12, bold=False, color=WHITE, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    return tf


def add_pill(slide, left, top, w, h, text, bg_rgb, txt_rgb=BG_OBSIDIAN, size=10.5):
    sh = add_rect(slide, left, top, w, h, bg_rgb, None, rounded=True)
    try:
        sh.adjustments[0] = 0.45
    except Exception:
        pass
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = True
    p.font.color.rgb = txt_rgb
    return sh


def init_slide(prs, badge, title, subtitle, num, total=9):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG_OBSIDIAN

    # Top thin glowing stripe
    add_rect(slide, 0, 0, 13.333, 0.09, EMERALD, rounded=False)
    add_rect(slide, 0, 0, 4.2, 0.09, GOLD, rounded=False)

    if badge:
        add_pill(slide, 0.6, 0.25, 2.7, 0.32, badge, CARD_SLATE, EMERALD, size=9.5)
    if title:
        add_text(slide, 0.6, 0.62, 12.1, 0.5, title, size=24, bold=True, color=WHITE)
    if subtitle:
        add_text(slide, 0.6, 1.08, 12.1, 0.35, subtitle, size=12.5, bold=False, color=CYAN)

    # Bottom footer bar
    add_rect(slide, 0.6, 7.02, 12.13, 0.02, BORDER_SUBTLE, rounded=False)
    add_text(slide, 0.6, 7.08, 9.5, 0.3,
             "SmartTrade Zone Signal  •  Intelligent System (Kelas C)  •  Fikri Adam  •  Dosen: Desti Fitriati, S.Kom., M.Kom.",
             size=9.5, color=SLATE_TXT)
    add_text(slide, 11.4, 7.08, 1.33, 0.3, f"Slide {num} / {total}", size=9.5, bold=True, color=GOLD, align=PP_ALIGN.RIGHT)
    return slide


def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # ================= SLIDE 1: HERO COVER =================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    s1.background.fill.solid()
    s1.background.fill.fore_color.rgb = BG_OBSIDIAN
    add_rect(s1, 0, 0, 0.28, 7.5, EMERALD, rounded=False)
    add_rect(s1, 0, 0, 0.28, 2.4, GOLD, rounded=False)

    add_pill(s1, 0.85, 0.85, 4.3, 0.4, "TUGAS BESAR • INTELLIGENT SYSTEM 2026", CARD_SLATE, GOLD, size=10.5)
    add_text(s1, 0.85, 1.5, 7.1, 1.6, "SmartTrade Zone\nSignal", size=44, bold=True, color=WHITE)
    add_text(s1, 0.85, 3.25, 7.1, 1.1,
             "Klasifikasi Sinyal Trading Real-Time XAU/USD Timeframe M5\nBerbasis Smart Money Concepts & Random Forest Classifier",
             size=16, bold=False, color=CYAN)
    add_rect(s1, 0.85, 4.45, 2.5, 0.06, GOLD, rounded=False)

    # 3 Bottom KPI Pills on Cover
    kpi_cov = [("100 Data", "Observasi M5", CYAN), ("Random Forest", "200 Trees", EMERALD), ("90.00%", "Test Accuracy", GOLD)]
    for i, (big, lbl, col) in enumerate(kpi_cov):
        lx = 0.85 + i * 2.35
        add_rect(s1, lx, 4.95, 2.15, 1.35, CARD_SLATE, col, border_w=1.4)
        add_text(s1, lx + 0.15, 5.15, 1.85, 0.55, big, size=20, bold=True, color=col)
        add_text(s1, lx + 0.15, 5.75, 1.85, 0.35, lbl, size=11, color=SLATE_TXT)

    # Right Info Card
    add_rect(s1, 8.35, 0.95, 4.35, 5.35, CARD_SLATE, BORDER_SUBTLE, border_w=1.5)
    add_rect(s1, 8.35, 0.95, 4.35, 0.14, CYAN, rounded=False)
    add_text(s1, 8.65, 1.35, 3.8, 0.4, "IDENTITAS PENYUSUN", size=12, bold=True, color=GOLD)
    info_blocks = [
        ("Pembuat / Mahasiswa", "Fikri Adam\nNPM: [Isi NPM Anda]"),
        ("Mata Kuliah", "Intelligent System (Kelas C)"),
        ("Dosen Pengampu", "Desti Fitriati, S.Kom., M.Kom."),
        ("Institusi", "Teknik Informatika — Fakultas Teknik\nUniversitas Pancasila (2026)"),
    ]
    cy = 1.9
    for k, v in info_blocks:
        add_text(s1, 8.65, cy, 3.75, 0.25, k, size=10.5, bold=True, color=CYAN)
        add_text(s1, 8.65, cy + 0.26, 3.75, 0.55, v, size=12.5, bold=True, color=WHITE)
        cy += 1.05

    # ================= SLIDE 2: APA YANG DIBUAT & UI MOCKUP =================
    s2 = init_slide(prs, "01 • LATAR BELAKANG & SOLUSI", "Apa yang Dibuat & Masalah yang Diselesaikan",
                    "Mengubah analisis candle M5 yang emosional menjadi keputusan AI terstruktur", 2)

    probs = [
        ("01", "Pergerakan Harga Per Detik", "Candle XAU/USD Timeframe M5 sangat fluktuatif; analisis manual sering tertinggal.", ROSE),
        ("02", "Bias Emosi & Late Entry", "Trader ritel kerap FOMO masuk pasar saat harga sudah jauh dari zona Order Block.", GOLD),
        ("03", "Solusi: SmartTrade Zone AI", "Mengklasifikasikan sinyal ke 3 keputusan objektif: BUY, SELL, atau WAIT secara otomatis.", EMERALD),
    ]
    for i, (num_txt, head, desc, col) in enumerate(probs):
        ty = 1.65 + i * 1.68
        add_rect(s2, 0.6, ty, 7.2, 1.45, CARD_SLATE, BORDER_SUBTLE)
        add_pill(s2, 0.85, ty + 0.38, 0.68, 0.68, num_txt, col, BG_OBSIDIAN, size=15)
        add_text(s2, 1.75, ty + 0.22, 5.8, 0.35, head, size=15, bold=True, color=col)
        add_text(s2, 1.75, ty + 0.62, 5.8, 0.7, desc, size=12, color=WHITE)

    # Right: Native SmartTrade Zone App Signal Card Mockup
    add_rect(s2, 8.15, 1.65, 4.55, 4.95, CARD_DARK, EMERALD, border_w=2.0)
    add_text(s2, 8.45, 1.88, 3.95, 0.3, "PRATINJAU OUTPUT APLIKASI", size=10, bold=True, color=SLATE_TXT)
    add_text(s2, 8.45, 2.22, 2.3, 0.45, "XAU/USD • M5", size=20, bold=True, color=WHITE)
    add_pill(s2, 11.1, 2.22, 1.3, 0.42, "BUY 90%", EMERALD, BG_OBSIDIAN, size=11.5)

    add_rect(s2, 8.45, 2.88, 3.95, 1.45, CARD_SLATE, BORDER_SUBTLE)
    levels = [("ENTRY AREA", "$3,762.50", WHITE), ("STOP LOSS", "$3,748.00", ROSE),
              ("TAKE PROFIT 1", "$3,785.00", EMERALD), ("TAKE PROFIT 2", "$3,810.00", CYAN)]
    for idx, (lk, lv, lc) in enumerate(levels):
        lx = 8.65 + (idx % 2) * 1.95
        ly = 3.02 + (idx // 2) * 0.65
        add_text(s2, lx, ly, 1.7, 0.22, lk, size=9, bold=True, color=SLATE_TXT)
        add_text(s2, lx, ly + 0.22, 1.7, 0.32, lv, size=13, bold=True, color=lc)

    add_rect(s2, 8.45, 4.52, 3.95, 0.95, CARD_SLATE, GOLD)
    add_text(s2, 8.65, 4.64, 3.55, 0.28, "Filter Anti Late-Entry & SMC", size=11, bold=True, color=GOLD)
    add_text(s2, 8.65, 4.95, 3.55, 0.45, "Jarak dari OB: 4.5 pips (< 9.8 pips)\nStatus: AMAN EKSEKUSI (BOS Bullish)", size=10.5, color=WHITE)
    add_pill(s2, 8.45, 5.72, 3.95, 0.55, "Catat ke Riwayat: KENA TP / KENA SL", CARD_SLATE, CYAN, size=10.5)

    # ================= SLIDE 3: ARSITEKTUR INTELLIGENT SYSTEM =================
    s3 = init_slide(prs, "02 • PENYELESAIAN INTELLIGENT SYSTEM", "Arsitektur 3 Komponen Sistem Intelijen",
                    "Menghubungkan data pasar M5, model Random Forest, dan evaluasi aplikasi nyata", 3)

    cols_arch = [
        ("KOMPONEN 1", "Basis Data & Ekstraksi Fitur", CYAN, [
            "Mengambil data candle M5 & harga live (OANDA / TradingView).",
            "Mengekstrak 8 fitur numerik: Trend, Pola SMC, Jarak Pivot, RSI-14, Body Ratio, Volume Spike, Makro USD, & Jarak Entry.",
        ]),
        ("KOMPONEN 2", "Mesin Inferensi Machine Learning", EMERALD, [
            "Dilatih pada 100 data klasifikasi M5 menggunakan Random Forest Classifier.",
            "Memetakan pola non-linier menjadi kelas BUY, SELL, atau WAIT.",
            "Menghasilkan AI Confidence Score (%) secara otomatis.",
        ]),
        ("KOMPONEN 3", "Antarmuka & Umpan Balik", GOLD, [
            "Menyajikan sinyal real-time + parameter MT5 ke trader.",
            "Mencatat status riwayat sinyal (Kena TP1/TP2 atau Kena SL).",
            "Menjadi data evaluasi berkelanjutan bagi sistem.",
        ]),
    ]
    for i, (tag, hd, col, items) in enumerate(cols_arch):
        lx = 0.6 + i * 4.25
        add_rect(s3, lx, 1.65, 3.65, 3.75, CARD_SLATE, col, border_w=1.6)
        add_pill(s3, lx + 0.25, 1.88, 1.55, 0.34, tag, col, BG_OBSIDIAN, size=9.5)
        add_text(s3, lx + 0.25, 2.38, 3.15, 0.45, hd, size=15, bold=True, color=WHITE)
        tf = add_text(s3, lx + 0.25, 2.95, 3.15, 2.2, f"• {items[0]}", size=11.5, color=SLATE_TXT)
        for it in items[1:]:
            p = tf.add_paragraph()
            p.text = f"\n• {it}"
            p.font.size = Pt(11.5)
            p.font.color.rgb = SLATE_TXT
        if i < 2:
            chev = s3.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(lx + 3.76), Inches(3.22), Inches(0.38), Inches(0.55))
            chev.fill.solid()
            chev.fill.fore_color.rgb = GOLD
            chev.line.fill.background()

    # Bottom banner difference
    add_rect(s3, 0.6, 5.68, 12.13, 1.05, CARD_DARK, BORDER_SUBTLE)
    add_text(s3, 0.85, 5.82, 11.6, 0.3, "MENGAPA TERMASUK INTELLIGENT SYSTEM?", size=11.5, bold=True, color=EMERALD)
    add_text(s3, 0.85, 6.14, 11.6, 0.5,
             "Sistem informasi biasa hanya mengolah aturan kaku atau menampilkan grafik statis, sedangkan SmartTrade Zone belajar "
             "dari pola 100 data M5 untuk memprediksi kelas keputusan serta menolak sinyal late-entry secara adaptif.", size=11.5, color=WHITE)

    # ================= SLIDE 4: DATASET 100 DATA M5 =================
    s4 = init_slide(prs, "03 • DATASET GOOGLE COLAB", "100 Data Klasifikasi Sinyal XAU/USD (Timeframe M5)",
                    "File: dataset_klasifikasi_sinyal_xauusd_m5_100.csv  |  8 Fitur Input + 3 Kelas Target", 4)

    # Top-left 3 class mini cards
    cls_cards = [("36 Data (36%)", "Kelas BUY", EMERALD), ("34 Data (34%)", "Kelas SELL", ROSE), ("30 Data (30%)", "Kelas WAIT", GOLD)]
    for i, (val_t, lbl_t, col) in enumerate(cls_cards):
        lx = 0.6 + i * 2.02
        add_rect(s4, lx, 1.6, 1.9, 1.05, CARD_SLATE, col, border_w=1.4)
        add_text(s4, lx + 0.12, 1.72, 1.66, 0.4, val_t, size=15, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_text(s4, lx + 0.12, 2.18, 1.66, 0.3, lbl_t, size=11, color=WHITE, align=PP_ALIGN.CENTER)

    # Left feature list + split card
    add_rect(s4, 0.6, 2.82, 5.95, 3.9, CARD_SLATE, BORDER_SUBTLE)
    add_text(s4, 0.85, 2.98, 5.45, 0.35, "8 Fitur Observasi M5 & Pembagian Data", size=14, bold=True, color=CYAN)
    feat_lines = [
        "1. Trend_Struktur (-1/0/1) & 2. Pola_SMC (BOS / CHoCH)",
        "3. Jarak_Pivot_Pips & 4. RSI_14 (Momentum Jenuh)",
        "5. Rasio_Body_Candle & 6. Rasio_Volume_Spike",
        "7. Sentimen_Makro_USD (-1 / 0 / +1)",
        "8. Jarak_Entry_Pips (Filter late-entry M5 >= 9.8 pips)",
        "Split Validasi: 80 Data Latih (80%) : 20 Data Uji (20%) + 5-Fold CV",
    ]
    tf4 = add_text(s4, 0.85, 3.45, 5.45, 3.1, f"• {feat_lines[0]}", size=11.5, color=WHITE)
    for ln in feat_lines[1:]:
        p = tf4.add_paragraph()
        p.text = f"\n• {ln}"
        p.font.size = Pt(11.5)
        p.font.color.rgb = GOLD if "Split" in ln else WHITE

    s4.shapes.add_picture(str(CHARTS / 'chart_distribusi_kelas_dark.png'), Inches(6.78), Inches(1.75), width=Inches(5.95))

    # ================= SLIDE 5: ALGORITMA YANG DIPAKAI =================
    s5 = init_slide(prs, "04 • ALGORITMA UTAMA", "Random Forest Classifier (Ensemble 200 Pohon Keputusan)",
                    "Dipilih karena stabil menghadapi noise candle Timeframe M5 dibanding pohon tunggal & K-NN", 5)

    s5.shapes.add_picture(str(RF_DIAG_PATH), Inches(0.6), Inches(1.62), width=Inches(5.95))
    s5.shapes.add_picture(str(CHARTS / 'chart_perbandingan_model_dark.png'), Inches(6.75), Inches(1.62), width=Inches(5.98))

    add_rect(s5, 0.6, 5.78, 12.13, 0.98, CARD_SLATE, EMERALD, border_w=1.5)
    add_text(s5, 0.85, 5.9, 11.6, 0.28, "HASIL KOMPARASI 3 ALGORITMA DI GOOGLE COLAB (20 DATA UJI UNSEEN)", size=11.5, bold=True, color=EMERALD)
    add_text(s5, 0.85, 6.22, 11.6, 0.45,
             f"Random Forest unggul pada data uji dengan Test Accuracy {RF['test_accuracy']:.2f}% (F1-Score {RF['f1_weighted']:.2f}%), "
             f"mengalahkan K-NN k=7 ({KNN['test_accuracy']:.2f}%) dan Decision Tree CART tunggal ({DT['test_accuracy']:.2f}%).",
             size=12, color=WHITE)

    # ================= SLIDE 6: FEATURE IMPORTANCE =================
    s6 = init_slide(prs, "05 • INTERPRETASI MODEL AI", "Fitur Penentu Keputusan Sinyal pada Timeframe M5",
                    "Random Forest mengungkap parameter mana yang paling memengaruhi arah sinyal", 6)

    s6.shapes.add_picture(str(CHARTS / 'chart_feature_importance_dark.png'), Inches(0.6), Inches(1.65), width=Inches(6.3))

    top_feats = [
        ("#1", f"Jarak_Pivot_Pips ({FI['Jarak_Pivot_Pips']:.2f}%)", "Menentukan bias harga apakah berada di zona premium/diskon relatif terhadap Pivot Point.", GOLD),
        ("#2", f"Jarak_Entry_Pips ({FI['Jarak_Entry_Pips']:.2f}%)", "Fitur pengaman anti late-entry: mencegah sinyal BUY/SELL ketika harga sudah jauh dari OB.", EMERALD),
        ("#3", f"RSI_14 ({FI['RSI_14']:.2f}%) & Volume ({FI['Rasio_Volume_Spike']:.2f}%)", "Mengonfirmasi kekuatan momentum dan dorongan transaksi institusi pada candle M5.", CYAN),
    ]
    for i, (rank, hd, desc, col) in enumerate(top_feats):
        ty = 1.65 + i * 1.72
        add_rect(s6, 7.15, ty, 5.58, 1.5, CARD_SLATE, col, border_w=1.4)
        add_pill(s6, 7.35, ty + 0.42, 0.62, 0.58, rank, col, BG_OBSIDIAN, size=14)
        add_text(s6, 8.15, ty + 0.2, 4.35, 0.35, hd, size=13.5, bold=True, color=col)
        add_text(s6, 8.15, ty + 0.6, 4.35, 0.78, desc, size=11, color=WHITE)

    # ================= SLIDE 7: EVALUASI AKHIR MODEL ML =================
    s7 = init_slide(prs, "06 • EVALUASI MODEL (GOOGLE COLAB)", "Evaluasi Akhir Klasifikasi: Confusion Matrix & 5-Fold CV",
                    "Diukur pada 20 data uji terpisah (unseen) serta validasi silang 5-Fold Cross-Validation", 7)

    # 4 Top KPI Cards
    kpis = [
        (f"{RF['test_accuracy']:.2f}%", "Test Accuracy\n(18/20 Benar)", EMERALD),
        (f"{RF['precision_weighted']:.2f}%", "Weighted\nPrecision", CYAN),
        (f"{RF['f1_weighted']:.2f}%", "Weighted\nRecall & F1-Score", GOLD),
        (f"{RF['cv_mean_accuracy']:.2f}%", "5-Fold Cross\nValidation Mean", WHITE),
    ]
    for i, (num_v, lbl_v, col) in enumerate(kpis):
        lx = 0.6 + i * 3.08
        add_rect(s7, lx, 1.58, 2.88, 1.38, CARD_SLATE, col, border_w=1.5)
        add_text(s7, lx + 0.15, 1.7, 2.58, 0.55, num_v, size=24, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_text(s7, lx + 0.15, 2.3, 2.58, 0.55, lbl_v, size=10.5, color=SLATE_TXT, align=PP_ALIGN.CENTER)

    add_rect(s7, 0.6, 3.2, 5.75, 3.55, CARD_SLATE, BORDER_SUBTLE)
    add_text(s7, 0.85, 3.4, 5.25, 0.35, "Analisis Confusion Matrix Random Forest", size=14.5, bold=True, color=EMERALD)
    cm_notes = [
        "Kelas WAIT terdeteksi 100% (6/6 tepat): model sukses menahan trader agar tidak masuk saat sideways atau late entry.",
        "Kelas BUY: 6 tepat, 1 diprediksi WAIT (sangat aman secara risiko).",
        "Kelas SELL: 6 tepat, 1 keliru ke BUY pada area perbatasan pivot.",
        "Skor 5-Fold CV konsisten (rata-rata 89,00%) membuktikan model tidak overfitting.",
    ]
    tf7 = add_text(s7, 0.85, 3.9, 5.25, 2.65, f"• {cm_notes[0]}", size=11.5, color=WHITE)
    for note in cm_notes[1:]:
        p = tf7.add_paragraph()
        p.text = f"\n• {note}"
        p.font.size = Pt(11.5)
        p.font.color.rgb = WHITE

    s7.shapes.add_picture(str(CHARTS / 'chart_confusion_matrix_dark.png'), Inches(6.6), Inches(3.12), width=Inches(6.1))

    # ================= SLIDE 8: EVALUASI AKHIR APLIKASI & DEMO FLOW =================
    s8 = init_slide(prs, "07 • EVALUASI AKHIR SISTEM", "Alur Kerja Live & Evaluasi Akhir Aplikasi SmartTrade Zone",
                    "Menggabungkan validasi model Google Colab dan pengukuran performa sinyal nyata di MT5", 8)

    steps_flow = [
        ("01", "Akuisisi Data M5", "Proxy API mengambil candle XAU/USD M5 secara real-time.", CYAN),
        ("02", "Ekstraksi 8 Fitur", "Menghitung Pivot, SMC (BOS/CHoCH), RSI, Body, Volume & Jarak OB.", BLUE if 'BLUE' in globals() else CYAN),
        ("03", "Prediksi AI", "Random Forest mengklasifikasi BUY / SELL / WAIT + skor %.", EMERALD),
        ("04", "Evaluasi TP vs SL", "Riwayat Signal melacak sinyal mana yang KENA TP atau KENA SL.", GOLD),
    ]
    for i, (st_n, st_h, st_d, col) in enumerate(steps_flow):
        lx = 0.6 + i * 3.08
        add_rect(s8, lx, 1.62, 2.88, 2.1, CARD_SLATE, col, border_w=1.5)
        add_pill(s8, lx + 0.2, 1.8, 0.58, 0.36, st_n, col, BG_OBSIDIAN, size=11)
        add_text(s8, lx + 0.2, 2.28, 2.48, 0.35, st_h, size=13.5, bold=True, color=WHITE)
        add_text(s8, lx + 0.2, 2.7, 2.48, 0.85, st_d, size=11, color=SLATE_TXT)

    add_rect(s8, 0.6, 4.02, 5.9, 2.7, CARD_SLATE, EMERALD, border_w=1.5)
    add_text(s8, 0.85, 4.2, 5.4, 0.35, "Evaluasi Lapis 1 — Model Machine Learning", size=14, bold=True, color=EMERALD)
    add_text(s8, 0.85, 4.65, 5.4, 1.85,
             "• Confusion Matrix & Classification Report (20 data uji M5)\n"
             "• Accuracy (90,00%), Precision (90,71%), Recall (90,00%), F1-Score (90,00%)\n"
             "• Stratified 5-Fold Cross-Validation (89,00%) di Google Colab", size=11.5, color=WHITE)

    add_rect(s8, 6.83, 4.02, 5.9, 2.7, CARD_SLATE, GOLD, border_w=1.5)
    add_text(s8, 7.08, 4.2, 5.4, 0.35, "Evaluasi Lapis 2 — Efektivitas Aplikasi Live", size=14, bold=True, color=GOLD)
    add_text(s8, 7.08, 4.65, 5.4, 1.85,
             "• Rasio Keberhasilan Riil (Winrate) pada tab Riwayat Signal\n"
             "• Pelacakan otomatis status transaksi: KENA TP1 / TP2 vs KENA SL\n"
             "• Penilaian kegunaan sistem oleh pengguna & kecepatan respon sinyal", size=11.5, color=WHITE)

    # ================= SLIDE 9: PENUTUP & KESIMPULAN 1-PANDANG =================
    s9 = init_slide(prs, "08 • RINGKASAN PRESENTASI 17 DESEMBER", "Kesimpulan & Rangkuman Siap Tanya Jawab",
                    "Seluruh poin yang disiapkan untuk mata kuliah Intelligent System (Dosen: Desti Fitriati, S.Kom., M.Kom.)", 9)

    quads = [
        ("APA YANG DIBUAT?", "Aplikasi SmartTrade Zone Signal — Sistem Pendukung Keputusan sinyal trading XAU/USD M5 (BUY / SELL / WAIT).", CYAN),
        ("DATANYA APA?", "100 Data Klasifikasi XAU/USD Timeframe M5 di Google Colab (36 BUY, 34 SELL, 30 WAIT) dengan 8 fitur SMC & momentum.", BLUE if 'BLUE' in globals() else CYAN),
        ("ALGORITMA APA?", "Random Forest Classifier (200 trees) dengan akurasi uji 90,00%, unggul atas K-NN (85,00%) & Decision Tree CART (75,00%).", EMERALD),
        ("EVALUASI AKHIRNYA?", "Confusion Matrix, Accuracy/Precision/Recall/F1-Score, 5-Fold CV di Colab + pelacakan status Kena TP vs Kena SL di aplikasi.", GOLD),
    ]
    for idx, (qh, qd, col) in enumerate(quads):
        lx = 0.6 + (idx % 2) * 6.2
        ty = 1.65 + (idx // 2) * 2.05
        add_rect(s9, lx, ty, 5.93, 1.82, CARD_SLATE, col, border_w=1.5)
        add_text(s9, lx + 0.25, ty + 0.22, 5.4, 0.35, qh, size=14, bold=True, color=col)
        add_text(s9, lx + 0.25, ty + 0.68, 5.4, 0.95, qd, size=12, color=WHITE)

    add_pill(s9, 3.66, 5.95, 6.0, 0.68, "TERIMA KASIH  •  FIKRI ADAM (TEKNIK INFORMATIKA — UP)", EMERALD, BG_OBSIDIAN, size=12)

    prs.save(PPTX_OUT)
    print("Saved Upgraded PPTX:", PPTX_OUT)


def build_pdf_slides():
    """Render versi PDF 9 slide yang selaras dengan PPTX modern untuk fallback perangkat."""
    c = rl_canvas.Canvas(str(PDF_SLIDES_OUT), pagesize=landscape(A4))
    W, H = landscape(A4)

    def base_page(badge, title, sub, idx):
        c.setFillColor(colors.HexColor('#0B1120'))
        c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColor(colors.HexColor('#10B981'))
        c.rect(0, H - 0.25 * cm, W, 0.25 * cm, fill=1, stroke=0)
        c.setFillColor(colors.HexColor('#F59E0B'))
        c.rect(0, H - 0.25 * cm, 9.0 * cm, 0.25 * cm, fill=1, stroke=0)

        if badge:
            c.setFillColor(colors.HexColor('#162032'))
            c.roundRect(1.4 * cm, H - 1.2 * cm, 7.2 * cm, 0.62 * cm, 6, fill=1, stroke=0)
            c.setFillColor(colors.HexColor('#10B981'))
            c.setFont('Helvetica-Bold', 8.5)
            c.drawString(1.7 * cm, H - 1.0 * cm, badge)
        if title:
            c.setFillColor(colors.white)
            c.setFont('Helvetica-Bold', 19)
            c.drawString(1.4 * cm, H - 2.0 * cm, title)
        if sub:
            c.setFillColor(colors.HexColor('#38BDF8'))
            c.setFont('Helvetica', 10.5)
            c.drawString(1.4 * cm, H - 2.6 * cm, sub)

        c.setStrokeColor(colors.HexColor('#334155'))
        c.line(1.4 * cm, 1.2 * cm, W - 1.4 * cm, 1.2 * cm)
        c.setFillColor(colors.HexColor('#94A3B8'))
        c.setFont('Helvetica', 8.5)
        c.drawString(1.4 * cm, 0.72 * cm, "SmartTrade Zone Signal  |  Intelligent System (Kelas C)  |  Fikri Adam  |  Dosen: Desti Fitriati, S.Kom., M.Kom.")
        c.setFillColor(colors.HexColor('#F59E0B'))
        c.setFont('Helvetica-Bold', 8.5)
        c.drawRightString(W - 1.4 * cm, 0.72 * cm, f"Slide {idx} / 9")

    def card(x, y, w, h, title, lines, accent='#10B981'):
        c.setFillColor(colors.HexColor('#162032'))
        c.setStrokeColor(colors.HexColor(accent))
        c.setLineWidth(1.3)
        c.roundRect(x, y, w, h, 8, fill=1, stroke=1)
        c.setFillColor(colors.HexColor(accent))
        c.setFont('Helvetica-Bold', 12)
        c.drawString(x + 0.45 * cm, y + h - 0.8 * cm, title)
        c.setFillColor(colors.white)
        c.setFont('Helvetica', 10)
        cy = y + h - 1.5 * cm
        max_ch = int((w / cm) * 4.5)
        for ln in lines:
            words = ln.split()
            cur = ""
            for wd in words:
                if len(cur) + len(wd) + 1 <= max_ch:
                    cur = (cur + " " + wd).strip()
                else:
                    c.drawString(x + 0.45 * cm, cy, cur)
                    cy -= 0.48 * cm
                    cur = "  " + wd
            if cur:
                c.drawString(x + 0.45 * cm, cy, cur)
                cy -= 0.65 * cm

    # Slide 1
    base_page("TUGAS BESAR • INTELLIGENT SYSTEM 2026", "SmartTrade Zone Signal",
              "Klasifikasi Sinyal Trading Real-Time XAU/USD Timeframe M5 Berbasis SMC & Random Forest Classifier", 1)
    card(1.4 * cm, 2.2 * cm, 13.0 * cm, 12.2 * cm, "Ringkasan Proyek & KPI", [
        "• Dataset: 100 Data Observasi XAU/USD Timeframe M5",
        "• Algoritma: Random Forest Classifier (200 Trees)",
        "• Test Accuracy: 90.00% | Weighted F1-Score: 90.00%",
        "• Evaluasi: Confusion Matrix, 5-Fold CV & Status TP/SL",
    ], '#10B981')
    card(15.2 * cm, 2.2 * cm, 13.1 * cm, 12.2 * cm, "Identitas Penyusun", [
        "• Pembuat: Fikri Adam (NPM: [Isi NPM Anda])",
        "• Mata Kuliah: Intelligent System (Kelas C)",
        "• Dosen Pengampu: Desti Fitriati, S.Kom., M.Kom.",
        "• Institusi: Prodi Teknik Informatika, Universitas Pancasila (2026)",
    ], '#F59E0B')
    c.showPage()

    # Slide 2
    base_page("01 • LATAR BELAKANG & SOLUSI", "Apa yang Dibuat & Masalah yang Diselesaikan",
              "Mengubah analisis candle M5 yang emosional menjadi keputusan AI terstruktur", 2)
    card(1.4 * cm, 2.2 * cm, 13.5 * cm, 12.2 * cm, "Masalah & Solusi SmartTrade Zone", [
        "• 01 Pergerakan Per Detik: Candle M5 cepat membuat analisis manual tertinggal.",
        "• 02 Bias Emosi & Late Entry: Trader kerap FOMO saat harga jauh dari Order Block.",
        "• 03 Solusi AI: Klasifikasi objektif ke 3 kelas BUY, SELL, atau WAIT secara real-time.",
    ], '#F59E0B')
    card(15.6 * cm, 2.2 * cm, 12.7 * cm, 12.2 * cm, "Pratinjau Output Aplikasi (XAU/USD M5)", [
        "• Sinyal AI: BUY (Confidence 90%) | Entry: $3,762.50",
        "• Risk Auto: SL $3,748.00 | TP1 $3,785.00 | TP2 $3,810.00",
        "• Filter Anti Late-Entry: Jarak OB 4.5 pips (< 9.8 pips)",
        "• Riwayat Signal mencatat status KENA TP atau KENA SL.",
    ], '#10B981')
    c.showPage()

    # Slide 3
    base_page("02 • PENYELESAIAN INTELLIGENT SYSTEM", "Arsitektur 3 Komponen Sistem Intelijen",
              "Integrasi Basis Data Fitur M5, Mesin Inferensi Random Forest, & Antarmuka Aplikasi", 3)
    card(1.4 * cm, 2.5 * cm, 8.4 * cm, 11.8 * cm, "1. Basis Data & Fitur M5", [
        "• Akuisisi candle M5 real-time.",
        "• Ekstraksi 8 fitur: Trend, Pola SMC, Pivot, RSI-14, Body Ratio, Volume, Makro, & Jarak Entry.",
    ], '#38BDF8')
    card(10.6 * cm, 2.5 * cm, 8.4 * cm, 11.8 * cm, "2. Mesin Inferensi AI", [
        "• Random Forest (200 Trees).",
        "• Belajar pola dari 100 data M5.",
        "• Output BUY / SELL / WAIT + skor %.",
    ], '#10B981')
    card(19.8 * cm, 2.5 * cm, 8.5 * cm, 11.8 * cm, "3. Antarmuka & Evaluasi", [
        "• Sinyal + parameter MT5 live.",
        "• Umpan balik riwayat Kena TP vs SL.",
    ], '#F59E0B')
    c.showPage()

    # Slide 4
    base_page("03 • DATASET GOOGLE COLAB", "100 Data Klasifikasi Sinyal XAU/USD (Timeframe M5)",
              "BUY (36), SELL (34), WAIT (30) | Split 80 Data Latih : 20 Data Uji + 5-Fold CV", 4)
    card(1.4 * cm, 2.2 * cm, 12.2 * cm, 12.2 * cm, "8 Fitur Observasi M5", [
        "• Trend_Struktur (-1/0/1) & Pola_SMC (-2 s/d +2)",
        "• Jarak_Pivot_Pips & RSI_14 (Momentum)",
        "• Rasio_Body_Candle & Rasio_Volume_Spike",
        "• Sentimen_Makro_USD & Jarak_Entry_Pips (anti late-entry >= 9.8 pips)",
    ], '#38BDF8')
    c.drawImage(str(CHARTS / 'chart_distribusi_kelas_dark.png'), 14.2 * cm, 2.7 * cm, width=14.0 * cm, height=9.2 * cm)
    c.showPage()

    # Slide 5
    base_page("04 • ALGORITMA UTAMA", "Random Forest Classifier (Ensemble 200 Pohon Keputusan)",
              "Mengungguli Decision Tree CART & K-NN pada pengujian unseen data M5", 5)
    c.drawImage(str(RF_DIAG_PATH), 1.4 * cm, 3.0 * cm, width=12.8 * cm, height=8.8 * cm)
    c.drawImage(str(CHARTS / 'chart_perbandingan_model_dark.png'), 14.8 * cm, 3.0 * cm, width=13.5 * cm, height=8.8 * cm)
    c.showPage()

    # Slide 6
    base_page("05 • INTERPRETASI MODEL AI", "Fitur Penentu Keputusan Sinyal pada Timeframe M5",
              "Top 3 Feature Importance pada Random Forest Classifier", 6)
    c.drawImage(str(CHARTS / 'chart_feature_importance_dark.png'), 1.4 * cm, 2.8 * cm, width=14.2 * cm, height=9.2 * cm)
    card(16.2 * cm, 2.2 * cm, 12.1 * cm, 12.2 * cm, "3 Fitur Terpenting", [
        f"• #1 Jarak_Pivot_Pips ({FI['Jarak_Pivot_Pips']:.2f}%): Posisi harga terhadap Pivot harian.",
        f"• #2 Jarak_Entry_Pips ({FI['Jarak_Entry_Pips']:.2f}%): Filter pencegah late entry di M5.",
        f"• #3 RSI_14 ({FI['RSI_14']:.2f}%): Indikator momentum jenuh beli/jual.",
    ], '#F59E0B')
    c.showPage()

    # Slide 7
    base_page("06 • EVALUASI MODEL (GOOGLE COLAB)", "Evaluasi Akhir Klasifikasi: Confusion Matrix & 5-Fold CV",
              f"Test Acc {RF['test_accuracy']:.2f}% | Precision {RF['precision_weighted']:.2f}% | Recall {RF['recall_weighted']:.2f}% | F1 {RF['f1_weighted']:.2f}% | CV {RF['cv_mean_accuracy']:.2f}%", 7)
    card(1.4 * cm, 2.2 * cm, 12.2 * cm, 12.2 * cm, "Analisis Confusion Matrix", [
        "• Kelas WAIT terdeteksi 100% (6/6 tepat): sukses menahan sinyal saat pasar sideways atau late entry.",
        "• BUY: 6 tepat, 1 diprediksi WAIT (aman secara risiko).",
        "• SELL: 6 tepat, 1 keliru ke BUY pada area perbatasan.",
        "• 5-Fold Cross-Validation Mean = 89.00% (stabil tanpa overfitting).",
    ], '#10B981')
    c.drawImage(str(CHARTS / 'chart_confusion_matrix_dark.png'), 14.2 * cm, 2.6 * cm, width=13.8 * cm, height=9.5 * cm)
    c.showPage()

    # Slide 8
    base_page("07 • EVALUASI AKHIR SISTEM", "Alur Kerja Live & Evaluasi Akhir Aplikasi SmartTrade Zone",
              "Dua Lapisan Evaluasi: Validasi Statistik Colab & Performa Sinyal Riil", 8)
    card(1.4 * cm, 2.2 * cm, 13.0 * cm, 12.2 * cm, "Evaluasi Lapis 1 — Model ML (Google Colab)", [
        "• Confusion Matrix & Classification Report (20 data uji M5).",
        "• Accuracy (90.00%), Precision (90.71%), Recall (90.00%), F1 (90.00%).",
        "• Stratified 5-Fold Cross-Validation (89.00%).",
    ], '#10B981')
    card(15.2 * cm, 2.2 * cm, 13.1 * cm, 12.2 * cm, "Evaluasi Lapis 2 — Aplikasi Live", [
        "• Alur: Candle M5 -> 8 Fitur -> Random Forest -> Sinyal MT5.",
        "• Pelacakan status hasil di Riwayat Signal: KENA TP vs KENA SL.",
        "• Pengukuran rasio winrate sinyal real-time untuk penyempurnaan model.",
    ], '#F59E0B')
    c.showPage()

    # Slide 9
    base_page("08 • RINGKASAN PRESENTASI 17 DESEMBER", "Kesimpulan & Rangkuman Siap Tanya Jawab",
              "SmartTrade Zone Signal — Fikri Adam | Dosen: Desti Fitriati, S.Kom., M.Kom.", 9)
    card(1.4 * cm, 8.6 * cm, 13.0 * cm, 5.8 * cm, "Apa yang Dibuat?", [
        "• SmartTrade Zone Signal: SPK klasifikasi sinyal XAU/USD M5 (BUY / SELL / WAIT).",
    ], '#38BDF8')
    card(15.2 * cm, 8.6 * cm, 13.1 * cm, 5.8 * cm, "Datanya Apa?", [
        "• 100 Data Klasifikasi XAU/USD Timeframe M5 (8 fitur SMC & momentum) di Google Colab.",
    ], '#38BDF8')
    card(1.4 * cm, 2.2 * cm, 13.0 * cm, 5.8 * cm, "Algoritma Apa?", [
        "• Random Forest Classifier (200 trees): Test Acc 90.00% > K-NN 85% & CART 75%.",
    ], '#10B981')
    card(15.2 * cm, 2.2 * cm, 13.1 * cm, 5.8 * cm, "Evaluasi Akhirnya?", [
        "• Confusion Matrix, Precision/Recall/F1, 5-Fold CV & tracking Kena TP vs Kena SL.",
    ], '#F59E0B')
    c.showPage()

    c.save()
    print("Saved Upgraded Slide PDF:", PDF_SLIDES_OUT)


if __name__ == '__main__':
    generate_rf_diagram()
    build_pptx()
    build_pdf_slides()

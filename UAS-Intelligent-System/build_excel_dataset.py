import json
from pathlib import Path
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE = Path(r'C:\Users\USER\.gemini\antigravity\scratch\SmartTradeZoneSignal\UAS-Intelligent-System')
CSV_PATH = BASE / 'dataset_klasifikasi_sinyal_xauusd_m5_100.csv'
XLSX_PATH = BASE / 'dataset_klasifikasi_sinyal_xauusd_m5_100.xlsx'
CSV_ID_PATH = BASE / 'dataset_klasifikasi_sinyal_xauusd_m5_100_excel_pemisah_titik_koma.csv'
METRICS = json.loads((BASE / 'metrics_summary.json').read_text(encoding='utf-8'))


def main():
    df = pd.read_csv(CSV_PATH)
    # Simpan juga CSV pemisah titik koma (;) agar jika dibuka langsung di Excel Windows Indonesia tetap terpisah kolom
    df.to_csv(CSV_ID_PATH, index=False, sep=';')

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Dataset_100_M5'
    ws.views.sheetView[0].showGridLines = True

    thin = Side(border_style='thin', color='CBD5E1')
    border_all = Border(left=thin, right=thin, top=thin, bottom=thin)

    header_fill = PatternFill(start_color='0F172A', end_color='0F172A', fill_type='solid')
    header_font = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
    zebra_fill = PatternFill(start_color='F8FAFC', end_color='F8FAFC', fill_type='solid')
    white_fill = PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid')

    label_styles = {
        'BUY': (PatternFill(start_color='DCFCE7', end_color='DCFCE7', fill_type='solid'), Font(name='Calibri', size=10.5, bold=True, color='166534')),
        'SELL': (PatternFill(start_color='FEE2E2', end_color='FEE2E2', fill_type='solid'), Font(name='Calibri', size=10.5, bold=True, color='991B1B')),
        'WAIT': (PatternFill(start_color='FEF3C7', end_color='FEF3C7', fill_type='solid'), Font(name='Calibri', size=10.5, bold=True, color='92400E')),
    }

    headers = list(df.columns)
    ws.row_dimensions[1].height = 28
    for col_idx, h in enumerate(headers, start=1):
        c = ws.cell(row=1, column=col_idx, value=h)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        c.border = border_all

    num_formats = {
        'Trend_Struktur': '0',
        'Pola_SMC': '0',
        'Jarak_Pivot_Pips': '0.0',
        'RSI_14': '0.0',
        'Rasio_Body_Candle': '0.00',
        'Rasio_Volume_Spike': '0.00',
        'Sentimen_Makro_USD': '0',
        'Jarak_Entry_Pips': '0.0',
    }

    for row_idx, row in enumerate(df.itertuples(index=False), start=2):
        ws.row_dimensions[row_idx].height = 20
        base_fill = zebra_fill if row_idx % 2 == 1 else white_fill
        for col_idx, (col_name, val) in enumerate(zip(headers, row), start=1):
            c = ws.cell(row=row_idx, column=col_idx, value=val)
            c.border = border_all
            c.alignment = Alignment(horizontal='center', vertical='center')

            if col_name == 'Label_Sinyal' and val in label_styles:
                fill_lbl, font_lbl = label_styles[val]
                c.fill = fill_lbl
                c.font = font_lbl
            else:
                c.fill = base_fill
                c.font = Font(name='Calibri', size=10.5, bold=(col_name == 'ID_Sampel'), color='0F172A')

            if col_name in num_formats:
                c.number_format = num_formats[col_name]

    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(df) + 1}"

    col_widths = {
        'ID_Sampel': 13,
        'Trend_Struktur': 16,
        'Pola_SMC': 12,
        'Jarak_Pivot_Pips': 18,
        'RSI_14': 11,
        'Rasio_Body_Candle': 19,
        'Rasio_Volume_Spike': 20,
        'Sentimen_Makro_USD': 20,
        'Jarak_Entry_Pips': 18,
        'Label_Sinyal': 15,
    }
    for col_idx, col_name in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = col_widths.get(col_name, 16)

    # Sheet 2: Keterangan Fitur & Ringkasan Hasil
    ws2 = wb.create_sheet(title='Ringkasan_dan_Keterangan')
    ws2['A1'] = 'DATASET KLASIFIKASI SINYAL XAU/USD TIMEFRAME M5 (100 DATA)'
    ws2['A1'].font = Font(name='Calibri', size=13, bold=True, color='0F172A')
    ws2['A2'] = 'Pembuat: Fikri Adam | Mata Kuliah: Intelligent System (Kelas C) | Dosen: Desti Fitriati, S.Kom., M.Kom.'
    ws2['A2'].font = Font(name='Calibri', size=10.5, italic=True, color='475569')

    ws2['A4'] = 'Distribusi Kelas (Otomatis dari Sheet Dataset_100_M5)'
    ws2['A4'].font = Font(name='Calibri', size=11, bold=True, color='0F172A')
    sum_headers = ['Kelas Sinyal', 'Jumlah Data', 'Persentase']
    for j, h in enumerate(sum_headers, start=1):
        c = ws2.cell(row=5, column=j, value=h)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal='center', vertical='center')
        c.border = border_all

    for i, lbl in enumerate(['BUY', 'SELL', 'WAIT'], start=6):
        c1 = ws2.cell(row=i, column=1, value=lbl)
        c2 = ws2.cell(row=i, column=2, value=f'=COUNTIF(Dataset_100_M5!J2:J101, "{lbl}")')
        c3 = ws2.cell(row=i, column=3, value=f'=B{i}/100')
        c1.fill, c1.font = label_styles[lbl]
        c3.number_format = '0.0%'
        for c in (c1, c2, c3):
            c.border = border_all
            c.alignment = Alignment(horizontal='center', vertical='center')

    ws2.cell(row=9, column=1, value='TOTAL').font = Font(bold=True)
    ws2.cell(row=9, column=2, value='=SUM(B6:B8)').font = Font(bold=True)
    c_tot_pct = ws2.cell(row=9, column=3, value='=SUM(C6:C8)')
    c_tot_pct.font = Font(bold=True)
    c_tot_pct.number_format = '0.0%'
    for col in range(1, 4):
        ws2.cell(row=9, column=col).border = border_all
        ws2.cell(row=9, column=col).alignment = Alignment(horizontal='center', vertical='center')

    ws2['A11'] = 'Keterangan 8 Fitur & Label Target'
    ws2['A11'].font = Font(name='Calibri', size=11, bold=True, color='0F172A')
    desc_rows = [
        ('ID_Sampel', 'Identitas unik sampel candle M5 (M5-001 s/d M5-100)'),
        ('Trend_Struktur', '1 = Bullish (HH+HL), 0 = Sideways, -1 = Bearish (LL+LH)'),
        ('Pola_SMC', '+2 = BOS Bullish, +1 = CHoCH Bullish, 0 = Netral/Sweep, -1 = CHoCH Bearish, -2 = BOS Bearish'),
        ('Jarak_Pivot_Pips', 'Jarak harga saat ini terhadap Pivot Point harian dalam satuan pips'),
        ('RSI_14', 'Indikator momentum Relative Strength Index periode 14 di timeframe M5'),
        ('Rasio_Body_Candle', 'Rasio kekuatan body candle |Close - Open| / (High - Low), rentang 0 - 1'),
        ('Rasio_Volume_Spike', 'Perbandingan volume candle M5 saat ini terhadap rata-rata 20 candle sebelumnya'),
        ('Sentimen_Makro_USD', '-1 = USD Melemah (Bullish Emas), 0 = Netral, +1 = USD Menguat (Bearish Emas)'),
        ('Jarak_Entry_Pips', 'Jarak keterlambatan harga dari zona Order Block awal (anti late-entry >= 9.8 pips)'),
        ('Label_Sinyal', 'Kelas target klasifikasi: BUY, SELL, atau WAIT'),
    ]
    for j, h in enumerate(['Nama Kolom', 'Penjelasan'], start=1):
        c = ws2.cell(row=12, column=j, value=h)
        c.fill = header_fill
        c.font = header_font
        c.border = border_all
    for idx, (col_n, desc) in enumerate(desc_rows, start=13):
        c1 = ws2.cell(row=idx, column=1, value=col_n)
        c2 = ws2.cell(row=idx, column=2, value=desc)
        c1.font = Font(bold=True)
        c1.border = border_all
        c2.border = border_all

    ws2.column_dimensions['A'].width = 24
    ws2.column_dimensions['B'].width = 68
    ws2.column_dimensions['C'].width = 16

    wb.save(XLSX_PATH)
    print("Saved XLSX:", XLSX_PATH)
    print("Saved Excel-ID CSV:", CSV_ID_PATH)


if __name__ == '__main__':
    main()

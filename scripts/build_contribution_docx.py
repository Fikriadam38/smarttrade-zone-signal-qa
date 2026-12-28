"""Membuat versi Word (.docx) yang dapat diedit penuh dari Deliverable 9:
09_Lembar_Kontribusi_Anggota_Kelompok 3.docx agar identik rapi dengan versi PDF."""

from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from build_test_plan_docx import (
    AMBER_RGB, BODY_RGB, NAVY_RGB, SLATE_RGB,
    add_para, add_table, set_font, setup_header_footer
)

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / 'UAS-PDV-Kelompok 3'


def main():
    """Generate 09_Lembar_Kontribusi_Anggota_Kelompok 3.docx inside UAS-PDV-Kelompok 3."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(1.6), Cm(1.6)
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.7)
    setup_header_footer(sec, 'Deliverable 9: Lembar Kontribusi Anggota')

    normal = doc.styles['Normal']
    set_font(normal)
    normal.font.size = Pt(9.2)
    normal.font.color.rgb = BODY_RGB

    add_para(
        doc,
        [('LEMBAR KONTRIBUSI ANGGOTA KELOMPOK', True, False, None)],
        size=18, before=0, after=4, color=NAVY_RGB, keep_with_next=True
    )
    add_para(
        doc,
        [('Proyek Besar UAS — Pengujian dan Validasi Perangkat Lunak Terintegrasi', False, False, None)],
        size=10.5, before=0, after=8, color=SLATE_RGB
    )
    add_para(
        doc,
        [('Catatan Integritas: Kolom nama anggota kelompok, NIM, persentase kontribusi riil, dan tanda tangan diisi oleh tim secara nyata saat pengumpulan tugas.', True, False, None)],
        size=8.6, before=0, after=8, color=AMBER_RGB
    )

    meta_tbl = [
        ['Nomor Kelompok', ': Kelompok 3', 'Judul Aplikasi Diuji', ': SmartTrade Zone Signal v2.1.0'],
        ['Mata Kuliah', ': Pengujian & Validasi Perangkat Lunak', 'Universitas / Tahun', ': Universitas Pancasila — 2026'],
    ]
    tbl_meta = add_table(doc, meta_tbl, [3.5, 5.2, 3.8, 5.3], zebra=False)
    # Style both label columns (0 and 2) in row 1 consistent with PDF metadata header strip
    for c_idx in (0, 2):
        cell = tbl_meta.rows[1].cells[c_idx]
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = NAVY_RGB

    add_para(doc, [(' ', False, False, None)], size=4, before=2, after=4)

    mem_tbl = [
        ['No', 'Nama Lengkap Mahasiswa', 'NPM / NIM', 'Peran QA Utama', 'Daftar Deliverable / Tugas Spesifik yang Dikerjakan', '% Bobot', 'Paraf Asli'],
        ['1', 'Fikri Adam', '4523215001', 'Pemilik Aplikasi & Test Lead', 'Penyusunan Test Plan, arsitektur aplikasi SmartTrade, koordinasi perbaikan bug & laporan akhir.', '20%', '\n\n'],
        ['2', 'Havyzulhaq Aulia', '4523215002', 'Bug / Defect Management', 'Mencatat bug yang ditemukan, menentukan prioritas & severity, mengirim laporan bug ke developer, memantau perbaikan, serta retesting pasca-fix. Tools: Defect_Tracker_SmartTrade.xlsx & GitHub.', '20%', '\n\n'],
        ['3', 'Audrey Rizki Khafila Wijaksono', '4523210025', 'Test Engineer (Black-Box & Defect)', 'Test case black-box (EP, BVA, Decision Table, State Transition), RTM 15 kebutuhan, serta pencatatan & verifikasi bug (BUG-01..12).', '20%', '\n\n'],
        ['4', 'Aldi Deriansyah', '4523215005', 'System Test, UAT & Usability', 'Skenario UAT end-to-end, Berita Acara UAT, kuesioner SUS beserta perhitungan skor dan interpretasi.', '20%', '\n\n'],
        ['5', 'Arjuna Satria', '4523210021', 'Automation & White-Box Engineer', 'Analisis White-Box (CFG & Cyclomatic Complexity 5 fungsi inti), 29 unit test Vitest (coverage 99,19%), Automated API Testing Postman & Newman (8+ endpoint, 75 assertion, data-driven CSV), serta pipeline CI GitHub Actions.', '20%', '\n\n'],
        ['', 'TOTAL KONTRIBUSI', '', '', 'Wajib genap 100% sesuai kontribusi aktual seluruh anggota.', '100%', ''],
    ]
    tbl = add_table(doc, mem_tbl, [0.8, 3.6, 2.2, 2.8, 4.9, 1.4, 2.1], zebra=True)
    # Bold TOTAL KONTRIBUSI row
    for c_idx in (1, 5):
        for run in tbl.rows[-1].cells[c_idx].paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = NAVY_RGB

    add_para(
        doc,
        [
            ('Deklarasi Etika & Penggunaan Alat Bantu AI: ', True, False, None),
            ('Kami menyatakan bahwa seluruh hasil eksekusi pengujian unit, API, coverage, CI, bug report, dan survei pengguna akhir dikumpulkan secara jujur serta transparan.', False, False, None),
        ],
        size=9.2, before=10, after=0, color=BODY_RGB
    )

    out_docx = PKG / '09_Lembar_Kontribusi_Anggota_Kelompok 3.docx'
    doc.save(str(out_docx))
    print('Saved Word Contribution Sheet:', out_docx)
    return out_docx


if __name__ == '__main__':
    main()

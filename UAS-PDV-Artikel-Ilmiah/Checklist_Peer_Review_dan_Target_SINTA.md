# Paket Luaran Publikasi & Checklist Pertemuan 5–6 (Artikel Ilmiah PVAL)

Dokumen ini mendampingi **Artikel Ilmiah PVAL (`Artikel_Ilmiah_PVAL_SmartTrade_Zone_Signal.docx/.pdf`)** agar kelompok siap menghadapi sesi **Peer Review (Pertemuan 5)** dan **Persiapan Submit SINTA 4–5 / Prosiding (Pertemuan 6)** sesuai instruksi slide perkuliahan.

## 1. Audit Kesesuaian Spesifikasi IMRAD (Slide Pertemuan 5)

| Komponen Naskah | Target Dosen (Pertemuan 5) | Terukur pada Artikel | Status |
| :--- | :--- | :--- | :--- |
| **Judul Artikel** | 10–20 kata (*Teknik + Objek + Konteks*) | **16 kata** | Lulus |
| **Abstrak** | 150–250 kata, 1 paragraf, 5 *moves* + *keywords* | **185 kata** + 5 Kata Kunci | Lulus |
| **1. Pendahuluan** | 500–700 kata (konteks + literatur + gap + kontribusi) | **531 kata** | Lulus |
| **2. Metode Penelitian** | 500–800 kata + Diagram Alir + Metrik | **560 kata** + Gambar 1 + Tabel 1 | Lulus |
| **3. Hasil dan Pembahasan** | 800–1.200 kata + Grafik/Tabel + Analisis | **935 kata** + Gambar 2–5 + Tabel 2–3 | Lulus |
| **4. Kesimpulan** | 150–250 kata (jawab tujuan + temuan + saran) | **174 kata** | Lulus |
| **Total Isi (tanpa Pustaka)** | **2.100–3.200 kata** | **2385 kata** | Lulus |
| **Daftar Pustaka** | `>= 10` referensi konsisten IEEE/APA (tersitasi) | **17 referensi IEEE `[1]..[17]`**, 100% tersitasi | Lulus |

---

## 2. Daftar Target Jurnal OJS (1 Utama + 2 Cadangan)

> Catatan: Lengkapi tautan spesifik dan verifikasi tenggat volume terbit langsung melalui portal SINTA (`https://sinta.kemdikbud.go.id`) sebelum melakukan unggah naskah OJS.

1. **Target Utama (SINTA 5 — Jurnal Internal Kampus Sendiri):**
   - **Nama Jurnal:** *JIAC (Journal of Informatics and Advanced Computing)*
   - **Penerbit:** Program Studi Teknik Informatika, Fakultas Teknik Universitas Pancasila
   - **e-ISSN / Akreditasi:** `2722-0346` | Terakreditasi **SINTA 5** (Jadwal terbit Mei & November)
   - **Portal OJS Resmi:** `https://journal.univpancasila.ac.id/index.php/jiac`
2. **Target Cadangan 1 (SINTA 4 — Khusus Rekayasa Perangkat Lunak & Pengujian):**
   - **Nama Jurnal:** *JATIKA (Jurnal Informatika dan Rekayasa Perangkat Lunak)*
   - **Penerbit:** Universitas Teknokrat Indonesia (Fokus RPL, sistem informasi, dan pengujian kualitas/SUS)
   - **Portal Pencarian Resmi SINTA:** Cari *"JATIKA"* di `https://sinta.kemdikbud.go.id/journals`
3. **Target Cadangan 2 (SINTA 4 — Rekayasa Web & Evaluasi Kualitas Aplikasi):**
   - **Nama Jurnal:** *Reputasi: Jurnal Rekayasa Perangkat Lunak*
   - **Penerbit:** LPPM Universitas Bina Sarana Informatika (UBSI)
   - **Portal Pencarian Resmi SINTA:** Cari *"Reputasi Jurnal Rekayasa Perangkat Lunak"* di `https://sinta.kemdikbud.go.id/journals`

---

## 3. Lembar Rubric Peer Review Antar-Kelompok (Skala 1–4, Slide Pertemuan 5)

| No | Aspek Evaluasi | Kriteria Penilaian | Skor (1–4) | Catatan Reviewer Kelompok Lain |
| :---: | :--- | :--- | :---: | :--- |
| 1 | **Abstrak & Kata Kunci** | 150–250 kata, memuat 5 *moves* lengkap & 3–5 *keywords* relevan | [ ] | ................................................... |
| 2 | **Latar Belakang & Gap** | Jelas masalah trading latency/risiko & kesenjangan literatur | [ ] | ................................................... |
| 3 | **State of the Art & Sitasi** | Minimal 3–5 sitasi di pendahuluan & konsisten [1]..[17] IEEE | [ ] | ................................................... |
| 4 | **Metodologi & Flowchart** | Gambar 1 alur penelitian jelas + rumus V(G), ROI & metrik | [ ] | ................................................... |
| 5 | **Penyajian Data & Visual** | Gambar 2–5 & Tabel 1–3 terbaca, resolusi tajam, tanpa angka fiktif | [ ] | ................................................... |
| 6 | **Pembahasan & Analisis** | Membahas akar 12 bug, `V(G)=15 > 10` pada `analyzeSMC()`, p95 & ROI | [ ] | ................................................... |
| 7 | **Kesimpulan & Saran** | Menjawab rumusan masalah berbasis metrik akhir & saran konkret | [ ] | ................................................... |
| 8 | **Tata Tulis & Plagiarisme** | Kalimat akademis orisinal, similarity Turnitin/Ithenticate `<= 20%` | [ ] | ................................................... |

---

## 4. Checklist Final Sebelum Submit OJS / Mengumpulkan ke Dosen

- [ ] Isi `[[email.ketua@univpancasila.ac.id]]`, `[[Isi Nomor Kelompok]]`, dan `[[Nama Dosen Pengampu PVAL]]` pada header artikel Word.
- [ ] Unduh template Word resmi OJS jurnal tujuan (mis. template *JIAC Universitas Pancasila*) lalu salin konten dari `Artikel_Ilmiah_PVAL_SmartTrade_Zone_Signal.docx` jika jurnal meminta format 2 kolom.
- [ ] Jika validasi UAT (5 user) & SUS (10 responden) sudah selesai dijalankan di lapangan via `tools/uat-sus-collector.html`, perbarui Subbagian 3.4 dengan skor SUS rata-rata dan tingkat kelulusan UAT yang sebenarnya.
- [ ] Cek skor kemiripan naskah (`<= 20%`) di Turnitin/perangkat cek kampus, lalu simpan **Bukti Screenshot Submit OJS** dan **Lembar Hasil Peer Review** ke folder ini.

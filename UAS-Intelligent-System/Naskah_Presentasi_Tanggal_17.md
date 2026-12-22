# Naskah Presentasi Singkat (Tanggal 17 Desember 2026)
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
> *Pertama, **evaluasi model machine learning di Google Colab** menggunakan **Confusion Matrix**, **Accuracy (90.00%)**, **Precision (90.71%)**, **Recall (90.00%)**, **F1-Score (90.00%)**, dan **5-Fold Cross-Validation (89.00%)**. Pada data uji, kelas WAIT terdeteksi 100% (6/6 tepat) sehingga efektif mencegah sinyal terlambat.*  
> *Kedua, **evaluasi langsung di aplikasi SmartTrade Zone**, yaitu mengukur performa sinyal live berdasarkan status **Kena TP (Take Profit)** dibanding **Kena SL (Stop Loss)** pada Riwayat Signal. Terima kasih Bu."*

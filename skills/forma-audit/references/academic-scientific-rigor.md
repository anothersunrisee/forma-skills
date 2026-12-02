# Standar Penulisan Akademik & Ilmiah (`/academic-paper` + `/nature-writing`)

Pedoman menyusun argumen ilmiah, menjaga keselarasan klaim-bukti, dan menyusun naskah siap publikasi (IMRaD, Skripsi/Tesis, maupun Laporan Riset).

## 1. Rantai Argumen & Kepastian Bukti (Modality Calibration)

Sesuaikan kekuatan kata kerja dengan bukti nyata yang dimiliki:
- **Bukti Eksperimen / Statistik Langsung:** Gunakan kata tegas (*menunjukkan*, *meningkatkan skor dari 53% menjadi 100%*, *p < 0,05*).
- **Korelasi / Sampel Terbatas:** Gunakan kualifikasi tepat (*berkaitan dengan*, *mengindikasikan kecenderungan pada kelompok uji N = 12*).
- **Hipotesis / Celah Riset:** Dilarang menulis *"belum ada penelitian di dunia"* hanya berdasar 1-2 paper. Nyatakan ruang lingkup pencarian (*"Dari penelusuran pada [database] rentang [tahun], belum ditemukan studi yang menguji..."*).

## 2. Disiplin Struktur per Bagian (IMRaD & Bab Akademik)

- **Abstract:** Ringkas 150-250 kata, memuat Masalah -> Pendekatan/Metode -> Hasil Numerik Kunci -> Makna/Dampak. Tanpa sitasi, tanpa akronim tak terdefinisi.
- **Introduction / Bab I:** Ikuti alur corong (*funnel*): Fenomena terukur -> Masalah nyata -> Kondisi penelitian terdahulu (dikelompokkan per tema, bukan *laundry list* "A melakukan X. B melakukan Y.") -> Celah riset (*Gap*) -> Rumusan Masalah & Tujuan. Setiap butir Identifikasi Masalah wajib terpetakan 1-to-1 ke bukti di Latar Belakang.
- **Methodology / Bab III:** Jelaskan desain, populasi/sampel, instrumen, dan prosedur analisis secara berurutan agar dapat direplikasi. Definisikan simbol dan variabel sebelum rumus dipakai.
- **Results & Discussion:** Pisahkan fakta angka dari interpretasi makna. Bandingkan hasil dengan studi rujukan secara adil, jelaskan keterbatasan nyata (*limitations*), dan hindari penutup generik.

## 3. Format Sitasi & LaTeX

Mendukung **APA 7 (default)**, **IEEE**, **Chicago**, **MLA 9**, dan **Vancouver**.
- **Aturan Sitasi Ketat:** Dilarang memfabrikasi nama penulis, tahun, judul jurnal, atau DOI. Sitasi belum terverifikasi wajib diberi label `[VERIFY CITATION]`.
- **Simbol & Persamaan LaTeX:** Gunakan `$ ... $` untuk notasi inline dan `$$ ... $$` untuk persamaan berdiri sendiri. Pada keluaran `.docx`, `build_docx.py` mengonversi notasi LaTeX ke simbol matematika rapi; untuk publikasi jurnal atau naskah penuh persamaan kompleks, gunakan `build_latex.py` untuk menghasilkan berkas `.tex` + `.bib`.

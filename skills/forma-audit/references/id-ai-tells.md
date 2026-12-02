# Katalog Anti-AI-Slop Bahasa Indonesia

Ringkasan kaidah penyuntingan prosa Bahasa Indonesia agar natural, lugas, dan lolos pemeriksaan `scripts/metrik.py`.

## 1. Larangan Keras Tanda Pisah & Artefak AI

- **Zero Em-Dash (`—`) & Zero En-Dash (`–`) di prosa:** Ganti dengan titik, koma, titik dua (hanya sebelum daftar/contoh), atau pecah menjadi dua kalimat. En-dash hanya sah untuk rentang halaman di daftar pustaka (mis. `189-194`).
- **Zero Residu Chatbot:** Hapus frasa seperti *"Tentu, berikut..."*, *"Semoga membantu"*, *"Jangan ragu untuk..."*.
- **Zero Pembuka Klise:** Hindari *"Di era digital saat ini..."*, *"Seiring dengan perkembangan teknologi..."*, *"Berdasarkan uraian di atas..."*. Mulai langsung pada fakta atau konteks spesifik.

## 2. Perbaikan Sintaksis (Akar Kekakuan)

1. **Pangkas Verba Ringan + Nominalisasi:**
   - `melakukan pengukuran terhadap` -> `mengukur`
   - `melakukan analisis terhadap` -> `menganalisis`
   - `memberikan pengaruh terhadap` -> `memengaruhi`
   - `mengalami peningkatan sebesar` -> `naik` / `meningkat`
   - `melaksanakan pengujian` -> `menguji`
2. **Jangan Hilangkan Pelaku Jika Pelaku Jelas:**
   - Buruk: *"Pengujian dilakukan dan laporan dibuat."*
   - Baik: *"Akun mahasiswa menguji modul SCORM, lalu pengajar memeriksa nilai di Gradebook."*
3. **Hindari Kalke Pronomina Relatif:**
   - Ganti `yang mana` dan `dimana` (jika bukan keterangan tempat fisik) dengan `sehingga`, `sedangkan`, `yang`, atau pecah menjadi kalimat baru.
4. **Cegah Preposisi Menghilangkan Subjek:**
   - Salah: *"Dalam penelitian ini menunjukkan bahwa..."*
   - Benar: *"Penelitian ini menunjukkan bahwa..."* atau *"Dalam penelitian ini ditunjukkan bahwa..."*.
5. **Konjungsi Tunggal (Jangan Ganda):**
   - Salah: *"Meskipun nilainya tinggi, tetapi..."* / *"Karena gagal, maka..."*
   - Benar: *"Meskipun nilainya tinggi, ..."* / *"Karena gagal, ..."*.

## 3. Variasi Ritme, Triplet, & Ketepatan Leksikal

- **Variasi Panjang Kalimat:** Campur kalimat pendek (8-12 kata), sedang (14-20 kata), dan kalimat jelas bertautan agar simpangan baku (`sd` di `metrik.py`) minimal `6.4`.
- **Hindari Triplet Berulang:** Jangan memaksa semua gagasan menjadi pola tiga butir (*"A, B, dan C"*) atau deret empat kata berawalan seragam terus-menerus.
- **Buang Frasa Kosong & Penyangkalan Retoris:** Hapus *"sangat penting"*, *"tidak dapat dipungkiri"*, *"memegang peranan penting"*, *"bukan sekadar X, melainkan Y"*, *"bukan berarti"*.
- **Rujukan Nomor, Bukan Spasial Semu:** Tulis *"Tabel 1"* atau *"Gambar 3"*, bukan *"tabel di bawah ini"* atau *"gambar di atas"*.
- **EYD & KBBI Baku:** Gunakan bentuk baku (`memengaruhi`, `mengubah`, `analisis`, `praktik`, `risiko`, `standardisasi`, `efektivitas`, `aktivitas`, `sistem`, `izin`, `objek`, `subjek`, `tolok ukur`, `apa pun`) dan rangkai bentuk terikat (`pascapanen`, `antarpengurus`, `multitahap`, `nonformal`, `prasyarat`).
- **Preset Akademik & Ajar:** Hindari kata ganti *saya/aku* di luar kutipan langsung, dan gunakan *jika* atau *apabila* alih-alih *bila*.

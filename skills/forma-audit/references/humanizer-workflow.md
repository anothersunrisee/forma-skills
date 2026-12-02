# Alur Lengkap Humanizer Indonesia (Gabungan Metrik + Uji Kalke & Suara)

**Prinsip Inti:** Lulus seluruh baris berambang `scripts/metrik.py` adalah **syarat perlu, bukan syarat cukup**. Naskah hasil terjemahan harfiah bisa lulus 9/9 metrik namun tetap terbaca kaku karena *kalke* (pinjam terjemah).

## 5 Aturan Wajib Penyuntingan

1. **Tulis ulang, jangan pangkas:** Pertahankan jumlah paragraf dan kedalaman argumen, bukan meringkas.
2. **Pertahankan seluruh angka, satuan, rujukan tabel/gambar, & sitasi:** Jangan ganti bilangan presisi dengan kata sifat samar.
3. **Ikuti register sasaran:** `akademik` (jurnal/skripsi/laporan formal), `ajar` (modul/jobsheet), atau `semiformal`.
4. **Nol em-dash (`—`) dan en-dash (`–`) di badan prosa:** En-dash hanya sah pada rentang angka di daftar pustaka/spesifikasi.
5. **Bahasa disunting, substansi dilaporkan:** Klaim tanpa bukti, angka bentrok, atau ketidaksesuaian derajat kepastian dicatat pada poin konfirmasi ke user, bukan diperbaiki diam-diam.

## Langkah Wajib Pasca-Metrik

### A. Uji Kalke dan Diksi (Terjemahan Tersembunyi)
Ajukan pertanyaan pada tiap paragraf: *"Kalimat bahasa Inggris apa yang ada di balik kalimat ini?"* Jika urutannya meniru klausa Inggris kata demi kata, tulis ulang gagasannya dalam struktur Indonesia alami:

| Pola Kalke | Hindari | Perbaikan Alami |
|---|---|---|
| Dokumen dijadikan pelaku | *Tulisan ini membahas...* | *Pada bagian ini dibahas...* / *Penulis menguraikan...* |
| Kata bentukan kaku | *teknologi pemungkin (enabling)*, *nilai tertanam* | *teknologi pendukung utama*, *nilai yang tertanam* |
| Imbuhan me- paksa | *meredistribusi*, *meremanufaktur* | *redistribusi*, *remanufaktur* (bentuk nomina sejajar) |
| Kiasan terjemahan | *paling kokoh (most robust)*, *selisih menyempit* | *paling andal*, *selisihnya mengecil* |
| Daftar digantung *adalah* | *Teknologi tersebut adalah A, B, C* | *Tabel 1 menyajikan tiga teknologi: A, B, C* |

### B. Personifikasi, Register Kolokial, & Pembuka Monoton
- Benda mati atau konsep abstrak tidak "berpikir", "merasa", atau "memilih" (kecuali istilah teknis mapan).
- Jangan mencampur kata santai (*banget, bikin, ngasih*) ke register `akademik`.
- Variasikan pembuka kalimat: subjek konkret, keterangan waktu/kondisi, atau penghubung logis yang tepat (*Karena itu*, *Namun*, *Akibatnya*). Jangan gunakan *Konsekuensinya* atau *Sedangkan* di awal kalimat.

### C. Kalibrasi Suara Penulis (Voice Calibration)
Jika user melampirkan tulisan mereka sebelumnya (atau laporan terdahulu), amati rata-rata panjang kalimat, preferensi istilah, dan cara membuka paragraf. Pertahankan ciri khas penulis selama bebas dari AI-slop dan sesuai kaidah EYD/KBBI.

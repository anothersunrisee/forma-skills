# Evidence & Data Acquisition Protocol

Pedoman menjaga akurasi data dari sumber lapangan/eksperimen hingga menjadi dokumen akhir.

## 1. Urutan Pencarian Sumber Kebenaran (Single Source of Truth)

Saat memulai tugas laporan, presentasi, atau spreadsheet, periksa sumber lokal dengan prioritas berikut:
1. **Data Primer / Eksperimen:** file `.csv`, `.xlsx`, `.json`, log eksekusi (`CHANGE_LOG.md`), database dump, atau hasil ukur instrumen.
2. **Bukti Visual & Observasi:** folder screenshot (`04_SCREENSHOTS/`, `screenshots/`, `assets/`), foto lapangan, dan transkrip wawancara.
3. **Panduan & Spesifikasi Resmi:** modul/jobsheet, RPS, rubrik penilaian, atau pedoman penulisan institusi.
4. **Catatan Sintesis / Draf:** file `.md` di vault atau catatan kelas.

Jika terdapat perbedaan angka antara draf lama dan log/rekapan terbaru, **data primer terbaru menang**, dan ketidaksinkronan wajib dilaporkan ke user saat konfirmasi.

## 2. Label Lapisan Bukti

| Label | Arti | Aturan Pemakaian |
|---|---|---|
| `[FACT]` | Fakta terverifikasi langsung | Wajib menyebut berkas sumber, tanggal, atau nomor dokumen. |
| `[LITERATURE]` | Temuan studi ilmiah / standar resmi | Wajib disertai penulis, tahun, dan sumber terverifikasi. |
| `[OBSERVATION]` | Pengamatan langsung di sistem/lapangan | Jelaskan konteks, kondisi uji, dan batasannya. |
| `[INTERPRETATION]` | Analisis atau penarikan makna dari bukti | Pisahkan jelas dari fakta mentah agar pembaca bisa menilai. |
| `[HYPOTHESIS]` | Dugaan kerja sebelum uji empiris | Dilarang ditulis seolah sudah terbukti. |
| `[SIMULATED]` | Data simulasi / pseudo-data terkalibrasi | Wajib diberi banner penjelas bahwa angka adalah simulasi prosedur, bukan data lapangan riil. |
| `[VERIFY]` | Butuh konfirmasi user atau pengecekan sumber primer | Wajib ditanyakan ke user pada Pre-Flight Confirmation Gate. |

*Catatan:* Hapus tag kurung siku hanya setelah user memverifikasi datanya (kecuali banner `[SIMULATED]` yang harus tetap transparan bila memang memakai data simulasi).

## 3. Aturan Anti-Halusinasi Klaim & Masalah

1. **Bedakan "Tidak Ditemukan" vs "Tidak Ada":** Jangan ubah *"tidak tercantum pada dokumen yang diperiksa"* menjadi *"tidak pernah ada/diajarkan"*.
2. **Jangan Fabrikasi Motivasi / Kutipan:** Jangan menulis *"narasumber ingin menyembunyikan X"* atau mengutip ucapan jika tidak ada di transkrip/log.
3. **Rumusan Masalah Netral Solusi:** Jelaskan friksi dan bukti kerusakannya lebih dulu, bukan langsung menulis *"Organisasi belum punya aplikasi web"*.
4. **Audit Silang Nama, Jabatan, & Angka:** Pastikan nama tokoh, NIM, nomor rekening/ID, tanggal, dan satuan unit konsisten 100% di seluruh bab, tabel, diagram, dan slide.
5. **Security & Redaction:** Sebelum memasukkan screenshot atau log ke laporan/slide, cek adanya API key, password, token, atau data pribadi sensitif. Wajib sensor/masking sebelum rilis.

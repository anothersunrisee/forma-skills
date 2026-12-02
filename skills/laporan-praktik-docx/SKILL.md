---
name: laporan-praktik-docx
description: Generate anti-slop, evidence-accurate Microsoft Word (.docx) practicum reports, lab modules, and academic proposals from Markdown with configurable presets (UNY 4-4-3-3 Academic, Hybrid Navy, Modern Clean), automatic Mermaid diagram rendering, framed screenshots, strict OOXML tables, and mandatory user confirmation of style and input data.
---

# Laporan Praktik & Academic DOCX Builder

Skill ini menggabungkan standar tata letak akademik, struktur laporan praktikum berbasis bukti (*screenshot + analisis*), pencegahan cacat OOXML Word, serta gerbang konfirmasi wajib sebelum dokumen dibangun.

## Langkah 1: Scan Data & Konfirmasi Wajib ke User (STOP Sebelum Build)

Sebelum menulis naskah atau menjalankan `build_docx.py`, agent **WAJIB**:
1. **Pindai folder proyek** untuk menemukan sumber primer: panduan/jobsheet, log perubahan (`CHANGE_LOG.md`), data lapangan/eksperimen (`.csv`/`.xlsx`/`.json`), dan folder bukti gambar/screenshot.
2. **Audit Keamanan & Akurasi:** Pastikan API key, password, atau token pada screenshot/log sudah di-mask (`••••`). Jangan pernah mengarang angka uji, kutipan, atau nama tokoh (`anti-slop-evidence-id`).
3. **Tampilkan Konfirmasi Style & Data kepada User:**
   - **Style & Identitas:** Pilih preset (`academic-uny` 4-4-3-3 Times New Roman | `hybrid-navy` 4-4-3-3 dengan tabel Navy `#1F4E79` & callout | `modern-clean` 2.5cm Calibri), konfirmasi isi Cover (`assets/config-template.json`: judul, subjudul, mata kuliah/proyek, dosen/pembina, daftar Nama & NIM/Tim, path logo opsional, institusi, tahun).
   - **Struktur Laporan:** Konfirmasi template struktur (7 Bagian Laporan Modul, Jobsheet Screenshot + `Analisis.`, atau Bab Akademik — lihat `references/practicum-structure.md`).
   - **Sumber Data & Celah:** Sebutkan berkas bukti dan gambar yang akan dipakai, serta data apa pun yang masih `[VERIFY]` atau `[SIMULATED]`.

Tunggu persetujuan (`ACC`) user sebelum melanjutkan.

## Langkah 2: Susun Naskah Markdown Bersih & Anti-Slop

1. Terapkan kaidah `anti-slop-evidence-id`: nol *em-dash* (`—`), nol *en-dash* (`–`) di prosa, kalimat aktif, hindari nominalisasi berlebih, dan cantumkan sumber bukti nyata.
2. Untuk gambar bukti/screenshot pada laporan praktikum:
   - Sisipkan gambar `![Deskripsi singkat](relative/path/to/image.png)` diikuti baris caption `*Gambar N. Judul Gambar*` dan paragraf **`Analisis.`** di bawahnya.
3. Untuk diagram alur/arsitektur, gunakan blok ````mermaid` standar (hindari ASCII art).

## Langkah 3: Build DOCX Secara Deterministik

Pastikan dependensi Python terpasang (`pip install -r requirements.txt` di folder skill ini). Siapkan `config.json` sesuai hasil konfirmasi Langkah 1, lalu jalankan:

```bash
python scripts/build_docx.py --input report.md --output report.docx --config config.json --preset hybrid-navy
```

Opsi berguna:
- `--preset academic-uny | hybrid-navy | modern-clean`
- `--no-cover` jika dokumen tidak memakai halaman sampul terpisah.
- `--no-mermaid` jika tidak ingin merender blok Mermaid via Kroki.

## Langkah 4: QA Wajib Sebelum Menyerahkan ke User

1. **Cek Anti-Slop Teks Indonesia:**
   ```bash
   python ../anti-slop-evidence-id/scripts/metrik.py report.md --preset akademik
   ```
2. **Validasi Struktur & Kebersihan OOXML:**
   ```bash
   python scripts/validate_ooxml.py report.docx
   ```
3. *(Jika LibreOffice + Poppler tersedia)* Konversi ke PDF/gambar untuk inspeksi visual halaman cover, pemotongan tabel, dan keterbacaan diagram.
4. Laporkan ke user path `.docx` final beserta ringkasan hasil `metrik.py` dan `validate_ooxml.py` secara jujur.

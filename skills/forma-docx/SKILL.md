---
name: forma-docx
description: Anti-slop, evidence-verified Microsoft Word (.docx) builder (/forma-docx) with Mode UNY (4-4-3-3), Mode Umum (Modern Clean), and Bring-Your-Own-Template learning (inspect_template.py), automatic Mermaid PNG diagrams, framed screenshots, strict OOXML tables, and mandatory confirmation.
---

# Forma DOCX — Practicum & Academic Word Builder (`/forma-docx`)

Mengubah draf Markdown berbasis bukti menjadi `.docx` bebas cacat OOXML dengan 3 mode gaya: **Mode UNY**, **Mode Umum**, atau **Belajar dari Template User (BYOT)**.

## Langkah 1: Konfirmasi Mode Style & Sumber Data (WAJIB)

Sebelum menulis naskah atau membangun `.docx`, tanyakan dan kunci konfirmasi user:
1. **Pilih Mode Style:**
   - **Mode UNY (`academic-uny` / `hybrid-navy`):** Kertas A4 margin 4-4-3-3 cm, Times New Roman 12 pt, Cover + Logo universitas, APA hanging indent, serta tabel Navy `#1F4E79` & bingkai screenshot (`hybrid-navy`).
   - **Mode Umum (`modern-clean`):** Kertas A4 margin 2.5 cm, Calibri 11 pt, layout bersih untuk laporan kerja/proyek umum.
   - **Mode Belajar dari Template User (`custom` / BYOT):** Jika user mengirim contoh file `.docx`/`.dotx` (kampus/kantor mereka), jalankan terlebih dahulu:
     ```bash
     python scripts/inspect_template.py path/ke/template_user.docx --out learned_config.json
     ```
     Lalu tunjukkan ringkasan font, margin, warna heading/tabel, dan outline yang diekstrak agar user mengonfirmasi sebelum dipakai.
2. **Audit Data & Bukti:** Pindai folder screenshot, log, CSV/XLSX, dan panduan tugas (`forma-audit`). Pastikan tidak ada angka tebakan dan seluruh gambar bukti terverifikasi.

## Langkah 2: Susun Naskah Anti-Slop

- Terapkan kaidah `forma-audit` (nol em-dash, kalimat aktif, rujuk `references/practicum-structure.md`).
- Untuk bukti praktikum: gunakan `![Caption](path/gambar.png)`, baris `*Gambar N. Judul*`, dan paragraf **`Analisis.`** di bawahnya.
- Untuk diagram alur: tulis blok ````mermaid` standar.

## Langkah 3: Build DOCX Secara Deterministik

```bash
# Memakai preset bawaan (academic-uny / hybrid-navy / modern-clean):
python scripts/build_docx.py --input report.md --output report.docx --config config.json --preset hybrid-navy

# Atau memakai hasil belajar dari template user:
python scripts/build_docx.py --input report.md --output report.docx --config learned_config.json --preset custom
```

## Langkah 4: QA Wajib

1. Cek metrik Bahasa Indonesia:
   ```bash
   python ../forma-audit/scripts/metrik.py report.md --preset akademik
   ```
2. Validasi struktur & kebersihan OOXML:
   ```bash
   python scripts/validate_ooxml.py report.docx
   ```
3. Cek halaman PDF/gambar (via LibreOffice atau Word) bila tersedia untuk memastikan cover, tabel, dan gambar rapi.

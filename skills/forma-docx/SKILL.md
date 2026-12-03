---
name: forma-docx
description: Anti-slop, evidence-verified Microsoft Word (.docx) & LaTeX (.tex) builder (/forma-docx) with True Template Clone (clone_docx.py), Mode UNY (4-4-3-3), Mode Umum, 300-DPI custom flowcharts (render_flowchart.py), framed screenshots, strict OOXML tables, and mandatory confirmation.
---

# Forma DOCX & LaTeX — Practicum & Academic Document Engine (`/forma-docx`)

Mengubah naskah berbasis bukti menjadi **`.docx`** atau **`.tex` (LaTeX)** yang bebas AI-slop, akurat data, dengan dukungan **True Template Clone**, **300-DPI Flowchart**, **Mode UNY**, dan **Mode Umum**.

## Langkah 1: Konfirmasi Mode Style, Clone, & Sumber Data (WAJIB)

Sebelum menyusun draf final atau menjalankan builder, agent **WAJIB** memindai folder proyek dan menanyakan konfirmasi user:

1. **Pilih Mode Format & Template:**
   - **A. Mode Clone Template Exact (`clone_docx.py` — Paling Presisi):** User menyiapkan file `.docx` referensi (kop surat, cover kampus/kantor, style bawaan). Jalankan analisis terlebih dahulu:
     ```bash
     python scripts/clone_docx.py --template path/ke/referensi.docx --analyze
     ```
     Tampilkan ringkasan cover, margin, font, header/footer, serta daftar heading hasil deteksi kepada user untuk dikonfirmasi (termasuk apakah Cover asli dipertahankan `--keep-cover` beserta teks penggantinya).
   - **B. Mode UNY (`academic-uny` / `hybrid-navy`):** Kertas A4 margin `4-4-3-3 cm`, `Times New Roman 12 pt`, Cover + Logo UNY bawaan (`assets/logo_uny.png` otomatis terpasang pada `academic-uny` tanpa perlu unduh ulang), APA hanging indent, tabel Navy `#1F4E79`, dan bingkai screenshot.
   - **C. Mode Umum (`modern-clean`):** Margin `2.5 cm`, `Calibri 11 pt`, tata letak laporan kerja/proyek modern.
   - **D. Mode LaTeX (`.tex`):** Gunakan `scripts/build_latex.py` untuk manuskrip jurnal/skripsi berbasis LaTeX (`booktabs`, `amsmath`, figure 300 DPI).
2. **Audit Bukti & Kaidah (`forma-audit`):** Konfirmasikan berkas sumber primer (`.csv`/`.xlsx`/log/screenshot), celah `[VERIFY]`, dan kepatuhan kaidah penulisan akademik (`humanizer-indonesia` + `academic-paper`).

## Langkah 2: Susun Naskah, Persamaan LaTeX, & Flowchart 300-DPI

- **Prosa:** Terapkan penuh alur `forma-audit` (nol em-dash, aktifkan kalimat, Uji Kalke 5b, kalibrasi klaim ilmiah).
- **Flowchart Rapi ISO 5807 (300-DPI, Bukan Mermaid Mentah):** Gunakan blok ````flowchart` JSON (otomatis dirender 2x supersampled 300 DPI oleh `render_flowchart.py`) dengan simbol standar **`terminator`** (kapsul Mulai/Selesai), **`io`** (jajaran genjang Input/Output), **`process`** (persegi panjang Proses), **`decision`** (belah ketupat dengan loop `Tidak -> Revisi`), **`document`** (gelombang Dokumen), **`database`** (silinder), **`subprocess`**, dan **`split_row`**:
  ```json
  {
    "title": "PROSEDUR PENGEMBANGAN",
    "nodes": [
      {"id": "0", "shape": "terminator", "title": "MULAI", "tone": "slate"},
      {"id": "1", "type": "split_row", "left": {"shape": "io", "title": "DAS SOLLEN", "body": ["Standar kurikulum"], "tone": "blue"}, "right": {"shape": "io", "title": "DAS SEIN", "body": ["Temuan audit lokal"], "tone": "red"}},
      {"id": "2", "shape": "process", "title": "FASE DESIGN & DEV", "body": ["Implementasi purwarupa dan instrumen"], "tone": "purple"},
      {"id": "3", "type": "decision", "title": "VALIDASI?", "question": "Apakah Aiken's V >= 0,78?", "loop_to": "2", "fail_label": "Tidak / Revisi", "pass_label": "Ya / Lanjut"},
      {"id": "4", "shape": "document", "title": "LAPORAN FINAL (.DOCX)", "tone": "teal"},
      {"id": "5", "shape": "terminator", "title": "SELESAI", "tone": "green"}
    ]
  }
  ```
  *(Blok ````mermaid` tetap didukung sebagai opsi tambahan).*
- **Persamaan LaTeX:** Tulis `$...$` atau `$$...$$` untuk rumus matematika/statistik.
- **Screenshot Bukti:** Gunakan `![Caption](path/gambar.png)`, `*Gambar N. Judul*`, dan paragraf **`Analisis.`**.

## Langkah 3: Build Dokumen Secara Deterministik

```bash
# 1. Mode Clone Template User (mempertahankan gaya, kop, & cover asli):
python scripts/clone_docx.py --template ref.docx --input report.md --output out.docx --keep-cover

# 2. Mode Preset Bawaan (academic-uny / hybrid-navy / modern-clean / custom):
python scripts/build_docx.py --input report.md --output out.docx --config config.json --preset hybrid-navy

# 3. Mode Ekspor LaTeX (.tex):
python scripts/build_latex.py --input report.md --output manuscript.tex --title "Judul" --author "Penulis"
```

## Langkah 4: QA Wajib

```bash
python ../forma-audit/scripts/metrik.py report.md --preset akademik
python scripts/validate_ooxml.py out.docx
```

---
name: presentasi-antislop-pptx
description: Build anti-slop, Light Studio Minimalist PowerPoint (.pptx) presentations from verified project data using a deterministic JSON-to-PPTX engine with ambient glow backgrounds, subtle card shadows, native charts, smart-cropped screenshots, optional staged PowerPoint animations, and mandatory confirmation of theme, layout, and data before building.
---

# Presentasi Anti-Slop PPTX Builder

Skill ini menggabungkan estetika *Light Studio Minimalist* (Metopen & MSI), aturan anti-slop visual (`pptx`), narasi terstruktur berbasis bukti, serta gerbang konfirmasi wajib sebelum membuat file `.pptx`.

## Langkah 1: Scan Aset & Konfirmasi Wajib ke User (STOP Sebelum Build)

Sebelum membuat `deck_spec.json` atau menjalankan script, agent **WAJIB**:
1. **Pindai sumber data & aset gambar** di workspace (`screenshots/`, `02 - Data Lapangan/`, laporan `.md`/`.docx`, spreadsheet hasil ukur).
2. **Tampilkan Konfirmasi Style & Data kepada User:**
   - **Tema & Palet Warna:** Pilih preset (`emerald-gold`, `ocean-slate`, `charcoal-minimal`, `berry-cream`, atau `custom` hex dari brand user).
   - **Mode & Durasi Presentasi:** Contoh: Pitch/Demo 6 slide (5 menit) | Responsi Komprehensif 15-25 slide (15 menit) | Pre-read offline.
   - **Tipografi & Animasi:** Font aman (`Calibri` atau `Cambria` + `Calibri`) dan mode animasi (`static` aman multi-OS vs `staged-com` untuk Windows PowerPoint).
   - **Audit Data & Gambar:** Daftar angka riil, chart, dan foto/screenshot terverifikasi yang akan dipakai (pastikan tidak ada API key/password bocor dan tidak ada angka tebakan).

Tunggu persetujuan (`ACC`) user sebelum mengeksekusi build.

## Langkah 2: Susun `deck_spec.json` Sesuai Aturan Anti-Slop

Rujuk `references/deck-design-system.md` dan `references/slide-patterns.md`:
- **Satu pesan inti per slide** dengan *Action Title* singkat (maks 10-12 kata, tanpa titik di akhir).
- **Dilarang keras membuat elemen AI-slop:** tanpa garis aksen di bawah judul, tanpa *accent bar/stripe* tipis di tepi kartu atau tepi slide, tanpa latar krem/abu kusam, dan tanpa slide teks polos berturut-turut.
- **Zero Em-Dash / En-Dash** di seluruh teks slide maupun *speaker notes*.
- **Speaker Notes** masuk ke properti `notes`, bukan kotak teks di slide.

## Langkah 3: Build PPTX Secara Deterministik

```bash
python scripts/build_pptx_from_spec.py --spec deck_spec.json --output deck.pptx
```

*(Opsional di Windows dengan Microsoft PowerPoint desktop terpasang, jika user memilih mode animasi bertahap)*:
```bash
python scripts/apply_animations.py --input deck.pptx
```

## Langkah 4: QA Wajib (Content, OOXML, & Visual)

1. **Content & Placeholder QA:**
   ```bash
   python scripts/slide_text.py deck.pptx
   ```
   Pastikan tidak ada placeholder (`TODO`, `XXX`, `lorem`), typo, atau em-dash.
2. **OOXML & Anti-Slop QA:**
   ```bash
   python ../laporan-praktik-docx/scripts/validate_ooxml.py deck.pptx
   ```
3. **Visual QA:** Buat *contact sheet* atau konversi PDF->JPG lalu periksa tiap slide untuk mendeteksi teks terpotong, kotak bertumpuk, atau kontras rendah:
   ```bash
   python scripts/thumbnail.py deck.pptx --out slide_grid.jpg
   ```

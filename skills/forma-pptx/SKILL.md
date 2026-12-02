---
name: forma-pptx
description: Light Studio Minimalist & anti-slop PowerPoint (.pptx) builder (/forma-pptx) with strict slide density discipline, Bring-Your-Own-Template extraction (inspect_template.py), native charts, smart-cropped screenshots, optional staged animations, and mandatory confirmation.
---

# Forma PPTX — Light Studio Minimalist Deck Builder (`/forma-pptx`)

Menghasilkan deck `.pptx` bersih tanpa garis aksen/edge-stripe AI-slop, bebas teks sesak, akurat terhadap data dan kaidah presentasi, serta mendukung **Mode Tema Bawaan** maupun **Belajar dari Template `.pptx`/`.potx` User (BYOT)**.

## Langkah 1: Konfirmasi Tema, Template, Kaidah Materi, & Data (WAJIB)

Sebelum menulis `deck_spec.json`, pindai laporan/data/gambar di workspace lalu konfirmasikan ke user:
1. **Mode Tema / Template:**
   - **Tema Bawaan Light Studio:** `ocean-slate` (Umum/Riset/EdTech), `emerald-gold` (Manajemen/Proyek), `charcoal-minimal` (Teknis/Demo), atau `berry-cream` (Eksekutif/Desain).
   - **Belajar dari Template User (BYOT):** Jika user memberikan file `.pptx`/`.potx` referensi, jalankan:
     ```bash
     python scripts/inspect_template.py path/ke/template_user.pptx --out learned_theme.json
     ```
     Tunjukkan font, dimensi kanvas, warna tema, dan layout yang diekstrak agar dikonfirmasi user.
2. **Alur Narasi & Kaidah Materi:** Konfirmasikan jumlah slide dan alur argumen (misal 6 slide demo 5 menit, atau 15-25 slide responsi: Masalah/Gejala -> Akar Masalah -> Aturan/Desain -> Bukti Uji -> Kesimpulan).
3. **Mode Animasi & Transisi Slide:**
   - **Animasi & Transisi OOXML Lintas OS (Default Aktif):** Mendukung transisi slide (`fade`, `push`, `wipe`, `split`, `cover`, `pull`, `cut`, `morph`, atau `none`) dan animasi bertahap (`FLOAT`, `FADE`, `WIPE`, `ZOOM`) di seluruh elemen kartu, grafik, tabel, dan gambar tanpa memerlukan Microsoft PowerPoint COM.
   - **Static (`--no-animate --transition none`):** Untuk PDF handout cetak atau slide diam tanpa animasi.
   - **Windows COM (`apply_animations.py --mode com`):** Opsional bila ingin injeksi timeline ulang langsung lewat PowerPoint Desktop Windows.
4. **Audit Data & Gambar:** Pastikan semua angka KPI, grafik, dan screenshot berasal dari sumber primer terverifikasi (`forma-audit`).

## Langkah 2: Susun `deck_spec.json` dengan Disiplin Anti-Padat

Rujuk `references/deck-design-system.md` dan `references/slide-patterns.md`:
- **1 Pesan Inti per Slide:** Judul aksi singkat (maks 10-12 kata, tanpa titik di akhir).
- **Anti-Teks-Sesak:** Maksimal **3-4 bullet per kartu** dan **12-16 kata per bullet**. Pindahkan rincian panjang atau skrip bicara ke field `notes` (Speaker Notes).
- **Zero Visual AI-Slop:** Dilarang menaruh garis bawah judul, *edge-stripe* di sisi kartu, latar krem default, slide teks polos berturut-turut, animasi berlebihan (*Bounce/Spin*), atau *em-dash*.
- **Kontrol Motion Global & Per-Slide:** Atur `"transition": "fade"`, `"transition_duration": 0.45`, `"animate": true`, `"animation_style": "FLOAT"` di root `deck_spec.json` atau timpa per slide (misal `"transition": "morph"` pada slide perbandingan/grafik).

## Langkah 3: Build PPTX (Dengan Transisi & Animasi Otomatis)

```bash
# Default: menyertakan transisi & animasi bertahap OOXML lintas OS
python scripts/build_pptx_from_spec.py --spec deck_spec.json --output deck.pptx

# Override transisi lewat CLI atau matikan animasi:
python scripts/build_pptx_from_spec.py --spec deck_spec.json --output deck.pptx --transition push
python scripts/build_pptx_from_spec.py --spec deck_spec.json --output deck.pptx --no-animate --transition none

# Tambah/ubah transisi pada .pptx yang sudah ada (lintas OS / Windows COM):
python scripts/apply_animations.py --input deck.pptx --transition morph --anim-style FLOAT --mode ooxml
python scripts/apply_animations.py --input deck.pptx --transition fade --mode com
```

## Langkah 4: QA Wajib (Isi, OOXML, & Visual)

1. **Content & Density QA:** `python scripts/slide_text.py deck.pptx`
2. **OOXML QA:** `python ../forma-docx/scripts/validate_ooxml.py deck.pptx`
3. **Visual QA:** `python scripts/thumbnail.py deck.pptx --out slide_grid.jpg` lalu periksa `slide_grid.jpg` untuk memastikan nol overlap, nol teks terpotong, dan keterbacaan visual.

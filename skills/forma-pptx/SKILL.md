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
3. **Mode Animasi:** `static` (lintas OS) atau `staged-com` (Windows PowerPoint desktop).
4. **Audit Data & Gambar:** Pastikan semua angka KPI, grafik, dan screenshot berasal dari sumber primer terverifikasi (`forma-audit`).

## Langkah 2: Susun `deck_spec.json` dengan Disiplin Anti-Padat

Rujuk `references/deck-design-system.md` dan `references/slide-patterns.md`:
- **1 Pesan Inti per Slide:** Judul aksi singkat (maks 10-12 kata, tanpa titik di akhir).
- **Anti-Teks-Sesak:** Maksimal **3-4 bullet per kartu** dan **12-16 kata per bullet**. Pindahkan rincian panjang atau skrip bicara ke field `notes` (Speaker Notes).
- **Zero Visual AI-Slop:** Dilarang menaruh garis bawah judul, *edge-stripe* di sisi kartu, latar krem default, slide teks polos berturut-turut, atau *em-dash*.

## Langkah 3: Build PPTX

```bash
python scripts/build_pptx_from_spec.py --spec deck_spec.json --output deck.pptx
```
*(Opsional di Windows bila mode animasi dipilih)*:
```bash
python scripts/apply_animations.py --input deck.pptx
```

## Langkah 4: QA Wajib (Isi, OOXML, & Visual)

1. **Content & Density QA:** `python scripts/slide_text.py deck.pptx`
2. **OOXML QA:** `python ../forma-docx/scripts/validate_ooxml.py deck.pptx`
3. **Visual QA:** `python scripts/thumbnail.py deck.pptx --out slide_grid.jpg` lalu periksa `slide_grid.jpg` untuk memastikan nol overlap, nol teks terpotong, dan keterbacaan visual.

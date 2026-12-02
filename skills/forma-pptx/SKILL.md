---
name: forma-pptx
description: Light Studio Minimalist & anti-slop PowerPoint (.pptx) builder (/forma-pptx) supporting preset themes, Bring-Your-Own-Template extraction (inspect_template.py), native charts, smart-cropped screenshots, optional staged animations, and mandatory confirmation.
---

# Forma PPTX — Light Studio Minimalist Deck Builder (`/forma-pptx`)

Menghasilkan deck `.pptx` bersih tanpa garis aksen/edge-stripe AI-slop, berbasis data terverifikasi, mendukung **Mode Tema Bawaan** maupun **Belajar dari Template `.pptx`/`.potx` User (BYOT)**.

## Langkah 1: Konfirmasi Tema, Template, & Data (WAJIB)

Sebelum menulis `deck_spec.json`, pindai aset gambar dan data di workspace lalu konfirmasikan ke user:
1. **Mode Tema / Template:**
   - **Tema Bawaan Light Studio:** `ocean-slate` (Umum/Riset/EdTech), `emerald-gold` (Manajemen/Proyek), `charcoal-minimal` (Teknis/Demo), atau `berry-cream` (Eksekutif/Desain).
   - **Belajar dari Template User (BYOT):** Jika user memberikan file `.pptx`/`.potx` referensi kampus/perusahaan, jalankan:
     ```bash
     python scripts/inspect_template.py path/ke/template_user.pptx --out learned_theme.json
     ```
     Salin blok `theme`, `head_font`, dan `body_font` hasil ekstraksi ke `deck_spec.json` setelah dikonfirmasi user.
2. **Durasi & Struktur Slide:** Misal 6 slide demo cepat (5 menit) atau 15-25 slide responsi lengkap (`references/slide-patterns.md`).
3. **Mode Animasi:** `static` (lintas OS) atau `staged-com` (Windows PowerPoint desktop).
4. **Audit Data & Gambar:** Pastikan semua angka KPI, chart, dan screenshot benar-benar berasal dari bukti lokal.

## Langkah 2: Susun `deck_spec.json` Anti-Slop

Rujuk `references/deck-design-system.md`:
- Satu pesan inti per slide, judul aksi singkat tanpa titik di akhir.
- Dilarang membuat garis bawah judul, edge-stripe di sisi kartu, latar krem default, atau em-dash.
- Catatan presenter masuk ke field `notes`.

## Langkah 3: Build PPTX

```bash
python scripts/build_pptx_from_spec.py --spec deck_spec.json --output deck.pptx
```
*(Opsional di Windows bila mode animasi dipilih)*:
```bash
python scripts/apply_animations.py --input deck.pptx
```

## Langkah 4: QA Wajib

1. **Content QA:** `python scripts/slide_text.py deck.pptx`
2. **OOXML QA:** `python ../forma-docx/scripts/validate_ooxml.py deck.pptx`
3. **Visual QA:** `python scripts/thumbnail.py deck.pptx --out slide_grid.jpg` (memakai LibreOffice atau Microsoft PowerPoint COM di Windows) lalu periksa `slide_grid.jpg`.

# Light Studio Minimalist Design System (Anti-Slop)

Prinsip visual yang diterapkan oleh `scripts/build_pptx_from_spec.py`:

## 1. Aturan Anti-Slop Visual (Hard Bans)

1. **Tanpa Garis Aksen di Bawah Judul:** Judul slide dipisahkan dari konten memakai *whitespace* yang bersih dan pill kategori, bukan garis horizontal hiasan.
2. **Tanpa Edge-Stripe / Accent Bar:** Dilarang menaruh bilah warna vertikal di kiri/kanan kartu atau pita penuh di atas/bawah slide. Gunakan latar tint lembut (`soft`), border tipis (`1 pt`), atau *drop shadow* halus (`6%` alpha).
3. **Tanpa Latar Krem Default (`#F5F5DC`, `#FFF8E1`) atau Abu Kusam:** Latar kanvas utama putih bersih (`#FFFFFF`) dengan pendar sudut pastel sangat tipis (*airy ambient glow*) agar kartu putih tetap kontras.
4. **Satu Warna Dominan + Aksen Terukur:** 60-70% putih/netral, 20-30% warna primer/sekunder lembut, dan 5-10% aksen tegas untuk KPI atau status.
5. **Font Aman Lintas OS:** Gunakan `Calibri` (atau pairing `Cambria` judul + `Calibri` isi). Hindari `Aptos` karena sering berubah metriknya di LibreOffice / Office lama.
6. **Batas Ukuran Minimum:** Judul konten `24-28 pt` bold, Judul Cover `36-42 pt` bold, subjudul kartu `14-16 pt` bold, isi `12.5-14 pt`, caption/footer `9.5-11 pt`. Jangan pernah memadatkan teks dengan ukuran di bawah `10 pt` untuk isi utama.

## 2. Preset Palet Warna Bawaan

| Preset | Primary | Primary Soft | Accent | Accent Soft | Nuansa |
|---|---|---|---|---|---|
| `ocean-slate` (Default) | `#1F4E8C` | `#E5EEFB` | `#0F766E` | `#E0F2F1` | Riset, EdTech, Sistem Informasi |
| `emerald-gold` | `#145A32` | `#E3F3EA` | `#96560E` | `#FBEFDC` | Manajemen, Sosial-Kelembagaan, Proyek |
| `charcoal-minimal` | `#1E293B` | `#F1F5F9` | `#2563EB` | `#DBEAFE` | Teknis, Software Engineering, Demo |
| `berry-cream` | `#6D2E46` | `#F7E8EE` | `#9A3412` | `#FFEDD5` | Humaniora, Desain, Presentasi Eksekutif |

User juga dapat mengirimkan palet `custom` via field `theme` di `deck_spec.json`.

## 3. Standar Motion: Transisi & Animasi (Anti-Slop)

1. **Transisi Slide Profesional (OOXML Lintas OS):** Gunakan preset halus `fade`, `push`, `wipe`, `split`, `cover`, atau `morph` (durasi `0.35-0.55` detik). Hindari transisi norak seperti *Curtains*, *Origami*, *Checkerboard*, atau *Vortex*.
2. **Staged Reveal Terkendali:**
   - **Step 0 (`afterEffect`):** Kicker pill & judul slide masuk otomatis saat slide dibuka tanpa perlu klik ekstra.
   - **Step 1+ (`clickEffect` + `withEffect`):** Kartu, grafik, atau tabel muncul bertahap per kelompok argumen pembicara (`FLOAT` = Ascend 420 ms, `FADE` = 350 ms, `WIPE` = 380 ms, `ZOOM` = 380 ms).
   - Dilarang memakai animasi *Bounce*, *Swivel*, atau *Spin* yang mengganggu pembacaan.

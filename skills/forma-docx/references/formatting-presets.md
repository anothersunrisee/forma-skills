# Formatting Presets & Config Schema

`scripts/build_docx.py` mendukung 3 preset bawaan yang dapat disesuaikan lewat `--config config.json`.

## 1. Perbandingan Preset

| Parameter | `academic-uny` | `hybrid-navy` | `modern-clean` |
|---|---|---|---|
| Ukuran Kertas | A4 (`21.0 x 29.7 cm`) | A4 (`21.0 x 29.7 cm`) | A4 (`21.0 x 29.7 cm`) |
| Margin (Kiri/Atas/Kanan/Bawah) | `4.0 / 4.0 / 3.0 / 3.0 cm` | `4.0 / 4.0 / 3.0 / 3.0 cm` | `2.5 / 2.5 / 2.5 / 2.5 cm` |
| Font Utama | Times New Roman `12 pt` | Times New Roman `12 pt` | Calibri `11 pt` |
| Font Kode Inline | Consolas `11 pt` | Consolas `11 pt` | Consolas `10 pt` |
| Warna Heading 1 | Hitam (`#000000`), Center | Navy (`#1F4E79`) + Garis Bawah | Navy/Slate (`#1B365D`), Left |
| Warna Header Tabel | Abu lembut (`#EDF1F7`), Teks Hitam | Navy (`#1F4E79`), Teks Putih | Slate (`#2C3E50`), Teks Putih |
| Zebra Row Tabel | Tidak (`#FFFFFF`) | Ya (`#F4F7FA`) | Ya (`#F8FAFC`) |
| Indentasi Awal Paragraf | `1.25 cm`, Justify, Spasi `1.5` | `1.25 cm`, Justify, Spasi `1.35` | `0 cm` (Block), Left/Justify, Spasi `1.15` |
| Bingkai Gambar Screenshot | Opsional (`frame_images: false`) | Bingkai tipis (`frame_images: true`) | Bingkai tipis (`frame_images: true`) |

## 2. Schema `config.json`

Semua field opsional; nilai yang tidak diisi akan memakai fallback netral atau diambil dari YAML/blok pembuka sebelum `---` di file Markdown.

```json
{
  "preset": "hybrid-navy",
  "frame_images": true,
  "cover": {
    "enabled": true,
    "title": "LAPORAN PRAKTIKUM PERTEMUAN 10",
    "subtitle": "Implementasi Paket SCORM 1.2 pada Moodle",
    "course": "Mata Kuliah Pengembangan E-Learning (PTF60220)",
    "lecturer": "Dosen Pengampu: [Nama Dosen]",
    "logo_path": "assets/logo.png",
    "logo_width_cm": 5.0,
    "authors_label": "Disusun Oleh:",
    "authors": [
      ["Nama", "[Nama Mahasiswa]"],
      ["NIM", "[NIM Mahasiswa]"]
    ],
    "institution_lines": [
      "DEPARTEMEN / PROGRAM STUDI",
      "FAKULTAS",
      "UNIVERSITAS",
      "2026"
    ]
  },
  "footer": {
    "prefix": "Halaman ",
    "show_on_cover": false
  }
}
```

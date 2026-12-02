# Pola Slide & Schema `deck_spec.json`

Gunakan variasi pola slide di bawah ini agar tidak terjebak pada slide *judul + bullet* yang monoton.

## Pola Slide yang Didukung (`type`)

1. **`cover`**: Hero full-bleed glow, pill kategori di atas, judul besar, subjudul, blok identitas (Penulis/NIM/Institusi), serta logo opsional di pojok kanan atas.
2. **`section`**: Pembatas antarbagian dengan nomor bab besar, judul bagian, dan ringkasan 1 kalimat.
3. **`kpi_cards`**: Baris atas 2-4 kartu KPI angka besar (`36-48 pt`) + label penjelasan, disusul baris bawah kesimpulan/poin terstruktur.
4. **`two_column`**: Perbandingan dua kolom sejajar (misal *Kondisi Lama vs Perubahan Baru*, *Masalah vs Solusi*, atau *Teks Kiri + Kartu Bukti Kanan*).
5. **`process_steps`**: Alur 3 sampai 4 tahap horizontal dengan nomor langkah dalam pill dan kartu ringkas di bawahnya (cocok untuk alur 3 tahap atau metodologi ADDIE/Waterfall).
6. **`chart_commentary`**: Native PowerPoint chart (`bar`, `column`, `line`) di sisi kiri + kartu interpretasi & temuan utama di sisi kanan.
7. **`image_showcase`**: 1 atau 2 bingkai screenshot/foto bukti (*smart aspect-ratio crop*, bebas distorsi) + kartu analisis/keterangan di samping atau bawahnya.
8. **`table`**: Tabel berdesain bersih dengan header berwarna tema, baris zebra halus, dan ringkasan insight di bawah.
9. **`closing`**: Ringkasan 3 poin utama, langkah tindak lanjut nyata, dan info kontak/repositori.

## Contoh Minimal `deck_spec.json`

```json
{
  "theme": "ocean-slate",
  "title": "Judul Presentasi",
  "footer_left": "Judul Singkat Proyek",
  "canvas": "16:9",
  "slides": [
    {
      "type": "cover",
      "pill": "LAPORAN PRAKTIKUM",
      "title": "Judul Utama Presentasi yang Spesifik",
      "subtitle": "Subjudul ringkas yang menjelaskan konteks dan hasil utama",
      "meta": ["Nama Penulis (NIM)", "Program Studi / Institusi", "Desember 2026"],
      "logo_path": ""
    },
    {
      "type": "kpi_cards",
      "kicker": "RINGKASAN HASIL",
      "title": "Pengujian Dua Akun Membuktikan Konsistensi Skor Gradebook",
      "cards": [
        {"value": "100%", "label": "Skor Tertinggi Peserta 01", "tone": "ok"},
        {"value": "40%", "label": "Skor Percobaan Awal Peserta 02", "tone": "warn"},
        {"value": "70,0", "label": "Rerata Kelas di Basic Report", "tone": "primary"}
      ],
      "takeaway_title": "Temuan Utama",
      "bullets": [
        ["Pencatatan Nilai:", "Moodle memilih percobaan tertinggi sesuai aturan Highest attempt."],
        ["Completion Status:", "Status Done aktif saat skor terkirim walau di bawah KKM."]
      ],
      "notes": "Jelaskan perbedaan skor paket dengan status completion saat presentasi."
    }
  ]
}
```

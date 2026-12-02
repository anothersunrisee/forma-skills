---
name: forma-audit
description: Evidence-first data verification, mandatory Style & Data Confirmation Gate, and Indonesian/English anti-slop prose auditor (/forma-audit). Use before authoring or reviewing any report, presentation, or spreadsheet.
---

# Forma Audit — Evidence-First & Anti-Slop Protocol (`/forma-audit`)

Skill ini menjadi gerbang kualitas dan akurasi data untuk seluruh suite **Forma** (`forma-docx`, `forma-pptx`, `forma-xlsx`).

## 1. Gerbang Konfirmasi Wajib (Style & Data Lock)

Sebelum membuat dokumen akhir, agent **WAJIB** memindai berkas referensi/data di folder kerja dan meminta persetujuan (`ACC`) user lewat format ringkas:

```markdown
## Konfirmasi Style & Data
1. **Mode Style & Template:**
   - Pilihan Mode: [Mode UNY Akademik | Mode Umum Modern | Belajar dari Template User (BYOT)]
   - File template referensi (jika BYOT): [path ke .docx/.pptx/.xlsx/.pdf atau "Tidak ada"]
   - Identitas Dokumen: [Judul, MK/Proyek, Penulis/Tim, Institusi, Logo]
2. **Audit Data & Sumber Bukti:**
   - Berkas terverifikasi ditemukan: [log, CSV/XLSX, transkrip, panduan, folder screenshot]
   - Celah / data belum lengkap: [tandai [VERIFY] — jangan ditebak]
   - Penanganan simulasi: [dilarang / tandai eksplisit [SIMULATED]]
3. **Rencana Struktur:**
   - [daftar bab / jumlah slide / daftar sheet]

Silakan ACC atau ubah poin di atas sebelum file dibangun.
```

## 2. Alur Pengambilan Data Akurat

1. **Baca Sumber Primer Dulu:** Periksa folder data, log eksperimen, spreadsheet hasil ukur, panduan tugas, dan folder gambar sebelum menyusun klaim.
2. **Zero-Fabrication:** Dilarang mengarang angka, kutipan, nama narasumber, atau referensi. Jika bukti belum tersedia, laporkan celahnya dan tandai `[VERIFY]`.
3. **Pisahkan Lapisan Bukti:** Rujuk `references/evidence-protocol.md` (`[FACT]`, `[LITERATURE]`, `[OBSERVATION]`, `[INTERPRETATION]`, `[HYPOTHESIS]`, `[SIMULATED]`).
4. **Redaksi Privasi Screenshot:** Pastikan tangkapan layar dan cuplikan log sudah menyamarkan bagian sensitif (`••••`) sebelum dimasukkan ke dokumen publik.

## 3. Penyaringan Anti-Slop (ID & EN)

- **Bahasa Indonesia (`references/id-ai-tells.md`):** Nol *em-dash* (`—`), nol *en-dash* (`–`) di prosa, kalimat aktif dengan pelaku jelas, pangkas verba ringan (*melakukan analisis* -> *menganalisis*), hindari kalke (`yang mana`, `dimana` non-tempat), dan buang pembuka klise.
- **Bahasa Inggris (`references/anti-slop-english.md`):** Hindari buzzword AI (*delve, leverage, seamless, showcase, robust*), kalimat *not just X, but Y*, dan em-dash.
- **Cek Otomatis Metrik Bahasa Indonesia:**
  ```bash
  python scripts/metrik.py <naskah.md> --preset akademik
  ```

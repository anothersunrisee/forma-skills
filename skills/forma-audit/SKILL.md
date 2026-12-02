---
name: forma-audit
description: Evidence-first data verification, mandatory Style & Data Confirmation Gate, Indonesian Humanizer (metrik.py + kalke/voice calibration), and academic/scientific writing rigor (/forma-audit). Merges humanizer-indonesia, academic-paper, and nature-writing standards. Use before authoring or auditing any report, paper, presentation, or spreadsheet.
---

# Forma Audit — Evidence-First, Humanizer ID, & Academic Rigor (`/forma-audit`)

Skill ini menggabungkan **Evidence-First Verification**, alur lengkap **`humanizer-indonesia`** (`metrik.py` + uji kalke + kalibrasi suara), serta disiplin riset dari **`academic-paper`** dan **`nature-writing`**.

## 1. Gerbang Konfirmasi Wajib (Style & Data Lock)

Sebelum membuat dokumen akhir, agent **WAJIB** memindai berkas sumber lokal dan meminta persetujuan (`ACC`) user:

```markdown
## Konfirmasi Style, Kaidah, & Data
1. **Mode Style & Template:**
   - Pilihan Mode: [Clone Template Exact (.docx) | Mode UNY Akademik | Mode Umum Modern | BYOT Style Extract]
   - File template / contoh tulisan penulis (jika ada): [path atau "Tidak ada"]
   - Format Output: [DOCX | PPTX | XLSX | LaTeX (.tex + .bib)]
   - Format Sitasi & Register: [APA 7 / IEEE / Chicago | akademik / ajar / semiformal]
2. **Audit Data & Sumber Bukti:**
   - Berkas terverifikasi ditemukan: [log, CSV/XLSX, transkrip, panduan, screenshot]
   - Celah data / sitasi belum terverifikasi: [tandai [VERIFY] — jangan ditebak]
   - Penanganan data simulasi: [dilarang / wajib diberi label [SIMULATED]]
3. **Rencana Struktur & Visual:**
   - [daftar bab/slide/sheet + diagram alur publication-grade bila dibutuhkan]

Mohon ACC atau koreksi poin di atas sebelum eksekusi.
```

## 2. Alur Pengambilan Data Akurat & Keutuhan Argumen

1. **Baca Sumber Primer Dulu:** Periksa folder data, log eksperimen, spreadsheet, panduan tugas, dan screenshot sebelum menulis klaim.
2. **Zero-Fabrication:** Dilarang mengarang angka, kutipan, nama tokoh, atau DOI/sitasi. Rujuk `references/evidence-protocol.md` (`[FACT]`, `[LITERATURE]`, `[OBSERVATION]`, `[INTERPRETATION]`, `[HYPOTHESIS]`, `[SIMULATED]`).
3. **Kalibrasi Kepastian Ilmiah:** Rujuk `references/academic-scientific-rigor.md`. Sesuaikan kekuatan klaim dengan bukti empiris (*modality calibration*), susun argumen berantai (*Known -> Gap -> Evidence -> Claim*), dan wajib tulis keterbatasan studi secara jujur.
4. **Redaksi Privasi Screenshot:** Pastikan screenshot dan cuplikan log menyamarkan bagian sensitif (`••••`) sebelum dimasukkan ke dokumen.

## 3. Penyaringan Anti-Slop & Humanizer Lengkap (ID & EN)

- **Bahasa Indonesia:** Ikuti alur lengkap di `references/humanizer-workflow.md` dan `references/id-ai-tells.md` (nol em-dash, aktifkan pelaku, pangkas verba ringan, **wajib Uji Kalke 5b**, cek personifikasi 5c, dan kalibrasi suara penulis). Jalankan:
  ```bash
  python scripts/metrik.py <naskah.md> --preset akademik
  ```
- **Bahasa Inggris:** Rujuk `references/anti-slop-english.md` (bebas buzzword AI, bebas *not just X, but Y*, bebas em-dash, klaim terukur).

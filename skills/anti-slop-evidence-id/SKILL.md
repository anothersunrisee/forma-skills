---
name: anti-slop-evidence-id
description: Enforces evidence-first data accuracy (zero fabrication), mandatory user confirmation of style and input data, and anti-AI-slop prose rules (Indonesian and English) across reports, presentations, and spreadsheets. Activate before writing or auditing any academic report, practicum report, slide deck, or data workbook.
---

# Anti-Slop & Evidence-First Protocol

Skill ini menggabungkan protokol verifikasi bukti lapangan, gerbang konfirmasi wajib ke user, serta penyaringan tulisan anti-slop (Bahasa Indonesia & Inggris).

## 1. Mandatory Pre-Flight Confirmation Gate (WAJIB)

Sebelum mengeksekusi dokumen akhir (`.docx`, `.pptx`, `.xlsx`, atau laporan panjang), agent **WAJIB** memindai folder sumber lokal terlebih dahulu lalu menyajikan ringkasan konfirmasi kepada user dan menunggu persetujuan (`ACC`):

```markdown
## Konfirmasi Style & Data Sebelum Eksekusi
1. **Style & Identitas:**
   - Preset / Tema: [contoh: UNY Akademik 4-4-3-3 / Light Studio Minimalist / Custom]
   - Bahasa & Register: [Indonesia Akademik / Indonesia Semiformal / English]
   - Identitas Cover/Header: [Judul, MK/Proyek, Penulis/NIM/Tim, Dosen/Klien, Logo]
2. **Audit Sumber Data & Bukti:**
   - Sumber terverifikasi ditemukan: [daftar file: transkrip, screenshot, CSV/XLSX, log, panduan]
   - Celah / data belum terverifikasi: [tandai [VERIFY] atau [MISSING], jangan ditebak]
   - Data simulasi (jika ada): [eksplisit ditandai [SIMULATED] atau dilarang?]
3. **Rencana Struktur Output:**
   - [daftar bab / jumlah slide / daftar sheet]

Mohon konfirmasi atau koreksi poin di atas sebelum saya membuat file final.
```

Jangan pernah menebak identitas, angka, nama tokoh, atau memilih style diam-diam jika sumbernya belum dikonfirmasi.

## 2. Alur Pengambilan Data Akurat (Data-First Workflow)

1. **Scan Workspace Dulu:** Cari sumber primer sebelum menulis satu paragraf pun (`02 - Data Lapangan/`, `04_SCREENSHOTS/`, `logs/`, `CHANGE_LOG.md`, file `.csv`/`.xlsx`, panduan/jobsheet, dan catatan wawancara).
2. **Zero-Fabrication Rule:** Dilarang mengarang angka, kutipan narasumber, DOI, URL, hasil uji lab, atau motivasi pihak lain. Jika bukti tidak ada, nyatakan eksplisit dan tandai `[VERIFY]`.
3. **Pisahkan Lapisan Bukti:** Rujuk `references/evidence-protocol.md` untuk label wajib (`[FACT]`, `[LITERATURE]`, `[OBSERVATION]`, `[INTERPRETATION]`, `[HYPOTHESIS]`, `[SIMULATED]`).
4. **Security & Privacy Masking:** Periksa seluruh screenshot, cuplikan log, dan teks input; pastikan API key, password, token, dan kredensial sensitif sudah di-mask (`••••`) sebelum dimasukkan ke dokumen.
5. **Push-Back Protocol:** Jika user meminta klaim atau angka tanpa dasar bukti, beri peringatan singkat dengan opsi verifikasi atau label `[HYPOTHESIS]` / `[SIMULATED]`.

## 3. Aturan Anti-Slop Prosa & Visual

- **Bahasa Indonesia:** Rujuk `references/id-ai-tells.md`. Wajib bebas *em-dash* (`—`) dan *en-dash* (`–`) di prosa, hindari verba ringan berlebih (`melakukan pengukuran` -> `mengukur`), kalke (`yang mana`, `dimana` non-tempat), kalimat pasif tanpa pelaku bila pelakunya jelas, pembuka klise (*"Di era digital saat ini..."*), dan penutup chatbot.
- **Bahasa Inggris:** Rujuk `references/anti-slop-english.md`. Hindari buzzword (*delve, leverage, crucial, showcase, seamless, robust*), *not just X, but Y*, trailing *-ing* filler, dan em-dash.
- **Audit Otomatis Teks Indonesia:** Jalankan skrip metrik sebelum finalisasi:
  ```bash
  python scripts/metrik.py <file.md> --preset akademik
  ```
  (Ganti `--preset ajar` untuk modul ajar atau `--preset semiformal` untuk ringkasan non-akademik).

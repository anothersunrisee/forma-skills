---
name: spreadsheet-data-audit
description: Build formula-driven, evidence-verified Microsoft Excel (.xlsx) workbooks for practicum scoring, financial analysis (TCO/SLA/budget), and statistical recaps with parameter-table-assumptions layout, automated formula/error auditing, and mandatory user confirmation of data provenance and sheet structure.
---

# Spreadsheet Data & Formula Audit Builder

Skill ini menggabungkan struktur analitik *Parameter -> Tabel Formula -> Blok Asumsi* (`openpyxl`), disiplin *formula-first* tanpa angka total *hardcoded*, audit error formula, dan gerbang konfirmasi wajib sebelum membuat file `.xlsx`.

## Langkah 1: Scan Data & Konfirmasi Wajib ke User (STOP Sebelum Build)

Sebelum menyusun `workbook_spec.json` atau menjalankan builder, agent **WAJIB**:
1. **Pindai berkas data mentah** (`.csv`, `.json`, log uji, atau catatan lapangan) dan pastikan setiap angka memiliki asal usul jelas (`[FACT]`, `[OBSERVATION]`, atau `[SIMULATED]`).
2. **Tampilkan Konfirmasi Style & Data kepada User:**
   - **Daftar Sheet & Tujuan:** Nama tab (mis. `TCO 3 Tahun`, `Rekap Uji`, `Validitas Aiken`) dan format satuan (`Rp`, `%`, desimal, dsb.).
   - **Parameter & Rumus:** Parameter input yang dipisah ke kotak parameter beserta rumus Excel yang akan dipakai (`=SUM`, `=AVERAGE`, `=IF`, dll.).
   - **Sumber Angka & Asumsi:** Daftar sumber angka terverifikasi, catatan jika ada angka `[VERIFY]` atau `[SIMULATED]`, dan butir asumsi perhitungan.

Tunggu persetujuan (`ACC`) user sebelum melanjutkan.

## Langkah 2: Susun `workbook_spec.json` dengan Prinsip Formula-First

Rujuk `references/excel-standards.md`:
- **Dilarang meng-hardcode hasil hitungan.** Total, rata-rata, persentase, selisih, dan status kelayakan (`PASS`/`FAIL`) wajib berupa formula Excel aktif (`=...`).
- **Pisahkan Parameter dari Tabel:** Taruh konstanta/ambang batas di *Parameter Box* agar mudah disimulasikan ulang tanpa menyunting puluhan sel.
- **Sertakan Blok Asumsi:** Catat satuan moneter, aturan pembulatan, dan definisi batas di bawah tabel.

## Langkah 3: Build XLSX Secara Deterministik

```bash
python scripts/build_xlsx_from_spec.py --spec workbook_spec.json --output workbook.xlsx
```

## Langkah 4: Audit Formula & OOXML Sebelum Diserahkan

1. **Audit Formula & Error Token:**
   ```bash
   python scripts/audit_xlsx.py workbook.xlsx
   ```
   Memeriksa keberadaan error Excel (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`), memastikan sel ringkasan memakai formula (bukan angka statis), serta mengecek *em-dash* / placeholder tertinggal.
2. *(Jika LibreOffice tersedia)* Konversi ke `.pdf` atau hitung ulang formula dengan `soffice --headless --convert-to xlsx` atau buka hasilnya untuk memastikan tidak ada kolom `###` terpotong.
3. Jalankan juga `python ../laporan-praktik-docx/scripts/validate_ooxml.py workbook.xlsx`.

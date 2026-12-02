---
name: forma-xlsx
description: Formula-first, evidence-verified Excel (.xlsx) builder (/forma-xlsx) with Parameter-Table-Assumptions layout, Bring-Your-Own-Template inspection (inspect_template.py), formula/error auditing (audit_xlsx.py), and mandatory confirmation.
---

# Forma XLSX — Formula-First Workbook Builder (`/forma-xlsx`)

Membangun workbook `.xlsx` analitik berstruktur *Parameter Box -> Tabel Formula -> Blok Asumsi* yang bebas angka total *hardcoded* dan mendukung mode umum maupun adaptasi template `.xlsx` milik user.

## Langkah 1: Konfirmasi Struktur & Provenance Data (WAJIB)

Sebelum menyusun `workbook_spec.json`:
1. **Pindai sumber data** (`.csv`, `.json`, log uji, atau file `.xlsx` referensi).
2. **Jika user memberikan `.xlsx` referensi (BYOT)**, ekstrak gaya & struktur kolomnya dengan:
   ```bash
   python scripts/inspect_template.py path/ke/referensi.xlsx --out learned_xlsx.json
   ```
3. **Konfirmasi ke User:**
   - Daftar tab/sheet, satuan nilai (`Rp`, `%`, `Poin`, dll.), dan palet header (`1F4E79` atau dari template user).
   - Daftar parameter input vs rumus Excel (`=SUM`, `=AVERAGE`, `=IF`, `=MAX`).
   - Asal-usul angka mentah serta asumsi perhitungan.

## Langkah 2: Build XLSX

Rujuk `references/excel-standards.md`, lalu jalankan:

```bash
python scripts/build_xlsx_from_spec.py --spec workbook_spec.json --output workbook.xlsx
```

## Langkah 3: Audit Formula & OOXML

```bash
python scripts/audit_xlsx.py workbook.xlsx
python ../forma-docx/scripts/validate_ooxml.py workbook.xlsx
```

Pastikan `Errors: 0`, tidak ada sel ringkasan yang di-hardcode, dan tidak ada token galat Excel (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`).

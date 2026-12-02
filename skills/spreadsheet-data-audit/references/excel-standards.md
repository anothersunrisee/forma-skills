# Excel Design & Formula Standards

Pedoman teknis untuk `scripts/build_xlsx_from_spec.py`:

## 1. Anatomi Tiap Sheet Analitik

1. **Header Identitas (`B2:B3`):** Judul analitik (14 pt Bold Navy `#1F4E79`) dan subjudul konteks/kasus (`11 pt` Bold `#333333`).
2. **Parameter Box (Opsional):** Daftar kode parameter (`P1`, `P2`, `Plafon`, dll.), deskripsi, nilai numerik mentah, dan satuan.
3. **Tabel Utama:**
   - Header Navy `#1F4E79` teks putih bold, teks membungkus (*wrap text*), tinggi baris memadai.
   - Border tipis abu netral `#D9D9D9`, *zebra striping* halus `#F8F9FA`.
   - Status otomatis (`PASS` / `LULUS` / `MEMENUHI` memakai latar `#E2EFDA` teks `#375623`; `FAIL` / `GAGAL` / `MELEBIHI` memakai latar `#FCE4D6` teks `#C65911`).
4. **Blok Asumsi & Catatan:** Daftar bernomor di bawah tabel yang menjelaskan satuan, rumus, dan sumber bukti.
5. **Ergonomi Sheet:** Gridlines aktif, freeze panes pada header tabel bila panjang, *auto-width* kolom dengan margin ekstra (`+4` karakter, maks `48`) agar angka tidak berubah menjadi `###`, serta orientasi landscape *fit-to-1-page-wide* saat dicetak.

## 2. Schema `workbook_spec.json`

```json
{
  "font": "Segoe UI",
  "header_color": "1F4E79",
  "sheets": [
    {
      "name": "Rekap Pengujian",
      "title": "REKAPITULASI SKOR PENGUJIAN SISTEM",
      "subtitle": "Sumber: Log Praktikum & Gradebook (Data Riil)",
      "parameters": [
        {"code": "P1", "label": "Ambang Batas Kelulusan (KKM)", "value": 75, "unit": "Poin", "format": "0"}
      ],
      "table": {
        "title": "Tabel Hasil Uji Multi-Akun",
        "headers": ["No", "Akun Uji", "Percobaan 1", "Percobaan 2", "Nilai Terbaik", "Status KKM", "Catatan"],
        "formats": ["0", "@", "0", "0", "0", "@", "@"],
        "rows": [
          [1, "peserta01", 53, 100, "=MAX(D10:E10)", "=IF(F10>=$D$6,\"LULUS\",\"TIDAK LULUS\")", "Peningkatan pada percobaan 2"],
          [2, "peserta02", 40, 40, "=MAX(D11:E11)", "=IF(F11>=$D$6,\"LULUS\",\"TIDAK LULUS\")", "Belum mengulang percobaan"]
        ],
        "summary_row": ["", "Rerata Kelas", "=AVERAGE(D10:D11)", "=AVERAGE(E10:E11)", "=AVERAGE(F10:F11)", "", "Dihitung otomatis via AVERAGE"]
      },
      "assumptions": [
        "1. Nilai parameter KKM berada di sel D6 (75 poin).",
        "2. Seluruh kolom Nilai Terbaik dan Status KKM memakai rumus Excel dinamis."
      ]
    }
  ]
}
```

<div align="center">

<img src="docs/assets/forma-banner.svg" alt="forma-skills Banner" width="100%"/>

<br/><br/>

[![License: MIT](https://img.shields.io/badge/License-MIT-10B981.svg?style=flat-square)](LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Standard-Agent%20Skills-1F4E8C.svg?style=flat-square)](https://agentskills.io)
[![Zero Fabrication](https://img.shields.io/badge/Data%20Policy-Zero%20Fabrication-0F766E.svg?style=flat-square)](#-alur-confirm-first--evidence-first)
[![Anti-Slop Verified](https://img.shields.io/badge/Anti--Slop-metrik.py%209%2F9-2563EB.svg?style=flat-square)](#-before-vs-after)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg?style=flat-square&logo=python&logoColor=white)](skills/forma-docx/requirements.txt)
[![Node 18+](https://img.shields.io/badge/Node-18%2B-339933.svg?style=flat-square&logo=nodedotjs&logoColor=white)](package.json)

**Stop AI document slop. Build evidence-accurate DOCX reports, Light Studio PPTX decks, and formula-first XLSX workbooks — tailored to your exact template.**

[Install via NPX](#-cara-install-1-baris) • [4 Slash Skills](#-paket-skill-forma-) • [3 Mode Gaya & BYOT](#-3-mode-gaya-uny-umum--template-user) • [Visual Showcase](#-showcase-hasil-nyata) • [Before vs After](#-before-vs-after)

</div>

---

## Mengapa `forma-skills`?

Sebagian besar AI coding agent menghasilkan dokumen yang terlihat rapi sekilas, tetapi rapuh saat diperiksa dosen, klien, atau penguji:

- **Halusinasi Data:** Mengarang angka pengujian, kutipan, atau nama tokoh ketika konteks lokal belum lengkap.
- **Menebak Gaya Diam-Diam:** Langsung membuat file tanpa mengonfirmasi layout, preset margin/font, atau kelengkapan bukti ke user.
- **AI-Slop Prosa & Visual:** Penuh *em-dash* (`—`), kalimat klise (*"Di era digital..."*), nominalisasi kaku (*"melakukan pengukuran"*), garis bawah aksen pada judul slide, serta angka total Excel yang di-hardcode.
- **Cacat OOXML:** Tabel terpotong di tengah halaman, bullet berubah menjadi kotak (`□`), diagram kepanjangan hingga terdistorsi, atau kesalahan XML.

**`forma-skills`** memaksa agent bekerja disiplin dengan **Pre-Flight Confirmation Gate** dan **skrip pembangun + auditor deterministik** di Python.

---

## 📦 Paket Skill (`forma-*`)

Install sekali, lalu panggil langsung di **Antigravity, Claude Code, Cursor, atau Codex** memakai slash command yang singkat:

| Slash Command | Skill | Kegunaan Utama | Skrip & QA Otomatis |
|---|---|---|---|
| `/forma-docx` | [`forma-docx`](skills/forma-docx/SKILL.md) | Laporan Praktikum, Modul, & Naskah Akademik `.docx` | `build_docx.py`, `inspect_template.py`, `render_mermaid.py`, `split_tall_diagrams.py`, `compress_docx_images.py`, `validate_ooxml.py` |
| `/forma-pptx` | [`forma-pptx`](skills/forma-pptx/SKILL.md) | Deck Presentasi *Light Studio Minimalist* `.pptx` | `build_pptx_from_spec.py`, `inspect_template.py`, `apply_animations.py`, `slide_text.py`, `thumbnail.py` |
| `/forma-xlsx` | [`forma-xlsx`](skills/forma-xlsx/SKILL.md) | Workbook Analitik *Formula-First* `.xlsx` | `build_xlsx_from_spec.py`, `inspect_template.py`, `audit_xlsx.py` |
| `/forma-audit` | [`forma-audit`](skills/forma-audit/SKILL.md) | Gerbang Konfirmasi Style/Data & Anti-Slop ID/EN | `metrik.py` (9 metrik gaya + 11 kaidah EYD/wacana Bahasa Indonesia) |

---

## ⚡ Cara Install (1 Baris)

### Opsi 1 — Lewat Vercel Skills CLI (`npx skills`) — Direkomendasikan
```bash
# Install seluruh 4 skill secara global ke IDE pilihanmu
npx skills add anothersunrisee/forma-skills -g -y

# Atau install skill spesifik saja
npx skills add anothersunrisee/forma-skills@forma-docx -g -y
```

### Opsi 2 — Langsung via `npx` dari GitHub
```bash
# Install global ke ~/.agents/skills/ (dan ~/.gemini/config/skills/ bila ada)
npx github:anothersunrisee/forma-skills

# Install lokal di proyek aktif (./.agents/skills/)
npx github:anothersunrisee/forma-skills --local
```

### Dependensi Python
```bash
pip install -r skills/forma-docx/requirements.txt
pip install -r skills/forma-pptx/requirements.txt
pip install -r skills/forma-xlsx/requirements.txt
```
*(Opsional)* Untuk Visual QA grid slide (`thumbnail.py`): pasang **LibreOffice + Poppler**, atau gunakan **Microsoft PowerPoint** di Windows (otomatis terdeteksi sebagai *fallback*).

---

## 🎨 3 Mode Gaya: UNY, Umum, & Template User (BYOT)

Skill ini dirancang **global** agar bisa dipakai mahasiswa UNY, mahasiswa kampus lain, maupun profesional:

| Mode | Kapan Dipakai | Yang Dilakukan Agent |
|---|---|---|
| **1. Mode UNY** (`academic-uny` / `hybrid-navy`) | Laporan praktikum, jobsheet, & proposal/skripsi standar UNY | Kertas A4 margin `4-4-3-3 cm`, `Times New Roman 12 pt`, Cover resmi + Logo, daftar pustaka APA *hanging indent*, dan bingkai screenshot (`hybrid-navy`). |
| **2. Mode Umum** (`modern-clean` / *Light Studio*) | Laporan proyek, dokumentasi kerja, & pitch deck universal | Margin `2.5 cm`, `Calibri`, dan palet *Light Studio* (`ocean-slate`, `emerald-gold`, `charcoal-minimal`, `berry-cream`). |
| **3. Mode Template User / BYOT** (`custom`) | Kamu punya template `.docx`, `.pptx`, atau `.xlsx` dari kampus/kantor sendiri | Agent menjalankan `inspect_template.py` pada file milikmu untuk mengekstrak font, margin, warna tema, warna header tabel, dan struktur bab ke JSON, lalu mengonfirmasinya sebelum build! |

---

## 🔍 Before vs After

<div align="center">
<img src="docs/assets/before-after.svg" alt="Before vs After Comparison" width="100%"/>
</div>

---

## 🖼️ Showcase Hasil Nyata

Kedua pratinjau di bawah ini **bukan mockup buatan manual**, melainkan keluaran nyata dari skrip `forma-docx` dan `forma-pptx` pada proyek praktikum:

### 1. Laporan Praktikum `.docx` (Cover Resmi + Bingkai Screenshot + Tabel Navy Anti-Pecah)
<div align="center">
<img src="docs/assets/docx-showcase.jpg" alt="Forma DOCX Showcase" width="100%"/>
</div>

### 2. Presentasi *Light Studio Minimalist* `.pptx` (Native Chart + Smart-Crop Screenshot + Zero Accent Bar)
<div align="center">
<img src="docs/assets/pptx-showcase.jpg" alt="Forma PPTX Showcase Grid" width="100%"/>
</div>

---

## 🛡️ Alur Confirm-First & Evidence-First

```text
[1. Scan Folder Proyek]  ──▶  [2. Konfirmasi Wajib ke User]  ──▶  [3. Build Deterministik]  ──▶  [4. QA Otomatis]
  • Log & data primer            • Pilih Mode UNY / Umum / BYOT       • build_docx.py                • metrik.py (ID)
  • Folder screenshot            • Kunci identitas cover/tema         • build_pptx_from_spec.py      • audit_xlsx.py
  • Panduan / template           • Cek celah data [VERIFY]            • build_xlsx_from_spec.py      • validate_ooxml.py
```

### Contoh Prompt Siap Pakai
- **`/forma-docx`:** *"Buatkan laporan praktikum dari folder `04_SCREENSHOTS/` dan `GUIDE.md` pakai Mode UNY `hybrid-navy`. Konfirmasi dulu style & kelengkapan datanya."*
- **`/forma-docx` (Template Sendiri):** *"Ini template `.docx` kampusku di `assets/template.docx`. Pelajari style-nya dulu, konfirmasi hasil ekstraknya, lalu susun laporan dari `data_uji.csv`."*
- **`/forma-pptx`:** *"Buat deck presentasi 6 slide dari `laporan.md` dan screenshot di `assets/` dengan tema `ocean-slate`. Konfirmasi kerangka slide sebelum build."*
- **`/forma-xlsx`:** *"Rekap data pengujian di `logs.json` menjadi workbook Excel lengkap dengan parameter KKM dan rumus status kelayakan."*

---

## Lisensi & Atribusi

Dirilis di bawah [MIT License](LICENSE).
Kaidah diagnostik teks Bahasa Indonesia pada `skills/forma-audit/scripts/metrik.py` mengadaptasi karya berlisensi MIT dari `humanizer-indonesia` (Pribadi Mumpuni Adhi, 2026), dipadukan dengan standar validasi OOXML dan tata kelola bukti empiris.

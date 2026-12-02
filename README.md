# fajarahnf-skills

Suite **Agent Skills** berstandar terbuka ([Agent Skills Specification](https://agentskills.io)) untuk menghasilkan **Laporan Praktikum / Akademik (`.docx`)**, **Presentasi Light Studio Minimalist (`.pptx`)**, dan **Workbook Analitik Formula-First (`.xlsx`)** yang rapi secara teknis, bebas pola AI-slop, dan akurat terhadap bukti lapangan.

---

## Mengapa Suite Ini Dibuat?

Sebagian besar AI coding agent cepat menghasilkan dokumen yang tampak rapi sekilas, tetapi sering bermasalah pada empat hal:
1. **Halusinasi & Fabrikasi Data:** Mengarang angka uji, kutipan, atau nama peran tanpa membaca sumber lokal.
2. **Menebak Style Diam-Diam:** Langsung membuat file tanpa mengonfirmasi layout, preset margin/font, atau kelengkapan bukti ke user.
3. **AI-Slop Prosa & Visual:** Banjir *em-dash* (`—`), kalimat pasif tanpa pelaku, nominalisasi kaku (*"melakukan pengukuran"*), atau slide dengan garis aksen di bawah judul dan *edge-stripe* generik.
4. **Cacat OOXML:** Tabel terpotong di tengah halaman, bullet berubah menjadi kotak (`□`), gambar terlalu tinggi hingga terdistorsi, atau rumus Excel diganti angka statis.

Suite ini menyelesaikan keempat masalah tersebut lewat **Gerbang Konfirmasi Wajib (Style & Data)** sebelum build, ditambah **skrip generator & auditor deterministik**.

---

## Daftar Skill (`skills/`)

| Skill | Fokus Utama | Fitur Kunci |
|---|---|---|
| [`anti-slop-evidence-id`](skills/anti-slop-evidence-id/SKILL.md) | Akurasi Bukti & Anti-Slop Bahasa Indonesia/Inggris | Scan sumber lokal dulu, *Zero-Fabrication*, label `[FACT]`/`[VERIFY]`/`[SIMULATED]`, security masking, dan audit `metrik.py`. |
| [`laporan-praktik-docx`](skills/laporan-praktik-docx/SKILL.md) | Pembuat Laporan Praktikum & Akademik `.docx` | Preset `academic-uny` (4-4-3-3), `hybrid-navy`, `modern-clean`; cover dinamis `config.json`; render Mermaid PNG; slicer diagram tinggi; kompresi gambar; tabel DXA `cantSplit` + `tblHeader`; validator OOXML. |
| [`presentasi-antislop-pptx`](skills/presentasi-antislop-pptx/SKILL.md) | Pembuat Deck Presentasi `.pptx` | Estetika *Light Studio Minimalist*, 9 tipe layout, ambient glow canvas, kartu bayangan halus tanpa *accent bar*, native chart, *smart-crop* foto, animasi COM opsional, `slide_text.py` & grid `thumbnail.py`. |
| [`spreadsheet-data-audit`](skills/spreadsheet-data-audit/SKILL.md) | Pembuat Workbook `.xlsx` Analitik | Layout *Parameter Box -> Tabel Formula -> Blok Asumsi*, 100% rumus aktif (`=SUM`, `=AVERAGE`, `=IF`), status highlight otomatis, dan `audit_xlsx.py` pendeteksi error/angka hardcoded. |

---

## Cara Install

### 1. Lewat Vercel Skills CLI (`npx skills`) — Direkomendasikan
```bash
# Install semua skill di repositori ini
npx skills add anothersunrisee/fajarahnf-skills

# Atau install skill spesifik secara global
npx skills add anothersunrisee/fajarahnf-skills@laporan-praktik-docx -g -y
```

### 2. Langsung via `npx` dari GitHub (Tanpa `skills` CLI)
```bash
# Install global ke ~/.agents/skills/ (dan ~/.gemini/config/skills/ bila ada)
npx github:anothersunrisee/fajarahnf-skills

# Install ke folder proyek saat ini (./.agents/skills/)
npx github:anothersunrisee/fajarahnf-skills --local

# Lihat daftar skill
npx github:anothersunrisee/fajarahnf-skills --list
```

---

## Dependensi Python untuk Skrip Eksekutor

Skrip di dalam masing-masing skill memakai Python 3.10+:

```bash
pip install -r skills/laporan-praktik-docx/requirements.txt
pip install -r skills/presentasi-antislop-pptx/requirements.txt
pip install -r skills/spreadsheet-data-audit/requirements.txt
```

*(Opsional untuk Visual QA slide grid `thumbnail.py`)*: Pasang **LibreOffice (`soffice`)** dan **Poppler (`pdftoppm`)** ke `PATH`.

---

## Alur Kerja Wajib Agent (Confirm-Before-Build)

Setiap kali skill dipicu, agent akan menjalankan 4 fase berikut:
1. **Scan Bukti Lokal:** Memeriksa folder proyek (`data/`, `screenshots/`, `logs/`, `CHANGE_LOG.md`, panduan/jobsheet).
2. **Konfirmasi Style & Data ke User:** Menampilkan ringkasan preset gaya, metadata cover/tema, daftar sumber data yang ditemukan, dan data apa saja yang masih `[VERIFY]` atau `[SIMULATED]` sebelum mengeksekusi file.
3. **Build Deterministik:** Menjalankan `build_docx.py`, `build_pptx_from_spec.py`, atau `build_xlsx_from_spec.py`.
4. **QA Otomatis:** Menjalankan `metrik.py` (anti-slop Indonesia), `validate_ooxml.py`, `slide_text.py`, dan `audit_xlsx.py`.

---

## Lisensi & Atribusi

Dirilis di bawah lisensi [MIT](LICENSE).
Sebagian kaidah diagnostik Bahasa Indonesia pada `metrik.py` mengadaptasi karya berlisensi MIT dari `humanizer-indonesia` (Pribadi Mumpuni Adhi, 2026), dipadukan dengan pola validasi OOXML dan tata kelola bukti empiris dari alur kerja proyek akademik & praktikum.

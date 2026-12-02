<div align="center">

<img src="docs/assets/forma-banner.svg" alt="forma-skills Banner" width="100%"/>

<br/><br/>

[![License: MIT](https://img.shields.io/badge/License-MIT-10B981.svg?style=flat-square)](LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Standard-Agent%20Skills-1F4E8C.svg?style=flat-square)](https://agentskills.io)
[![Zero Fabrication](https://img.shields.io/badge/Data%20Policy-Zero%20Fabrication-0F766E.svg?style=flat-square)](#-alur-confirm-first--evidence-first)
[![Humanizer ID](https://img.shields.io/badge/Humanizer%20ID-metrik.py%209%2F9-2563EB.svg?style=flat-square)](#-before-vs-after)
[![LaTeX & Flowchart](https://img.shields.io/badge/Engine-LaTeX%20%2B%20300DPI%20Flowchart-7C3AED.svg?style=flat-square)](#-flowchart-300-dpi--latex-support)

**Bukan sekadar pemoles tampilan. `forma-skills` memastikan isi laporan, presentasi, dan spreadsheet Anda akurat terhadap data lapangan, patuh pada kaidah penulisan akademik/ilmiah, dan sesuai template asli Anda.**

[Install via NPX](#-cara-install-1-baris) • [Mode Clone Template](#-mode-clone-exact--mode-global) • [Before vs After](#-before-vs-after) • [Flowchart & LaTeX](#-flowchart-300-dpi--latex-support) • [Showcase Nyata](#-showcase-hasil-nyata)

</div>

---

## Mengapa `forma-skills` Berbeda?

Banyak orang mengira skill dokumen hanya merapikan margin dan warna. Padahal, masalah terberat dokumen buatan AI ada pada **isi dan keakuratan**:
1. **Halusinasi & Fabrikasi Data:** AI sering mengarang angka pengujian, kutipan, atau nama tokoh ketika konteks proyek belum lengkap.
2. **Penulisan AI-Slop & Tidak Sesuai Kaidah:** Bahasa kaku penuh *em-dash* (`—`), kalimat terjemahan (*kalke*), klaim melebih-lebihkan bukti (*overclaiming*), dan struktur paragraf tidak koheren.
3. **PPTX Sesak & Tanpa Alur:** Slide dipenuhi dinding teks 10 pt, garis aksen dekoratif di bawah judul, tanpa bukti visual, dan melenceng dari isi materi/laporan.
4. **DOCX & Template Berantakan:** Heading palsu (teks bold biasa), bullet berubah kotak (`□`), tabel terpotong di tengah halaman, dan mengabaikan kop surat/template kampus atau kantor user.

`forma-skills` menggabungkan kekuatan **`humanizer-indonesia`** (uji metrik + uji kalke + kalibrasi suara), **`academic-paper` & `nature-writing`** (rantai klaim-bukti, modalitas ilmiah, LaTeX), serta **skrip generator OOXML deterministik** dengan **Gerbang Konfirmasi Wajib ke User** sebelum satu file pun dibangun.

---

## 📦 Paket Skill (`forma-*`)

| Slash Command | Skill | Fokus & Kemampuan Utama |
|---|---|---|
| `/forma-docx` | [`forma-docx`](skills/forma-docx/SKILL.md) | **Clone Template `.docx` Exact** (`clone_docx.py`), Mode UNY (`4-4-3-3`), Mode Umum, **Flowchart ISO 5807 300-DPI** (`render_flowchart.py`), rumus & ekspor **LaTeX `.tex`** (`build_latex.py`), bingkai screenshot, tabel DXA `cantSplit` + `tblHeader`, & validator OOXML. |
| `/forma-pptx` | [`forma-pptx`](skills/forma-pptx/SKILL.md) | *Light Studio Minimalist* `.pptx`, disiplin 1 pesan per slide (maks 3-4 bullet ringkas), adaptasi template `.pptx`/`.potx` (`inspect_template.py`), **Transisi (`fade`/`push`/`wipe`/`morph`) & Animasi Bertahap OOXML Lintas OS** (`apply_animations.py`), native charts, *smart-crop*, `slide_text.py`, & `thumbnail.py`. |
| `/forma-xlsx` | [`forma-xlsx`](skills/forma-xlsx/SKILL.md) | Workbook analitik *Parameter Box -> Tabel Formula -> Blok Asumsi*, 100% rumus aktif (`=SUM`, `=AVERAGE`, `=IF`), adaptasi `.xlsx` referensi, & `audit_xlsx.py`. |
| `/forma-audit` | [`forma-audit`](skills/forma-audit/SKILL.md) | Gerbang Konfirmasi Wajib (Style + Data), *Zero-Fabrication*, pelabelan bukti (`[FACT]`/`[OBSERVATION]`/`[VERIFY]`), alur lengkap `humanizer-indonesia` (`metrik.py` + Uji Kalke 5b), & rigor akademik. |

---

## ⚡ Cara Install (1 Baris)

### Opsi 1 — Vercel Skills CLI (`npx skills`) — Direkomendasikan
```bash
npx skills add anothersunrisee/forma-skills -g -y
```

### Opsi 2 — Langsung via `npx` dari GitHub
```bash
# Install global ke ~/.agents/skills/ (dan ~/.gemini/config/skills/ bila ada)
npx github:anothersunrisee/forma-skills

# Install lokal ke folder proyek aktif (./.agents/skills/)
npx github:anothersunrisee/forma-skills --local
```

### Dependensi Python
```bash
pip install -r skills/forma-docx/requirements.txt
pip install -r skills/forma-pptx/requirements.txt
pip install -r skills/forma-xlsx/requirements.txt
```

---

## 🧬 Mode Clone Exact & Mode Global

`forma-skills` bisa dipakai oleh siapa saja (UNY, kampus lain, peneliti, maupun tim korporat):

| Mode | Cara Kerja | Kapan Dipakai |
|---|---|---|
| **1. Mode Clone Template (`.docx`)** | User menyiapkan file `.docx` acuan. Agent menjalankan `clone_docx.py --analyze`, **meminta konfirmasi user** soal cover/kop surat/heading yang dipertahankan, lalu menyuntikkan naskah baru ke dalam kloningan `.docx` asli (`--keep-cover`). | Anda punya template skripsi/laporan resmi kampus atau kop surat kantor yang tidak boleh meleset 1 milimeter pun. |
| **2. Mode UNY (`academic-uny` / `hybrid-navy`)** | A4 margin `4-4-3-3 cm`, `Times New Roman 12 pt`, Cover + Logo, APA *hanging indent*, dan tabel Navy + bingkai bukti (`hybrid-navy`). | Laporan praktikum, jobsheet, atau proposal UNY. |
| **3. Mode Umum & BYOT (`modern-clean` / `inspect_template.py`)** | Preset modern bersih (`Calibri`, margin `2.5 cm`, palet *Light Studio*), atau ekstrak otomatis gaya dari `.docx`/`.pptx`/`.xlsx` referensi Anda. | Laporan kerja, presentasi produk, & riset umum. |

---

## 🔍 Before vs After

<table>
  <thead>
    <tr>
      <th width="50%">❌ Before (Tanpa Skill — Output AI Mentah)</th>
      <th width="50%">✅ After (Dengan <code>forma-skills</code>)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center">
        <img src="docs/assets/before-docx.png" alt="Before DOCX" width="100%"/>
        <br/><sub><b>DOCX Before:</b> Heading palsu, bullet <code>□</code>, <em>em-dash</em>, angka tebakan tanpa sumber, lebar kolom acak, dan markdown bocor.</sub>
      </td>
      <td align="center">
        <img src="docs/assets/after-docx.png" alt="After DOCX" width="100%"/>
        <br/><sub><b>DOCX After:</b> Tabel Navy DXA anti-pecah, lolos <code>metrik.py</code> 9/9, margin &amp; daftar berjenjang presisi, serta data terverifikasi.</sub>
      </td>
    </tr>
    <tr>
      <td align="center">
        <img src="docs/assets/before-pptx.jpg" alt="Before PPTX" width="100%"/>
        <br/><sub><b>PPTX Before:</b> Latar krem default, <em>edge-stripe</em> &amp; garis bawah judul AI-slop, dinding teks sesak tanpa bukti visual.</sub>
      </td>
      <td align="center">
        <img src="docs/assets/after-pptx.jpg" alt="After PPTX" width="100%"/>
        <br/><sub><b>PPTX After:</b> <em>Light Studio Minimalist</em> bersih, 1 pesan inti per slide, grafik native, dan poin berbasis bukti nyata.</sub>
      </td>
    </tr>
  </tbody>
</table>

### Perbandingan Detail: Sebelum vs Sesudah Pakai `forma-skills`

| Aspek | ❌ Before (AI Mentah Tanpa Skill) | ✅ After (Dengan `forma-skills`) |
|---|---|---|
| **Struktur & Heading DOCX** | Memakai teks bold biasa sehingga Navigation Pane & Daftar Isi kosong; margin & spasi acak; bullet berubah jadi kotak `□`. | Memakai `Heading 1..4` asli (`outlineLvl` + `keep_with_next`), bullet Unicode solid dengan tab stop presisi, atau kloning persis template user (`clone_docx.py`). |
| **Tabel & Gambar DOCX** | Baris tabel terpotong di tengah kalimat saat ganti halaman; diagram Mermaid mentah sering kotak sempit/buram. | `cantSplit` + `tblHeader` berulang tiap halaman, lebar kolom DXA anti-pecah kata, diagram high-DPI 300 DPI (`render_flowchart.py`), & screenshot terbingkai + `Analisis.`. |
| **Isi & Kaidah Prosa** | Penuh *em-dash* (`—`), kalimat terjemahan kaku (*"Tulisan ini membahas..."*), angka ditebak tanpa sumber, & klaim berlebihan. | Disaring `forma-audit`: lolos 9/9 metrik `metrik.py`, bebas *kalke*, klaim terkalibrasi sesuai bukti primer (`[FACT]`/`[VERIFY]`), dan dikonfirmasi user sebelum build. |
| **Desain & Materi PPTX** | Dinding teks sesak 40+ kata per poin, garis aksen di bawah judul, *edge-stripe* dekoratif, dan isi slide melenceng dari materi laporan. | **1 pesan inti per slide** (maks 3-4 bullet @ 12-16 kata), detail bicara masuk Speaker Notes, *Light Studio* tanpa *accent bar*, native charts, & inspeksi visual `slide_grid.jpg`. |
| **Rumus & Spreadsheet** | Total dan status di-hardcode angka mati di Excel; rumus matematika di Word berantakan. | **100% formula aktif** diaudit `audit_xlsx.py` (`0` error `#REF!`/`#VALUE!`), serta konversi LaTeX ke simbol matematika rapi atau ekspor penuh ke `.tex`. |

---

## 📐 Flowchart ISO 5807 300-DPI & LaTeX Support

Tidak lagi bergantung pada Mermaid mentah yang sering meluber atau sekadar kotak seragam: blok ````flowchart` JSON dirender langsung oleh `render_flowchart.py` (2x *supersampled* ke 300 DPI) dengan **simbol flowchart standar ISO 5807** — kapsul **Terminator**, jajaran genjang **Input/Output**, persegi panjang **Process**, belah ketupat **Decision** lengkap dengan *loop* `Tidak -> Revisi`, gelombang **Document**, silinder **Database**, dan **Subprocess** — serta mendukung ekspor ke **DOCX** maupun **LaTeX `.tex`** (`build_latex.py`).

<div align="center">
<img src="docs/assets/flowchart-showcase.png" alt="300 DPI Flowchart Showcase" width="92%"/>
</div>

---

## 🖼️ Showcase Hasil Nyata

<div align="center">
<img src="docs/assets/docx-showcase.jpg" alt="Forma DOCX Showcase" width="100%"/>
<br/><br/>
<img src="docs/assets/pptx-showcase.jpg" alt="Forma PPTX Showcase Grid" width="100%"/>
</div>

---

## Lisensi & Atribusi

Dirilis di bawah [MIT License](LICENSE).
Menggabungkan standar terbuka [Agent Skills](https://agentskills.io), adaptasi diagnostik Bahasa Indonesia berlisensi MIT dari `humanizer-indonesia` (Pribadi Mumpuni Adhi, 2026), kaidah penulisan akademik/ilmiah, dan generator OOXML deterministik.

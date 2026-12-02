# DOCX OOXML Engineering Gotchas

Ringkasan kendala teknis Microsoft Word OOXML yang wajib dicegah oleh builder:

1. **Urutan Elemen `<w:tblPr>` Ketat:** ISO/IEC 29500 mewajibkan urutan tepat: `tblW -> jc -> tblBorders -> tblLayout -> tblCellMar -> tblLook`. Urutan acak membuat Word menandai dokumen rusak atau mengabaikan margin sel.
2. **Dual Table Widths (DXA):** Selalu set `<w:tblGrid><w:gridCol w:w="..."/></w:tblGrid>` DAN `<w:tcW w:w="..." w:type="dxa"/>` pada setiap sel. Jangan pakai persentase karena rusak di Google Docs/LibreOffice.
3. **Shading Pakai `CLEAR`, Bukan `SOLID`:** `<w:shd w:val="clear" w:color="auto" w:fill="1F4E79"/>`. Nilai `solid` merender latar hitam pekat.
4. **Header Tabel Berulang & Anti-Orphan:** Header row memakai `<w:tblHeader/>` dan setiap row memakai `<w:cantSplit/>` agar baris tabel tidak terpotong di tengah kalimat saat pindah halaman.
5. **Solid Bullet `\u2022` dengan Font Teks:** Jangan gunakan font `Symbol` untuk bullet karena pada beberapa sistem Windows/Linux berubah menjadi kotak (`□`). Pakai `\u2022` dalam `Times New Roman` atau `Calibri` dengan tab stop & hanging indent eksplisit.
6. **Heading Asli Word + `keep_with_next`:** Setiap heading harus memakai style bawaan `Heading 1..4` dengan `outlineLvl` (0..3) dan `keep_with_next = True` agar muncul di Navigation Pane / TOC dan tidak tertinggal sendirian di dasar halaman.
7. **Cover Terpisah (`different_first_page_header_footer`):** Halaman 1 tidak menampilkan nomor halaman; footer `Halaman X` mulai tampil di halaman 2+.
8. **Gambar Rasio Tinggi Ekstrem:** Diagram Mermaid vertikal tinggi dipecah per celah kosong (`split_tall_diagrams.py`) sebelum disisipkan agar tidak mengecil tak terbaca atau meluap keluar margin halaman.

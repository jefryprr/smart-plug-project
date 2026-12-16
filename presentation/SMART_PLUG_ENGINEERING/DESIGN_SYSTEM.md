# Design System — Academic Presentation

## Arah desain

Presentasi ini dibuat seperti paper yang dipindahkan ke layar, bukan seperti deck pemasaran.
Isi utama adalah gambar teknik, tabel, dan keterangan singkat. Tidak ada kartu, chip, ikon,
gradien, atau bayangan.

Keputusan yang diambil:

- tiga warna saja;
- judul serif, isi sans-serif;
- tabel gaya booktabs;
- gambar tanpa bingkai;
- satu aksen navy untuk penanda struktural.

## Warna

| Peran | Hex | Pemakaian |
|---|---|---|
| Paper | `#FFFFFF` | Latar seluruh slide |
| Ink | `#141414` | Teks utama, garis tabel, judul |
| Accent | `#1F3A5F` | Label bagian, nomor gambar, kolom teknis, nomor halaman |

Dua abu-abu yang muncul adalah tint dari ink, bukan warna keempat:

| Tint | Hex | Pemakaian |
|---|---|---|
| Muted | `#555555` | Keterangan, sumber, teks sekunder |
| Rule | `#C9C9C9` | Garis pemisah dan garis tabel tipis |

Tidak ada hijau, amber, cyan, atau merah. Status PASS dan HOLD ditulis sebagai kata,
bukan sebagai warna. Dengan begitu, status tetap terbaca oleh pembaca dengan buta warna
dan tidak bergantung pada warna semata.

## Tipografi

| Peran | Font | Ukuran |
|---|---|---|
| Judul slide | Georgia | 26 pt |
| Judul cover | Georgia | 42 pt |
| Subjudul / lead | Georgia Italic | 12 pt (cover 16 pt) |
| Isi | Segoe UI | 9–10 pt |
| Nilai teknis | Consolas | 7–9 pt |
| Label bagian | Segoe UI | 8 pt, spacing 1,1 |
| Sumber / catatan | Segoe UI | 7,5–8,5 pt |
| Footer | Segoe UI / Georgia | 7 pt / 8 pt |

Georgia memberi kesan dokumen akademik. Segoe UI menjaga keterbacaan pada proyektor.
Consolas memisahkan nama sinyal, GPIO, dan net dari kalimat biasa.

## Kanvas dan grid

| Token | Nilai |
|---|---|
| Ukuran | 13,333 × 7,5 in (16:9) |
| Margin kiri/kanan | 0,85 in |
| Lebar konten | 11,63 in |
| Eyebrow | 0,52 in |
| Judul | 0,76 in |
| Lead | 1,26 in |
| Garis header | 1,62 in |
| Footer | 7,12 in |

Tidak ada slide master PowerPoint. Setiap slide dibangun dari primitif yang sama:
`header`, `footer`, `caption`, `booktabs`, dan `picture`.

## Komponen

- **Header**: label bagian 8 pt navy, judul Georgia 26 pt, lead Georgia italic 12 pt,
  lalu garis 0,6 pt.
- **Gambar**: tanpa bingkai dan tanpa latar; hanya caption di bawah.
- **Caption**: `Gambar N.` dalam Segoe UI 8 pt bold navy, diikuti deskripsi 8 pt muted.
- **Tabel**: booktabs. Garis atas 1 pt, garis bawah header 0,6 pt, garis bawah tabel 1 pt.
  Tidak ada garis vertikal dan tidak ada isian sel. Header 8,2 pt bold; isi 9 pt.
- **Catatan**: paragraf biasa, bukan daftar bernomor. Catatan yang belum terselesaikan
  ditulis miring.
- **Footer**: nama proyek di kiri, nama mata kuliah di kanan, nomor halaman Georgia di ujung.

## Perlakuan aset teknik

1. Diagram blok dan flowchart memakai PNG 300 dpi dari folder `HASIL/VISIO`.
2. Skematik EasyEDA dirender dari PDF vektor pada 400–450 dpi, lalu dipotong per blok.
3. Grid kanvas EasyEDA yang tipis dihilangkan dengan threshold. Garis, teks, simbol, dan pin
   dipertahankan.
4. Whitespace antar-blok dirapatkan, tetapi urutan cluster dan label tidak diubah.
5. Skematik tidak diberi bingkai atau latar abu-abu. Latar putih menyatu dengan paper.
6. Tidak ada gambar AI, stock photo, atau render perangkat fiktif.

## Alasan desain

- Tiga warna mengurangi gangguan visual. Perhatian tetap pada garis skematik dan angka.
- Judul serif dan tabel booktabs mengikuti kebiasaan publikasi akademik.
- Tanpa warna status, pembaca harus membaca kata `HOLD` atau `SELESAI`. Ini lebih aman
  daripada mengandalkan hijau dan merah.
- Tanpa kartu dan bayangan, slide tidak terlihat seperti template kantor.
- Ruang putih yang lebar memberi tempat untuk gambar dan memudahkan pembaca mengikuti
  satu gagasan per slide.

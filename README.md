# sscasn2026

Peta penempatan formasi CASN 2026 (SSCASN): 30.695 formasi, warna per provinsi dan titik per kabupaten/kota, lengkap dengan filter dan detail tiap formasi.

**Buka:** `index.html` langsung di browser. Satu file, tanpa server. Peta dasar butuh internet, sedangkan batas wilayah, titik, dan filter tetap jalan offline.

## Fitur
- Warna provinsi = total kebutuhan. Titik oranye = kebutuhan per kab/kota. Klik provinsi/titik untuk memfilter.
- Filter: jenis pengadaan, jenis formasi, instansi, jenjang pendidikan, penghasilan, kualifikasi pendidikan (cari dan pilih lebih dari satu prodi), jabatan/unit/lokasi, provinsi, kab/kota, tingkat lokasi, dan PDDIKTI dosen belum PNS (muncul saat jenjang S-2 dipilih).
- Kartu formasi menampilkan jumlah kualifikasi pendidikan. Klik kartu untuk melihat detail lengkap (kualifikasi, uraian tugas, persyaratan).

- Persaingan instansi: pelamar per kursi tiap instansi (data BKN hingga 18 Des 2026 09.00 WIB via detik.com, `data/pelamar_per_instansi.csv`), tampil di kartu/detail, bisa difilter dan dipakai untuk mengurutkan. Ini rata-rata instansi; jumlah pelamar per formasi tidak dipublikasikan.
- Counter pengunjung via [Abacus](https://abacus.jasoncameron.dev) (gratis, tanpa akun). Dihitung sekali per sesi browser; membuka file lokal tidak menambah hitungan.

## Penentuan lokasi
Kab/kota ditebak dari teks `lokasi_formasi` ("KAB. X", nama kota, kampus, RSUD, POLDA, taman nasional, dll.):
- Kantor tingkat provinsi → ibu kota provinsi.
- Tanpa nama daerah → **pusat**, ditaruh di Jakarta Pusat.
- Hanya menyebut wilayah/regional (Kanwil, "Wilayah Maluku Papua", "UPT … 1") → **tak spesifik**, tampil di daftar tetapi tidak digambar di peta.
- Titik kab/kota = rata-rata centroid desa/kelurahan.

Pencocokan berbasis teks, jadi bisa ada lokasi yang keliru.

## Build ulang
```bash
python3 build.py
```
Butuh Python 3 saja (tanpa library tambahan). Isi folder:
- `build.py`: pemetaan lokasi + menyusun `index.html`.
- `template.html`: halaman (Leaflet + filter).
- `data/formasi_sscasn_2026.csv`: seluruh formasi SSCASN 2026.
- `data/formasi_cpns_2026_sesuai_ijazah.csv`: sumber hasil cek PDDIKTI: jumlah dosen prodi yang terindikasi belum PNS, khusus formasi S-2).
- `data/gis/`: batas 38 provinsi, centroid desa/kelurahan, indeks kab/kota.
- `vendor/leaflet/`: Leaflet 1.9.4 (lisensi BSD-2, lihat `vendor/leaflet/LICENSE`).

## Deploy (Vercel)
Import repo ini di Vercel tanpa build command atau framework (Other/static). `.vercelignore` membuat hanya `index.html` (dan README) yang di-deploy. Setelah data berubah, jalankan `python3 build.py`, lalu commit `index.html`.

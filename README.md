# WebGIS Django: UMKM Depok, Pariwisata Pesisir Bali, dan Dashboard Analisis

Praktikum WebGIS memakai Django dan PostgreSQL. Isinya tiga bagian:

- **Wilayah Indonesia**: provinsi, kabupaten/kota, dan kecamatan.
- **UMKM Coffee Shop Kota Depok**: 214 titik dengan rating, review, harga, franchise, order online, dan klaster hasil K-Means.
- **Pariwisata Pesisir Bali**: pantai, akomodasi, dan transportasi.

Tiap bagian punya halaman dashboard (grafik, peta Leaflet, tabel) dan menu kelola data di Django Admin.

## Halaman

| Alamat | Isi |
|---|---|
| `/dashboard/` | Dashboard wilayah Indonesia |
| `/dashboard/umkm/` | Dashboard UMKM coffee shop Depok |
| `/dashboard/bali/` | Dashboard pesisir Bali |
| `/petabali/` | Peta penuh pantai, akomodasi, dan transportasi Bali |
| `/admin/` | Kelola data (CRUD) |

## Kebutuhan

- Python 3.10 atau lebih baru
- PostgreSQL dan pgAdmin4
- Koneksi internet (Leaflet, Chart.js, Tailwind, dan peta dimuat dari CDN)

## Cara menjalankan

1. **Clone dan siapkan environment**
   ```powershell
   git clone https://github.com/kholi-lah/projectSIG.git
   cd projectSIG
   python -m venv venv
   venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Buat database kosong** bernama `webgis_db` di pgAdmin4 (milikmu sendiri).

3. **Atur koneksi database.** Salin `webumkm/local_settings.example.py` menjadi `webumkm/local_settings.py`, lalu isi `PASSWORD` dengan password PostgreSQL di komputermu. Setiap orang memakai password sendiri; file ini tidak ikut ke GitHub.

4. **Isi data wilayah** (provinces, regencies, districts) dari sumber data wilayah yang dipakai di praktikum:
   `TODO: tulis link repo wilayah-indonesia yang kamu pakai di sini`
   Jalankan file SQL-nya di Query Tool pada `webgis_db`. Kalau file itu berisi `CREATE TABLE`, jalankan dulu sebelum migrasi, lalu pakai `python manage.py migrate --fake-initial` pada langkah 5.

5. **Buat tabel**
   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Isi data praktikum.** Di Query Tool pada `webgis_db`, jalankan berurutan:
   1. `data/bali.sql`
   2. `data/umkm_depok.sql`

   Kedua file aman dijalankan ulang dan sudah menambahkan baris wilayah yang dibutuhkan (Bali dan Kota Depok) kalau belum ada.

7. **Jalankan server**
   ```powershell
   python manage.py runserver
   ```
   Buka `http://127.0.0.1:8000/dashboard/`.

## Struktur singkat

```
dashboard_analisis/   dashboard (view, API JSON, template, JS)
petaindonesia/        model, admin, dan halaman peta
gempabumi/            app praktikum gempa bumi
data/                 SQL data praktikum (Bali dan UMKM Depok)
webumkm/              pengaturan project
```

## Catatan data

- **UMKM Depok** berasal dari form pengumpulan data kelas. Data dibersihkan (format koordinat, rating, dan review diperbaiki, duplikat digabung). Baris yang koordinat atau ratingnya tidak bisa dipulihkan tidak dimasukkan.
- **Klaster** memakai K-Means (k = 4) dengan fitur rating, log jumlah review, kategori harga, dan lokasi jalan. Struktur klaster tergolong lemah sampai sedang (silhouette 0,28), karena rating hampir seragam.
- **Akomodasi Bali** adalah data contoh (fiktif), dan koordinat pantai berupa perkiraan.

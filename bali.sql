-- ============================================================
-- Data WebGIS Pariwisata Pesisir Bali (transportasi, pantai, akomodasi)
-- Jalankan SETELAH: python manage.py migrate
-- Aman dijalankan ulang: baris dengan id yang sama DIPERBARUI.
--
-- SUMBER DATA
--   * Nama tempat, alamat, koordinat (latitude/longitude), nomor telepon,
--     rating dan jumlah ulasan: Google Maps (Places), diambil 20 Desember 2026.
--   * nearest_transportation_id, nearest_beach_id, jarak_ke_pantai_m:
--     DIHITUNG dari koordinat (jarak garis lurus, rumus haversine) terhadap
--     titik-titik pada berkas ini. Bukan jarak tempuh.
--   * kategori pantai (selancar, sunrise, dst.): klasifikasi penulis.
--   * Tidak tersedia di Google Maps, sehingga diisi nilai kosong:
--     operator, fasilitas, bintang (NULL). Nilai 0 pada tiket_masuk dan
--     harga_per_malam berarti TIDAK DIKETAHUI, bukan gratis.
-- Kode kabkota Bali: 5101 Jembrana, 5102 Tabanan, 5103 Badung, 5104 Gianyar,
--   5105 Klungkung, 5106 Bangli, 5107 Karangasem, 5108 Buleleng, 5171 Denpasar
-- ============================================================

-- 0) Pra-syarat wilayah (dilewati jika sudah ada dari impor data wilayah)
INSERT INTO provinces (id, name, alt_name, latitude, longitude)
VALUES (51, 'BALI', '', 0, 0)
ON CONFLICT (id) DO NOTHING;

INSERT INTO regencies (id, province_id, name, alt_name, latitude, longitude) VALUES
  (5101, 51, 'JEMBRANA',   '', 0, 0),
  (5102, 51, 'TABANAN',    '', 0, 0),
  (5103, 51, 'BADUNG',     '', 0, 0),
  (5104, 51, 'GIANYAR',    '', 0, 0),
  (5105, 51, 'KLUNGKUNG',  '', 0, 0),
  (5106, 51, 'BANGLI',     '', 0, 0),
  (5107, 51, 'KARANGASEM', '', 0, 0),
  (5108, 51, 'BULELENG',   '', 0, 0),
  (5171, 51, 'DENPASAR',   '', 0, 0)
ON CONFLICT (id) DO NOTHING;

-- 1) TRANSPORTASI (dulu, karena dirujuk oleh tabel beaches)
INSERT INTO transportations (id, regency_id, name, jenis, operator, alamat, latitude, longitude) VALUES
(1, 5103, 'Bandara Internasional I Gusti Ngurah Rai', 'bandara', '', 'Jl. Airport Ngurah Rai, Tuban, Kec. Kuta Sel., Kabupaten Badung, Bali 80361', -8.7469933, 115.1681655),
(2, 5171, 'Pelabuhan Benoa', 'pelabuhan', '', 'Jl. Raya Pelabuhan Benoa, Pedungan, Denpasar Selatan, Kota Denpasar, Bali', -8.7370395, 115.2110971),
(3, 5107, 'Pelabuhan Padang Bai', 'pelabuhan', '', 'Jl. Pelabuhan Padang Bai, Kabupaten Karangasem, Bali 80871', -8.5334509, 115.5080811),
(4, 5101, 'Pelabuhan Gilimanuk', 'pelabuhan', '', 'Gilimanuk - Cekik, Gilimanuk, Kec. Melaya, Kabupaten Jembrana, Bali 82252', -8.1620665, 114.4369056),
(5, 5171, 'Terminal Ubung', 'terminal', '', 'Jl. HOS Cokroaminoto, Ubung, Kota Denpasar, Bali 80116', -8.6351840, 115.2061193)
ON CONFLICT (id) DO UPDATE SET regency_id=EXCLUDED.regency_id, name=EXCLUDED.name, jenis=EXCLUDED.jenis,
  operator=EXCLUDED.operator, alamat=EXCLUDED.alamat, latitude=EXCLUDED.latitude, longitude=EXCLUDED.longitude;

-- 2) PANTAI
INSERT INTO beaches (id, regency_id, nearest_transportation_id, name, kategori, deskripsi, fasilitas, tiket_masuk, latitude, longitude) VALUES
(1, 5103, 1, 'Pantai Kuta', 'selancar', 'Google Maps: rating 4,5 dari 43.101 ulasan', '', 0, -8.7184926, 115.1686322),
(2, 5171, 2, 'Pantai Sanur', 'sunrise', 'Google Maps: rating 4,5 dari 6.580 ulasan', '', 0, -8.7071782, 115.2626236),
(3, 5103, 1, 'Pantai Jimbaran', 'sunset', 'Google Maps: rating 4,4 dari 3.741 ulasan', '', 0, -8.7765946, 115.1663701),
(4, 5103, 2, 'Pantai Nusa Dua', 'keluarga', 'Google Maps: rating 4,5 dari 1.690 ulasan', '', 0, -8.7957616, 115.2328213),
(5, 5108, 5, 'Pantai Lovina', 'snorkeling', 'Lokasi Google Maps: Lovina Beach, Anturan, Buleleng', '', 0, -8.1606090, 115.0299151),
(6, 5107, 3, 'Pantai Amed', 'snorkeling', 'Google Maps: rating 4,5 dari 2.087 ulasan', '', 0, -8.3354249, 115.6576354)
ON CONFLICT (id) DO UPDATE SET regency_id=EXCLUDED.regency_id, nearest_transportation_id=EXCLUDED.nearest_transportation_id,
  name=EXCLUDED.name, kategori=EXCLUDED.kategori, deskripsi=EXCLUDED.deskripsi, fasilitas=EXCLUDED.fasilitas,
  tiket_masuk=EXCLUDED.tiket_masuk, latitude=EXCLUDED.latitude, longitude=EXCLUDED.longitude;

-- 3) AKOMODASI
INSERT INTO accommodations (id, regency_id, nearest_beach_id, name, jenis, bintang, harga_per_malam, jarak_ke_pantai_m, kontak, latitude, longitude) VALUES
(1, 5103, 1, 'The Kuta Beach Heritage Hotel Bali', 'hotel', NULL, 0, 267, '+62 361 3007080', -8.7205919, 115.1698035),
(2, 5171, 2, 'Sanora Villa Sanur', 'villa', NULL, 0, 1209, '+62 822-1173-8877', -8.6969597, 115.2588570),
(3, 5103, 3, 'InterContinental Bali Resort', 'resort', NULL, 0, 305, '+62 361 701888', -8.7792255, 115.1671608),
(4, 5108, 5, 'Villa Casa Shanti', 'villa', NULL, 0, 122, '', -8.1595602, 115.0295944),
(5, 5107, 6, 'Pelangi Beach Homestay', 'homestay', NULL, 0, 908, '', -8.3351498, 115.6493836)
ON CONFLICT (id) DO UPDATE SET regency_id=EXCLUDED.regency_id, nearest_beach_id=EXCLUDED.nearest_beach_id,
  name=EXCLUDED.name, jenis=EXCLUDED.jenis, bintang=EXCLUDED.bintang, harga_per_malam=EXCLUDED.harga_per_malam,
  jarak_ke_pantai_m=EXCLUDED.jarak_ke_pantai_m, kontak=EXCLUDED.kontak, latitude=EXCLUDED.latitude, longitude=EXCLUDED.longitude;

-- Sinkronkan sequence auto-increment setelah insert manual
SELECT setval(pg_get_serial_sequence('transportations', 'id'), (SELECT MAX(id) FROM transportations));
SELECT setval(pg_get_serial_sequence('beaches',         'id'), (SELECT MAX(id) FROM beaches));
SELECT setval(pg_get_serial_sequence('accommodations',  'id'), (SELECT MAX(id) FROM accommodations));

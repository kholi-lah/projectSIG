-- ============================================================
-- Data contoh WebGIS Pariwisata Pesisir Bali (transportasi, pantai, akomodasi)
-- Jalankan SETELAH: python manage.py migrate
-- Aman dijalankan ulang (baris yang sudah ada dilewati).
-- Kode kabkota Bali: 5101 Jembrana, 5102 Tabanan, 5103 Badung, 5104 Gianyar,
--   5105 Klungkung, 5106 Bangli, 5107 Karangasem, 5108 Buleleng, 5171 Denpasar
-- CATATAN: koordinat bersifat perkiraan dan akomodasi adalah data contoh
-- (fiktif). Ganti dengan data OpenStreetMap/Google Maps untuk laporan final.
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
(1, 5103, 'Bandara Internasional I Gusti Ngurah Rai', 'bandara',   'Angkasa Pura Indonesia', 'Tuban, Kuta',          -8.7482, 115.1672),
(2, 5171, 'Pelabuhan Benoa',                          'pelabuhan', 'Pelindo',                'Benoa, Denpasar',      -8.7470, 115.2120),
(3, 5107, 'Pelabuhan Padangbai',                      'pelabuhan', 'ASDP',                   'Padangbai, Karangasem', -8.5280, 115.5090),
(4, 5101, 'Pelabuhan Gilimanuk',                      'pelabuhan', 'ASDP',                   'Gilimanuk, Jembrana',   -8.1670, 114.4400),
(5, 5171, 'Terminal Ubung',                           'terminal',  'Dishub Bali',            'Ubung, Denpasar',       -8.6270, 115.2050)
ON CONFLICT (id) DO NOTHING;

-- 2) PANTAI
INSERT INTO beaches (id, regency_id, nearest_transportation_id, name, kategori, deskripsi, fasilitas, tiket_masuk, latitude, longitude) VALUES
(1, 5103, 1, 'Pantai Kuta',         'selancar',   'Pantai ikonik untuk berselancar dan sunset', 'Parkir, toilet, penyewaan papan selancar', 0,     -8.7184, 115.1686),
(2, 5171, 2, 'Pantai Sanur',        'sunrise',    'Pantai tenang dengan pemandangan matahari terbit', 'Jalur sepeda, kafe, toilet',        0,     -8.6905, 115.2630),
(3, 5103, 1, 'Pantai Jimbaran',     'sunset',     'Terkenal dengan seafood di tepi pantai',     'Restoran, parkir',                  0,     -8.7913, 115.1613),
(4, 5103, 2, 'Pantai Nusa Dua',     'keluarga',   'Pantai berombak tenang di kawasan resort',   'Parkir, toilet, area bermain',      0,     -8.8007, 115.2310),
(5, 5108, 5, 'Pantai Lovina',       'snorkeling', 'Pantai utara dengan atraksi lumba-lumba',    'Perahu wisata, warung',             0,     -8.1608, 115.0242),
(6, 5107, 3, 'Pantai Amed',         'snorkeling', 'Spot diving dan snorkeling di timur Bali',   'Dive shop, homestay',               0,     -8.3480, 115.6560)
ON CONFLICT (id) DO NOTHING;

-- 3) AKOMODASI
INSERT INTO accommodations (id, regency_id, nearest_beach_id, name, jenis, bintang, harga_per_malam, jarak_ke_pantai_m, kontak, latitude, longitude) VALUES
(1, 5103, 1, 'Contoh Hotel Kuta',       'hotel',    4, 900000,  300, '-', -8.7200, 115.1700),
(2, 5171, 2, 'Contoh Villa Sanur',      'villa',    5, 2500000, 150, '-', -8.6920, 115.2610),
(3, 5103, 3, 'Contoh Resort Jimbaran',  'resort',   5, 3500000, 100, '-', -8.7930, 115.1630),
(4, 5108, 5, 'Contoh Homestay Lovina',  'homestay', NULL, 250000, 200, '-', -8.1620, 115.0260),
(5, 5107, 6, 'Contoh Homestay Amed',    'homestay', NULL, 300000, 120, '-', -8.3495, 115.6570)
ON CONFLICT (id) DO NOTHING;

-- Sinkronkan sequence auto-increment setelah insert manual
SELECT setval(pg_get_serial_sequence('transportations', 'id'), (SELECT MAX(id) FROM transportations));
SELECT setval(pg_get_serial_sequence('beaches',         'id'), (SELECT MAX(id) FROM beaches));
SELECT setval(pg_get_serial_sequence('accommodations',  'id'), (SELECT MAX(id) FROM accommodations));

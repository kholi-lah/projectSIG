from django.db import models

class Provinsi(models.Model):
    id = models.BigIntegerField(primary_key=True)
    name = models.CharField(max_length=255)
    alt_name = models.CharField(max_length=255, default='')
    latitude = models.FloatField(default=0)
    longitude = models.FloatField(default=0)

    class Meta:
        db_table = 'provinces'
        verbose_name = 'Provinsi'
        verbose_name_plural = 'Daftar Provinsi'

    def __str__(self):
        return self.name

class Kabkota(models.Model):
    id = models.BigIntegerField(primary_key=True)

    province = models.ForeignKey(
        Provinsi,
        on_delete=models.CASCADE,
        db_column='province_id',
        related_name='kabkota'
    )

    name = models.CharField(max_length=255)
    alt_name = models.CharField(max_length=255, default='')
    latitude = models.FloatField(default=0)
    longitude = models.FloatField(default=0)

    class Meta:
        db_table = 'regencies'
        verbose_name = 'Kabupaten/Kota'
        verbose_name_plural = 'Daftar Kabupaten/Kota'

    def __str__(self):
        return self.name

class Kecamatan(models.Model):
    id = models.BigIntegerField(primary_key=True)

    regency = models.ForeignKey(
        Kabkota,
        on_delete=models.CASCADE,
        db_column='regency_id',
        related_name='kecamatan'
    )

    name = models.CharField(max_length=255)
    alt_name = models.CharField(max_length=255, default='')
    latitude = models.FloatField(default=0)
    longitude = models.FloatField(default=0)

    class Meta:
        db_table = 'districts'
        verbose_name = 'Kecamatan'
        verbose_name_plural = 'Daftar Kecamatan'

    def __str__(self):
        return self.name


class KategoriUMKM(models.Model):
    id = models.AutoField(primary_key=True)
    nama = models.CharField(max_length=45)

    class Meta:
        db_table = 'kategori_umkm'
        verbose_name = 'Kategori UMKM'
        verbose_name_plural = 'Daftar Kategori UMKM'

    def __str__(self):
        return self.nama


class UMKM(models.Model):
    id = models.AutoField(primary_key=True)

    kecamatan = models.ForeignKey(
        Kecamatan,
        on_delete=models.CASCADE,
        db_column='kecamatan_id',
        related_name='umkm'
    )

    kategori_umkm = models.ForeignKey(
        KategoriUMKM,
        on_delete=models.CASCADE,
        db_column='kategori_umkm_id',
        related_name='umkm'
    )

    nama = models.CharField(max_length=100)
    latitude = models.FloatField(default=0)
    longitude = models.FloatField(default=0)
    rating = models.FloatField(default=0)
    jml_review = models.IntegerField(default=0)

    # Kode numerik; sesuaikan arti kodenya dengan dataset.
    kategori_harga = models.IntegerField(default=0)
    lokasi_jalan = models.IntegerField(default=0)
    afiliasi_franchise = models.CharField(max_length=100, blank=True, default='')
    bisa_order_online = models.BooleanField(default=False)
    
    # Hasil klastering (diisi dari analisis data, boleh kosong).
    klaster = models.IntegerField(null=True, blank=True)
    label_klaster = models.CharField(max_length=100, blank=True, default='')

    class Meta:
        db_table = 'umkm'
        verbose_name = 'UMKM'
        verbose_name_plural = 'Daftar UMKM'

    def __str__(self):
        return self.nama

class Transportasi(models.Model):
    class Jenis(models.TextChoices):
        BANDARA = 'bandara', 'Bandara'
        PELABUHAN = 'pelabuhan', 'Pelabuhan'
        TERMINAL = 'terminal', 'Terminal'
        HALTE = 'halte', 'Halte'

    kabkota = models.ForeignKey(
        Kabkota,
        on_delete=models.CASCADE,
        db_column='regency_id',
        related_name='transportasi'
    )
    name = models.CharField(max_length=255)
    jenis = models.CharField(max_length=20, choices=Jenis.choices)
    operator = models.CharField(max_length=255, blank=True, default='')
    alamat = models.CharField(max_length=255, blank=True, default='')
    latitude = models.FloatField(default=0)
    longitude = models.FloatField(default=0)

    class Meta:
        db_table = 'transportations'
        verbose_name = 'Transportasi'
        verbose_name_plural = 'Daftar Transportasi'

    def __str__(self):
        return f'{self.name} ({self.get_jenis_display()})'


class Pantai(models.Model):
    class Kategori(models.TextChoices):
        SELANCAR = 'selancar', 'Selancar'
        KELUARGA = 'keluarga', 'Keluarga'
        SUNSET = 'sunset', 'Sunset'
        SUNRISE = 'sunrise', 'Sunrise'
        SNORKELING = 'snorkeling', 'Snorkeling & Diving'

    kabkota = models.ForeignKey(
        Kabkota,
        on_delete=models.CASCADE,
        db_column='regency_id',
        related_name='pantai'
    )
    transportasi_terdekat = models.ForeignKey(
        Transportasi,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='nearest_transportation_id',
        related_name='pantai_terdekat'
    )
    name = models.CharField(max_length=255)
    kategori = models.CharField(max_length=20, choices=Kategori.choices)
    deskripsi = models.TextField(blank=True, default='')
    fasilitas = models.CharField(max_length=255, blank=True, default='')
    tiket_masuk = models.PositiveIntegerField(default=0)
    latitude = models.FloatField(default=0)
    longitude = models.FloatField(default=0)

    class Meta:
        db_table = 'beaches'
        verbose_name = 'Pantai'
        verbose_name_plural = 'Daftar Pantai'

    def __str__(self):
        return self.name


class Akomodasi(models.Model):
    class Jenis(models.TextChoices):
        HOTEL = 'hotel', 'Hotel'
        VILLA = 'villa', 'Villa'
        HOMESTAY = 'homestay', 'Homestay'
        RESORT = 'resort', 'Resort'

    kabkota = models.ForeignKey(
        Kabkota,
        on_delete=models.CASCADE,
        db_column='regency_id',
        related_name='akomodasi'
    )
    pantai_terdekat = models.ForeignKey(
        Pantai,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='nearest_beach_id',
        related_name='akomodasi_terdekat'
    )
    name = models.CharField(max_length=255)
    jenis = models.CharField(max_length=20, choices=Jenis.choices)
    bintang = models.PositiveSmallIntegerField(null=True, blank=True)
    harga_per_malam = models.PositiveIntegerField(default=0)
    jarak_ke_pantai_m = models.PositiveIntegerField(null=True, blank=True)
    kontak = models.CharField(max_length=100, blank=True, default='')
    latitude = models.FloatField(default=0)
    longitude = models.FloatField(default=0)

    class Meta:
        db_table = 'accommodations'
        verbose_name = 'Akomodasi'
        verbose_name_plural = 'Daftar Akomodasi'

    def __str__(self):
        return self.name
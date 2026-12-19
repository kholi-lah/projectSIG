from django.contrib import admin
from .models import (
    Provinsi, Kabkota, Kecamatan, KategoriUMKM, UMKM,
    Pantai, Akomodasi, Transportasi,
)

@admin.register(Provinsi)
class ProvinsiAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'alt_name', 'latitude', 'longitude')
    search_fields = ('name', 'alt_name')
    ordering = ('id',)

@admin.register(Kabkota)
class KabkotaAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'province')
    search_fields = ('name',)
    list_filter = ('province',)

@admin.register(Kecamatan)
class KecamatanAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'regency')
    search_fields = ('name',)
    list_filter = ('regency',)
    ordering = ('id',)

@admin.register(KategoriUMKM)
class KategoriUMKMAdmin(admin.ModelAdmin):
    list_display = ('id', 'nama')
    search_fields = ('nama',)

@admin.register(UMKM)
class UMKMAdmin(admin.ModelAdmin):
    list_display = ('id', 'nama', 'kecamatan', 'kategori_umkm',
                    'rating', 'jml_review', 'afiliasi_franchise',
                    'bisa_order_online', 'klaster', 'label_klaster')
    list_filter = ('kategori_umkm', 'klaster', 'bisa_order_online',
                   'afiliasi_franchise', 'kecamatan__regency')
    search_fields = ('nama', 'kecamatan__name')
    # Kecamatan jumlahnya ribuan; pakai kotak pencarian, bukan dropdown.
    autocomplete_fields = ('kecamatan',)

@admin.register(Transportasi)
class TransportasiAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'jenis', 'kabkota', 'operator')
    list_filter = ('jenis', 'kabkota')
    search_fields = ('name',)

@admin.register(Pantai)
class PantaiAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'kategori', 'kabkota', 'tiket_masuk')
    list_filter = ('kategori', 'kabkota')
    search_fields = ('name',)

@admin.register(Akomodasi)
class AkomodasiAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'jenis', 'bintang', 'kabkota', 'pantai_terdekat')
    list_filter = ('jenis', 'bintang', 'kabkota')
    search_fields = ('name',)
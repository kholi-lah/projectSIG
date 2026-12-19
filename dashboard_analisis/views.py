from django.db.models import Avg, Count, Sum
from django.http import JsonResponse
from django.shortcuts import render

from petaindonesia.models import (
    Provinsi, Kabkota, Kecamatan, KategoriUMKM, UMKM,
    Pantai, Akomodasi, Transportasi,
)
from .ibu_kota import IBU_KOTA_PROVINSI

BALI_PROVINCE_ID = 51   # kode wilayah Provinsi Bali
MAX_MARKER = 1000       # batas marker di peta
MAX_ROWS = 500          # batas baris tabel


def _int(request, key):
    """Ambil parameter GET sebagai integer; nilai tidak valid -> None."""
    try:
        return int(request.GET.get(key, ''))
    except (TypeError, ValueError):
        return None


def nama_ibu_kota(nama_provinsi):
    if not nama_provinsi:
        return 'BELUM TERSEDIA'
    ibu_kota = IBU_KOTA_PROVINSI.get(nama_provinsi.strip().upper())
    return ibu_kota.upper() if ibu_kota else 'BELUM TERSEDIA'


def _titik(queryset):
    """Hanya koordinat valid (bukan 0) yang dijadikan marker."""
    return queryset.exclude(latitude=0).exclude(longitude=0)


# ----------------------------------------------------------------
# Halaman
# ----------------------------------------------------------------
def wilayah(request):
    return render(request, 'dashboard_analisis/wilayah.html', {
        'active': 'wilayah',
        'provinces': Provinsi.objects.order_by('name'),
    })


def umkm(request):
    provinces = (
        Provinsi.objects.filter(kabkota__kecamatan__umkm__isnull=False)
        .distinct().order_by('name')
    )
    return render(request, 'dashboard_analisis/umkm.html', {
        'active': 'umkm',
        'provinces': provinces,
        'kategori_list': KategoriUMKM.objects.order_by('nama'),
        'klaster_list': (UMKM.objects.filter(klaster__isnull=False)
                         .values('klaster', 'label_klaster').distinct()
                         .order_by('klaster')),
    })


def bali(request):
    return render(request, 'dashboard_analisis/bali.html', {
        'active': 'bali',
        'kabkota_list': Kabkota.objects.filter(
            province_id=BALI_PROVINCE_ID).order_by('name'),
    })


# ----------------------------------------------------------------
# API bersama: daftar Kabupaten/Kota per Provinsi
# ----------------------------------------------------------------
def api_kabkota(request):
    province_id = _int(request, 'province_id')
    if province_id is None:
        return JsonResponse({'results': []})

    qs = Kabkota.objects.filter(province_id=province_id)
    if request.GET.get('scope') == 'umkm':
        qs = qs.filter(kecamatan__umkm__isnull=False).distinct()

    return JsonResponse({'results': list(qs.order_by('name').values('id', 'name'))})


# ----------------------------------------------------------------
# API Dashboard Wilayah (Praktikum 13)
# ----------------------------------------------------------------
def api_wilayah(request):
    province_id = _int(request, 'province_id')
    regency_id = _int(request, 'regency_id')

    selected_province = (
        Provinsi.objects.filter(pk=province_id).first() if province_id else None
    )
    selected_regency = None
    if regency_id:
        q = Kabkota.objects.all()
        if selected_province:
            q = q.filter(province=selected_province)
        selected_regency = q.filter(pk=regency_id).first()

    if selected_regency:
        summary = (1, 1, Kecamatan.objects.filter(regency=selected_regency).count())
    elif selected_province:
        summary = (
            1,
            Kabkota.objects.filter(province=selected_province).count(),
            Kecamatan.objects.filter(regency__province=selected_province).count(),
        )
    else:
        summary = (Provinsi.objects.count(), Kabkota.objects.count(),
                   Kecamatan.objects.count())

    if selected_regency:
        level = 'kecamatan'
        items = list(Kecamatan.objects.filter(regency=selected_regency)
                     .select_related('regency__province').order_by('name'))
        chart = {
            'title': f'10 Kecamatan di {selected_regency.name}',
            'labels': [i.name for i in items[:10]],
            'values': [1 for _ in items[:10]],
        }
        rows = [{'id': i.id, 'name': i.name, 'parent': i.regency.name,
                 'capital': nama_ibu_kota(i.regency.province.name),
                 'province': i.regency.province.name} for i in items]
        map_qs = Kecamatan.objects.filter(regency=selected_regency)
    elif selected_province:
        level = 'kabupaten_kota'
        items = list(Kabkota.objects.filter(province=selected_province)
                     .select_related('province').order_by('name'))
        top = (Kabkota.objects.filter(province=selected_province)
               .annotate(total=Count('kecamatan'))
               .order_by('-total', 'name')[:10])
        chart = {
            'title': ('10 Kabupaten/Kota dengan Kecamatan Terbanyak di '
                      f'{selected_province.name}'),
            'labels': [i.name for i in top],
            'values': [i.total for i in top],
        }
        rows = [{'id': i.id, 'name': i.name, 'parent': i.province.name,
                 'capital': nama_ibu_kota(i.province.name),
                 'province': i.province.name} for i in items]
        map_qs = Kabkota.objects.filter(province=selected_province)
    else:
        level = 'provinsi'
        items = list(Provinsi.objects.order_by('name'))
        top = (Provinsi.objects.annotate(total=Count('kabkota'))
               .order_by('-total', 'name')[:10])
        chart = {
            'title': '10 Provinsi dengan Kabupaten/Kota Terbanyak',
            'labels': [i.name for i in top],
            'values': [i.total for i in top],
        }
        rows = [{'id': i.id, 'name': i.name, 'parent': '-',
                 'capital': nama_ibu_kota(i.name), 'province': i.name}
                for i in items]
        map_qs = Provinsi.objects.all()

    map_points = [
        {'id': p.id, 'name': p.name, 'latitude': p.latitude,
         'longitude': p.longitude}
        for p in _titik(map_qs)
    ]

    return JsonResponse({
        'summary': {'provinces': summary[0], 'regencies': summary[1],
                    'districts': summary[2]},
        'chart': chart, 'level': level,
        'map_points': map_points, 'rows': rows,
    })


# ----------------------------------------------------------------
# API Dashboard UMKM
# ----------------------------------------------------------------
def api_umkm(request):
    province_id = _int(request, 'province_id')
    regency_id = _int(request, 'regency_id')
    kategori_id = _int(request, 'kategori_id')
    klaster = _int(request, 'klaster')

    qs = UMKM.objects.select_related(
        'kategori_umkm', 'kecamatan__regency__province')
    if province_id:
        qs = qs.filter(kecamatan__regency__province_id=province_id)
    if regency_id:
        qs = qs.filter(kecamatan__regency_id=regency_id)
    if kategori_id:
        qs = qs.filter(kategori_umkm_id=kategori_id)
    if klaster:
        qs = qs.filter(klaster=klaster)

    agg = qs.aggregate(total=Count('id'), rata=Avg('rating'),
                       review=Sum('jml_review'))
    per_kategori = (qs.values('kategori_umkm__nama')
                    .annotate(total=Count('id'))
                    .order_by('-total', 'kategori_umkm__nama'))
    per_klaster = (qs.filter(klaster__isnull=False)
                   .values('klaster', 'label_klaster')
                   .annotate(total=Count('id')).order_by('klaster'))
    per_franchise = (qs.exclude(afiliasi_franchise='')
                     .values('afiliasi_franchise')
                     .annotate(total=Count('id'))
                     .order_by('-total', 'afiliasi_franchise')[:8])
    online = qs.filter(bisa_order_online=True).count()
    per_kecamatan = (qs.values('kecamatan__name')
                     .annotate(total=Count('id'))
                     .order_by('-total', 'kecamatan__name')[:10])

    rows = [{
        'id': u.id, 'nama': u.nama, 'kategori': u.kategori_umkm.nama,
        'kecamatan': u.kecamatan.name,
        'kabkota': u.kecamatan.regency.name,
        'provinsi': u.kecamatan.regency.province.name,
        'rating': u.rating, 'review': u.jml_review,
        'franchise': u.afiliasi_franchise,
        'online': 'Ya' if u.bisa_order_online else 'Tidak',
        'klaster': u.label_klaster,
    } for u in qs.order_by('-rating', 'nama')[:MAX_ROWS]]

    points = [{
        'id': u.id, 'name': u.nama, 'kategori': u.kategori_umkm.nama,
        'rating': u.rating, 'review': u.jml_review,
        'kecamatan': u.kecamatan.name,
        'klaster_no': u.klaster, 'klaster': u.label_klaster,
        'latitude': u.latitude, 'longitude': u.longitude,
    } for u in _titik(qs)[:MAX_MARKER]]

    return JsonResponse({
        'summary': {
            'total': agg['total'] or 0,
            'rating': round(agg['rata'] or 0, 2),
            'review': agg['review'] or 0,
            'kategori': per_kategori.count(),
            'online': online,
        },
        'chart_kategori': {
            'labels': [i['kategori_umkm__nama'] for i in per_kategori],
            'values': [i['total'] for i in per_kategori],
        },
        'chart_klaster': {
            'labels': [f"{i['klaster']}. {i['label_klaster']}" for i in per_klaster],
            'values': [i['total'] for i in per_klaster],
        },
        'chart_franchise': {
            'labels': [i['afiliasi_franchise'] for i in per_franchise],
            'values': [i['total'] for i in per_franchise],
        },
        'chart_kecamatan': {
            'labels': [i['kecamatan__name'] for i in per_kecamatan],
            'values': [i['total'] for i in per_kecamatan],
        },
        'map_points': points, 'rows': rows,
    })


# ----------------------------------------------------------------
# API Dashboard Pariwisata Bali
# ----------------------------------------------------------------
def _hitung_per_pilihan(qs, field, choices):
    label = dict(choices)
    data = qs.values(field).annotate(total=Count('id')).order_by('-total', field)
    return {
        'labels': [label.get(i[field], i[field]) for i in data],
        'values': [i['total'] for i in data],
    }


def api_bali(request):
    regency_id = _int(request, 'regency_id')

    pantai = Pantai.objects.filter(
        kabkota__province_id=BALI_PROVINCE_ID).select_related(
        'kabkota', 'transportasi_terdekat')
    akomodasi = Akomodasi.objects.filter(
        kabkota__province_id=BALI_PROVINCE_ID).select_related(
        'kabkota', 'pantai_terdekat')
    transportasi = Transportasi.objects.filter(
        kabkota__province_id=BALI_PROVINCE_ID).select_related('kabkota')

    if regency_id:
        pantai = pantai.filter(kabkota_id=regency_id)
        akomodasi = akomodasi.filter(kabkota_id=regency_id)
        transportasi = transportasi.filter(kabkota_id=regency_id)

    harga = akomodasi.aggregate(rata=Avg('harga_per_malam'))['rata'] or 0

    return JsonResponse({
        'summary': {
            'pantai': pantai.count(),
            'akomodasi': akomodasi.count(),
            'transportasi': transportasi.count(),
            'harga_rata': round(harga),
        },
        'chart_pantai': _hitung_per_pilihan(
            pantai, 'kategori', Pantai.Kategori.choices),
        'chart_akomodasi': _hitung_per_pilihan(
            akomodasi, 'jenis', Akomodasi.Jenis.choices),
        'chart_transportasi': _hitung_per_pilihan(
            transportasi, 'jenis', Transportasi.Jenis.choices),
        'pantai': [{
            'id': p.id, 'nama': p.name, 'kategori': p.get_kategori_display(),
            'kabkota': p.kabkota.name, 'tiket': p.tiket_masuk,
            'fasilitas': p.fasilitas,
            'transportasi': (p.transportasi_terdekat.name
                             if p.transportasi_terdekat else '-'),
            'lat': p.latitude, 'lng': p.longitude,
        } for p in pantai.order_by('name')],
        'akomodasi': [{
            'id': a.id, 'nama': a.name, 'jenis': a.get_jenis_display(),
            'bintang': a.bintang, 'kabkota': a.kabkota.name,
            'harga': a.harga_per_malam, 'jarak': a.jarak_ke_pantai_m,
            'pantai': a.pantai_terdekat.name if a.pantai_terdekat else '-',
            'lat': a.latitude, 'lng': a.longitude,
        } for a in akomodasi.order_by('name')],
        'transportasi': [{
            'id': t.id, 'nama': t.name, 'jenis': t.get_jenis_display(),
            'kabkota': t.kabkota.name, 'operator': t.operator,
            'lat': t.latitude, 'lng': t.longitude,
        } for t in transportasi.order_by('name')],
    })

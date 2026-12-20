import json

from django.db.models import Avg, Count, Sum
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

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
        # Semua provinsi dipakai pada form tambah/ubah (bukan hanya yang sudah punya UMKM).
        'semua_provinsi': Provinsi.objects.order_by('name'),
        'bisa_ubah': _boleh_ubah(request),
    })


def bali(request):
    return render(request, 'dashboard_analisis/bali.html', {
        'active': 'bali',
        'kabkota_list': Kabkota.objects.filter(
            province_id=BALI_PROVINCE_ID).order_by('name'),
        'bisa_ubah': _boleh_ubah(request),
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


# ----------------------------------------------------------------
# CRUD UMKM (tambah, ubah, hapus) langsung dari dashboard
# ----------------------------------------------------------------
def _boleh_ubah(request):
    """Hanya staf yang sudah login (akun admin Django) yang boleh mengubah data."""
    u = request.user
    return bool(u.is_authenticated and u.is_active and u.is_staff)


def _tolak_jika_bukan_staf(request):
    if _boleh_ubah(request):
        return None
    return JsonResponse(
        {'ok': False,
         'errors': {'__all__': 'Masuk sebagai staf lewat halaman admin '
                               'untuk menambah, mengubah, atau menghapus data.'}},
        status=403)


def api_kecamatan(request):
    """Daftar kecamatan pada satu kabupaten/kota (untuk form)."""
    regency_id = _int(request, 'regency_id')
    if regency_id is None:
        return JsonResponse({'results': []})
    qs = Kecamatan.objects.filter(regency_id=regency_id).order_by('name')
    return JsonResponse({'results': list(qs.values('id', 'name'))})


def api_umkm_detail(request, pk):
    """Data satu UMKM untuk mengisi form ubah."""
    u = (UMKM.objects.select_related('kecamatan__regency__province')
         .filter(pk=pk).first())
    if not u:
        return JsonResponse({'ok': False, 'errors': {'__all__': 'Data tidak ditemukan.'}},
                            status=404)
    return JsonResponse({'ok': True, 'data': {
        'id': u.id, 'nama': u.nama,
        'kategori_umkm': u.kategori_umkm_id,
        'province': u.kecamatan.regency.province_id,
        'regency': u.kecamatan.regency_id,
        'kecamatan': u.kecamatan_id,
        'latitude': u.latitude, 'longitude': u.longitude,
        'rating': u.rating, 'jml_review': u.jml_review,
        'kategori_harga': u.kategori_harga, 'lokasi_jalan': u.lokasi_jalan,
        'afiliasi_franchise': u.afiliasi_franchise,
        'bisa_order_online': u.bisa_order_online,
    }})


def _angka(data, kunci, tipe, errors, label, minimum, maksimum, wajib=True):
    mentah = data.get(kunci)
    if mentah in (None, ''):
        if wajib:
            errors[kunci] = f'{label} wajib diisi.'
        return None
    try:
        nilai = tipe(str(mentah).replace(',', '.')) if tipe is float else tipe(mentah)
    except (TypeError, ValueError):
        errors[kunci] = f'{label} harus berupa angka.'
        return None
    if not (minimum <= nilai <= maksimum):
        errors[kunci] = f'{label} harus antara {minimum} dan {maksimum}.'
        return None
    return nilai


def _validasi_umkm(data):
    """Kembalikan (nilai_bersih, errors)."""
    errors = {}
    nama = str(data.get('nama') or '').strip()
    if not nama:
        errors['nama'] = 'Nama wajib diisi.'
    elif len(nama) > 100:
        errors['nama'] = 'Nama maksimal 100 karakter.'

    kategori = kecamatan = None
    kategori_id = _angka(data, 'kategori_umkm', int, errors, 'Kategori', 1, 10**9)
    if kategori_id is not None:
        kategori = KategoriUMKM.objects.filter(pk=kategori_id).first()
        if not kategori:
            errors['kategori_umkm'] = 'Kategori tidak ditemukan.'

    kecamatan_id = _angka(data, 'kecamatan', int, errors, 'Kecamatan', 1, 10**12)
    if kecamatan_id is not None:
        kecamatan = Kecamatan.objects.filter(pk=kecamatan_id).first()
        if not kecamatan:
            errors['kecamatan'] = 'Kecamatan tidak ditemukan.'

    lat = _angka(data, 'latitude', float, errors, 'Latitude', -90, 90)
    lng = _angka(data, 'longitude', float, errors, 'Longitude', -180, 180)
    rating = _angka(data, 'rating', float, errors, 'Rating', 0, 5)
    review = _angka(data, 'jml_review', int, errors, 'Jumlah review', 0, 10**7)
    harga = _angka(data, 'kategori_harga', int, errors, 'Kategori harga', 0, 10,
                   wajib=False)
    jalan = _angka(data, 'lokasi_jalan', int, errors, 'Lokasi jalan', 0, 10,
                   wajib=False)

    franchise = str(data.get('afiliasi_franchise') or '').strip()
    if len(franchise) > 100:
        errors['afiliasi_franchise'] = 'Afiliasi franchise maksimal 100 karakter.'

    if errors:
        return None, errors
    return {
        'nama': nama, 'kategori_umkm': kategori, 'kecamatan': kecamatan,
        'latitude': lat, 'longitude': lng, 'rating': rating,
        'jml_review': review, 'kategori_harga': harga or 0,
        'lokasi_jalan': jalan or 0, 'afiliasi_franchise': franchise,
        'bisa_order_online': bool(data.get('bisa_order_online')),
    }, None


def _baca_json(request):
    try:
        data = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) else None


@require_http_methods(['POST'])
def api_umkm_simpan(request):
    """Tambah (tanpa id) atau ubah (dengan id) satu UMKM."""
    ditolak = _tolak_jika_bukan_staf(request)
    if ditolak:
        return ditolak
    data = _baca_json(request)
    if data is None:
        return JsonResponse({'ok': False, 'errors': {'__all__': 'Format data tidak valid.'}},
                            status=400)

    bersih, errors = _validasi_umkm(data)
    if errors:
        return JsonResponse({'ok': False, 'errors': errors}, status=400)

    pk = data.get('id')
    if pk:
        obj = UMKM.objects.filter(pk=pk).first()
        if not obj:
            return JsonResponse(
                {'ok': False, 'errors': {'__all__': 'Data tidak ditemukan.'}}, status=404)
        for kunci, nilai in bersih.items():
            setattr(obj, kunci, nilai)
        obj.save()
        pesan = f'UMKM "{obj.nama}" diperbarui.'
    else:
        obj = UMKM.objects.create(**bersih)
        pesan = f'UMKM "{obj.nama}" ditambahkan.'
    return JsonResponse({'ok': True, 'id': obj.id, 'message': pesan})


@require_http_methods(['POST'])
def api_umkm_hapus(request, pk):
    ditolak = _tolak_jika_bukan_staf(request)
    if ditolak:
        return ditolak
    obj = UMKM.objects.filter(pk=pk).first()
    if not obj:
        return JsonResponse({'ok': False, 'errors': {'__all__': 'Data tidak ditemukan.'}},
                            status=404)
    nama = obj.nama
    obj.delete()
    return JsonResponse({'ok': True, 'message': f'UMKM "{nama}" dihapus.'})


# ----------------------------------------------------------------
# CRUD Pariwisata Bali: pantai, akomodasi, transportasi
# ----------------------------------------------------------------
# Tiap kolom: (nama, jenis, label, wajib, opsi)
#   jenis: str | text | int | float | choice | fk_kabkota | fk_transportasi | fk_pantai
ENTITAS_BALI = {
    'pantai': {
        'model': Pantai, 'label': 'Pantai',
        'kolom': [
            ('name', 'str', 'Nama', True, 255),
            ('kabkota', 'fk_kabkota', 'Kabupaten/kota', True, None),
            ('kategori', 'choice', 'Kategori', True, Pantai.Kategori),
            ('transportasi_terdekat', 'fk_transportasi', 'Transportasi terdekat', False, None),
            ('fasilitas', 'str', 'Fasilitas', False, 255),
            ('tiket_masuk', 'int', 'Tiket masuk (Rp)', False, (0, 10**9)),
            ('deskripsi', 'text', 'Deskripsi', False, 5000),
            ('latitude', 'float', 'Latitude', True, (-90, 90)),
            ('longitude', 'float', 'Longitude', True, (-180, 180)),
        ]},
    'akomodasi': {
        'model': Akomodasi, 'label': 'Akomodasi',
        'kolom': [
            ('name', 'str', 'Nama', True, 255),
            ('kabkota', 'fk_kabkota', 'Kabupaten/kota', True, None),
            ('jenis', 'choice', 'Jenis', True, Akomodasi.Jenis),
            ('bintang', 'int', 'Bintang (1-5)', False, (1, 5)),
            ('harga_per_malam', 'int', 'Harga per malam (Rp)', False, (0, 10**9)),
            ('pantai_terdekat', 'fk_pantai', 'Pantai terdekat', False, None),
            ('jarak_ke_pantai_m', 'int', 'Jarak ke pantai (m)', False, (0, 10**7)),
            ('kontak', 'str', 'Kontak', False, 100),
            ('latitude', 'float', 'Latitude', True, (-90, 90)),
            ('longitude', 'float', 'Longitude', True, (-180, 180)),
        ]},
    'transportasi': {
        'model': Transportasi, 'label': 'Transportasi',
        'kolom': [
            ('name', 'str', 'Nama', True, 255),
            ('kabkota', 'fk_kabkota', 'Kabupaten/kota', True, None),
            ('jenis', 'choice', 'Jenis', True, Transportasi.Jenis),
            ('operator', 'str', 'Operator', False, 255),
            ('alamat', 'str', 'Alamat', False, 255),
            ('latitude', 'float', 'Latitude', True, (-90, 90)),
            ('longitude', 'float', 'Longitude', True, (-180, 180)),
        ]},
}


def _spec_bali(entitas):
    return ENTITAS_BALI.get(entitas)


def _validasi_bali(spec, data):
    errors, bersih = {}, {}
    for nama, jenis, label, wajib, opsi in spec['kolom']:
        mentah = data.get(nama)
        kosong = mentah in (None, '')
        if kosong:
            if wajib:
                errors[nama] = f'{label} wajib diisi.'
            else:
                if jenis in ('int',):
                    bersih[nama] = None if nama in ('bintang', 'jarak_ke_pantai_m') else 0
                elif jenis.startswith('fk_'):
                    bersih[nama] = None
                elif jenis in ('str', 'text'):
                    bersih[nama] = ''
            continue
        if jenis in ('str', 'text'):
            teks = str(mentah).strip()
            if len(teks) > opsi:
                errors[nama] = f'{label} maksimal {opsi} karakter.'
            elif wajib and not teks:
                errors[nama] = f'{label} wajib diisi.'
            else:
                bersih[nama] = teks
        elif jenis in ('int', 'float'):
            tipe = int if jenis == 'int' else float
            try:
                nilai = tipe(str(mentah).replace(',', '.')) if tipe is float else tipe(mentah)
            except (TypeError, ValueError):
                errors[nama] = f'{label} harus berupa angka.'
                continue
            if not (opsi[0] <= nilai <= opsi[1]):
                errors[nama] = f'{label} harus antara {opsi[0]} dan {opsi[1]}.'
            else:
                bersih[nama] = nilai
        elif jenis == 'choice':
            if mentah not in [c[0] for c in opsi.choices]:
                errors[nama] = f'{label} tidak valid.'
            else:
                bersih[nama] = mentah
        else:  # foreign key
            model = {'fk_kabkota': Kabkota, 'fk_transportasi': Transportasi,
                     'fk_pantai': Pantai}[jenis]
            try:
                pk = int(mentah)
            except (TypeError, ValueError):
                errors[nama] = f'{label} tidak valid.'
                continue
            qs = model.objects.filter(pk=pk)
            if jenis == 'fk_kabkota':
                qs = qs.filter(province_id=BALI_PROVINCE_ID)   # hanya Bali
            obj = qs.first()
            if not obj:
                errors[nama] = f'{label} tidak ditemukan.'
            else:
                bersih[nama] = obj
    return bersih, errors


def api_bali_opsi(request):
    """Pilihan untuk form: kabupaten/kota Bali, transportasi, dan pantai."""
    return JsonResponse({
        'kabkota': list(Kabkota.objects.filter(province_id=BALI_PROVINCE_ID)
                        .order_by('name').values('id', 'name')),
        'transportasi': list(Transportasi.objects.filter(
            kabkota__province_id=BALI_PROVINCE_ID).order_by('name')
            .values('id', 'name')),
        'pantai': list(Pantai.objects.filter(
            kabkota__province_id=BALI_PROVINCE_ID).order_by('name')
            .values('id', 'name')),
        'pilihan': {
            'pantai': {'kategori': Pantai.Kategori.choices},
            'akomodasi': {'jenis': Akomodasi.Jenis.choices},
            'transportasi': {'jenis': Transportasi.Jenis.choices},
        },
    })


def api_bali_detail(request, entitas, pk):
    spec = _spec_bali(entitas)
    obj = spec['model'].objects.filter(pk=pk).first() if spec else None
    if not obj:
        return JsonResponse({'ok': False, 'errors': {'__all__': 'Data tidak ditemukan.'}},
                            status=404)
    data = {}
    for nama, jenis, *_ in spec['kolom']:
        nilai = getattr(obj, nama + '_id') if jenis.startswith('fk_') else getattr(obj, nama)
        data[nama] = nilai
    data['id'] = obj.id
    return JsonResponse({'ok': True, 'data': data})


@require_http_methods(['POST'])
def api_bali_simpan(request, entitas):
    ditolak = _tolak_jika_bukan_staf(request)
    if ditolak:
        return ditolak
    spec = _spec_bali(entitas)
    if not spec:
        return JsonResponse({'ok': False, 'errors': {'__all__': 'Jenis data tidak dikenal.'}},
                            status=404)
    data = _baca_json(request)
    if data is None:
        return JsonResponse({'ok': False, 'errors': {'__all__': 'Format data tidak valid.'}},
                            status=400)
    bersih, errors = _validasi_bali(spec, data)
    if errors:
        return JsonResponse({'ok': False, 'errors': errors}, status=400)

    pk = data.get('id')
    if pk:
        obj = spec['model'].objects.filter(pk=pk).first()
        if not obj:
            return JsonResponse({'ok': False, 'errors': {'__all__': 'Data tidak ditemukan.'}},
                                status=404)
        for kunci, nilai in bersih.items():
            setattr(obj, kunci, nilai)
        obj.save()
        pesan = f'{spec["label"]} "{obj.name}" diperbarui.'
    else:
        obj = spec['model'].objects.create(**bersih)
        pesan = f'{spec["label"]} "{obj.name}" ditambahkan.'
    return JsonResponse({'ok': True, 'id': obj.id, 'message': pesan})


@require_http_methods(['POST'])
def api_bali_hapus(request, entitas, pk):
    ditolak = _tolak_jika_bukan_staf(request)
    if ditolak:
        return ditolak
    spec = _spec_bali(entitas)
    obj = spec['model'].objects.filter(pk=pk).first() if spec else None
    if not obj:
        return JsonResponse({'ok': False, 'errors': {'__all__': 'Data tidak ditemukan.'}},
                            status=404)
    nama = obj.name
    obj.delete()
    return JsonResponse({'ok': True, 'message': f'{spec["label"]} "{nama}" dihapus.'})

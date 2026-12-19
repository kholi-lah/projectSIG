from django.shortcuts import render

def petasatu(request):
    return render(
        request,
        'petaindonesia/petasatu.html'
    )

def petadua(request):
    return render(request, 'petaindonesia/petadua.html')

def peta_provinsi(request):
    return render(request, "petaindonesia/peta_provinsi.html")

def petani_jawa(request):
    return render(request, "petaindonesia/petani_jawa.html")

def peta_bali(request):
    from .models import Pantai, Akomodasi, Transportasi

    pantai = [
        {
            'nama': p.name,
            'kategori': p.get_kategori_display(),
            'kabkota': p.kabkota.name,
            'tiket': p.tiket_masuk,
            'fasilitas': p.fasilitas,
            'lat': p.latitude,
            'lng': p.longitude,
        }
        for p in Pantai.objects.select_related('kabkota')
        if p.latitude and p.longitude
    ]
    akomodasi = [
        {
            'nama': a.name,
            'jenis': a.get_jenis_display(),
            'kabkota': a.kabkota.name,
            'bintang': a.bintang,
            'harga': a.harga_per_malam,
            'jarak': a.jarak_ke_pantai_m,
            'pantai': a.pantai_terdekat.name if a.pantai_terdekat else '-',
            'lat': a.latitude,
            'lng': a.longitude,
        }
        for a in Akomodasi.objects.select_related('kabkota', 'pantai_terdekat')
        if a.latitude and a.longitude
    ]
    transportasi = [
        {
            'nama': t.name,
            'jenis': t.get_jenis_display(),
            'kabkota': t.kabkota.name,
            'operator': t.operator,
            'lat': t.latitude,
            'lng': t.longitude,
        }
        for t in Transportasi.objects.select_related('kabkota')
        if t.latitude and t.longitude
    ]
    return render(request, 'petaindonesia/peta_bali.html', {
        'pantai': pantai,
        'akomodasi': akomodasi,
        'transportasi': transportasi,
    })
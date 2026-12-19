document.addEventListener('DOMContentLoaded', () => {
    const app = document.getElementById('app');
    const provinceFilter = document.getElementById('provinceFilter');
    const regencyFilter = document.getElementById('regencyFilter');
    const kategoriFilter = document.getElementById('kategoriFilter');
    const klasterFilter = document.getElementById('klasterFilter');
    const pencarian = document.getElementById('tableSearch');
    const legenda = document.getElementById('legendaKlaster');

    const peta = buatPeta('map', [-2.5, 118], 5);
    const lapisan = L.layerGroup().addTo(peta);

    // Klaster 1-4 memakai warna palet 1-4.
    const warnaKlaster = no => PALETTE[(no - 1) % PALETTE.length] || '#6B7C85';

    provinceFilter.addEventListener('change', async () => {
        await muatKabkota(app.dataset.kabkotaUrl, provinceFilter.value,
                          regencyFilter, 'umkm');
        muat();
    });
    regencyFilter.addEventListener('change', muat);
    kategoriFilter.addEventListener('change', muat);
    klasterFilter.addEventListener('change', muat);

    pencarian.addEventListener('input', () => {
        const kata = pencarian.value.trim().toLowerCase();
        document.querySelectorAll('#umkmTable tr').forEach(tr => {
            tr.style.display = tr.textContent.toLowerCase().includes(kata) ? '' : 'none';
        });
    });

    function isiLegenda(daftar) {
        const unik = {};
        daftar.forEach(p => { if (p.klaster_no) unik[p.klaster_no] = p.klaster; });
        const nomor = Object.keys(unik).sort();
        legenda.hidden = !nomor.length;
        legenda.innerHTML = nomor.map(no =>
            '<div><span class="dot" style="background:' + warnaKlaster(no) + '"></span>' +
            escapeHtml(no + '. ' + unik[no]) + '</div>').join('');
    }

    async function muat() {
        const data = await ambilJson(app.dataset.apiUrl, {
            province_id: provinceFilter.value,
            regency_id: regencyFilter.value,
            kategori_id: kategoriFilter.value,
            klaster: klasterFilter.value
        });

        document.getElementById('kpiTotal').textContent = angka(data.summary.total);
        document.getElementById('kpiRating').textContent =
            String(data.summary.rating).replace('.', ',');
        document.getElementById('kpiReview').textContent = angka(data.summary.review);
        document.getElementById('kpiOnline').textContent = angka(data.summary.online);

        grafikBatang('chartKecamatan', data.chart_kecamatan, true, 'Jumlah UMKM');
        grafikBatang('chartFranchise', data.chart_franchise, true, 'Jumlah UMKM');
        grafikDonat('chartKlaster', data.chart_klaster);
        grafikDonat('chartKategori', data.chart_kategori);

        lapisan.clearLayers();
        const titik = [];
        data.map_points.forEach(p => {
            titikPeta(p.latitude, p.longitude, warnaKlaster(p.klaster_no), 6)
                .bindPopup(
                    '<strong>' + escapeHtml(p.name) + '</strong><br>' +
                    'Kategori: ' + escapeHtml(p.kategori) + '<br>' +
                    'Kecamatan: ' + escapeHtml(p.kecamatan) + '<br>' +
                    'Rating: ' + p.rating + ' (' + angka(p.review) + ' review)<br>' +
                    'Klaster: ' + escapeHtml(p.klaster || '-'))
                .addTo(lapisan);
            titik.push([p.latitude, p.longitude]);
        });
        pasKeTitik(peta, titik, [-2.5, 118], 5);
        isiLegenda(data.map_points);

        isiTabel('umkmTable', data.rows,
                 ['id', 'nama', 'kategori', 'kecamatan', 'kabkota',
                  'rating', 'review', 'franchise', 'online', 'klaster']);
        pencarian.value = '';
    }

    muat();
});

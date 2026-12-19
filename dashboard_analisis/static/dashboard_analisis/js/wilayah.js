document.addEventListener('DOMContentLoaded', () => {
    const app = document.getElementById('app');
    const provinceFilter = document.getElementById('provinceFilter');
    const regencyFilter = document.getElementById('regencyFilter');

    const peta = buatPeta('map', [-2.5, 118], 5);
    const lapisan = L.layerGroup().addTo(peta);

    provinceFilter.addEventListener('change', async () => {
        await muatKabkota(app.dataset.kabkotaUrl, provinceFilter.value, regencyFilter);
        muat();
    });
    regencyFilter.addEventListener('change', muat);

    async function muat() {
        const data = await ambilJson(app.dataset.apiUrl, {
            province_id: provinceFilter.value,
            regency_id: regencyFilter.value
        });

        document.getElementById('totalProvinsi').textContent = angka(data.summary.provinces);
        document.getElementById('totalKabkota').textContent = angka(data.summary.regencies);
        document.getElementById('totalKecamatan').textContent = angka(data.summary.districts);

        document.getElementById('chartTitle').textContent = data.chart.title;
        grafikBatang('analysisChart', data.chart, true, 'Jumlah data wilayah');

        lapisan.clearLayers();
        const titik = [];
        data.map_points.forEach(p => {
            titikPeta(p.latitude, p.longitude, AKSEN, 6)
                .bindPopup('<strong>' + escapeHtml(p.name) + '</strong><br>ID: ' + p.id)
                .addTo(lapisan);
            titik.push([p.latitude, p.longitude]);
        });
        pasKeTitik(peta, titik, [-2.5, 118], 5);

        isiTabel('wilayahTable', data.rows,
                 ['id', 'name', 'parent', 'capital', 'province']);
    }

    muat();
});

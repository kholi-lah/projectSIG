document.addEventListener('DOMContentLoaded', () => {
    const app = document.getElementById('app');
    const regencyFilter = document.getElementById('regencyFilter');
    const PUSAT_BALI = [-8.4095, 115.1889];

    // Pantai, akomodasi, transportasi = palet 1, 2, 3.
    const WARNA = {pantai: PALETTE[0], akomodasi: PALETTE[1], transportasi: PALETTE[2]};

    const peta = buatPeta('map', PUSAT_BALI, 10);
    const lPantai = L.layerGroup().addTo(peta);
    const lAkomodasi = L.layerGroup().addTo(peta);
    const lTransportasi = L.layerGroup().addTo(peta);

    L.control.layers(null, {
        'Pantai': lPantai, 'Akomodasi': lAkomodasi, 'Transportasi': lTransportasi
    }, {collapsed: false}).addTo(peta);

    const legenda = L.control({position: 'bottomleft'});
    legenda.onAdd = function () {
        const div = L.DomUtil.create('div', 'legenda');
        div.innerHTML =
            '<span class="dot" style="background:' + WARNA.pantai + '"></span>Pantai<br>' +
            '<span class="dot" style="background:' + WARNA.akomodasi + '"></span>Akomodasi<br>' +
            '<span class="dot" style="background:' + WARNA.transportasi + '"></span>Transportasi';
        return div;
    };
    legenda.addTo(peta);

    regencyFilter.addEventListener('change', muat);

    // Tab tabel
    document.querySelectorAll('[data-tab]').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('[data-tab]').forEach(b => {
                const aktif = b === btn;
                b.classList.toggle('is-active', aktif);
                b.setAttribute('aria-selected', aktif);
            });
            document.querySelectorAll('[data-panel]').forEach(p => {
                p.hidden = p.dataset.panel !== btn.dataset.tab;
            });
        });
    });

    // Tombol Ubah/Hapus di popup (disediakan oleh bali_crud.js bila staf login).
    const aksi = (jenis, id) => window.aksiBali ? window.aksiBali(jenis, id) : '';

    function tambah(lapisan, daftar, warna, isiPopup, semua) {
        lapisan.clearLayers();
        daftar.forEach(d => {
            if (!d.lat || !d.lng) return;
            titikPeta(d.lat, d.lng, warna, 8).bindPopup(isiPopup(d)).addTo(lapisan);
            semua.push([d.lat, d.lng]);
        });
    }

    async function muat() {
        const data = await ambilJson(app.dataset.apiUrl, {regency_id: regencyFilter.value});

        document.getElementById('kpiPantai').textContent = angka(data.summary.pantai);
        document.getElementById('kpiAkomodasi').textContent = angka(data.summary.akomodasi);
        document.getElementById('kpiTransportasi').textContent = angka(data.summary.transportasi);
        document.getElementById('kpiHarga').textContent = rupiah(data.summary.harga_rata);

        grafikBatang('chartPantai', data.chart_pantai, false, 'Jumlah pantai');
        grafikDonat('chartAkomodasi', data.chart_akomodasi);
        grafikDonat('chartTransportasi', data.chart_transportasi);

        const semua = [];
        tambah(lPantai, data.pantai, WARNA.pantai, p =>
            '<b>' + escapeHtml(p.nama) + '</b><br>Kategori: ' + escapeHtml(p.kategori) +
            '<br>Kab/kota: ' + escapeHtml(p.kabkota) +
            '<br>Tiket: ' + (p.tiket ? rupiah(p.tiket) : 'Gratis') +
            aksi('pantai', p.id), semua);
        tambah(lAkomodasi, data.akomodasi, WARNA.akomodasi, a =>
            '<b>' + escapeHtml(a.nama) + '</b><br>Jenis: ' + escapeHtml(a.jenis) +
            '<br>Harga per malam: ' + rupiah(a.harga) +
            '<br>Pantai terdekat: ' + escapeHtml(a.pantai) +
            aksi('akomodasi', a.id), semua);
        tambah(lTransportasi, data.transportasi, WARNA.transportasi, t =>
            '<b>' + escapeHtml(t.nama) + '</b><br>Jenis: ' + escapeHtml(t.jenis) +
            '<br>Operator: ' + escapeHtml(t.operator || '-') +
            aksi('transportasi', t.id), semua);
        pasKeTitik(peta, semua, PUSAT_BALI, 10);

        isiTabel('tblPantai', data.pantai,
            ['id', 'nama', 'kategori', 'kabkota', 'tiket', 'fasilitas', 'transportasi'],
            {tiket: v => v ? rupiah(v) : 'Gratis'});
        isiTabel('tblAkomodasi', data.akomodasi,
            ['id', 'nama', 'jenis', 'bintang', 'kabkota', 'harga', 'pantai', 'jarak'],
            {harga: v => rupiah(v)});
        isiTabel('tblTransportasi', data.transportasi,
            ['id', 'nama', 'jenis', 'kabkota', 'operator']);
        if (window.setelahMuatBali) window.setelahMuatBali(data);
    }

    window.BALI = {peta: peta, muat: muat};
    muat();
});

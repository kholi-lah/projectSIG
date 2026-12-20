document.addEventListener('DOMContentLoaded', () => {
    const app = document.getElementById('app');
    const provinceFilter = document.getElementById('provinceFilter');
    const regencyFilter = document.getElementById('regencyFilter');
    const kategoriFilter = document.getElementById('kategoriFilter');
    const klasterFilter = document.getElementById('klasterFilter');
    const pencarian = document.getElementById('tableSearch');
    const legenda = document.getElementById('legendaKlaster');
    const bisaUbah = app.dataset.bisaUbah === '1';
    const csrf = (app.querySelector('[name=csrfmiddlewaretoken]') || {}).value || '';
    const dlgForm = document.getElementById('dlgForm');
    const dlgHapus = document.getElementById('dlgHapus');
    const form = document.getElementById('formUmkm');
    const toast = document.getElementById('toast');
    const banner = document.getElementById('bannerPilih');
    const namaById = {};          // id -> nama, dipakai dialog hapus
    let idHapus = null;
    let sedangPilih = false;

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
            namaById[p.id] = p.name;
            titikPeta(p.latitude, p.longitude, warnaKlaster(p.klaster_no), 6)
                .bindPopup(
                    '<strong>' + escapeHtml(p.name) + '</strong><br>' +
                    'Kategori: ' + escapeHtml(p.kategori) + '<br>' +
                    'Kecamatan: ' + escapeHtml(p.kecamatan) + '<br>' +
                    'Rating: ' + p.rating + ' (' + angka(p.review) + ' review)<br>' +
                    'Klaster: ' + escapeHtml(p.klaster || 'belum ada') +
                    (bisaUbah ? tombolAksi(p.id) : ''))
                .addTo(lapisan);
            titik.push([p.latitude, p.longitude]);
        });
        pasKeTitik(peta, titik, [-2.5, 118], 5);
        isiLegenda(data.map_points);

        isiTabel('umkmTable', data.rows,
                 ['id', 'nama', 'kategori', 'kecamatan', 'kabkota',
                  'rating', 'review', 'franchise', 'online', 'klaster']);
        data.rows.forEach(r => { namaById[r.id] = r.nama; });
        tambahKolomAksi(data.rows);
        pencarian.value = '';
    }

    // ------------------------------------------------------------
    // CRUD
    // ------------------------------------------------------------
    function tombolAksi(id) {
        return '<div class="aksi-sel mt-2">' +
            '<button type="button" class="tombol tombol-kecil" data-aksi="ubah" data-id="' + id + '">Ubah</button>' +
            '<button type="button" class="tombol tombol-kecil" data-aksi="hapus" data-id="' + id + '">Hapus</button></div>';
    }

    function tambahKolomAksi(rows) {
        const tbody = document.getElementById('umkmTable');
        const baris = tbody.querySelectorAll('tr');
        if (!rows.length) {
            const td = baris[0] && baris[0].querySelector('td');
            if (td) td.colSpan = 11;
            return;
        }
        baris.forEach((tr, i) => {
            const td = document.createElement('td');
            if (bisaUbah) td.innerHTML = tombolAksi(rows[i].id);
            else td.textContent = '-';
            tr.appendChild(td);
        });
    }

    function info(pesan, galat) {
        toast.textContent = pesan;
        toast.classList.toggle('is-error', !!galat);
        toast.hidden = false;
        clearTimeout(info._t);
        info._t = setTimeout(() => { toast.hidden = true; }, 4000);
    }

    async function kirim(url, badan) {
        const res = await fetch(url, {
            method: 'POST',
            headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
            body: JSON.stringify(badan || {})
        });
        let data = {};
        try { data = await res.json(); } catch (e) { data = {ok: false, errors: {__all__: 'Respons server tidak valid.'}}; }
        return {status: res.status, data};
    }

    function isiPilihan(select, daftar, placeholder, terpilih) {
        select.innerHTML = '';
        const kosong = document.createElement('option');
        kosong.value = ''; kosong.textContent = placeholder;
        select.appendChild(kosong);
        daftar.forEach(d => {
            const o = document.createElement('option');
            o.value = d.id; o.textContent = d.name;
            select.appendChild(o);
        });
        select.disabled = !daftar.length;
        if (terpilih) select.value = String(terpilih);
    }

    const fProv = document.getElementById('f_provinsi');
    const fKab = document.getElementById('f_kabkota');
    const fKec = document.getElementById('f_kecamatan');

    async function muatKabForm(provId, kabId) {
        isiPilihan(fKec, [], 'Pilih kecamatan');
        if (!provId) { isiPilihan(fKab, [], 'Pilih kabupaten/kota'); return; }
        const r = await ambilJson(app.dataset.kabkotaUrl, {province_id: provId});
        isiPilihan(fKab, r.results, 'Pilih kabupaten/kota', kabId);
    }
    async function muatKecForm(kabId, kecId) {
        if (!kabId) { isiPilihan(fKec, [], 'Pilih kecamatan'); return; }
        const r = await ambilJson(app.dataset.kecamatanUrl, {regency_id: kabId});
        isiPilihan(fKec, r.results, 'Pilih kecamatan', kecId);
    }
    fProv.addEventListener('change', () => muatKabForm(fProv.value));
    fKab.addEventListener('change', () => muatKecForm(fKab.value));

    function bersihkanGalat() {
        document.getElementById('formError').hidden = true;
        form.querySelectorAll('[data-err]').forEach(e => { e.textContent = ''; });
        form.querySelectorAll('.is-error').forEach(e => e.classList.remove('is-error'));
    }

    function tampilkanGalat(errors) {
        bersihkanGalat();
        Object.entries(errors || {}).forEach(([kunci, pesan]) => {
            if (kunci === '__all__') {
                const box = document.getElementById('formError');
                box.textContent = pesan; box.hidden = false;
                return;
            }
            const slot = form.querySelector('[data-err="' + kunci + '"]');
            if (slot) slot.textContent = pesan;
            const input = form.elements[kunci];
            if (input && input.classList) input.classList.add('is-error');
        });
        const pertama = form.querySelector('.is-error');
        if (pertama) pertama.focus();
    }

    function bukaForm(judul) {
        document.getElementById('dlgJudul').textContent = judul;
        bersihkanGalat();
        dlgForm.showModal();
    }

    async function bukaTambah() {
        form.reset();
        form.elements.id.value = '';
        await muatKabForm('');
        bukaForm('Tambah UMKM');
    }

    async function bukaUbah(id) {
        try {
            const url = app.dataset.detailUrl.replace('/0/', '/' + id + '/');
            const r = await (await fetch(url)).json();
            if (!r.ok) { info(r.errors.__all__, true); return; }
            const d = r.data;
            form.reset();
            form.elements.id.value = d.id;
            form.elements.nama.value = d.nama;
            form.elements.kategori_umkm.value = d.kategori_umkm;
            form.elements.latitude.value = d.latitude;
            form.elements.longitude.value = d.longitude;
            form.elements.rating.value = d.rating;
            form.elements.jml_review.value = d.jml_review;
            form.elements.kategori_harga.value = d.kategori_harga;
            form.elements.lokasi_jalan.value = d.lokasi_jalan;
            form.elements.afiliasi_franchise.value = d.afiliasi_franchise;
            form.elements.bisa_order_online.checked = d.bisa_order_online;
            fProv.value = d.province;
            await muatKabForm(d.province, d.regency);
            await muatKecForm(d.regency, d.kecamatan);
            bukaForm('Ubah UMKM');
        } catch (e) {
            info('Gagal mengambil data UMKM.', true);
        }
    }

    function bukaKonfirmasiHapus(id) {
        idHapus = id;
        document.getElementById('hapusNama').textContent = namaById[id] || ('#' + id);
        dlgHapus.showModal();
    }

    form.addEventListener('submit', async ev => {
        ev.preventDefault();
        const tombol = document.getElementById('btnSimpan');
        tombol.disabled = true;
        const badan = {
            id: form.elements.id.value || null,
            nama: form.elements.nama.value,
            kategori_umkm: form.elements.kategori_umkm.value,
            kecamatan: form.elements.kecamatan.value,
            latitude: form.elements.latitude.value,
            longitude: form.elements.longitude.value,
            rating: form.elements.rating.value,
            jml_review: form.elements.jml_review.value,
            kategori_harga: form.elements.kategori_harga.value,
            lokasi_jalan: form.elements.lokasi_jalan.value,
            afiliasi_franchise: form.elements.afiliasi_franchise.value,
            bisa_order_online: form.elements.bisa_order_online.checked
        };
        try {
            const {data} = await kirim(app.dataset.simpanUrl, badan);
            if (!data.ok) { tampilkanGalat(data.errors); return; }
            dlgForm.close();
            info(data.message);
            await muat();
        } catch (e) {
            tampilkanGalat({__all__: 'Tidak bisa terhubung ke server. Coba lagi.'});
        } finally {
            tombol.disabled = false;
        }
    });

    document.getElementById('btnHapusYa').addEventListener('click', async () => {
        const tombol = document.getElementById('btnHapusYa');
        tombol.disabled = true;
        try {
            const url = app.dataset.hapusUrl.replace('/0/', '/' + idHapus + '/');
            const {data} = await kirim(url);
            dlgHapus.close();
            if (data.ok) { info(data.message); await muat(); }
            else info((data.errors || {}).__all__ || 'Gagal menghapus.', true);
        } catch (e) {
            dlgHapus.close();
            info('Tidak bisa terhubung ke server.', true);
        } finally {
            tombol.disabled = false;
        }
    });

    document.querySelectorAll('[data-tutup]').forEach(b =>
        b.addEventListener('click', () => b.closest('dialog').close()));

    const btnTambah = document.getElementById('btnTambah');
    if (btnTambah) btnTambah.addEventListener('click', bukaTambah);

    // Tombol Ubah/Hapus di tabel dan di popup peta.
    document.addEventListener('click', ev => {
        const b = ev.target.closest('[data-aksi]');
        if (!b) return;
        const id = Number(b.dataset.id);
        peta.closePopup();
        if (b.dataset.aksi === 'ubah') bukaUbah(id);
        else bukaKonfirmasiHapus(id);
    });

    // Pilih koordinat dengan mengklik peta.
    function akhiriPilih() {
        sedangPilih = false;
        banner.hidden = true;
        document.body.classList.remove('mode-pilih');
        peta.off('click', saatKlikPeta);
        dlgForm.showModal();
    }
    function saatKlikPeta(e) {
        form.elements.latitude.value = e.latlng.lat.toFixed(6);
        form.elements.longitude.value = e.latlng.lng.toFixed(6);
        ['latitude', 'longitude'].forEach(k => {
            form.elements[k].classList.remove('is-error');
            const slot = form.querySelector('[data-err="' + k + '"]');
            if (slot) slot.textContent = '';
        });
        akhiriPilih();
    }
    document.getElementById('btnPilihPeta').addEventListener('click', () => {
        dlgForm.close();
        sedangPilih = true;
        banner.hidden = false;
        document.body.classList.add('mode-pilih');
        document.getElementById('map').scrollIntoView({block: 'center'});
        peta.on('click', saatKlikPeta);
    });
    document.getElementById('batalPilih').addEventListener('click', () => {
        if (sedangPilih) akhiriPilih();
    });

    muat();
});

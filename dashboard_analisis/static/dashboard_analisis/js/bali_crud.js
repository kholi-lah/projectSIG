// CRUD pantai, akomodasi, dan transportasi pada dashboard Bali.
document.addEventListener('DOMContentLoaded', () => {
    const app = document.getElementById('app');
    const bisaUbah = app.dataset.bisaUbah === '1';
    const csrf = (app.querySelector('[name=csrfmiddlewaretoken]') || {}).value || '';
    const dlgForm = document.getElementById('dlgForm');
    const dlgHapus = document.getElementById('dlgHapus');
    const form = document.getElementById('formBali');
    const kolom = document.getElementById('formKolom');
    const toast = document.getElementById('toast');
    const banner = document.getElementById('bannerPilih');
    const TBODY = {pantai: 'tblPantai', akomodasi: 'tblAkomodasi', transportasi: 'tblTransportasi'};
    const LABEL = {pantai: 'pantai', akomodasi: 'akomodasi', transportasi: 'transportasi'};
    const nama = {pantai: {}, akomodasi: {}, transportasi: {}};

    // t: text | number | textarea | select ; src: sumber pilihan select
    const FIELDS = {
        pantai: [
            {n: 'name', l: 'Nama', t: 'text', wajib: 1},
            {n: 'kabkota', l: 'Kabupaten/kota', t: 'select', src: 'kabkota', wajib: 1},
            {n: 'kategori', l: 'Kategori', t: 'select', src: 'kategori', wajib: 1},
            {n: 'transportasi_terdekat', l: 'Transportasi terdekat', t: 'select', src: 'transportasi'},
            {n: 'fasilitas', l: 'Fasilitas', t: 'text'},
            {n: 'tiket_masuk', l: 'Tiket masuk (Rp)', t: 'number'},
            {n: 'deskripsi', l: 'Deskripsi', t: 'textarea'},
            {n: 'latitude', l: 'Latitude', t: 'text', wajib: 1, koordinat: 1},
            {n: 'longitude', l: 'Longitude', t: 'text', wajib: 1, koordinat: 1}
        ],
        akomodasi: [
            {n: 'name', l: 'Nama', t: 'text', wajib: 1},
            {n: 'kabkota', l: 'Kabupaten/kota', t: 'select', src: 'kabkota', wajib: 1},
            {n: 'jenis', l: 'Jenis', t: 'select', src: 'jenis', wajib: 1},
            {n: 'bintang', l: 'Bintang (1-5)', t: 'number'},
            {n: 'harga_per_malam', l: 'Harga per malam (Rp)', t: 'number'},
            {n: 'pantai_terdekat', l: 'Pantai terdekat', t: 'select', src: 'pantai'},
            {n: 'jarak_ke_pantai_m', l: 'Jarak ke pantai (m)', t: 'number'},
            {n: 'kontak', l: 'Kontak', t: 'text'},
            {n: 'latitude', l: 'Latitude', t: 'text', wajib: 1, koordinat: 1},
            {n: 'longitude', l: 'Longitude', t: 'text', wajib: 1, koordinat: 1}
        ],
        transportasi: [
            {n: 'name', l: 'Nama', t: 'text', wajib: 1},
            {n: 'kabkota', l: 'Kabupaten/kota', t: 'select', src: 'kabkota', wajib: 1},
            {n: 'jenis', l: 'Jenis', t: 'select', src: 'jenis', wajib: 1},
            {n: 'operator', l: 'Operator', t: 'text'},
            {n: 'alamat', l: 'Alamat', t: 'text'},
            {n: 'latitude', l: 'Latitude', t: 'text', wajib: 1, koordinat: 1},
            {n: 'longitude', l: 'Longitude', t: 'text', wajib: 1, koordinat: 1}
        ]
    };

    let entitas = null, idUbah = null, idHapus = null, hapusJenis = null, opsi = null;

    window.aksiBali = (jenis, id) => bisaUbah
        ? '<div class="aksi-sel mt-2">' +
          '<button type="button" class="tombol tombol-kecil" data-aksi="ubah" data-jenis="' + jenis + '" data-id="' + id + '">Ubah</button>' +
          '<button type="button" class="tombol tombol-kecil" data-aksi="hapus" data-jenis="' + jenis + '" data-id="' + id + '">Hapus</button></div>'
        : '';

    window.setelahMuatBali = data => {
        ['pantai', 'akomodasi', 'transportasi'].forEach(j => {
            data[j].forEach(r => { nama[j][r.id] = r.nama; });
            const tbody = document.getElementById(TBODY[j]);
            const baris = tbody.querySelectorAll('tr');
            if (!data[j].length) {
                const td = baris[0] && baris[0].querySelector('td');
                if (td) td.colSpan = td.colSpan + 1;
                return;
            }
            baris.forEach((tr, i) => {
                const td = document.createElement('td');
                if (bisaUbah) td.innerHTML = window.aksiBali(j, data[j][i].id);
                else td.textContent = '-';
                tr.appendChild(td);
            });
        });
    };

    if (!bisaUbah) return;   // pengunjung biasa: hanya melihat

    function info(pesan, galat) {
        toast.textContent = pesan;
        toast.classList.toggle('is-error', !!galat);
        toast.hidden = false;
        clearTimeout(info._t);
        info._t = setTimeout(() => { toast.hidden = true; }, 4000);
    }

    function url(pola, jenis, id) {
        return pola.replace('ENTITAS', jenis).replace('/0/', '/' + id + '/');
    }

    async function kirim(alamat, badan) {
        const res = await fetch(alamat, {
            method: 'POST',
            headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
            body: JSON.stringify(badan || {})
        });
        let data;
        try { data = await res.json(); }
        catch (e) { data = {ok: false, errors: {__all__: 'Respons server tidak valid.'}}; }
        return data;
    }

    async function muatOpsi() {
        opsi = await (await fetch(app.dataset.opsiUrl)).json();
    }

    function daftarPilihan(f, jenis) {
        if (f.src === 'kategori') return opsi.pilihan.pantai.kategori.map(c => ({id: c[0], name: c[1]}));
        if (f.src === 'jenis') return opsi.pilihan[jenis].jenis.map(c => ({id: c[0], name: c[1]}));
        return opsi[f.src];
    }

    function bangunForm(jenis) {
        kolom.innerHTML = '';
        FIELDS[jenis].forEach(f => {
            const wrap = document.createElement('div');
            const label = document.createElement('label');
            label.className = 'lbl'; label.htmlFor = 'g_' + f.n; label.textContent = f.l;
            let input;
            if (f.t === 'textarea') {
                input = document.createElement('textarea'); input.rows = 3;
            } else if (f.t === 'select') {
                input = document.createElement('select');
                const k = document.createElement('option');
                k.value = ''; k.textContent = f.wajib ? 'Pilih ' + f.l.toLowerCase() : 'Tidak ada / kosong';
                input.appendChild(k);
                daftarPilihan(f, jenis).forEach(d => {
                    const o = document.createElement('option');
                    o.value = d.id; o.textContent = d.name; input.appendChild(o);
                });
            } else {
                input = document.createElement('input');
                input.type = 'text';
                if (f.t === 'number') input.inputMode = 'numeric';
                if (f.koordinat) input.inputMode = 'decimal';
            }
            input.id = 'g_' + f.n; input.name = f.n; input.className = 'field';
            const galat = document.createElement('p');
            galat.className = 'galat-kolom'; galat.dataset.err = f.n;
            wrap.append(label, input, galat);
            kolom.appendChild(wrap);
            if (f.n === 'longitude') {
                const tb = document.createElement('button');
                tb.type = 'button'; tb.id = 'btnPilihPeta';
                tb.className = 'tombol mt-3'; tb.textContent = 'Pilih lokasi di peta';
                tb.addEventListener('click', mulaiPilih);
                kolom.appendChild(tb);
            }
        });
    }

    function bersihkanGalat() {
        document.getElementById('formError').hidden = true;
        form.querySelectorAll('[data-err]').forEach(e => { e.textContent = ''; });
        form.querySelectorAll('.is-error').forEach(e => e.classList.remove('is-error'));
    }

    function tampilkanGalat(errors) {
        bersihkanGalat();
        Object.entries(errors || {}).forEach(([k, pesan]) => {
            if (k === '__all__') {
                const box = document.getElementById('formError');
                box.textContent = pesan; box.hidden = false; return;
            }
            const slot = form.querySelector('[data-err="' + k + '"]');
            if (slot) slot.textContent = pesan;
            const el = form.elements[k];
            if (el && el.classList) el.classList.add('is-error');
        });
        const pertama = form.querySelector('.is-error');
        if (pertama) pertama.focus();
    }

    async function bukaForm(jenis, id) {
        try { await muatOpsi(); } catch (e) { info('Gagal memuat pilihan form.', true); return; }
        entitas = jenis; idUbah = id || null;
        bangunForm(jenis);
        if (id) {
            const r = await (await fetch(url(app.dataset.detailUrl, jenis, id))).json();
            if (!r.ok) { info(r.errors.__all__, true); return; }
            FIELDS[jenis].forEach(f => {
                const v = r.data[f.n];
                form.elements[f.n].value = (v === null || v === undefined) ? '' : v;
            });
        }
        document.getElementById('dlgJudul').textContent =
            (id ? 'Ubah ' : 'Tambah ') + LABEL[jenis];
        bersihkanGalat();
        dlgForm.showModal();
    }

    form.addEventListener('submit', async ev => {
        ev.preventDefault();
        const tombol = document.getElementById('btnSimpan');
        tombol.disabled = true;
        const badan = {id: idUbah};
        FIELDS[entitas].forEach(f => { badan[f.n] = form.elements[f.n].value; });
        try {
            const data = await kirim(url(app.dataset.simpanUrl, entitas, 0), badan);
            if (!data.ok) { tampilkanGalat(data.errors); return; }
            dlgForm.close();
            info(data.message);
            await window.BALI.muat();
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
            const data = await kirim(url(app.dataset.hapusUrl, hapusJenis, idHapus));
            dlgHapus.close();
            if (data.ok) { info(data.message); await window.BALI.muat(); }
            else info((data.errors || {}).__all__ || 'Gagal menghapus.', true);
        } catch (e) {
            dlgHapus.close(); info('Tidak bisa terhubung ke server.', true);
        } finally {
            tombol.disabled = false;
        }
    });

    document.querySelectorAll('[data-tutup]').forEach(b =>
        b.addEventListener('click', () => b.closest('dialog').close()));
    document.querySelectorAll('[data-tambah]').forEach(b =>
        b.addEventListener('click', () => bukaForm(b.dataset.tambah)));

    document.addEventListener('click', ev => {
        const b = ev.target.closest('[data-aksi]');
        if (!b) return;
        const jenis = b.dataset.jenis, id = Number(b.dataset.id);
        window.BALI.peta.closePopup();
        if (b.dataset.aksi === 'ubah') bukaForm(jenis, id);
        else {
            idHapus = id; hapusJenis = jenis;
            document.getElementById('hapusNama').textContent =
                (LABEL[jenis] + ' ' + (nama[jenis][id] || '#' + id));
            dlgHapus.showModal();
        }
    });

    // Pilih koordinat dengan klik pada peta.
    function akhiriPilih() {
        banner.hidden = true;
        document.body.classList.remove('mode-pilih');
        window.BALI.peta.off('click', saatKlik);
        dlgForm.showModal();
    }
    function saatKlik(e) {
        form.elements.latitude.value = e.latlng.lat.toFixed(6);
        form.elements.longitude.value = e.latlng.lng.toFixed(6);
        ['latitude', 'longitude'].forEach(k => {
            form.elements[k].classList.remove('is-error');
            const slot = form.querySelector('[data-err="' + k + '"]');
            if (slot) slot.textContent = '';
        });
        akhiriPilih();
    }
    function mulaiPilih() {
        dlgForm.close();
        banner.hidden = false;
        document.body.classList.add('mode-pilih');
        document.getElementById('map').scrollIntoView({block: 'center'});
        window.BALI.peta.on('click', saatKlik);
    }
    document.getElementById('batalPilih').addEventListener('click', akhiriPilih);
});

// Fungsi bersama untuk semua halaman dashboard.
function cssVar(nama) {
    return getComputedStyle(document.body).getPropertyValue(nama).trim();
}
const PALETTE = ['--c1', '--c2', '--c3', '--c4', '--c5', '--c6'].map(cssVar);
const AKSEN = PALETTE[0];

function escapeHtml(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, c => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;'
    })[c]);
}

function angka(n) { return Number(n || 0).toLocaleString('id-ID'); }
function rupiah(n) { return 'Rp ' + angka(n); }

async function ambilJson(url, params) {
    const query = new URLSearchParams();
    Object.entries(params || {}).forEach(([k, v]) => { if (v) query.set(k, v); });
    const response = await fetch(url + (query.toString() ? '?' + query : ''));
    if (!response.ok) throw new Error('Gagal mengambil data: ' + url);
    return response.json();
}

// ---------- Peta ----------
function buatPeta(id, pusat, zoom) {
    const peta = L.map(id, {zoomControl: false}).setView(pusat, zoom);
    L.control.zoom({position: 'bottomright'}).addTo(peta);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; OpenStreetMap contributors'
    }).addTo(peta);
    return peta;
}

function pasKeTitik(peta, titik, pusatDefault, zoomDefault) {
    if (titik.length) {
        peta.fitBounds(titik, {padding: [50, 50], maxZoom: 13});
    } else {
        peta.setView(pusatDefault, zoomDefault);
    }
    setTimeout(() => peta.invalidateSize(), 100);
}

function titikPeta(lat, lng, warna, radius) {
    return L.circleMarker([lat, lng], {
        radius: radius || 7, color: '#ffffff', weight: 1.5,
        fillColor: warna, fillOpacity: 0.92
    });
}

// ---------- Grafik ----------
Chart.defaults.font.family = '"Instrument Sans", sans-serif';
Chart.defaults.font.size = 12;
Chart.defaults.color = '#566B73';

const _grafik = {};
function gambarGrafik(canvasId, config) {
    if (_grafik[canvasId]) _grafik[canvasId].destroy();
    _grafik[canvasId] = new Chart(document.getElementById(canvasId), config);
}

// Batang horizontal (peringkat) memakai satu warna; batang tegak memakai palet.
function grafikBatang(canvasId, data, horizontal, label) {
    gambarGrafik(canvasId, {
        type: 'bar',
        data: {
            labels: data.labels,
            datasets: [{
                label: label || 'Jumlah',
                data: data.values,
                backgroundColor: horizontal ? AKSEN
                    : data.labels.map((_, i) => PALETTE[i % PALETTE.length]),
                borderRadius: 4, maxBarThickness: 28
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            indexAxis: horizontal ? 'y' : 'x',
            plugins: {legend: {display: false}},
            scales: {
                x: {beginAtZero: true, grid: {color: '#E8EEF0'},
                    border: {display: false}, ticks: {precision: 0, autoSkip: false}},
                y: {beginAtZero: true, grid: {color: horizontal ? 'transparent' : '#E8EEF0'},
                    border: {display: false}, ticks: {precision: 0, autoSkip: false}}
            }
        }
    });
}

function grafikDonat(canvasId, data) {
    gambarGrafik(canvasId, {
        type: 'doughnut',
        data: {
            labels: data.labels,
            datasets: [{
                data: data.values,
                backgroundColor: data.labels.map((_, i) => PALETTE[i % PALETTE.length]),
                borderColor: '#F3F6F6', borderWidth: 3
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false, cutout: '62%',
            plugins: {legend: {position: 'bottom', labels: {boxWidth: 10, boxHeight: 10, usePointStyle: true}}}
        }
    });
}

// ---------- Tabel ----------
// Nilai dimasukkan lewat textContent (aman dari XSS).
function isiTabel(tbodyId, rows, kolom, formatter) {
    const tbody = document.getElementById(tbodyId);
    tbody.innerHTML = '';
    if (!rows.length) {
        tbody.innerHTML = '<tr><td colspan="' + kolom.length + '">Tidak ada data untuk filter ini.</td></tr>';
        return;
    }
    rows.forEach(row => {
        const tr = document.createElement('tr');
        kolom.forEach(k => {
            const td = document.createElement('td');
            const nilai = formatter && formatter[k] ? formatter[k](row[k], row) : row[k];
            td.textContent = (nilai === null || nilai === undefined || nilai === '') ? '-' : nilai;
            tr.appendChild(td);
        });
        tbody.appendChild(tr);
    });
}

// ---------- Filter ----------
async function muatKabkota(url, provinceId, regencySelect, scope) {
    regencySelect.innerHTML = '<option value="">Semua kabupaten/kota</option>';
    regencySelect.disabled = !provinceId;
    if (!provinceId) return;
    const hasil = await ambilJson(url, {province_id: provinceId, scope: scope});
    hasil.results.forEach(item => {
        const opt = document.createElement('option');
        opt.value = item.id;
        opt.textContent = item.name;
        regencySelect.appendChild(opt);
    });
}

// Tombol "Atur ulang": kosongkan semua filter, lalu muat ulang lewat filter pertama.
document.addEventListener('DOMContentLoaded', () => {
    const tombol = document.getElementById('resetFilter');
    if (!tombol) return;
    tombol.addEventListener('click', () => {
        const filter = [...document.querySelectorAll('[data-filter]')];
        filter.forEach(s => { s.value = ''; });
        if (filter.length) filter[0].dispatchEvent(new Event('change'));
    });
});

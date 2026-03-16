'use strict';

// ── Ayarlar ──────────────────────────────────────────────────────────────────
const API = ''; // aynı origin; farklı host için "http://localhost:8000" yaz

// ── Harita Başlatma ───────────────────────────────────────────────────────────
const map = L.map('map', {
  center: [39.0, 35.0],
  zoom: 6,
  zoomControl: true,
});

// Koyu harita tema (CartoDB Dark Matter)
L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
  attribution: '© OpenStreetMap, © CartoDB',
  maxZoom: 19,
}).addTo(map);

// ── Katmanlar ────────────────────────────────────────────────────────────────
let heatLayer   = null;
let markerCluster = L.markerClusterGroup({ chunkedLoading: true });
map.addLayer(markerCluster);

let currentView = 'heatmap';  // 'heatmap' | 'markers'
let crimeTypes  = {};         // { crime_type: { label, color } }
let typeChart   = null;

// ── Yardımcılar ──────────────────────────────────────────────────────────────
const $ = id => document.getElementById(id);

function showLoading(v) {
  $('loading-indicator').classList.toggle('hidden', !v);
}

function crimeColor(type) {
  return crimeTypes[type]?.color ?? '#808080';
}

function makeDot(color) {
  return L.divIcon({
    className: '',
    html: `<div style="
      width:12px;height:12px;border-radius:50%;
      background:${color};border:2px solid rgba(255,255,255,.7);
      box-shadow:0 0 6px ${color}88;
    "></div>`,
    iconSize: [12, 12],
    iconAnchor: [6, 6],
  });
}

// ── API Çağrıları ─────────────────────────────────────────────────────────────
async function apiFetch(path) {
  const res = await fetch(API + path);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

// ── Suç Türlerini Yükle ───────────────────────────────────────────────────────
async function loadCrimeTypes() {
  crimeTypes = await apiFetch('/api/crimes/types');

  const sel1 = $('filter-crime-type');
  const sel2 = $('report-crime-type');
  for (const [key, { label }] of Object.entries(crimeTypes)) {
    [sel1, sel2].forEach(sel => {
      const opt = document.createElement('option');
      opt.value = key;
      opt.textContent = label;
      sel.appendChild(opt);
    });
  }
}

// ── İlleri Yükle ─────────────────────────────────────────────────────────────
async function loadProvinces() {
  const { provinces } = await apiFetch('/api/locations/provinces');
  const sel = $('filter-province');
  provinces.forEach(p => {
    const opt = document.createElement('option');
    opt.value = p;
    opt.textContent = p;
    sel.appendChild(opt);
  });
}

// ── İlçeleri Güncelle ────────────────────────────────────────────────────────
async function updateDistricts(province) {
  const sel = $('filter-district');
  sel.innerHTML = '<option value="">Tüm İlçeler</option>';
  sel.disabled = !province;
  if (!province) return;

  const { districts } = await apiFetch(`/api/locations/districts/${encodeURIComponent(province)}`);
  districts.forEach(d => {
    const opt = document.createElement('option');
    opt.value = d;
    opt.textContent = d;
    sel.appendChild(opt);
  });
}

// ── Haritayı Güncelle ────────────────────────────────────────────────────────
async function refreshMap() {
  showLoading(true);
  const province  = $('filter-province').value;
  const district  = $('filter-district').value;
  const crimeType = $('filter-crime-type').value;
  const days      = $('filter-days').value;

  try {
    const params = new URLSearchParams({ days });
    if (province)  params.set('province', province);
    if (district)  params.set('district', district);
    if (crimeType) params.set('crime_type', crimeType);

    if (currentView === 'heatmap') {
      await renderHeatmap(params);
    } else {
      await renderMarkers(params);
    }

    await refreshStats(province, district, days);
    await refreshRecent();

    // İl seçildiyse oraya git
    if (province) {
      const coords = await apiFetch(
        `/api/locations/coords/${encodeURIComponent(province)}`
      );
      if (coords.lat) map.setView([coords.lat, coords.lng], district ? 11 : 8);
    }
  } catch (err) {
    console.error('Harita güncellenemedi:', err);
  } finally {
    showLoading(false);
  }
}

async function renderHeatmap(params) {
  if (heatLayer) { map.removeLayer(heatLayer); heatLayer = null; }
  markerCluster.clearLayers();

  const points = await apiFetch(`/api/crimes/heatmap?${params}`);
  if (!points.length) return;

  const heatData = points.map(p => [p.lat, p.lng, p.weight * 1.5]);
  heatLayer = L.heatLayer(heatData, {
    radius: 28,
    blur: 22,
    maxZoom: 14,
    gradient: {
      0.0: '#0000ff',
      0.3: '#00ffff',
      0.5: '#00ff00',
      0.7: '#ffff00',
      1.0: '#ff0000',
    },
  }).addTo(map);
}

async function renderMarkers(params) {
  if (heatLayer) { map.removeLayer(heatLayer); heatLayer = null; }
  markerCluster.clearLayers();

  params.set('limit', '300');
  const events = await apiFetch(`/api/crimes/?${params}`);

  events.forEach(ev => {
    if (!ev.latitude || !ev.longitude) return;

    const color  = crimeColor(ev.crime_type);
    const marker = L.marker([ev.latitude, ev.longitude], { icon: makeDot(color) });

    const dateStr  = ev.event_date ?? '—';
    const srcLink  = ev.source_url
      ? `<a class="popup-link" href="${ev.source_url}" target="_blank">Habere git ↗</a>`
      : '';

    marker.bindPopup(`
      <span class="popup-type" style="background:${color}">
        ${ev.crime_label ?? ev.crime_type}
      </span>
      <div class="popup-title">${ev.title ?? ''}</div>
      <div class="popup-meta">
        📍 ${[ev.province, ev.district, ev.neighborhood].filter(Boolean).join(' › ') || '—'}<br>
        📅 ${dateStr} &nbsp;|&nbsp; 📰 ${ev.source_name ?? '—'}
      </div>
      ${srcLink}
    `);

    markerCluster.addLayer(marker);
  });
}

// ── İstatistikler ─────────────────────────────────────────────────────────────
async function refreshStats(province, district, days) {
  let data;
  if (district && province) {
    data = await apiFetch(
      `/api/stats/district/${encodeURIComponent(province)}/${encodeURIComponent(district)}?days=${days}`
    );
  } else if (province) {
    data = await apiFetch(`/api/stats/province/${encodeURIComponent(province)}?days=${days}`);
  } else {
    data = await apiFetch(`/api/stats/overview?days=${days}`);
  }

  $('total-events').textContent = `${data.total_events ?? 0} olay`;
  $('stats-period').textContent = `(son ${days} gün)`;

  renderTypeChart(data.by_type ?? data.crime_types ?? {});
}

function renderTypeChart(byType) {
  const labels = [];
  const values = [];
  const colors = [];

  for (const [key, val] of Object.entries(byType)) {
    labels.push(val.label ?? key);
    values.push(val.count ?? 0);
    colors.push(crimeColor(key));
  }

  if (typeChart) typeChart.destroy();

  typeChart = new Chart($('type-chart'), {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{ data: values, backgroundColor: colors, borderWidth: 0 }],
    },
    options: {
      plugins: {
        legend: {
          display: true,
          position: 'bottom',
          labels: { color: '#7b8299', font: { size: 10 }, boxWidth: 10, padding: 6 },
        },
      },
      cutout: '65%',
    },
  });
}

// ── Son Haberler ──────────────────────────────────────────────────────────────
async function refreshRecent() {
  const events = await apiFetch('/api/crimes/recent?limit=10');
  const list   = $('recent-list');

  if (!events.length) {
    list.innerHTML = '<span style="color:var(--text-muted);font-size:11px">Henüz veri yok</span>';
    return;
  }

  list.innerHTML = events.map(ev => {
    const color = crimeColor(ev.crime_type);
    const loc   = [ev.province, ev.district].filter(Boolean).join(' › ') || '—';
    return `
      <div class="recent-item" data-url="${ev.source_url ?? ''}"
           style="border-left-color:${color}">
        <div class="ri-type" style="color:${color}">
          ${ev.crime_label ?? ev.crime_type}
        </div>
        <div class="ri-title">${ev.title ?? '—'}</div>
        <div class="ri-meta">📍 ${loc}</div>
      </div>
    `;
  }).join('');

  list.querySelectorAll('.recent-item').forEach(item => {
    item.addEventListener('click', () => {
      const url = item.dataset.url;
      if (url) window.open(url, '_blank');
    });
  });
}

// ── Olay Bildir ───────────────────────────────────────────────────────────────
$('btn-report').addEventListener('click', async () => {
  const crime_type = $('report-crime-type').value;
  if (!crime_type) {
    $('report-status').textContent = '⚠️ Suç türü seçin.';
    return;
  }

  const body = {
    crime_type,
    description: $('report-desc').value.trim() || null,
    province:    $('report-province').value.trim() || null,
    district:    $('report-district').value.trim() || null,
  };

  try {
    await fetch(API + '/api/crimes/report', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    $('report-status').style.color = '#2ecc71';
    $('report-status').textContent = '✓ Bildiriminiz alındı, teşekkürler.';
    $('report-desc').value = '';
  } catch {
    $('report-status').style.color = '#e74c3c';
    $('report-status').textContent = '✗ Gönderilemedi, tekrar deneyin.';
  }
});

// ── Olay Dinleyiciler ─────────────────────────────────────────────────────────
$('filter-province').addEventListener('change', e => {
  updateDistricts(e.target.value);
});

$('btn-apply').addEventListener('click', refreshMap);

$('filter-days').addEventListener('change', refreshMap);

document.querySelectorAll('.view-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    currentView = btn.dataset.view;
    refreshMap();
  });
});

$('overlay-close').addEventListener('click', () => {
  $('map-overlay-info').classList.add('hidden');
});

// ── Manuel Scrape Tetikleyici (geliştirme) ────────────────────────────────────
async function triggerScrape() {
  await fetch(API + '/api/scrape-now', { method: 'POST' });
  setTimeout(refreshMap, 3000);
}

// ── Başlat ────────────────────────────────────────────────────────────────────
(async () => {
  await Promise.all([loadCrimeTypes(), loadProvinces()]);
  await refreshMap();

  // Her 5 dakikada bir otomatik yenile
  setInterval(refreshMap, 5 * 60 * 1000);
})();

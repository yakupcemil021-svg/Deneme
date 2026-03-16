/**
 * Türkiye Suç Haritası — Service Worker
 *
 * Strateji:
 *  - Statik dosyalar (HTML/CSS/JS/ikonlar): Önce cache, yoksa ağdan al
 *  - API çağrıları (/api/*): Önce ağdan al, başarısızsa cache'den sun
 *  - Cache'ler sürümlüdür; yeni sürümde eski cache silinir
 */

const CACHE_VERSION = 'suc-haritasi-v1';
const API_CACHE     = 'suc-haritasi-api-v1';

const STATIC_ASSETS = [
  '/',
  '/index.html',
  '/css/style.css',
  '/js/app.js',
  '/manifest.json',
  '/icons/icon-192.png',
  '/icons/icon-512.png',
  // CDN kütüphaneleri — çevrimdışı çalışma için önbelleğe al
  'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',
  'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',
  'https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js',
  'https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css',
  'https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css',
  'https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js',
  'https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js',
];

// ── Kurulum: statik dosyaları önbelleğe al ───────────────────────────────────
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_VERSION)
      .then(cache => cache.addAll(STATIC_ASSETS))
      .then(() => self.skipWaiting())
  );
});

// ── Aktivasyon: eski cache'leri temizle ──────────────────────────────────────
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys
          .filter(k => k !== CACHE_VERSION && k !== API_CACHE)
          .map(k => caches.delete(k))
      )
    ).then(() => self.clients.claim())
  );
});

// ── Fetch: istek yakalama ─────────────────────────────────────────────────────
self.addEventListener('fetch', event => {
  const { request } = event;
  const url = new URL(request.url);

  // API istekleri → Network First
  if (url.pathname.startsWith('/api/')) {
    event.respondWith(networkFirst(request, API_CACHE, 10_000));
    return;
  }

  // Statik dosyalar → Cache First
  event.respondWith(cacheFirst(request));
});

// ── Stratejiler ───────────────────────────────────────────────────────────────

/** Cache First: önce cache'e bak, yoksa ağdan al ve cache'e yaz */
async function cacheFirst(request) {
  const cached = await caches.match(request);
  if (cached) return cached;

  try {
    const response = await fetch(request);
    if (response.ok) {
      const cache = await caches.open(CACHE_VERSION);
      cache.put(request, response.clone());
    }
    return response;
  } catch {
    // Çevrimdışıysa ve cache'de yoksa boş yanıt
    return new Response('Çevrimdışısınız ve bu içerik önbellekte yok.', {
      status: 503,
      headers: { 'Content-Type': 'text/plain;charset=UTF-8' },
    });
  }
}

/** Network First: önce ağdan al (timeout ile), başarısızsa cache'den sun */
async function networkFirst(request, cacheName, timeoutMs) {
  const cache = await caches.open(cacheName);

  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);

    const response = await fetch(request, { signal: controller.signal });
    clearTimeout(timer);

    if (response.ok) {
      cache.put(request, response.clone());
    }
    return response;
  } catch {
    const cached = await cache.match(request);
    if (cached) return cached;

    return new Response(
      JSON.stringify({ error: 'Çevrimdışı — önbellekte veri yok.' }),
      { status: 503, headers: { 'Content-Type': 'application/json' } }
    );
  }
}

// ── Arka Plan Senkronizasyonu (kullanıcı bildirim kuyruğu) ───────────────────
self.addEventListener('sync', event => {
  if (event.tag === 'sync-reports') {
    event.waitUntil(syncPendingReports());
  }
});

async function syncPendingReports() {
  const db = await openReportStore();
  const pending = await db.getAll();
  for (const report of pending) {
    try {
      const res = await fetch('/api/crimes/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(report.data),
      });
      if (res.ok) await db.delete(report.id);
    } catch { /* tekrar dene */ }
  }
}

/** Basit IndexedDB yardımcısı — çevrimdışı raporları saklar */
function openReportStore() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open('suc-haritasi-offline', 1);
    req.onupgradeneeded = e => e.target.result.createObjectStore('reports', { keyPath: 'id', autoIncrement: true });
    req.onsuccess = e => {
      const db = e.target.result;
      resolve({
        add:    data => new Promise((res, rej) => {
          const tx = db.transaction('reports', 'readwrite');
          tx.objectStore('reports').add({ data });
          tx.oncomplete = res; tx.onerror = rej;
        }),
        getAll: () => new Promise((res, rej) => {
          const tx = db.transaction('reports', 'readonly');
          const req2 = tx.objectStore('reports').getAll();
          req2.onsuccess = () => res(req2.result);
          req2.onerror = rej;
        }),
        delete: id => new Promise((res, rej) => {
          const tx = db.transaction('reports', 'readwrite');
          tx.objectStore('reports').delete(id);
          tx.oncomplete = res; tx.onerror = rej;
        }),
      });
    };
    req.onerror = reject;
  });
}

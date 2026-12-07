// Sky combat service worker: app shell + libraries offline, map tiles always from the network.
const VERSION = 'skycombat-v4';
const SHELL = ['./', 'models/f16.glb', 'models/spitfire.glb', 'vendor/three/examples/jsm/loaders/GLTFLoader.js', 'vendor/three/examples/jsm/utils/BufferGeometryUtils.js', 'index.html', 'config.js', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png',
  'vendor/three/build/three.module.js',
  'vendor/three/examples/jsm/environments/RoomEnvironment.js',
  'vendor/three/examples/jsm/geometries/RoundedBoxGeometry.js',
  'vendor/fonts/fonts.css',
  'vendor/fonts/Barlow-400.woff2', 'vendor/fonts/Barlow-500.woff2', 'vendor/fonts/Barlow-600.woff2',
  'vendor/fonts/BarlowCondensed-500.woff2', 'vendor/fonts/BarlowCondensed-600.woff2', 'vendor/fonts/BarlowCondensed-700.woff2'];
const LIBS = /cdn\.jsdelivr\.net\/npm\/(three|cesium)@|fonts\.(googleapis|gstatic)\.com/;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {
    // stale-while-revalidate for the game itself
    e.respondWith(caches.match(req).then(hit => {
      const net = fetch(req).then(res => {
        if (res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
        return res;
      }).catch(() => hit);
      return hit || net;
    }));
    return;
  }
  if (LIBS.test(url.href)) {
    // cache-first for pinned library versions and fonts
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok || res.type === 'opaque') { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
      return res;
    })));
  }
  // everything else (satellite imagery, terrain, Cesium ion) goes straight to the network
});

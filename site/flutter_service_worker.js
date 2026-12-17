// The site used to be a Flutter app that installed a service worker under this
// name. A browser that still has one would keep showing the old app from its
// cache. This replaces it with a worker that deletes those caches, removes
// itself and reloads the page. It caches nothing. Safe to delete this file
// after 2027.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) await caches.delete(name);
    await self.registration.unregister();
    for (const client of await self.clients.matchAll({ type: 'window' })) client.navigate(client.url);
  })());
});

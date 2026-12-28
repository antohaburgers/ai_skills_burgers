# PWA: keeping a previous cache does not make old assets reachable

Status: isolated service-worker handler check. This complements the pwa-development release baseline: test an old tab's deferred asset, not just its saved state. It is separate from stale writes (#10) and disabled storage (#11).

Sources: [Endless Trophy worker](https://github.com/antohaburgers/endless_trophy/blob/f03118d2386a67a0516ec2825906be90be46ff68/public/sw.js) and [client update handler](https://github.com/antohaburgers/endless_trophy/blob/f03118d2386a67a0516ec2825906be90be46ff68/src/main.ts#L1291-L1309), MIT at that revision; [Service Workers spec: claim](https://w3c.github.io/ServiceWorker/#clients-claim). No source copied, no new dependencies.

In this snapshot a user can ask the waiting worker to activate. Activation retains the last two shell caches and claims clients. The reload handler only reloads the initiating document. The new worker's regular asset handler looks up its own cache, not the retained old one.

Invoked the original fetch listener, supplying a minimal URL/cache/network fixture. Simulated requests controlled by build B while build A's cache still existed:
- Build B's hashed asset: B cache hit.
- Old hashed asset, offline: network error despite file in A cache.
- Same old asset when the fixture server returns 404: returns 404.
- Navigation with a mode query: returns B shell, as intended.

This is conditional on an old document actually requesting a lazy asset after the worker changes and the server no longer serving that file. No browser lifecycle, actual missing game asset, device behavior, latency or memory impact verified.

## Reusable release test
1. Serve A and B on one origin under the same repo scope. Give A a lazy JS asset with a distinct hash and leave it unused until after updating.
2. Open A in two tabs. Activate B from one tab. Confirm which worker controls the other tab and trigger the lazy action there with the old hash removed from the server, then offline.
3. If the scenario fails, either wait for old clients to exit, explicitly coordinate their reloads, retain the corresponding server assets, or add a restricted previous-cache fallback for exact immutable hashed assets only. Never fall back for HTML, stable URLs or save data. Check cache bounds and same-origin repo scope.
4. Verify B mode links still serve B HTML, both tabs preserve their saves, and standalone iOS is tested separately.

No changes to the game, catalog, installer or deployment.

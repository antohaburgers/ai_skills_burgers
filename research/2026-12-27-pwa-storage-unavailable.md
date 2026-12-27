# PWA: keep startup usable when storage is denied

Status: isolated source-level check, not a browser/device reproduction. Applies to pwa-development and mobile browser games with route preferences and local saves. Distinct from stale writes across tabs (PR #10).

- Public source: [Modes.js](https://github.com/antohaburgers/endless_trophy/blob/f03118d2386a67a0516ec2825906be90be46ff68/src/game/Modes.js) and [SaveManager.js](https://github.com/antohaburgers/endless_trophy/blob/f03118d2386a67a0516ec2825906be90be46ff68/src/game/SaveManager.js), MIT at that revision. No game code copied here.
- Browser behavior: [HTML Web Storage](https://html.spec.whatwg.org/multipage/webstorage.html#dom-localstorage), including SecurityError on storage acquisition and quota failure on writes. No dependency or network needed; cost and mobile performance not measured.

Ran actual resolveMode and SaveManager against small in-memory doubles, with exported declarations wired together. Five observations:

| Input | Result |
|---|---|
| No route parameter; readable saved preference polar | polar |
| Explicit classic; fake preference read throws SecurityError | classic, because parameter bypasses that read |
| No route parameter; fake preference read throws SecurityError | resolver throws |
| Write failure double | SaveManager.save returns false |
| Read denial handled by the test adapter returning null | default technical route selected |

The throwing read is a defensive test double, not a claim that WebKit throws at exactly that call. In a user agent the getter window.localStorage itself can throw before the resolver is called. Other startup consumers also access storage; an isolated route fix alone would not demonstrate application-wide recovery.

## Adoption test

1. Inject failure at storage acquisition before app modules load, then separately inject a write-only quota failure.
2. Assert that the title/menu loads and explicit/default mode resolution still works. Exercise garage, settings and the first checkpoint too.
3. Prefer a single guarded storage adapter. If saving is unavailable, clearly warn that this session won't survive restart; never report an in-memory write as a durable save. Preserve existing readable data if only writes fail.
4. Restore real storage and reload: verify old saves intact and normal checkpoint persistence. Test Safari in-browser and standalone separately. Do not equate private browsing with denial; isolate the failure explicitly.

No changes to app, catalog, installer or deployment. Full boot and iPhone behavior not tested.

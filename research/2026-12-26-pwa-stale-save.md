# Multi-mode PWA: test stale writes to the same save slot

**Status: isolated storage fixture verified; browser reproduction and device testing pending.** Applies to pwa-development / quality-control. No new package, licenses, assets or network costs; no runtime change. Mobile storage partitioning and performance were not measured.

## Why now

The [mode chooser](https://github.com/antohaburgers/endless_trophy/blob/f03118d2386a67a0516ec2825906be90be46ff68/src/game/Modes.js) keeps the original journey key and uses independent keys for new modes. The [current test](https://github.com/antohaburgers/endless_trophy/blob/f03118d2386a67a0516ec2825906be90be46ff68/tools/modes-test.mjs) verifies isolation between modes, not between two sessions of the same mode. The [save manager](https://github.com/antohaburgers/endless_trophy/blob/f03118d2386a67a0516ec2825906be90be46ff68/src/game/SaveManager.js) unconditionally writes the slot and stamps the write time; the game forces saves on pagehide and beforeunload. The [HTML Web Storage standard](https://html.spec.whatwg.org/multipage/webstorage.html) advises assuming no locking across agent clusters.

## Cheap reproduction and acceptance

In a JS fixture, use the actual pinned resolveMode and SaveManager with a map as shared storage. Open two technical mode objects and a polar mode. Save technical 842 m, retain this snapshot in A, save technical 1100 m from B and polar 221 m separately. Write A's old snapshot last. Verified result: technical rolls back to 842 m; polar stays 221 m. This simulates a possible write order, not an observed browser lifecycle reproduction.

In a temporary browser profile, open two same-origin tabs of the same mode. Advance B, then background or close A. Reload and verify B's coherent state (position, seed, inventory/config) remains and that a different mode still saves. Add a deliberate new journey as a control: older tabs must not resurrect the previous run. Do not select by maximum mileage or wall-clock timestamp; both can legitimize the wrong run.

If reproduced, first consider an explicit single writer per slot with an honest read-only state for a second tab. If multi-tab writes are needed, use a transactional compare/revision in a storage backend that supports it; give intentional new journeys a new run identity. A storage event can notify a stale tab, but it does not make a localStorage read/compare/write atomic. Verify ordinary resumes, explicit resets, and the Home Screen app separately: two contexts might not share storage in the same way. Keep existing keys until a separately verified migration exists.
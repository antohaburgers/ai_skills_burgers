# Fast projectiles: sweep the sample phase of grazing hits

Status: tested isolated real collision code, not a match or rendering test. Applies to a puck, ball or small projectile. Different from a timing-window route test: the varying phase is between discrete physics samples and a stationary collider.

Sources: [hockey3x3 puck handler](https://github.com/antohaburgers/hockey3x3/blob/6dbad4cd7569914636f6739b6c03b8809a0181ba/puck.js), [existing simulation](https://github.com/antohaburgers/hockey3x3/blob/6dbad4cd7569914636f6739b6c03b8809a0181ba/sim.mjs), and [Rapier CCD notes](https://rapier.rs/docs/user_guides/javascript/rigid_bodies/#continuous-collision-detection). The game's LICENSES.md covers bundled dependencies; a license for the game code wasn't established. No donor code copied. The fixture used only existing puck/math/skate functions, no packages.

## Isolated result

At 72 m/s and a 1/120 s tick the game takes 15 collision samples, 40 mm apart. A centered hit is not a sufficient test for the resulting post model: the chord of a nearly tangent pass is much shorter than 40 mm.

Tested both goals without players or keepers, at height 0.4 m, offsetting the initial along-shot distance in 20 increments over 40 mm to sweep the sample phase. The puck started 0.32 m before post center plus that offset, with longitudinal velocity only. Observed the post event from the original handler:

| Distance from post center across shot | Geometric expectation | Post events per direction |
| --- | --- | --- |
| 0 (baseline) | contact | 20/20 |
| 91.9 mm (0.1 mm inside the 92 mm test radius) | contact | 5/20 |
| 92.1 mm (0.1 mm outside) | no contact | 0/20 |

This does not show false goals; these shots were outside the goal mouth. It shows a discrete contact decision depends on sample phase inside the modeled radius. At this tiny margin, choosing a consistent tolerance may matter more than counting every graze. No Safari, phone FPS or realistic shot distribution measured.

## Practical application

Keep the existing centered shots and add mirrored phase sweeps: center hit, narrow graze, just outside. If it matters in play, use a swept segment versus the existing post circle/cylinder over a physics interval. Compare contact time against goal-plane crossing before triggering either event if both are candidates. This targets a few rigid goal features without increasing the substep count everywhere. Benchmark separately on the device; do not infer FPS from the fixture.

# Team sports AI: evaluate a pass at puck arrival time, not only current positions

Status: isolated source-level test, not a match. Useful for the mobile sports game profile, without introducing a heavyweight AI library.

Sources: [hockey3x3 pass selection](https://github.com/antohaburgers/hockey3x3/blob/6dbad4cd7569914636f6739b6c03b8809a0181ba/actions.js), [puck handler](https://github.com/antohaburgers/hockey3x3/blob/6dbad4cd7569914636f6739b6c03b8809a0181ba/puck.js), and [TIGERs Mannheim, RoboCup 2025 team paper, pass selection/intercept score](https://download.tigers-mannheim.de/papers/2025-RoboCup-Champion.pdf#page=9). Game license not established (dependency notices only). No donor code copied; no packages, paid API, or GPU required for the fixture. The paper is a reference for the concept, not a proposed dependency.

The current candidate ranking uses distance, position and static lane clearance. The actual launch leads the receiver. A moving defender can reach a lane that looked open when the pass was selected.

## Controlled check

Invoked the original targets/action/puck/math/skate functions with deterministic noise (random = 0.5). Coordinates x,z in metres: puck (0,0), passer (-0.89,-0.15) facing +x, forward receiver (8,0) facing -x, alternate receiver (3,4) facing -x, defender (4,1.7) facing -z. Fixed receiver positions, defender prescribed lateral velocity, normal pass/friction/puck config, skill 90, 120 Hz. Keeper and full AI absent. Recorded first player to gain possession. The forced-alternate case selects that receiver while retaining identical players/physics.

| Defender lateral velocity | Receiver selected | First possession | Time |
| --- | --- | --- | --- |
| 0 m/s | forward | forward | 45 ticks |
| -7 m/s, toward lane | forward | opponent | 39 ticks |
| -7 m/s, alternate forced | alternate | alternate | 27 ticks |
| +7 m/s, away | forward | forward | 45 ticks |

Ranking is forward 7.584 vs alternate 5.793 regardless of defender velocity. This is one controlled geometry, not an estimate of actual interception probability or proof of a match-level regression.

## Practical improvement and acceptance test

For the two candidate teammates, estimate puck travel time along each proposed trajectory. At a few times within that short flight, compare the predicted puck location with defender reach (current velocity, bounded acceleration, collision radius, optionally reaction delay). Penalize near-arrival threats rather than treating every nearby defender as an interception. Preserve current ranking when neither lane is threatened. Use identical deterministic noise for baseline and candidate versions.

For a real acceptance test, mix stationary, closing, moving-away, converging and mirrored situations, including player-controlled receivers. Count intended teammate receptions, other teammate recoveries, opponent interceptions, and expired/no reception separately; ordinary completed-pass statistics alone do not measure targeting. Record ranking CPU time and compare full-match results before changing defaults. On a 3-player team only two candidates need scoring; no actual CPU/memory or Safari performance measurement has been made.

No changes to the game, catalog, installer, or deployment.

---
name: smart-debugging
description: Diagnose a reproducible failure, regression or performance discrepancy using evidence and a focused regression check. Skip for feature implementation with no reported failure.
---

# Smart debugging

1. Capture expected vs observed behavior, smallest input, environment and last known good version. Reproduce with the normal entry point. For intermittent failures, record runs, seeds or timing and preserve the original evidence.
2. Read the first causally relevant error and its surrounding events. Follow the actual data/control path. Redact secrets from logs. If a previously working commit is known, consider a bounded git bisect with a reliable pass/fail command.
3. Rank hypotheses by evidence and specify an observation that would distinguish each. Change one variable at a time. Use a minimal fixture, temporary diagnostic or bounded profiler run to isolate the first incorrect state.
4. Add a check that fails for the observed mechanism and passes after the smallest fix. Preserve adjacent behavior and remove temporary diagnostics. Re-run the original reproduction and nearby tests.
5. Report reproduction, cause, fix and checks. If reproduction or cause remains uncertain, give the observed facts and the missing evidence separately.

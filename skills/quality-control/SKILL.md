---
name: quality-control
description: Verify a substantive repository change or release candidate and report readiness with evidence. Skip for brainstorming and changes with no runnable or inspectable deliverable.
---

# Quality control

1. Map acceptance criteria and diff risks to checks. Read project test commands and CI configuration. Start with the narrowest checks that exercise changed behavior, then run relevant lint, type checks, builds and regression suites.
2. Verify through the normal entry point. Include boundary inputs, existing data and expected failures where affected. For outputs that ship, inspect the built artifact or exercise it in the target runtime when feasible.
3. Record commands, exit results, environments and relevant versions. For a failure, identify whether there is evidence that it predates the change, is environmental or follows from it. Avoid repeated runs without a changed condition unless investigating flakiness.
4. Review the diff for accidental changes and missing deliverables. Summarize passed, failed and unrun checks with reasons and the resulting readiness decision.

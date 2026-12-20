---
name: project-architecture
description: Design module boundaries, data ownership, persistence and migration for a new subsystem or material architecture change. Skip for localized edits inside an established boundary.
---

# Project architecture

1. Identify workflows, change drivers, platform constraints, data lifetimes and failure modes. Map existing modules and dependency direction. Trace one representative request through input, processing, persistence and output.
2. Compare the smallest workable design against one credible alternative. Decide which module owns each invariant and record public contracts, error handling and why each new dependency or interface pays for itself.
3. Specify how data is serialized, versioned and recovered. For saves or schemas, test an old fixture, a new fixture and interrupted writes. Define migration order, compatibility window and rollback or recovery before destructive steps.
4. Identify cross-boundary risks such as duplicated writes, retries or concurrent updates. Prefer a single owner and make retry behavior explicit. Prototype only uncertain boundaries using a vertical slice.
5. Deliver a compact module/data-flow description, decisions, staged implementation and acceptance checks. Fit the design to current workflows and leave extension points where there is an evidenced need.

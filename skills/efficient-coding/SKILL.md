---
name: efficient-coding
description: Implement scoped repository changes with focused context and a verification budget. Use for feature work and refactors where preserving existing behavior matters. Skip for explanation-only requests or when a more specific workflow already covers the change.
---

# Efficient coding

1. Read the applicable repository instructions, working tree status, nearest entry point, current callers and relevant tests. Use targeted searches and bounded reads. Extend the search only when an uncovered caller, data shape or contract can change the solution.
2. Write down the acceptance condition and the smallest behavior-preserving boundary. Reuse an existing helper only if its contract fits. Trace persisted data and public callers before changing a shared API.
3. Choose a working strategy (these are effort levels):
   - **ECO** for local, reversible changes with a known contract. Read the immediate callers and run the narrowest meaningful check.
   - **STANDARD** by default. Check affected interfaces and adjacent behavior, run focused regression tests and the applicable static check.
   - **QUALITY** for cross-module, persistent-data or hard-to-reverse changes. Check failure paths, backward compatibility, rollback and relevant integration coverage.
4. Batch independent reads where possible. Keep confirmed facts, unresolved questions and command results in a compact working record. Retry only when an input, hypothesis or environment has changed. Use additional agents only when authorized and when independent work offsets coordination cost.
5. Review the diff against the acceptance condition and run the chosen checks. Return the change, observed results and residual gaps. Escalate effort when evidence shows the change crosses the original boundary.

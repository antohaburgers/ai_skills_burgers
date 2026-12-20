---
name: open-source-research
description: Evaluate maintained open-source components before adopting them. Use for dependency selection or replacement with compatibility and licensing constraints. Skip for routine use of a dependency already chosen.
---

# Open source research

1. Record the required API, runtime targets, resource limits, acceptable licenses and the baseline without a new dependency. Search package registries and upstream repositories using these constraints.
2. Shortlist two or three candidates. Verify an exact release, install/build requirements, direct and material transitive dependencies, maintenance signals and upstream advisories. Read the license at that release and identify attribution, source-distribution or redistribution obligations. Mark missing or ambiguous rights as unresolved.
3. Prototype the riskiest integration path in a scratch directory with representative input. Pin the version, measure only what the decision needs and record the commands and failure conditions. Inspect the package's install behavior before running it.
4. Compare candidates on observed compatibility, operational cost, license obligations and removal cost. Cite upstream URLs and release IDs. Report what the prototype proved and remaining assumptions. Keep the prototype isolated until integration is in scope.

Если не хватает готового компонента или ассета, открой [выборку открытых ресурсов](references/open-resources.md).

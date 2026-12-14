# Kairo Runtime — AI engineering infrastructure

[Source code](https://github.com/Kal-elSam/harness) · [npm package](https://www.npmjs.com/package/@kal-elsam/kairo-runtime)

**Role:** Creator and maintainer · **Status:** Open source

## Problem

A team using several AI coding environments has to decide which model can perform a task, whether it is available, and how to allocate limited provider quota without sacrificing quality.

## Engineering approach

Kairo complements gentle-ai rather than replacing its workflow authority. It combines provider eligibility, role-specific quality thresholds, quota signals and capability evidence to select eligible models. Feedback from execution can inform future selection. Unavailable signals remain unknown; unsupported automatic execution can require a manual handoff.

```mermaid
flowchart LR
    A[Task and role] --> B[Eligibility and quality checks]
    C[Quota and capability signals] --> B
    B --> D[Routing and fallback policy]
    D --> E[Agent environment]
    E --> F[Outcome feedback]
    F --> B
```

## Technical decisions

- Keep model/provider selection separate from the host workflow.
- Use project-scoped routing and configuration rather than one global assignment.
- Preserve existing configuration through previews, managed changes and backups.
- Expose operational evidence through CLI and MCP integrations.

## Evidence

The public repository contains the package manifest, source, automated tests, CI workflows, changelog and release documentation. [CI runs](https://github.com/Kal-elSam/harness/actions/workflows/ci.yml) and [npm](https://www.npmjs.com/package/@kal-elsam/kairo-runtime) are independently accessible. Adoption, cost savings and service-level outcomes are not claimed without measurements.

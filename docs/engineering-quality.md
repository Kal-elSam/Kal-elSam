# Engineering quality and delivery evidence

This page distinguishes publicly reproducible evidence from implementation descriptions of private projects. It is not a certification, penetration test or claim of production readiness.

## Public verification

| Project | What to inspect |
| --- | --- |
| Kairo Runtime | [Current CI](https://github.com/Kal-elSam/harness/actions/workflows/ci.yml), [dated CI run](https://github.com/Kal-elSam/harness/actions/runs/48414682919), [release workflow](https://github.com/Kal-elSam/harness/blob/main/.github/workflows/publish.yml), [security policy](https://github.com/Kal-elSam/harness/blob/main/SECURITY.md), [npm package](https://www.npmjs.com/package/@kal-elsam/kairo-runtime) |
| Profile automation | [Validation](../.github/workflows/validate-profile.yml), [public signal refresh](../.github/workflows/refresh-profile.yml), [contribution calendar refresh](../.github/workflows/refresh-contributions.yml), [public data contracts](public-data.md) |
| Portfolio | [Source](https://github.com/Kal-elSam/Portafolio) and [live portfolio](https://portfolio-devsam.vercel.app/) |

### A dated example

Kairo Runtime's main-branch CI run on 2026-12-09 completed successfully on Node.js 22 and 24. The Node.js 22 test log reports 9,761 passing and zero failing tests; other test statuses are not counted as passes. Smoke tests and package-content checks also succeeded. These are historical results tied to the [original run](https://github.com/Kal-elSam/harness/actions/runs/48414682919), not a current aggregate or a performance claim.

## Private system descriptions

- [ARI](../showcases/ari.md): conversation state, booking workflows, external integrations and application-level test commands.
- [Private Income Lab](../showcases/pil.md): Rust workspace boundaries, financial arithmetic, persistence, dashboard verification and CI security controls.

Private repositories are not queried by the profile automation. Their source, audit findings, secrets and customer or financial data are not part of the public evidence.

## Reading the evidence

Workflow badges show GitHub's reported workflow status. Historical test counts always carry a date and source. npm downloads include automated installs. Contributions indicate visible activity, not code quality, productivity or hours worked. No cost reduction, revenue, adoption or security guarantee is claimed without supporting evidence.

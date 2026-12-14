# Public engineering data contract

This repository is the public source for the profile and an optional future data source for the portfolio website. It never imports private repositories or credentials.

- [Public signals](../data/public-signals.json): schema_version 1; npm latest tag, dated downloads, and allowlisted repository push dates.
- [Contribution calendar](../data/contributions.json): schema_version 1; dated anonymous GitHub calendar snapshot. Days contain ISO dates, GitHub's own level (0–4), and a count when the public markup supplies it. Missing counts are null, never inferred. Publicly visible anonymous contribution aggregates can include private contributions if the account owner has opted to display them.
- If the source fails, the workflow fails visibly and preserves the last dated snapshot. The HTML calendar endpoint is not a guaranteed public API; no private PAT is used as a fallback.

- [Curated project catalog](../data/projects.json): schema_version 1; four selected public-facing descriptions, technologies, visibility, evidence type and showcase/asset links. Private implementations have no repository URL or package URL. The README gallery is generated from this allowlist with `python3 scripts/render_projects.py`; validation checks that the generated gallery matches the catalog. The website can consume this catalog in a separate reviewed integration.

## Website integration

The existing portfolio home contains a dedicated ContributionGraph component and a dated contributionSnapshot. Keep its visual design, routing and content. A future reviewed change can consume the versioned JSON at build time or with a cached server-side fetch, validate it and retain the last valid snapshot if the upstream fetch fails. Avoid direct browser requests, new dependencies and automatic deployment changes.

Use the portfolio's repository-specific spec, test, lint, build, review and approval process. This document does not modify the website or its deployment.

# Profile design and tooling

The profile uses a small allowlist of public sources and generated assets. It does not query private repositories, use personal access tokens or publish artificial activity.

| Tool | Decision |
| --- | --- |
| [beautify-github-profile](https://github.com/rzashakeri/beautify-github-profile), [github-readme-profile](https://github.com/CondorCoders/github-readme-profile), [awesome-github-readme-tools](https://github.com/HenryLok0/awesome-github-readme-tools) | Design and discovery references |
| [markdown-badges](https://github.com/Ileriayo/markdown-badges), [Shields.io](https://shields.io/) | Selective, meaningful badges; Shields used |
| [Capsule Render](https://github.com/kyechan99/capsule-render) | Alternative to the locally stored SVG banner |
| [Readme Typing SVG](https://github.com/DenverCoder1/readme-typing-svg) | Optional; static headline avoids moving text |
| [Metrics](https://github.com/lowlighter/metrics) | Reassess if additional data is required; no broad token for presentation |
| [Skill Icons](https://github.com/tandpfun/skill-icons) | Used for technology icons |
| [GitHub Readme Stats](https://github.com/anuraghazra/github-readme-stats) | Alternative; public signals dashboard is generated in-repo |
| [Profile Cards Action](https://github.com/seijikohara/profile-cards-action) | Alternative; custom SVG project cards do not require third-party execution |
| [GitHub Profile 3D](https://github.com/yoshi389111/github-profile-3d-contrib) | Optional decoration; native contribution calendar already available |
| [GitSkins](https://github.com/Furina-he/gitskins) | Design reference; GitHub profile layout remains platform-controlled |
| [pixelartgifs](https://github.com/hackwithdev/pixelartgifs) | Decorative; not used |

## Maintenance

- Edit the public profile and case studies directly.
- The weekly workflow refreshes npm and public repository metadata; it writes the managed README section and the public signals SVG only when they change.
- Project cards are locally stored SVG files, intentionally curated rather than automatically importing private metadata.
- The profile generator uses Python's standard library, validates data and preserves the rest of the README.
- Private projects are represented by sanitized, high-level summaries. Never copy private files, credentials or customer data into this repository.

## Theme and activity

- Native picture elements choose locally stored light and dark SVG variants. No browser extension is required.
- A separate weekly workflow refreshes the anonymously visible GitHub calendar. It fails closed on invalid or stale data and preserves the prior dated snapshot.
- The profile publishes versioned JSON for reuse by the website; see [public data contract](public-data.md).

- A read-only validation workflow tests both generators, checks relative links and SVG safety, and verifies the public data contracts on pushes and pull requests.

- [Engineering quality evidence](engineering-quality.md) links to dated public checks and records the boundaries of private-project descriptions. Historical test counts are not generated or extrapolated from activity.

- The selected project gallery is generated offline from `data/projects.json`. Edit the curated catalog, run `python3 scripts/render_projects.py`, and commit both the catalog and README. Existing validation rejects a stale gallery or unapproved repository links. Private projects remain manually curated.

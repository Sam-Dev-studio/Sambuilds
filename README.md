<div align="center">

# Sam Builds

### Useful software. Built carefully.

Web experiences · Business tools · Developer utilities

[Portfolio](https://sam-dev-studio.github.io/Sambuilds/) · [Start a project](https://github.com/Sam-Dev-studio/Sambuilds/issues/new?template=project-inquiry.yml) · [GitHub profile](https://github.com/Sam-Dev-studio)

[![CI](https://github.com/Sam-Dev-studio/Sambuilds/actions/workflows/ci.yml/badge.svg)](https://github.com/Sam-Dev-studio/Sambuilds/actions/workflows/ci.yml)

</div>

---

## Web concepts

A collection of five self-directed website concepts exploring different business contexts. These are portfolio exercises, not commissioned client websites.

| Concept | Industry | Preview |
| --- | --- | --- |
| [Atelier Dental](sites/atelier-dental.html) | Healthcare | [Open](https://sam-dev-studio.github.io/Sambuilds/sites/atelier-dental.html) |
| [Solstice House](sites/solstice-house.html) | Boutique hospitality | [Open](https://sam-dev-studio.github.io/Sambuilds/sites/solstice-house.html) |
| [Northline Legal](sites/northline-legal.html) | Professional services | [Open](https://sam-dev-studio.github.io/Sambuilds/sites/northline-legal.html) |
| [Ember & Oak](sites/ember-and-oak.html) | Food and dining | [Open](https://sam-dev-studio.github.io/Sambuilds/sites/ember-and-oak.html) |
| [Arcform Digital](sites/arcform-digital.html) | Digital products | [Open](https://sam-dev-studio.github.io/Sambuilds/sites/arcform-digital.html) |

## Business software prototype

### [frontdesk](software/frontdesk)

A local booking-system prototype with a customer booking flow, staff view, REST API, and SQLite database.

- Node.js 22.13+; no third-party packages.
- Validates booking requests and prevents double-booking at the database level.
- Includes tests for important API behaviour.
- Runs locally; it is not a production-hosted service. See its README for setup and deployment requirements.

## Developer tools and systems projects

| Project | Purpose | Stack |
| --- | --- | --- |
| [samsh](software/samsh) | Unix-style shell with pipelines, redirection, and background commands | C11 |
| [agentkit](software/agentkit) | Offline Markdown skill runner for coding-agent workflows | Python |
| [pulse](software/pulse) | Terminal system status: load, memory, uptime, process count | Python |
| [forge](software/forge) | Project scaffolding for Python CLI, C tools, and Node projects | Python |
| [tally](software/tally) | Offline terminal expense tracker backed by local SQLite | Python, SQLite |

Each tool has its own README and tests.

## Browser experiments

- [Royal Chess](games/chess.html) — chess against a computer opponent. [Play](https://sam-dev-studio.github.io/Sambuilds/games/chess.html)
- [Star Siege](games/siege.html) — space shooter with boss waves. [Play](https://sam-dev-studio.github.io/Sambuilds/games/siege.html)
- [Citadel Defence](games/citadel.html) — tower defence over twenty waves. [Play](https://sam-dev-studio.github.io/Sambuilds/games/citadel.html)
- [Afterglow](games/afterglow.html) — two-mode browser game.
- [Neon Dash](games/neon-dash.html) — endless runner.

[All games](https://sam-dev-studio.github.io/Sambuilds/games/) · [Open the live portfolio](https://sam-dev-studio.github.io/Sambuilds/) · [Photo credits](CREDITS.md)

## Quality checks

GitHub Actions runs tests for all six software projects on pushes and pull requests. The workflow covers the C shell, four Python tools, and the Node.js booking prototype.

[View the CI workflow](.github/workflows/ci.yml)

## Project inquiries

Have a website, workflow, or software problem to solve? [Open a project inquiry](https://github.com/Sam-Dev-studio/Sambuilds/issues/new?template=project-inquiry.yml) with the desired outcome, key requirements, and timeline.

Project inquiries are public. Do not include credentials, customer records, or confidential business information.

---

<div align="center">

*Understand the problem. Build the right thing.*

</div>

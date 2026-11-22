# How I work

I build software products by directing AI coding agents. I decide what to build and why, the agents write most of the code, and a set of written rules controls how that code gets reviewed, merged and released.

This repository describes those rules. It is for two kinds of reader: people who want to know how I deliver, and teams that are starting to use coding agents and want to see a setup that runs every day on real products.

## What this setup has delivered

| Measure | To date |
| --- | --- |
| Products | 4 private product repositories: a web and mobile career-readiness platform, an events platform, a boat marketplace and a marketing site |
| Merged pull requests | 2,000+ since March 2026, about 1,600 of them since September 2026 |
| Agent platforms | Codex and Claude Code, each reviewing the other's work |
| Written workflow | 12 skills of my own, 12 worker profiles, one delivery specification shared by all four repositories |
| Team shape | One person directing, agents implementing, a human tester confirming fixes |

The product case studies are in [selected-products](https://github.com/gokselkacar/selected-products).

## The delivery loop

```mermaid
flowchart TD
    A[Scope and acceptance criteria] --> B[Coordinator session]
    B --> C[Worker writes the change in its own worktree]
    C --> D[Coordinator re-runs the checks]
    D --> E[Reviews matched to risk tier]
    E --> F{Coordinator judges each finding}
    F -->|valid and in scope| C
    F -->|clean| G[Independent verdict on the exact commit]
    G --> H[Merge gate]
    H --> I[Release tag]
    I --> J[Deploy to dev]
    J --> K[Verify the live behaviour]
    K --> L[Staging and production, each with my approval]
```

Three ideas carry most of the weight.

1. **One coordinator, many workers.** I talk to one session. It hands bounded tasks to workers, and only it may open pull requests, merge or deploy. Every approval I give lives in one place.
2. **Reviews inform, the coordinator decides.** A review bot or a second model gives a point of view. The coordinator checks each finding against the code before acting on it.
3. **A worker saying "done" proves nothing.** A change counts as done when a worker that did not write it has run it and the checks pass on the exact commit being merged.

## Pages

| Page | What it covers |
| --- | --- |
| [Operating model](docs/01-operating-model.md) | The coordinator, the workers, and what a worker brief contains |
| [Review and merge](docs/02-review-and-merge.md) | Risk tiers, how findings are judged, the merge gate |
| [Authority and safety](docs/03-authority-and-safety.md) | What agents do alone, what waits for me, and the guards that hold either way |
| [Memory and decisions](docs/04-memory-and-decisions.md) | How agents find what was already decided, and how long sessions keep their place |
| [Working with the owner](docs/05-working-with-the-owner.md) | How agents ask me questions and what they do while I'm away |
| [Cost and quality](docs/06-cost-and-quality.md) | Choosing models, keeping tests honest, keeping the CI bill down |
| [Where to start](docs/07-where-to-start.md) | The order I would set this up in for a team new to coding agents |

Templates you can copy: a [worker brief](templates/worker-brief.md), a [decision packet](templates/decision-packet.md) and a [task tracker](templates/task-tracker.md).

## What is not here

The product source code, my full skill and instruction files, customer details, security configuration and assessment content stay private. This repository gives the method and its shape. The working files contain details that belong to the company and its customers.

## Contact

- [LinkedIn](https://www.linkedin.com/in/gokselkacaroglu/)
- [goksel.kacar@hotmail.com](mailto:goksel.kacar@hotmail.com)

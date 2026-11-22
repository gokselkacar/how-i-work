<img src="./assets/readme/banner.webp" width="100%" alt="How I work. The rules my team of AI agents works under. Operating model, review, authority, memory and cost.">

# How I work

I work with a team of AI agents that I set up and direct. I decide what to build and why, the agents do most of the hands-on work, and a set of written rules controls how that work gets reviewed, merged and released.

This repository describes those rules. Most of it is about software delivery, because that is where a mistake costs the most. The same setup also runs marketing copy, product films, documents and daily operations.

Other people working with coding agents may find parts of it useful.

## Where it runs

I use this setup every day as AI Solution Developer at StartNew Technologies, on a web and mobile career-readiness platform, an events platform, a boat marketplace and a marketing site.

<img src="./assets/readme/numbers.webp" width="100%" alt="At StartNew Technologies: 2,000+ merged pull requests since March 2026. 4 products across web, mobile and cloud. 10,000+ assessment questions curated with AI-assisted checks. 2 agent platforms, each reviewing the other's work.">

<img src="./assets/readme/system.webp" width="100%" alt="What I maintain behind the rules: 12 skills I wrote for recurring jobs, 12 worker profiles each with a fixed model, effort and tool set, 3 review tiers set by the files a change touches, and 1 delivery specification shared by every repository.">

About 1,600 of those pull requests were merged since September 2026. The team is one person directing, agents doing the hands-on work, and a human tester confirming fixes. The product case studies are in [selected-products](https://github.com/gokselkacar/selected-products).

## The delivery loop

<img src="./assets/readme/delivery-loop.webp" width="100%" alt="The delivery loop in four stages. 1, Plan, me and the coordinator: scope and acceptance criteria, then the coordinator splits the work into bounded tasks. I decide what gets built. 2, Build and review, agents on their own: a worker writes the change in its own worktree, the coordinator re-runs the checks, reviews are matched to the risk tier, and the coordinator judges each finding. 3, Merge and dev, agents on their own: an independent verdict on the exact commit, the merge gate, a release tag, a deploy to dev, and a check of the live behaviour. 4, Release, agents prepare and I approve: the same tag is deployed to staging, a smoke test runs and a human tester confirms, the same tag is deployed to production, and the live behaviour is checked. Each deploy waits for me. A failed check at any stage sends the change back to the worker, and nothing moves forward until it passes.">

The amber diamonds are checks. On production, a failed check can mean rolling back first and fixing afterwards.

Three ideas carry most of the weight.

<img src="./assets/readme/three-ideas.webp" width="100%" alt="1. One coordinator, many workers: I talk to one session. It hands bounded tasks to workers, and only it may open pull requests, merge or deploy. 2. Reviews inform, the coordinator decides: a review bot or a second model gives a point of view, and the coordinator checks each finding against the code. 3. Done gets a second look: a change counts as done when a worker that did not write it has run it, on the exact commit being merged.">

## Pages

| Page | What it covers |
| --- | --- |
| [Operating model](docs/01-operating-model.md) | The coordinator, the workers, and what a worker brief contains |
| [Review and merge](docs/02-review-and-merge.md) | Risk tiers, how findings are judged, the merge gate |
| [Authority and safety](docs/03-authority-and-safety.md) | What agents do alone, what waits for me, and the guards that hold either way |
| [Memory and decisions](docs/04-memory-and-decisions.md) | How agents find what was already decided, and how long sessions keep their place |
| [Working with the owner](docs/05-working-with-the-owner.md) | How agents ask me questions and what they do while I'm away |
| [Cost and quality](docs/06-cost-and-quality.md) | Choosing models, keeping tests honest, keeping the CI bill down |
| [Where I would start again](docs/07-where-to-start.md) | The order I would set this up in if I started again |

Three templates I use are in this repository: a [worker brief](templates/worker-brief.md), a [decision packet](templates/decision-packet.md) and a [task tracker](templates/task-tracker.md).

## What is not here

The product source code, my full skill and instruction files, customer details, security configuration and assessment content stay private. This repository gives the method and its shape. The working files contain details that belong to the company and its customers.

## Contact

<a href="https://www.linkedin.com/in/gokselkacaroglu/"><img src="./assets/readme/pill-linkedin.webp" height="36" alt="LinkedIn"></a>&nbsp;
<a href="mailto:goksel.kacar@hotmail.com"><img src="./assets/readme/pill-email.webp" height="36" alt="Email"></a>

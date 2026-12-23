<p>
<picture>
  <source media="(max-width: 720px)" srcset="./assets/readme/guide-header-small.svg">
  <img src="./assets/readme/banner.webp" width="100%" alt="How I work. The rules my team of AI agents works under. Operating model, review, authority, memory and cost.">
</picture>
</p>

I set the goals and the limits. I work mainly with Claude Code and Codex. The agents do most of the hands-on work. Before a change can merge, a different agent has to show that it works.

I wrote rules for how agents review, merge and release code. I also use the team for marketing copy, product films, documents and daily operations.

**[Try the projects](https://gokselkacar.github.io/how-i-work/)** · [Compare local and hosted models](https://gokselkacar.github.io/how-i-work/comparison/) · [Explore the workflow examples](https://gokselkacar.github.io/how-i-work/#workflow)

## What did I decide?

I used to repeat the same approvals in different chats. I built [`decisions`](https://gokselkacar.github.io/how-i-work/commands/#decisions) to find what I decided and [`recall`](https://gokselkacar.github.io/how-i-work/commands/#recall) to search the work behind it. In the tea shop example, one command finds the completed backup test. The other also finds how long the restore took.

[Run both commands](tools/decision-search/README.md#try-both-commands)

## Which rule applies?

An agent found a two-day pickup rule for an order placed in April. The rule took effect in May. In a test with fictional records, I checked whether giving the search a date and the conditions for each rule would put the right source first.

[Move the order date](https://gokselkacar.github.io/how-i-work/recall/) · [Read the case study](tools/recall-evaluation/case-study.md) · [Check the counts](tools/recall-evaluation/)

## The decision the index missed

A search for an old decision came back empty. The decision was still in the file. My index had dropped the end of a long table.

**[Explore the 151 rows](https://gokselkacar.github.io/how-i-work/decision-rows/)** · [Compare nine search checks](https://gokselkacar.github.io/how-i-work/decision-check/) · [Run the example](tools/decision-search/README.md#run-the-example) · [Code](tools/decision-search/recall.py) · [What failed](tools/decision-search/README.md#what-failed)

## Why I kept two blocks

I wanted work agents to stay out of my personal notes without asking me more questions. In a seven-day replay, the guard blocked two extra commands. Both used a wildcard that matched my personal folder.

**[Try the guard examples](https://gokselkacar.github.io/how-i-work/context-separation/#try)** · [Read the case study](docs/09-context-separation.md) · [Run it offline](tools/context-demo/)

## Who checks the change?

<p>
<picture>
  <source media="(max-width: 720px)" srcset="./assets/readme/review-flow-small.svg">
  <img src="./assets/readme/review-flow.svg" width="100%" alt="A worker writes the change. The coordinator judges review findings. A different worker verifies the result. Failed checks go back to the writer.">
</picture>
</p>

The coordinator checks each finding against the code. A worker who neither wrote nor fixed the change tests the exact version proposed for merge.

**[Try the review](https://gokselkacar.github.io/how-i-work/review/)** · [Follow the example from brief to decision](docs/08-worked-example.md) · [See the review rules](docs/02-review-and-merge.md)

## The delivery loop

1. **Plan.** I set the goal and how to tell whether it works. One coordinator gives each worker a bounded task.
2. **Build and review.** Workers use separate worktrees. The files they touch determine the review tier. A failed check sends the change back.
3. **Verify and merge.** The coordinator checks the independent verdict, reviews and CI results against the same commit. The team checks the release in development.
4. **Release.** The coordinator checks what I authorised for that environment. A human tester checks fixes. After a release, the team checks the live behaviour.

<details>
<summary>See the full delivery diagram from November 2026</summary>

<img src="./assets/readme/delivery-loop.webp" width="100%" alt="The delivery loop in four stages. 1, Plan, me and the coordinator: scope and acceptance criteria, then the coordinator splits the work into bounded tasks. I decide what gets built. 2, Build and review, agents on their own: a worker writes the change in its own worktree, the coordinator re-runs the checks, reviews are matched to the risk tier, and the coordinator judges each finding. 3, Merge and dev, agents on their own: an independent verdict on the exact commit, the merge gate, a release tag, a deploy to dev, and a check of the live behaviour. 4, Release, agents prepare and I approve: the same tag is deployed to staging, a smoke test runs and a human tester confirms, the same tag is deployed to production, and the live behaviour is checked. Each deploy waits for me. A failed check at any stage sends the change back to the worker, and nothing moves forward until it passes.">

The amber diamonds mark checks. This diagram shows the approval rules for that setup at the time. On production, a failed check can mean rolling back first.

</details>

## Where I use it

As AI Solution Developer at StartNew Technologies, I lead the day-to-day product and development work on [four products](https://github.com/gokselkacar/selected-products#at-startnew-technologies). StartNew Technologies owns the products. I also direct product films and review copy and documents.

By November 2026, the private repositories had 2,000+ merged pull requests since March. About 1,600 of those had merged since September. These counts cover work across the four products. They don't measure revenue, productivity or how much code any one person wrote.

## Templates

Start with the [worked example](docs/08-worked-example.md). The [worker brief](templates/worker-brief.md) sets the limits. The [task tracker](templates/task-tracker.md) records the evidence. The [decision packet](templates/decision-packet.md) puts an approval in front of me.

## Pages

| Page | What it covers |
| --- | --- |
| [Operating model](docs/01-operating-model.md) | The coordinator, the workers, and what a worker brief contains |
| [Review and merge](docs/02-review-and-merge.md) | Risk tiers, how findings are judged, the merge gate |
| [Authority and safety](docs/03-authority-and-safety.md) | What agents do alone, what waits for me, and the guards that hold either way |
| [Memory and decisions](docs/04-memory-and-decisions.md) | How agents find what was already decided, and how long sessions keep their place |
| [Work and personal context](docs/09-context-separation.md) | A missed check in Codex and what I learned from replaying seven days of agent activity |
| [How agents work with me](docs/05-how-agents-work-with-me.md) | How agents ask me questions and what they do while I'm away |
| [Cost and quality](docs/06-cost-and-quality.md) | Choosing models, keeping tests honest, keeping the CI bill down |
| [Where I would start again](docs/07-where-to-start.md) | The order I would set this up in if I started again |

## What stays private

Product source code, customer details, assessment content, security settings and my full agent instructions stay private. The [decision search](tools/decision-search/) includes invented examples you can run locally.

## Contact

<a href="https://www.linkedin.com/in/gokselkacaroglu/"><img src="./assets/readme/pill-linkedin.webp" height="36" alt="LinkedIn"></a>&nbsp;
<a href="mailto:goksel.kacar@hotmail.com"><img src="./assets/readme/pill-email.webp" height="36" alt="Email"></a>

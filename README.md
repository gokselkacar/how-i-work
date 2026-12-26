# AI projects by Goksel Kacaroglu

<a href="https://gokselkacar.github.io/how-i-work/">
<picture>
  <source media="(max-width: 720px)" srcset="./assets/readme/home-small.webp">
  <img src="./assets/readme/home.webp" width="100%" alt="Goksel Kacaroglu, AI Solution Developer. I build AI workflows and test where they fail. Beside it, one row in a downloaded file says East and should say West.">
</picture>
</a>

**[All projects](https://gokselkacar.github.io/how-i-work/)** · [Read the guides](#pages) · [Read the templates](#templates)

You can try each project in your browser. All the demos use fictional data. Here you'll also find the code for Recall and the rules I set for my AI helpers, also called agents.

## Projects

| Project | What I found | Links |
| --- | --- | --- |
| **AI Product Guide Checker** | I check whether a help guide still gives the right result after a software update. In 8 of 32 fictional updates, the error was inside the downloaded file. None of the AI models could see it in a screenshot. Checking the files caught all 8. | [Demo](https://gokselkacar.github.io/how-i-work/guide-checker/) · [Code](https://github.com/gokselkacar/ai-product-guide-checker) |
| **Bilingual AI Returns Desk** | I tested 34 clear fictional messages in English and Turkish. Extra checks stopped 22 of 25 bad replies and 7 of 9 good ones. Those counts are preliminary because an AI made the first judgement about which replies were bad. The AI missed 3 of 12 customers who needed a person to step in. The checks missed those same 3. When I ran new checks on 64 saved test replies, staff could approve 0 of 39 replies an AI judged bad, down from 1 of 39. | [Demo](https://gokselkacar.github.io/how-i-work/returns-desk/) · [Code](https://github.com/gokselkacar/bilingual-ai-returns-desk) |
| **Private vs. Hosted AI** | Can AI spot one changed detail in a product listing? The first three models shown each passed all 16 clear pairs of listings. Four more pairs are disputed because the supplier's wording leaves room for doubt. A person needs to decide those. | [Demo](https://gokselkacar.github.io/how-i-work/listings/) · [Code](https://github.com/gokselkacar/private-vs-hosted-ai) |
| **Recall** | Recall helps my AI assistants find current decisions and the notes behind them. It put the right record first for 20 of 30 questions. A prototype given extra information, including rule dates entered by hand, did so for 29 of 30. I didn't test the answers. | [Demo](https://gokselkacar.github.io/how-i-work/recall/) · [Code](tools/decision-search/) |
| **Counted Three Times** | I tested database instructions written by AI in a language called SQL. The instructions gave the right totals for the first orders. Then they counted one $9.50 order three times and reported $28.50. | [Demo](https://gokselkacar.github.io/how-i-work/counted-three-times/) · [Code](https://github.com/gokselkacar/counted-three-times) |
| **Eight weeks after launch** | I tested five alarms for spotting old dates in an assistant's replies. In all 30 simulated tests, comparing the assistant's dates with the policy triggered an alarm that included an old date. In 6 of those tests, another issue triggered an earlier alarm. | [Demo](https://gokselkacar.github.io/how-i-work/eight-weeks-after-launch/) · [Code](https://github.com/gokselkacar/eight-weeks-after-launch) |
| **Trick Emails** | I gave 12 trick emails to eight AI models. With the Returns Desk's full instructions, none fell for a trick. With only the shop policy, the smallest model confirmed two fake refund approvals. Staff could approve only 48 of 96 replies to honest customers. | [Demo](https://gokselkacar.github.io/how-i-work/trick-emails/) · [Code](https://github.com/gokselkacar/trick-emails) |
| **Does this invoice match?** | I ran ten fixed checks on 30 fictional bakery invoices. They stopped 15 of 18 wrong ones. Seven of eight AI models caught all three errors visible only in the notes. Three of those seven missed a wrong tax rate the checks always catch. | [Demo](https://gokselkacar.github.io/how-i-work/invoice-check/) · [Code](https://github.com/gokselkacar/invoice-check) |

A script played the assistant in the alarm tests. I tested eight AI models on the trick emails and invoices. Each model answered the emails twice, once with the full instructions and once with only the shop policy. Each model checked the invoices once.

[Compare five tasks](https://gokselkacar.github.io/how-i-work/comparison/) shows where the models disagreed. One model ran locally and two ran on a provider's computers.

## Recall

I kept repeating the same approvals in different chats, so I built Recall to search past decisions. The `decisions` command finds what I decided. The `recall` command also searches the notes behind each decision. When I replace a rule, Recall lists the old one separately under history.

Two tests on fictional records show where it failed.

- **Missing rows.** Recall read only 65 of the 151 rows in a long table without reporting an error. After the fix, it read all 151.
- **The wrong date.** For a pickup order placed in April, Recall's first result was a rule that starts in May. On 30 other test questions, Recall put the right record first 20 times. A prototype put it first 29 times on those same questions. The prototype also received dates, links between rules and any known details that could affect which rule applied, such as whether the order was for pickup. Someone has to add the dates and links by hand for every rule that needs them. I tested only which record came first. I didn't test the answers.

**[Try the search](https://gokselkacar.github.io/how-i-work/recall/#search)** · [Move the order date](https://gokselkacar.github.io/how-i-work/recall/#timeline) · [See how a search can mislead](https://gokselkacar.github.io/how-i-work/recall/#reliability) · [Run it yourself](tools/decision-search/README.md#try-both-commands) · [Read the date test](tools/recall-evaluation/case-study.md)

## Inside my workflow

I set the goals and the limits. I work mainly with Claude Code and Codex, and the agents do most of the hands-on work. Four small demos show the rules I set for them.

| Demo | What you can do | The written rules |
| --- | --- | --- |
| [Folder limits for AI](https://gokselkacar.github.io/how-i-work/context-separation/) | See what happens when a work search tries to open a personal folder. | [Work and personal context](docs/09-context-separation.md) |
| [What AI may do alone](https://gokselkacar.github.io/how-i-work/approvals/) | Guess which jobs can go ahead, which need my approval and which get blocked. | [Authority and safety](docs/03-authority-and-safety.md) |
| [Splitting a job between AI helpers](https://gokselkacar.github.io/how-i-work/job-split/) | Pick a job and watch riskier work get more checks. | [Operating model](docs/01-operating-model.md) |
| [Rechecking a change after review](https://gokselkacar.github.io/how-i-work/review/) | Break a shop page and see which check finds it. | [Review and merge](docs/02-review-and-merge.md) |

## How I check and release a change

<p>
<picture>
  <source media="(max-width: 720px)" srcset="./assets/readme/review-flow-small.webp">
  <img src="./assets/readme/review-flow.webp" width="100%" alt="One change, three roles. A worker writes the change. The coordinator judges the reviews. A different worker tests the result. A failed check sends the change back to the writer. The repaired change is version 2 and starts its checks again. Here 1 has passed and 2 are unchecked.">
</picture>
</p>

1. **Plan.** I set the goal and decide how to tell if the change works. One AI agent coordinates the work and gives each worker a task with clear limits.
2. **Build and review.** Each worker edits its own copy of the project. The number of reviews depends on which files change. If a check fails, the change goes back to the writer. Checks start again on the new version.
3. **Verify and merge.** A worker who did not write the change tests it. The coordinator makes sure that test, the reviews and the automatic checks all cover the same version. Agents then check the release on the development site.
4. **Release.** The coordinator checks what I've authorised for the site in question. A human tester checks fixes. After release, the agents check how the live site behaves. If a check fails there, the first step may be to restore the previous version.

[Follow one bug from brief to decision](docs/08-worked-example.md)

## Where I use it

As AI Solution Developer at StartNew Technologies, I lead the day-to-day product and development work on [four products](https://github.com/gokselkacar/selected-products#at-startnew-technologies). StartNew Technologies owns the products. I also direct product films and review copy and documents.

By November 2026, the private repositories for all four products had recorded 2,000+ merged pull requests since March. Each counts a proposed set of changes added to a project. About 1,600 of those requests were merged since September. These counts don't measure revenue, productivity or how much code any one person wrote.

## Templates

Start with the [worked example](docs/08-worked-example.md). The [worker brief](templates/worker-brief.md) sets the limits. The [task tracker](templates/task-tracker.md) records the evidence. The [decision packet](templates/decision-packet.md) puts the decision I need to make in one place.

## Pages

| Page | What it covers |
| --- | --- |
| [Operating model](docs/01-operating-model.md) | The coordinator, the workers, and what a worker brief contains |
| [Review and merge](docs/02-review-and-merge.md) | How risk affects reviews, how the coordinator weighs findings and when changes can be combined |
| [Authority and safety](docs/03-authority-and-safety.md) | What agents can do alone, what needs my approval and which limits always apply |
| [Memory and decisions](docs/04-memory-and-decisions.md) | How agents find past decisions and keep track of their work in long sessions |
| [Work and personal context](docs/09-context-separation.md) | A missed check in Codex and what I learned from replaying seven days of agent activity |
| [How agents work with me](docs/05-how-agents-work-with-me.md) | How agents ask me questions and what they do while I'm away |
| [Cost and quality](docs/06-cost-and-quality.md) | How I choose models, keep tests honest and control the cost of automated checks |
| [A worked example](docs/08-worked-example.md) | One bug, from the brief to the decision |
| [Where I would start again](docs/07-where-to-start.md) | The order I would set this up in if I started again |

## What stays private

Product source code, customer details, assessment content, security settings and my full agent instructions stay private. The public copy of [Recall](tools/decision-search/) comes with invented examples you can run on your own computer.

## Contact

[LinkedIn](https://www.linkedin.com/in/gokselkacaroglu/) · [Email](mailto:goksel.kacar@hotmail.com) · [GitHub profile](https://github.com/gokselkacar)

# Operating model

<picture>
  <source media="(max-width: 720px)" srcset="../assets/readme/operating-model-small.webp">
  <img src="../assets/readme/operating-model.webp" width="100%" alt="The operating model. I send goals, decisions and approvals to one coordinator. Questions and results come back. The coordinator plans the work, hands out tasks and checks what comes back. Only the coordinator may merge, release or deploy. It gives each worker one task as a written brief, and the worker returns the change or what it found. One worker writes the change in its own copy. Another worker reads it for mistakes. A different worker tries it like a customer. A worker never starts another agent, asks me a question, or pushes, merges or deploys.">
</picture>

**[Splitting a job between AI helpers](https://gokselkacar.github.io/how-i-work/job-split/)**. Pick a job and watch riskier work get more checks.

## One coordinator

I talk to one AI agent, the coordinator. It plans the work, assigns tasks to other agents called workers and checks their results. The coordinator is responsible for the final result. Only it may open a pull request, merge a change, create a release or deploy it.

I started with one session per task and one per repository. That failed in a specific way. An approval I gave in one chat did not count in another, so I spent my day visiting chats to repeat myself. With one coordinator, every approval sits in one conversation with its scope written down.

## Workers report directly to the coordinator

A worker gets one bounded task and reports back. Three rules keep workers predictable.

- A worker never starts another agent. Only the coordinator delegates.
- A worker never asks me a question. It returns the question to the coordinator, which asks me.
- A worker never pushes, merges or deploys. It returns a record of its changes (a diff), the commands it ran and the exit codes that show how each command ended.

## How I assigned the work

In November 2026, I used 12 worker profiles. I set the model, reasoning effort and available tools for each one. For recurring jobs, I wrote or adapted sets of instructions called skills. The coordinator followed the same delivery process across profiles and assigned one of [three review tiers](02-review-and-merge.md#review-by-risk) based on the files that changed.

I grouped the profiles by what the worker could do.

| Level | Can do | Used for |
| --- | --- | --- |
| Read | Read files and search | Analysis, review, digests of long documents |
| Inspect | Read plus run commands that change nothing | Running tests, checking live systems, reading results from automated checks (CI) |
| Exec | Edit files and run commands in a separate working copy (Git worktree) | Writing the change |

The coordinator picked the least expensive profile that could do the job. In the picture above, the worker that writes needed Exec. The one that reads could use Read. The one that tries the result needed Inspect.

## What a brief contains

A worker inherits nothing. It does not know the conversation, the rules or what was decided last week. So every brief states:

- the objective, in one or two sentences;
- the context it needs, as file paths and the specific earlier decisions that apply;
- what it owns and may change, and what it must leave alone;
- the constraints, such as "do not add a dependency";
- what done looks like;
- the evidence to return.

The [worker brief template](../templates/worker-brief.md) has the layout.

## One writer per file

Each worker that writes code gets its own Git worktree, created from the current main branch. Two workers never edit the same files at once. Some areas allow one writer at a time across the whole repository: the database schema, the dependency lockfile, identity and access rules, and the release pipeline.

Before any work starts, the coordinator checks what else is running: other sessions, open trackers, existing worktrees and uncommitted changes. If the new task overlaps with one in progress, it asks me before going further.

## Parallel where it helps

More workers do not always mean faster delivery. Tasks on a dependency chain have to merge in order, and reviews and my approvals are usually the narrow point. The coordinator runs workers in parallel across separate files and repositories, and prepares the next task on the chain while the current one is in review.

[All pages](../README.md#pages) · Next, [Review and merge](02-review-and-merge.md)

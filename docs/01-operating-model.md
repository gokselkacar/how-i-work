# Operating model

<img src="../assets/docs/operating-model.webp" width="100%" alt="The operating model. At the top, me. Goals, decisions and approvals go down to the coordinator, and questions and results come back up. The coordinator is the one session I talk to. It plans the work, hands out tasks, checks what comes back and owns the final result, and it is the only session that opens pull requests, merges, releases or deploys. Below it are three kinds of worker: a Read worker that reads and reviews, an Inspect worker that checks the live state with read-only commands, and an Exec worker that writes the change in its own worktree. The coordinator sends each worker one bounded task as a brief, and the worker returns a diff, the commands it ran and their exit codes. A worker never starts another agent, never asks me a question, and never pushes, merges or deploys.">

## One coordinator

I talk to one session, the coordinator. It plans the work, hands tasks to workers, checks what comes back and owns the final result. It is the only session that may open a pull request, merge, cut a release or deploy.

I started with one session per task and one per repository. That failed in a specific way. An approval I gave in one chat did not count in another, so I spent my day visiting chats to repeat myself. With one coordinator, every approval sits in one conversation with its scope written down.

## Workers are leaves

A worker gets one bounded task and reports back. Three rules keep workers predictable.

- A worker never starts another agent. Only the coordinator delegates.
- A worker never asks me a question. It returns the question to the coordinator, which asks me.
- A worker never pushes, merges or deploys. It returns a diff, the commands it ran and their exit codes.

I keep 12 worker profiles. Each profile fixes three things: the model, the reasoning effort and the tools. The tools come in three levels.

| Level | Can do | Used for |
| --- | --- | --- |
| Read | Read files and search | Analysis, review, digests of long documents |
| Inspect | Read plus run read-only commands | Checking live state, reading CI results |
| Exec | Edit files and run commands in a worktree | Writing the change |

The coordinator picks the cheapest profile that can do the task well. A review that needs to run tests goes to an inspect worker, not a read worker.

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

[How I work](../README.md) · Next, [Review and merge](02-review-and-merge.md)

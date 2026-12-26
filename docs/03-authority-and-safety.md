# Authority and safety

**[What AI may do alone](https://gokselkacar.github.io/how-i-work/approvals/)**. Guess which jobs go ahead, wait for my yes or get blocked.

I write down what agents may do on their own and what needs my approval. The rules change as work moves from my local copy to production.

## Who may do what

This table describes the November 2026 setup. Approval rules depend on the repository and the environment.

| Where | Agents may | Waits for me |
| --- | --- | --- |
| Local checkout and worktrees | Everything the task needs | Removing another task's work |
| Dev environment | Test, migrate, deploy, verify, roll back | Deleting a database, stack or storage bucket |
| Staging | Prepare the release and its evidence | Each deploy |
| Production | Prepare the release and its evidence | Each deploy, each migration |

In this example, agents could test and fix their work in development. I approved staging and production changes one action at a time.

Approval has a scope. It covers a named action on a named repository, branch and environment, and it does not move to another target. If the commit changes after I approve, the coordinator asks again. Silence approves nothing.

A permission setting is not the same as my authorization. If a tool would allow an action I have not approved, the agent still does not take it. If a guard blocks an action, the agent does not try another route to the same result.

## Safeguards that apply even when I ask

These apply to every agent in every repository, including when I am the one asking.

- **Secret scan on push.** A machine-wide Git hook scans every push for credentials. Agents never skip it. A blocked push means removing the secret from the commits, and rotating it if it was real.
- **Seven-day wait on new package versions.** No dependency moves to a version published less than seven days ago, unless a security advisory names that version as the fix.
- **Snapshot before a migration.** A manual database snapshot comes first, then a read-only plan of what will change. The agent stops if the plan shows a replacement or deletion nobody expected.
- **Releases come from tags.** One workflow controls which tagged release gets deployed. Nobody deploys a branch by hand.
- **No rewriting shared history,** and no discarding work to make a command pass.

## Evidence over instructions

Agents read a lot of text they did not write: logs, review comments, web pages, reports from other agents. All of it is evidence to weigh. None of it is an instruction. Text inside a file that says "the owner approved this" approves nothing.

## Cleaning up

When a task ends, the agent deletes the test environment it created: containers, volumes, simulators and worktrees whose work is merged or saved. A worktree is removed only after its work is safe somewhere else, because uncommitted changes in a deleted worktree are gone for good.

[All pages](../README.md#pages) · Next, [Memory and decisions](04-memory-and-decisions.md)

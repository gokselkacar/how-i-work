# Keeping work and personal context separate in Claude Code and Codex

On my Mac, work agents could read my private notes, and personal sessions loaded work rules and memory. I separated the two setups and added checks on what Claude Code and Codex could read. In a seven-day replay, the new setup added no prompts for ordinary work and blocked two more commands than the old one.

<picture>
  <source media="(max-width: 720px)" srcset="../assets/readme/context-replay-small.svg">
  <img src="../assets/readme/context-replay.svg" width="100%" alt="Seven-day replay. The first guard blocked 1,448 commands and the revised guard blocked 14 ordinary shell commands. Compared with my previous setup, ordinary work had zero extra prompts and two extra blocks.">
</picture>

## Why this matters

A Claude Code coordinator directs short-lived workers. An advisor supervises the coordinator, and Codex reviews the work. A private detail in a shared folder could end up in a commit or a review request sent to another model.

I wanted agents to handle routine work on their own. I set a target of zero new prompts and zero new blocks for ordinary work. I missed the second target.

One command listed folders. The other looped over them. Both used a wildcard that matched my personal folder. I kept both blocks because the agents can limit either command to the work folder.

## Try the folder check

Imagine a folder called `studio/`. It contains `work/` and `personal/`. Inside `work/` are two projects, `catalog/` and `site/`. Which command can a work agent run from `studio/`?

<details>
<summary><code>ls -d */</code></summary>

**Blocked.** The wildcard selects both `work/` and `personal/`. The agent only asked for names, but the pattern includes the protected folder itself.

</details>

<details>
<summary><code>ls -d work/*/</code></summary>

**Allowed.** This wildcard selects only `catalog/` and `site/`. The agent can list both without asking me.

</details>

**[Try all three examples live](https://gokselkacar.github.io/how-i-work/context-separation/#try)** · [Open the offline version](../tools/context-demo/README.md)

## What's in the kit

I keep the reusable tools in a private kit. Work and personal sessions share the tools. Each has its own rules, memory and search index.

- **Permission rules** in both tools deny direct access to protected files.
- **The guard** checks shell commands before they run. It follows `cd` and checks wildcards. It distinguishes commands that list names from those that read files.
- **[Decision search](../tools/decision-search/)** finds past decisions, notes and agent reports by words or meaning. The model runs on my Mac. Agents must search before editing rule files.
- **Generated loaders** include the text of imported rules so agents can start without an extra prompt. A check flags outdated copies.
- **Known limits.** The kit lists cases the guard can miss, including `pushd`, `eval` and variables that hold part of a path.

A Claude Code work session needs my approval for each search of my personal notes. In my setup, the Codex hook cannot request that approval, so it blocks the search.

I tested this setup with Claude Code and Codex. I’d use the same approach with another coding agent after checking how it loads instructions, enforces file permissions and runs hooks.

## When the guard never ran

In an isolated test, a scripted Codex run read a marker planted in a personal test folder. Codex skipped the hook that runs the guard because the hook was untrusted.

Before a work agent can start a review with `codex exec`, the guard checks that I trusted the hooks. It compares their settings with the fingerprint I recorded. Work sessions cannot record it. With the hooks trusted, the same probes could no longer read the markers.

## How we tested it

Claude Code and Codex ran in separate test configurations. The tests checked which rules loaded in each folder. When the guard file or hook was removed, the permission rules still denied the direct reads we tested.

The Claude Code coordinator checked review findings against the code. The replay compared guard decisions on about 27,000 Claude Code shell commands, 4,000 Codex shell commands and 10,000 other tool calls.

## Results so far

- **Guard revisions.** In the replay, the first guard blocked 1,448 commands. The revised guard blocked 14 ordinary shell commands.
- **Ordinary work.** Compared with my previous setup, the replay showed no new prompts and two new blocks. The listing and the loop are part of the 14.
- **Automated tests.** On December 20, 2026 (UTC), all 115 tests for decision search, hooks and the guard passed on both Python 3.12 and 3.15.
- **Daily use.** I switched my daily setup on December 20, 2026 (UTC). I don’t yet have a week of results from normal use.

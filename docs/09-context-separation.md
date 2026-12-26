# Keeping work and personal context separate in Claude Code and Codex

I separated work and personal sessions on my Mac and added a safety check called the guard. It checks shell commands before Claude Code or Codex runs them. I replayed seven days of past commands to see what would change. Compared with my earlier setup, the new one would have asked me no extra questions and blocked two additional commands. Both would have reached my personal folder.

<picture>
  <source media="(max-width: 720px)" srcset="../assets/readme/context-replay-small.webp">
  <img src="../assets/readme/context-replay.webp" width="100%" alt="Replay of seven days of past agent commands. The first guard blocked 1,448 commands. The revised guard blocked 14, all of which would have reached my personal folder. Compared with my earlier setup, the revised guard would have asked no extra questions. Two of the 14 commands were newly blocked.">
</picture>

## Why this matters

A Claude Code coordinator directs short-lived workers. Codex reviews the work. A private detail in a shared folder could end up in a commit or a review request sent to another model.

I wanted agents to handle routine work on their own. I set a target of no extra questions and no new stops. I missed the second one by two.

One command listed folders. The other went through them in turn. Both used a wildcard, a pattern that matched several folders, including my personal one. I kept both stops, because an agent can ask for the work folder alone and carry on.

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

**[Folder limits for AI](https://gokselkacar.github.io/how-i-work/context-separation/#try)**. Try a search that reaches a personal folder. You can also [open the offline version](../tools/context-demo/README.md).

## What's in the kit

I keep the reusable tools in a private kit. Work and personal sessions share the tools. Each has its own rules, memory and search index.

- **Permission rules** in both tools deny direct access to protected files.
- **The guard** checks shell commands before they run. It follows `cd` and checks wildcards. It distinguishes commands that list names from those that read files.
- **[Recall](../tools/decision-search/)** finds past decisions, notes and agent reports by words or meaning. The model runs on my Mac. Agents must search before editing rule files.
- **Generated loaders** include the text of imported rules so agents can start without an extra prompt. A check flags outdated copies.
- **Known limits.** The kit lists cases the guard can miss, including `pushd`, `eval` and variables that hold part of a path.

A Claude Code work session needs my approval each time it searches my personal notes. In my setup, the automatic check (hook) in Codex cannot ask for that approval, so it blocks the search.

I tested this setup with Claude Code and Codex. I'd use the same approach with another coding agent after checking how it loads instructions, enforces file permissions and runs hooks.

## When the guard never ran

In an isolated test, a scripted Codex run read a marker planted in a personal test folder. Codex skipped the hook that runs the guard because the hook was untrusted.

Before a work agent can start a review with `codex exec`, the guard checks that I trusted the hooks. The guard compares the current hook settings with a fingerprint I recorded to identify the settings I trusted. Work sessions cannot record that fingerprint. Once the hooks were trusted, the same tests could no longer read the markers.

## How I tested it

Claude Code and Codex ran in separate test configurations. The tests checked which rules loaded in each folder. When the guard file or hook was removed, the permission rules still denied the direct reads I tested.

The Claude Code coordinator checked review findings against the code. The replay compared guard decisions on about 27,000 Claude Code shell commands, 4,000 Codex shell commands and 10,000 other tool calls.

## Results so far

- **Guard revisions.** In the replay, the first guard blocked 1,448 commands and the revised guard blocked 14. All 14 would have reached my personal folder. They included searches that would have read it and two commands whose wildcard selected it.
- **Compared with my earlier setup.** The replay showed no extra questions and two new stops, the listing and the loop. Both are among the 14.
- **Automated tests.** On December 20, 2026 (UTC), all 115 tests for Recall, the hooks and the guard passed on both Python 3.12 and 3.15. The public copy of Recall has 32 of its own tests.
- **Daily use.** I switched my daily setup on December 20, 2026 (UTC). The counts of questions and blocked commands come from the replay. They do not cover daily use since then.

[All pages](../README.md#pages)

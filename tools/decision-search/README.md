# Decision search

This is the tool behind [Memory and decisions](../../docs/04-memory-and-decisions.md). It searches my recorded decisions, trackers and notes on my own machine. Its hook blocks an edit to a rule file until the agent has searched first.

I use it every day with Claude Code and Codex. This copy has my folder names, project names and decision text taken out. The logic is the same.

## What it does

`recall.py` indexes Markdown files into a local SQLite database and searches them.

- Each dated bullet and each decision row is one entry. A result points to one line, written as `path:line`. The agent reads about 40 lines around it and leaves the rest of the file alone.
- An entry ranks by how many of the question's words it holds. Rare words count more. Among close matches the newest comes first.
- `--decisions` keeps to decisions. That means the decision index, the rows of the decision log, memory notes and lines marked as the owner's words.
- Entries labelled as replaced, done or expired go into a separate history block. `--history` shows the whole chain, newest first.
- A profile lists what one project searches. The current folder picks the profile.

The other three files:

| File | What it does |
| --- | --- |
| `hook.py` | Three hooks. The first tells a new session where the decisions are. The second attaches a matching decision to my message. The third denies an edit to a rule file unless the same session searched in the last 30 minutes. |
| `chats.py` | Indexes past Claude Code and Codex transcripts, so `recall.py --chats` can search what was said. It masks strings shaped like keys and passwords before it stores them. |
| `check.py` | Compares the decision index with the decision log and lists what is out of step. |

## Run the example

You need Python 3.9 or newer. There is nothing to install.

The `example` folder holds an invented decision log, a decision index and one tracker for a small tea shop. `profiles/example.json` points at them.

```bash
cd tools/decision-search
```

```bash
python3 recall.py --profile example --decisions deploy weekday
```

The answer lists D-6 as the current decision. D-2 comes under history, because the index says D-6 replaced it.

```text
2026-03-16 · index · D-6 · .../example/decision-index.md:8
    - 2026-03-16 · D-6 · Deploys to production may happen on any weekday before 15:00. · status: current · related: replaces D-2
== Older or one-off entries (history only, do not follow; ...):
2026-01-20 · [REPLACED] index · D-2 · .../example/decision-index.md:6
    - 2026-01-20 · D-2 · Deploys to production happen on Tuesdays only. · status: superseded by D-6 (2026-03-16)
```

More to try:

```bash
python3 recall.py --profile example --history deploy
```

```bash
python3 recall.py --profile example --ref D-7
```

```bash
python3 recall.py --profile example --where
```

```bash
python3 check.py --profile example
```

`check.py` reports two log rows with no index line. I left D-3 and D-4 out of the index so the check has something to find.

The tests need no model and no network. They write only to a temporary folder.

```bash
python3 -m unittest discover -s tests
```

## Meaning search is optional

Word search works with nothing else installed. The search can also rank decisions by meaning. For that you need [Ollama](https://ollama.com) running, the `qwen3-embedding:0.6b` model pulled, and `numpy`.

With the model, `budget ceiling` finds the decision about the spending cap, which shares no word with it. Without the model the same search finds nothing, and the last line of the output says the model did not answer.

The model runs on your machine and no text leaves it. Set `AGENT_RECALL_EMBED_MODEL=off` to turn it off. On macOS the tool starts the Ollama app in the background if it is installed but not running.

## Use it on your own notes

1. Copy `profiles/example.json` and change the paths. `match` lists the folders where this profile applies. `decision_row` is a pattern for one row of your decision log.
2. Edit `profiles/global.json`. Every profile also searches what it lists, so put your memory notes and global rule files there.
3. Add the `bin` folder to your `PATH`. It gives you `recall` and `decisions`, the two commands the hook watches for.
4. Wire the hooks. For Claude Code this goes in `~/.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [
      {"hooks": [{"type": "command", "command": "python3 /path/to/decision-search/hook.py session-start", "timeout": 10}]}
    ],
    "UserPromptSubmit": [
      {"hooks": [{"type": "command", "command": "python3 /path/to/decision-search/hook.py prompt", "timeout": 10}]}
    ],
    "PreToolUse": [
      {"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash",
       "hooks": [{"type": "command", "command": "python3 /path/to/decision-search/hook.py pretool", "timeout": 10}]}
    ]
  }
}
```

The index and the search receipts live in `~/.cache/agent-recall`, readable by your user only. `AGENT_RECALL_CACHE` moves them.

## What it does not do

- It does not write or label decisions. I do that, or an agent does. The tool only reads.
- It does not judge whether a decision applies. It returns the line, and the agent still has to read it and cite it.
- It reads Markdown only.
- The edit block is a reminder and not a security control. Any internal error lets the edit through, so a broken hook never stops all work. Its check of shell commands is a pattern match, and an unusual command can get past it.
- It reads a label only at the start of an entry, or in the status field of an index line. A label inside a table cell is ignored. That is on purpose, because a new row often names the old one it replaces.
- It does not protect you from a repository you do not trust. It indexes the Markdown of the folder you work in, and a line there that reads like one of my decisions can be attached to my message. The agent tools already load that folder's `AGENTS.md` as instructions, so the tool adds little risk, but it adds no defence. A repository's own `.agent-recall.json` can only add files inside that repository.
- The word matching is crude. `production` also matches `product`.
- The hook that attaches a decision to a message stays silent on a small index like the example. It needs rare words to be sure of a match.
- It is for one person on one machine. There is no server and no sync.
- I run it on macOS. It should work on Linux. It will not run on Windows, because it uses file locks from `fcntl`.
- The chat reader depends on the transcript formats of two tools, and those formats change.

## What failed

On 2026-11-23 I found that the tool had been dropping decisions without any error.

One of my decision logs is a long table with the date in the first column. The indexer knew two kinds of entry: a dated bullet, and a table row that starts with an id such as `D-12`. My rows had no id, so the whole table became one block. A block is cut at 6,000 characters. Every row after the cut was missing from the index.

A search for one of those rows returned nothing. That reads the same as "no decision on record", which is the answer an agent trusts most.

The fix is three lines. A profile says what a decision row looks like, with `decision_row`, and each line that matches becomes its own entry. The test `test_last_row_of_a_long_table_is_found` builds a 150-row table and searches for the last row. It fails if you take the fix out.

The tool had no tests before that day. I wrote the ones in this folder for this copy.

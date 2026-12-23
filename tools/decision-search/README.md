# Decision search

This is the tool behind [Memory and decisions](../../docs/04-memory-and-decisions.md). It searches my recorded decisions, trackers and notes on my own machine. Its hook blocks an edit to a rule file until the agent has searched first.

I use decision search with Claude Code and Codex. This public version uses invented examples. It includes an index refresh fix that you can [test offline](#run-the-example).

## Try both commands

I built two commands that search the same local index. [`decisions`](https://gokselkacar.github.io/how-i-work/commands/#decisions) finds recorded decisions and entries marked as my words. [`recall`](https://gokselkacar.github.io/how-i-work/commands/#recall) searches more broadly, including trackers, notes and earlier reports.

In the fictional tea shop, I asked for a backup test before the spring sale. The [decision index](example/decision-index.md) says the test is done. Only the [tracker](example/notes/spring-sale-tracker.md) says how long the restore took.

From the repository root, run the commands below in a shell with Python 3.9 or newer and SQLite FTS5. The example profile uses three invented files. This run uses word search and a separate temporary cache.

```sh
(
  cd tools/decision-search/example || exit 1
  export AGENT_RECALL_EMBED_MODEL=off
  export AGENT_RECALL_PROFILE=example
  cache=$(mktemp -d) || exit 1
  export AGENT_RECALL_CACHE="$cache"
  ../bin/decisions backup restore
  ../bin/recall backup restore
)
```

The first command returns the completed decision, D-7. The second also returns the tracker entry on line 8. The restore took 14 minutes.

Try `backup` alone. Both searches show only D-7. The tool groups records by reference, so it skips the tracker entry when it follows the matching decision. Adding `restore` moves the tracker entry ahead of D-7 in `recall`. Both records then appear. The [interactive example](https://gokselkacar.github.io/how-i-work/commands/#decisions) shows all six recorded searches.

## What it does

`recall.py` indexes Markdown files into a local SQLite database and searches them.

- Each dated bullet and each recognised decision row is one entry. A result points to one line, written as `path:line`. The agent reads about 40 lines around it and leaves the rest of the file alone.
- An entry ranks by how many of the question's words it holds. Rare words count more. Among close matches the newest comes first.
- `--decisions` keeps to decisions. That means the decision index, the rows of the decision log, memory notes and lines marked as the owner's words.
- Entries labelled as replaced, done or expired go into a separate history block. `--history` shows the whole chain, newest first.
- A profile lists what one project searches. The current folder picks the profile.

Three related tools share the same profiles.

| File | What it does |
| --- | --- |
| `hook.py` | Three hooks. The first tells a new session where the decisions are. The second attaches a matching decision to my message. The third denies an edit to a rule file unless the same session searched in the last 30 minutes. |
| `chats.py` | Indexes past Claude Code and Codex transcripts, so `recall.py --chats` can search what was said. It masks strings shaped like keys and passwords before it stores them. |
| `check.py` | Compares the decision index with the decision log and lists what is out of step. |

## Run the example

Use Python 3.9 or newer with SQLite FTS5 on macOS or Linux. The example uses the standard library. From the repository root, run this command.

```bash
python3 -B tools/decision-search/demo.py
```

[The demo](demo.py) builds an invented tea shop log in a temporary folder. It indexes the log, changes one setting and repeats the search against the same file and database. It turns meaning search off. It does not read your notes or need a model.

```text
Search for "samovar rentals" in 151 invented decisions.
Without the row rule | 65/151 complete rows | no match
With the row rule | 151/151 complete rows | line 155
| 2026-04-30 | Samovar rentals stop for the winter. | the last row |
```

The count is the number of complete source rows found in the index. It measures coverage of this table. Line 155 includes four lines above the first decision. The search term appears only in the final row.

[See the regression test](tests/test_decision_search.py#L67-L81) · [Read what failed](#what-failed) · [Follow the review](../../docs/08-worked-example.md)

## Does the right decision come back?

At an invented print shop, poster orders used to ship on Fridays. A newer rule says they ship on weekdays. If the old decision has no status, the search puts the right answer first and still shows both rules as current.

**[Compare the two searches live](https://gokselkacar.github.io/how-i-work/decision-check/)** · [Read the evaluation](evaluate.py) · [Download the HTML](decision-check.html)

Switch between two recorded searches. Open each question to compare the expected answer with the one the tool returned.

<details>
<summary>See what changed when I marked the Friday rule as replaced</summary>

| Decision | Missing status | Marked as replaced |
| --- | --- | --- |
| D-20 · Ship on weekdays | First result | First result |
| D-2 · Ship on Fridays only | Also current | History |

The first result stayed the same. Checking only the top answer would have missed the conflict.

</details>

Run the checks from the repository root.

```bash
python3 -B tools/decision-search/evaluate.py
```

- **Seven searches.** The first result must match both the decision ID and its wording. The print shop and a bindery use the same IDs for different answers. A replaced or completed shop decision in the current results also fails the check.
- **Two messages.** Small talk and an automated notification should get no hint. A separate check confirms that the same hook gives a hint when someone asks about a matching rule.
- **One comparison.** The script removes the old status in a temporary copy, repeats the search, restores the status and checks both lists again.

The checks use invented records, a temporary index and word search. They don’t measure accuracy on real projects or with a language model. To generate a new offline report, run `python3 -B tools/decision-search/evaluate.py --html > results.html`.

## Look up a replaced decision

The `example` folder holds an invented decision log, a decision index and one tracker. [The example profile](profiles/example.json) points to them. Run the remaining commands from the tool folder. Use a temporary cache to keep the exercise separate.

```bash
cd tools/decision-search
export AGENT_RECALL_EMBED_MODEL=off
export AGENT_RECALL_CACHE="$(mktemp -d)"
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

Try the history, a single reference and the list of sources.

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

`check.py` reports two log rows with no index line. I left D-3 and D-4 out of the index so the check has something to find. Exit code 1 is expected for this example.

The tests need no model and no network. They write only to a temporary folder.

```bash
python3 -m unittest discover -s tests
```

## Meaning search is optional

If you set the variables above, start a fresh shell before trying meaning search. Word search works with nothing else installed. The search can also rank decisions by meaning. For that you need [Ollama](https://ollama.com) running, the `qwen3-embedding:0.6b` model pulled, and `numpy`.

With the model, `budget ceiling` finds the decision about the spending cap, which shares no word with it. Without the model the same search finds nothing, and the last line of the output says the model did not answer.

The model runs on your machine and no text leaves it. Set `AGENT_RECALL_EMBED_MODEL=off` to turn it off. On macOS the tool starts the Ollama app in the background if it is installed but not running.

## Use it on your own notes

1. Copy `profiles/example.json` and change the paths. `match` lists the folders where this profile applies. `decision_row` is a pattern for one row of your decision log.
2. Edit `profiles/global.json`. Every profile also searches what it lists, so put your memory notes and global rule files there.
3. Add the `bin` folder to your `PATH`. It gives you `recall` and `decisions`, the two commands the hook watches for.
4. Wire the hooks. The following example shows the Claude Code settings in `~/.claude/settings.json`.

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

One log had a date in its first column. The indexer recognised dated bullets and rows that started with an ID such as `D-12`. It treated the rest of the table as a single block and kept only the first 6,000 characters. In the demo that includes 65 complete decisions and part of the next one. A missing result looked like evidence that nobody had made a decision.

A profile can now specify a `decision_row` pattern. Each matching row becomes its own entry. A table with a different format still needs the right pattern. Long individual entries can still be cut off.

### Why a second search matters

A fresh index found the last row. An existing one still missed it after the pattern changed. The refresh used the file modification time to decide whether to parse it again. Even a full folder scan left that timestamp unchanged.

This public copy also checks the parsing settings and the source assigned to each file. A changed folder filter triggers a fresh scan. If two rules split a folder into notes and trackers, repeated searches keep those sources separate. Removing a source updates the document count used to weight search terms. The [tests](tests/test_decision_search.py) cover all three cases and a changed profile with an unchanged file.

[Back to the operating model](../../README.md)

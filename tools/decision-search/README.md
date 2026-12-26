# Recall

<a href="https://gokselkacar.github.io/how-i-work/recall/"><img src="../../assets/readme/recall.png" width="100%" alt="Recall. Find the current decision. Keep the old one behind it. A card marked Replaced says Fridays only. The card in front is marked Current and says poster orders ship on weekdays. Fictional print shop records."></a>

I built Recall so AI agents can look up decisions I made in earlier sessions. It searches my recorded decisions, trackers and notes on my own machine. It shows rules marked as replaced separately under history. An automatic check called a hook normally blocks edits to rule files unless the same session searched in the last 30 minutes. An internal error can let an edit through, so I use it only as a reminder.

**[Try it in your browser](https://gokselkacar.github.io/how-i-work/recall/)** · [How I use it](../../docs/04-memory-and-decisions.md)

I use Recall with Claude Code and Codex, two AI assistants that can edit files. This public version uses invented examples. You can [test offline](#run-the-example) how Recall updates its search index when the rule for reading a file changes but the file stays the same.

## Try both commands

Both commands search the same local index, a database of entries from my files. [`decisions`](https://gokselkacar.github.io/how-i-work/recall/#search) finds recorded decisions and entries marked as my words. [`recall`](https://gokselkacar.github.io/how-i-work/recall/#search) searches more broadly, including trackers, notes and earlier reports.

In the fictional tea shop, I asked for a backup test before the spring sale. The [decision index](example/decision-index.md) says the test is done. Only the [tracker](example/notes/spring-sale-tracker.md) says how long the restore took.

Open a terminal in the project's top folder and run the commands below. You'll need Python 3.9 or newer and SQLite FTS5 for word search. The example searches three invented files and keeps its search data in a separate temporary folder.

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

The first command finds decision D-7 under "Older or one-off entries". The backup test is done, so there's no instruction left to follow. The second command also finds the note on line 8 of the work log. It says the restore took 14 minutes.

Try `backup` alone. Both searches show only D-7. Recall groups records that refer to the same decision. With `backup` alone, D-7 ranks ahead of the tracker entry, so Recall skips that entry. Adding `restore` puts the tracker entry ahead of D-7 in `recall`, and both appear. The [interactive example](https://gokselkacar.github.io/how-i-work/recall/#search) shows all six recorded searches.

## What it does

`recall.py` indexes Markdown files into a local SQLite database and searches them.

- Each dated bullet and each recognised decision row is one entry. A result points to one line, written as `path:line`. The agent reads about 40 lines around it and leaves the rest of the file alone.
- For word search, Recall counts how many words from the question appear in each entry. Rare words count more. When matches are close, the newest entry comes first.
- `--decisions` limits the search to the decision index, decision log rows, memory notes and lines marked as the owner's words.
- Entries labelled as replaced, done or expired go into a separate history block. `--history` shows the whole chain, newest first.
- A search profile specifies which files Recall searches for a project. Recall uses the current folder to choose the profile.

Three related tools share the same profiles.

| File | What it does |
| --- | --- |
| `hook.py` | Runs three automatic actions called hooks. The first tells a new session where to find decisions. The second attaches a matching decision to my message. The third normally blocks edits to a rule file unless the same session searched in the last 30 minutes. |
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

The counts show how many of the table's 151 rows made it into the index in full. Only the final row contains the search term. It appears on line 155 because four lines come before the first decision.

[See the regression test](tests/test_decision_search.py#L67-L81) · [Read what failed](#what-failed) · [Follow the review](../../docs/08-worked-example.md)

## Does the right decision come back?

At an invented print shop, poster orders used to ship on Fridays. A newer rule says they ship on weekdays. If the old decision has no status, the search puts the right answer first and still shows both rules as current.

**[Compare the two recorded searches](https://gokselkacar.github.io/how-i-work/recall/#reliability)** · [Read the evaluation](evaluate.py) · [Offline report](decision-check.html)

The Recall page and the offline report show the same two recorded searches and nine checks. The report also lists the expected answer beside each returned one. `evaluate.py` writes the report, and a test checks that the saved copy matches a fresh run.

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

The checks use invented records, a temporary index and word search. They don't measure accuracy on real projects or with a language model. To generate a new offline report, run `python3 -B tools/decision-search/evaluate.py --html > results.html`.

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

If you set the variables above, start a fresh shell before trying meaning search. The earlier commands turned it off. Word search needs no additional software. To rank decisions by meaning, install `numpy`, download the `qwen3-embedding:0.6b` model and run [Ollama](https://ollama.com).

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

- Recall leaves the source decisions unchanged. I write and label them myself or have an agent do it.
- It does not judge whether a decision applies. It returns the line, and the agent still has to read it and cite it.
- Recall does not check when a rule takes effect. In a [test on fictional records](../recall-evaluation/case-study.md), the original search ranked the right record first for 20 of 30 questions with one correct source. A prototype given extra information about dates, conditions and links between rules did so for 29 of 30. This folder does not include the prototype.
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

With the new pattern, a fresh index found the last row. An existing index still missed it. Recall checked the file's modification time to decide whether to read it again. Changing the pattern left that time unchanged, so Recall skipped the file even during a full folder scan.

This public copy also checks the parsing settings and the source assigned to each file. A changed folder filter triggers a fresh scan. If two rules split a folder into notes and trackers, repeated searches keep those sources separate. Removing a source updates the document count used to weight search terms. The [tests](tests/test_decision_search.py) cover all three cases and a changed profile with an unchanged file.

[All projects](https://gokselkacar.github.io/how-i-work/) · [Back to the project overview](../../README.md)

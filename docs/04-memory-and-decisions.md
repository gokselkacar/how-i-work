# Memory and decisions

An agent starts each session knowing nothing about last week. Without help it asks me the same question twice, or quietly reverses something I decided a month ago. I use [Recall](https://gokselkacar.github.io/how-i-work/recall/) to find past decisions and a tracker file to record where each task stands.

## Search before recommending

Before an agent writes a rule, a plan or a worker brief, or recommends anything to me, it searches what is already on record. The search covers my recorded decisions, the trackers, the reference notes and earlier agents' reports. A second mode searches what I said in past sessions.

Recall can match the words I used or find the same idea in different words. For meaning search, a small model runs on my machine. The search text stays there.

The agent then cites what it found: the date, the reference and how it bears on the current work. If the search finds nothing, it says so. The rule is not to ask me again for a decision that is already recorded.

Before an agent edits a rule file, an automatic check called a hook looks for a search by that session in the last 30 minutes. It blocks the edit if it finds none. An internal error can let the edit through, so I treat it as a reminder.

## Changing my mind

I change decisions often. The newest one wins, and the old one stays as labelled history.

| Label | Meaning |
| --- | --- |
| SUPERSEDED | Fully replaced by a newer decision |
| NARROWED | Partly replaced, with a note on what still applies |
| UNTIL | Temporary, with its end date or condition |
| DONE | A one-off that already happened |

When a request contradicts something on record, the agent says so once before acting: "On this date you said X. This changes it to Y." Then it records the change and labels every copy of the old position, including the ones in runbooks and script defaults.

## Keeping context small

Agents do not load everything at the start of a session. They search, then read about 40 lines around the result. Nobody reads a whole decision log or chat history end to end. Worker briefs carry the specific lines that apply, with their references.

## The code

[Run Recall](../tools/decision-search/README.md#run-the-example) on an invented log. The public version leaves out my private files and decisions.

- `recall.py` is the search. `hook.py` holds three hooks. One checks for a recent search before a rule edit.
- An invented decision log comes with it, so you can run a search in two minutes.
- The tests run offline. The meaning search needs a local model and is optional.

The [failure report](../tools/decision-search/README.md#what-failed) shows how a decision went missing and why a fresh database hid a second bug.

## The tracker is the memory

Each substantial task has one Markdown tracker. It holds the objective, the acceptance criteria, what I have approved and in what words, who owns which files, what was validated and what is blocked. The next session can pick up from that file.

When a long session's context gets summarised, the coordinator re-reads its rules and the tracker and carries on. The [task tracker template](../templates/task-tracker.md) shows the sections.

## When to start a fresh session

The coordinator decides this at each natural break, such as a merge or a deploy. It starts fresh when the summary has lost something it needs, when it catches itself re-deriving what was already settled, or when the next step does not need this session's history. It never starts a fresh session while a worker is running or a live operation is still in progress. Its handoff ends with one line I can paste into the next session.

[All pages](../README.md#pages) · Next, [How agents work with me](05-how-agents-work-with-me.md)

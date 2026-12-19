# Why the search still missed the last decision

A new index found the last decision in a long table. An existing index still missed it. The difference came down to when the tool decides to read a file again.

The numbers come from a local run of the [public tool](../tools/decision-search/) on an invented tea shop log. The brief and review below show how I would share the work with agents.

## The brief

**Goal.** Find the winter decision about samovar rentals after the owner updates the rule for reading dated rows. The log itself must stay unchanged.

**Scope.** Work on the public indexer and its tests. Use an invented log, a temporary database and word search. Leave the owner's files, installed tools and settings alone.

**Acceptance criteria**

- Reuse the same database for both searches. Do not touch the source file between them.
- After the rule changes, the search must find the last decision and point at its source line.
- Another search with no further changes should reuse the index.

[Blank worker brief](../templates/worker-brief.md)

## The review

The first test starts with the correct date pattern. It passes. That leaves a question unanswered. What happens to a database that already holds the old result?

The coordinator can check that concern without guessing. Index the log first. Then give the same profile a date pattern and search again. Before the refresh fix, the file timestamp matched and the indexer skipped the file. A full folder scan also left it unchanged.

The fix makes the index depend on the settings used to read the file. The [test](../tools/decision-search/tests/test_decision_search.py#L67-L81) now starts with an existing index.

## The verification

From the repository root, run the example.

```bash
python3 -B tools/decision-search/demo.py
```

| Same file and query | Complete rows | Search result |
| --- | ---: | --- |
| No dated-row pattern | 65 of 151 | No match |
| Dated-row pattern added | 151 of 151 | Line 155 |

The last row says “Samovar rentals stop for the winter.” The four lines above the data explain why decision 151 sits on line 155. The raw file is unchanged. The profile tells the indexer where each decision starts.

A separate verifier would rerun the example and tests on the proposed commit, then check the result against the source line. The verdict should name what was tested, the version and any gap. These results cover this table shape and local word search. They tell us nothing about meaning search or other log formats.

[Blank task tracker](../templates/task-tracker.md) · [Review and merge](02-review-and-merge.md)

## The decision

I’d keep the fix in the public example. Before changing an installed copy, I’d check that the right files are still in the index and that I can restore the previous setup.

[Blank decision packet](../templates/decision-packet.md) · [Back to How I work](../README.md)

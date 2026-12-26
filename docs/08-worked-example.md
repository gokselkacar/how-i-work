# A worked example, from brief to decision

I changed how [Recall](../tools/decision-search/README.md), my search tool for past decisions, reads a long table. When I built its search index from scratch, it found the last decision. When I reused an existing index, it still missed that decision. Recall had skipped the unchanged file even though the rule for reading it had changed.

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

To check, the coordinator can index the log without a rule for recognising dated rows. Then it can add that rule to the same search profile and search again using the same database. Before the fix, Recall saw that the file's modification time had stayed the same and skipped it, even during a full folder scan.

The fix makes the index depend on the settings used to read the file. The [test](../tools/decision-search/tests/test_decision_search.py#L67-L81) now starts with an existing index.

## The verification

From the repository root, run the example.

```bash
python3 -B tools/decision-search/demo.py
```

| Same file and query | Complete rows in the index | Search result |
| --- | ---: | --- |
| No dated-row pattern | 65 of 151 | No match |
| Dated-row pattern added | 151 of 151 | Line 155 |

The last row says "Samovar rentals stop for the winter." The file has four lines before the first decision, so decision 151 is on line 155. Only the search profile changed. It now tells Recall where each decision starts.

A separate verifier would rerun the example and tests on the proposed commit, then check the result against the source line. The verdict should name what was tested, the version and any gap. These results cover this table shape and local word search. They tell us nothing about meaning search or other log formats.

[Blank task tracker](../templates/task-tracker.md) · [Review and merge](02-review-and-merge.md)

## The decision

I'd keep the fix in the public example. Before changing an installed copy, I'd check that the right files are still in the index and that I can restore the previous setup.

[Blank decision packet](../templates/decision-packet.md) · [All pages](../README.md#pages)

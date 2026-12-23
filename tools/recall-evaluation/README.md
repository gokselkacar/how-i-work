# Which decision applies?

**[Try the timeline](https://gokselkacar.github.io/how-i-work/recall/)** · [Read the case study](case-study.md) · [See all 640 rows](cases.csv)

The search ranked a May rule first for an April order. On 30 held-out questions with one correct source, it put the right record first 20 times. The prototype did so 29 times. It also had a date, hand-written validity periods, links between rules and any known conditions.

This test measures retrieval. In the [separate model comparison](https://gokselkacar.github.io/how-i-work/comparison/#recall), different models read the same saved results and chose an action and sources. Neither test used personal notes.

## Run it offline

Open `index.html` directly. The timeline simulates two fictional print shops. The replay and result grid display recorded searches. No server, Recall installation, network or model is required.

1. In Ink Press, compare April 30 and May 1. Leave the fulfillment method unspecified. Then switch to Quill Press and select delivery on May 10.
2. Replay D01. Check the April rule in third place. Compare D02 to see the correct number supported by the wrong rule.
3. Select H18 to inspect an exception found in history. Open H22 to see a miss that survived the changes.
4. Open the wrong-condition test and switch between a missing, correct and incorrect filter.

## Recount the results

Run the following in the extracted folder with Python 3.10 or later.

```sh
python3 -IB recount.py
```

You can also pass the downloaded JSON file to the script. It checks question text, project membership, source records and expected evidence, then recomputes first, top three, current-list coverage, empty results, both required records, conflicts and wrong-project results. Historical rows do not count in current rankings. It reports how often the required record was present only in history. It does not re-run Recall or grade generated answers.

`cases.csv` contains all 640 question and method combinations. The files in `fixtures` and `labels` use a vertical bar as the separator. Dates are month and day in 2026. Empty conditions mean unknown. The eligibility windows have inclusive ends. The extra date and condition files were made by hand. The answer key was never indexed.

Four fictional projects were used for development. The four held-out projects contributed 30 single-source questions, four clarification cases, one conflict and five unsupported questions. Repeated wording tests boundary dates. The eight condition substitutions were tried later. The data cannot establish a real-world accuracy rate.

The original search received a project and question. The experimental ranking also received a requested date, condition if known, validity intervals and links from exceptions to defaults. An agent created the fictional records, wrote the checks and built the visualization at the project owner's direction. No human adjudication is claimed.

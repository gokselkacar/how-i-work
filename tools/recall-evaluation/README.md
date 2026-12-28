# Which decision applies?

**[Try the timeline](https://gokselkacar.github.io/how-i-work/recall/#timeline)** · [Read the case study](case-study.md) · [See all 640 rows](cases.csv)

Recall put a May rule first for an April poster order at a fictional print shop. That was a practice question. On 30 test questions with a single right record, the original search put that record first 20 times. A prototype did so 29 times. It had extra information about when each rule applied and which rules were exceptions to others. It also got the date of the question and any known detail that could change the answer, such as pickup or delivery. Someone has to enter the rule dates and links by hand for every rule that needs them.

This test measures which record comes first. It does not test answers. In the [separate model comparison](https://gokselkacar.github.io/how-i-work/comparison/#recall), different models read the same saved results and chose an action and sources. Neither test used personal notes.

**My part.** I asked for this test, set its limits and chose the timeline design. I had a coding agent create the test data, run the comparisons and build the page.

## Run it offline

Download this repository and open `tools/recall-evaluation/index.html` in your browser. It is the same page as the [Recall page](https://gokselkacar.github.io/how-i-work/recall/) on the website. The timeline simulates two fictional print shops. The other sections show recorded searches. You need no server, Recall installation, network or model. The links to the website and GitHub need a connection.

1. Under "Look closer", open "Timeline: move the order date". Choose "Ink Press" and "Not said". Press "Apr 30", then "May 1". Then choose "Quill Press" and "Delivery", and press "May 10".
2. Open "All 80 recorded questions" and choose Practice 1. The original search puts the April rule in third place. Choose Practice 2 to see the right number supported by the wrong rule.
3. Choose Test 18 to see an exception that the original search found only in history. Choose Test 22 to see a miss that remains in both searches. Choose Test 39 to see the right record in first place that still does not answer the question. In the data, these are D01, D02, H18, H22 and H39.
4. Open "What if someone gives the wrong condition?" and switch between "None", the right condition and the wrong one.

## Recount the results

Run this in the `tools/recall-evaluation` folder with Python 3.10 or later.

```sh
python3 -IB recount.py
```

Open "How the test worked, and its limits" on the page and press "Download the recorded data" to get it as JSON. You can pass that file to the script. The script checks the questions and records, then recounts how often the right record came first or appeared in the first three current results. It separately counts cases where the record appeared only in history. Those do not count as hits. It also counts empty results, conflicts and results from the wrong project. It does not re-run Recall or grade generated answers.

In the output, `combined` is the original search. `window` adds the dates when each rule applied. `linked` is the prototype. It adds dates, known conditions and links from exceptions to their general rules. The other five names refer to different ways of ordering the same records.

`cases.csv` has 640 rows, one for each combination of question and search method. The files in `fixtures` and `labels` use a vertical bar as the separator. Dates give the month and day in 2026. A blank condition means the detail was unknown. A rule applies through the last date listed for it. I had a coding agent write the extra date and condition files. Recall never searched the answer key.

Four fictional projects were for practice. Four others were kept aside for the test. Of the 40 test questions, 30 had one right record, four needed another detail, one had conflicting records and five had no answer on record. Some questions repeat to test what happens when a rule changes. The eight trials with changed conditions came after scoring. These results can't tell us how often Recall would succeed in everyday use.

The original search got only the question and the name of the fictional place. The prototype also got the date in question, any known condition, the dates each rule applied and links from exceptions to general rules. I set the limits for the test and chose the timeline. An AI coding assistant created the fictional records, wrote the checks and built the page. No person independently reviewed which records were marked as correct.

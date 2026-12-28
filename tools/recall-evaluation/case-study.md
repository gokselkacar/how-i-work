# The right number from the wrong rule

I use Recall to find past decisions across my coding tools. I wanted to know whether a plausible search result was the right evidence for a particular date and project.

The example is a fictional print shop. In April, every poster order takes five business days. From May 1, new pickup orders take two business days. Delivery still takes five. For a May order, I need to know whether the customer wants pickup or delivery before I can give a time.

For an April 10 pickup, Recall ranked the two-day rule first. The April rule came third. For an April 30 delivery, the top result said five days. The number was right. The rule took effect the next day.

[Move the order date](https://gokselkacar.github.io/how-i-work/recall/#timeline). To see both recorded searches, open "All 80 recorded questions" further down the same page. Choose Practice 1 for pickup or Practice 2 for delivery.

## How I checked

I required an isolated copy, fictional records and a separate answer key. A coding agent created the test data, checked each expected answer with a second set of rules, ran the comparisons and built the timeline I chose. The same agent wrote both checks. I have not had a person independently review the expected answers.

The evaluation covered 80 questions across eight fictional projects. I used four projects for development and reserved four for testing. Those four test projects supplied 40 questions. Of these, 30 had one correct record. The rest needed clarification, had conflicting records or lacked evidence.

I measured where the correct source appeared in the search results. I did not test whether an agent could use it to give the right answer.

## What changed

The original search received the question and the project. It matched words and compared meanings using saved numerical representations of text (embeddings) from a local Qwen3 model. The prototype also received the requested date, any known condition such as pickup or delivery, the dates when each rule applied and links between exceptions and their general rules. Someone has to add the rule dates and links by hand.

| 30 test questions | Right record first | In the first three |
| --- | ---: | ---: |
| Original search | 20/30 (66.7%) | 24/30 (80%) |
| Check validity dates | 25/30 (83.3%) | 30/30 (100%) |
| Improved version: dates, conditions and exception links | 29/30 (96.7%) | 30/30 (100%) |

The original search returned all 30 correct sources somewhere in its output, but six appeared only in history and did not count as hits. Checking the dates brought all 30 into the first three current results. For a festival, the prototype could put a temporary ten-apple limit above the usual sixteen. It still ranked a label instruction first when asked how many apples fit in a labelled crate. Both searches returned records for all five questions that had no answer on record.

The right record first is not always an answer. For "Can I borrow a torch after sunset?" both searches put the right record first. It allows borrowing until closing but does not say when that is, so it cannot settle the question.

## When to ask

In a follow-up, I tried supplying the wrong condition. The correct record lost first place in six of eight trials. When I left the condition field blank, the correct record stayed first in all eight. The questions themselves still gave the condition, so this does not show what happens when that information is missing altogether. I would ask the person ordering the posters whether they want pickup or delivery.

The projects are small and some questions repeat around date boundaries. This experiment used extra information that everyday searches do not have. It cannot establish an accuracy rate for everyday searches.

[Inspect all 640 result rows](cases.csv) · [Recount the results](README.md#recount-the-results)

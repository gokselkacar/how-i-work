# Review and merge

**[Rechecking a change after review](https://gokselkacar.github.io/how-i-work/review/)**. Break a shop page and see which check finds it.

## Review by risk

The files a change touches determine its risk tier and how much review it needs. The author's confidence makes no difference.

| Tier | Typical change | Review before merge |
| --- | --- | --- |
| T0 | Documentation, copy, formatting | Checks pass, plus an independent verdict |
| T1 | Ordinary features and fixes | One model review plus an independent verdict |
| T2 | Accounts, security, payments, data, migrations | Two different models review, plus an independent verdict |

A change that touches a T2 area moves up to T2 automatically, whatever it was planned as.

## The coordinator is the judge

Automated reviewers and other AI models often see little beyond the proposed changes. The coordinator checks each finding against the code by asking four questions.

1. Is it true when the coordinator reads the code itself?
2. Did this change introduce it, or was it already on the main branch?
3. Can a real user reach it?
4. What is the smallest fix?

A finding gets fixed in the pull request when the change introduced it, a real user can trigger it, and the fix is small and in scope. Older problems go to the backlog. Hardening against a state the code cannot reach is declined, with the evidence written down.

The coordinator checks the evidence behind a reviewer's severity label. A vote among reviewers cannot settle a finding. A bot's objection alone is no reason to cut a feature.

Agents must bring me every finding about security, privacy, separation between customers' data (tenant isolation), payments or data loss. They cannot dismiss any of these themselves.

## The independent verdict

Before a merge, a worker that neither wrote nor fixed the change runs it. It tests the exact commit that will be merged against the agreed requirements (acceptance criteria). It reports PASS or FAIL with evidence from tests or the running app.

This step exists because an agent that wrote a change tends to report that it works. A separate worker did not write it and has no reason to defend it.

## The merge gate

Merging goes through one script, never a direct merge command. The script refuses unless:

- the automated checks (CI) passed on the exact commit proposed for merge;
- the reviews the tier requires ran on that same commit;
- the independent verdict is PASS;
- no finding that requires my attention remains open.

The coordinator merges T0, T1 and most T2 changes itself when the gate passes. I sign off in person on changes that take effect the moment they merge: CI workflows, release and deploy tooling, repository settings and wider access permissions.

## Checks that mean something

- Before changing code, the worker runs the relevant checks once and records what already fails. Later it is clear which failures are new.
- A check that failed to start, or only parsed the syntax, does not count as verification.
- Nobody weakens a check, swallows an error or swaps in a mock to turn a result green.
- An old successful run is not evidence about today's code.

[All pages](../README.md#pages) · Next, [Authority and safety](03-authority-and-safety.md)

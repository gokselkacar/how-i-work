# Review and merge

## Review by risk

Every change gets a tier, and the tier comes from the files it touches, never from how confident the author feels.

| Tier | Typical change | Review before merge |
| --- | --- | --- |
| T0 | Documentation, copy, formatting | Checks pass, plus an independent verdict |
| T1 | Ordinary features and fixes | One model review plus an independent verdict |
| T2 | Accounts, security, payments, data, migrations | Two different models review, plus an independent verdict |

A change that touches a T2 area moves up to T2 automatically, whatever it was planned as.

## The coordinator is the judge

Review bots and second models are useful and short-sighted. They see the diff and little else. So the coordinator treats every finding as a claim to check, and asks four questions.

1. Is it true, when I read the code myself?
2. Did this change introduce it, or was it already on the main branch?
3. Can a real user reach it?
4. What is the smallest fix?

A finding gets fixed in the pull request when the change introduced it, a real user can trigger it, and the fix is small and in scope. Older problems go to the backlog. Hardening against a state the code cannot reach is declined, with the evidence written down.

The coordinator checks the evidence behind a reviewer's severity label. A vote among reviewers cannot settle a finding. A bot’s objection alone is no reason to cut a feature.

Some classes of finding are never dismissed by an agent. Anything about security, privacy, tenant isolation, payments or data loss comes to me.

## The independent verdict

Before a merge, a worker that neither wrote nor fixed the change runs it. It checks the behaviour against the acceptance criteria, on the exact commit that will be merged, and reports PASS or FAIL with evidence from tests or the running app.

This step exists because of one failure. An agent that wrote a change tends to report it works. A separate worker with no stake in the answer catches what the author talked itself past.

## The merge gate

Merging goes through one script, never a direct merge command. The script refuses unless:

- CI is green on the exact head commit;
- the reviews the tier requires ran on that same commit;
- the independent verdict is PASS;
- no finding in a never-dismiss class is open.

The coordinator merges T0, T1 and most T2 changes itself when the gate passes. I sign off in person on changes that take effect the moment they merge: CI workflows, release and deploy tooling, repository settings and wider access permissions.

## Checks that mean something

- Before changing code, the worker runs the relevant checks once and records what already fails. Later it is clear which failures are new.
- A check that failed to start, or only parsed the syntax, does not count as verification.
- Nobody weakens a check, swallows an error or swaps in a mock to turn a result green.
- An old successful run is not evidence about today's code.

[How I work](../README.md) · Next, [Authority and safety](03-authority-and-safety.md)

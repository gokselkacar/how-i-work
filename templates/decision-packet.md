# Decision packet

Use this when an agent needs the owner's approval for a higher-risk action. It should fit on one screen.

```text
P-<number>: <the decision in one line>

WHAT IT IS
<Two or three sentences in plain language.>

EXACT ACTION
- Repository: <repo>
- Commit or tag: <full identifier>
- Environment: <dev | staging | production>
- Review tier: <T0 | T1 | T2>
- Command or workflow: <what will run>

WHAT YOU SHOULD CHECK (3 at most)
1. <the thing only the owner can judge>
2. <...>

EVIDENCE
- Checks: <result, with a link>
- Reviews: <which ran, on which commit>
- Independent verdict: <PASS or FAIL, with a link>

RISK AND ROLLBACK
- What could go wrong: <specific>
- How to undo it: <specific, and how long it takes>

RECOMMENDATION
<One pick and the reason.>

REPLY WITH
P-<number> approve | approve with <change> | no | later
```

## Rules around the packet

- One high-risk packet at a time.
- The approval covers the exact commit named. If the commit changes, ask again.
- "Later" parks the packet. Other work continues.
- Record the owner's reply in their own words, with its scope.

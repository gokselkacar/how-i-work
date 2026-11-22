# Task tracker

One Markdown file per substantial task. The coordinator updates it as it works and re-reads the top block after every context summary. Keep it under about 200 lines and move detail into evidence files.

```markdown
# <Task name>

## Start here
- Objective: <one or two sentences>
- Done means: <observable acceptance criteria>
- Rules that apply: <links to the instruction files>
- Not approved: <actions that still need the owner>

## Approvals (owner's own words)
| Date | Scope | Words | Status |
| --- | --- | --- | --- |
| <date> | <action, repo, environment> | "<quote>" | active / used / revoked |

## Waiting on the owner
| Item | Recommendation | What it blocks |
| --- | --- | --- |

## Work
| Task | Owner | Worktree and branch | Base commit | State |
| --- | --- | --- | --- | --- |

## Decisions and contradictions
- <date>: <decision>. Replaces: <earlier decision, if any>

## Validation
| What | Commit | Result | Evidence path |
| --- | --- | --- | --- |

## Blockers
- <blocker, the evidence, the smallest action that resolves it>

## Next
- <next action>

## Log
- <date and time>: <one line>
```

## Notes

- A summary grants no new authority and proves nothing about current state. Recheck what matters after resuming.
- Evidence goes stale. Re-run a check when the code, the dependencies or the base branch changed.
- Never put secrets in a tracker.

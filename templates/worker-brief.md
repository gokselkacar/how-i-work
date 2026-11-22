# Worker brief

Copy this for each task handed to a worker. A worker knows only what the brief tells it.

```text
OBJECTIVE
<One or two sentences. What must be true when you finish.>

CONTEXT
- Repository and base: <repo>, branch <branch> at <commit>
- Read first: <paths to the instruction file and the files that matter>
- Decisions that apply: <date, reference, the decision in one line>
- Already ruled out: <what was tried or checked, so you don't repeat it>

YOU OWN
- <files or folders you may change>

LEAVE ALONE
- <files, branches, environments and shared resources that are off limits>

CONSTRAINTS
- Do not start other agents.
- Do not push, merge, deploy or message anyone.
- Do not ask the owner. Return any question to me.
- <task-specific limits, such as "no new dependencies">

DONE MEANS
- <observable result 1>
- <observable result 2>

RETURN
- The diff, or the findings with file paths and line numbers
- Every command you ran and its exit code
- Checks that failed before you started, and checks that fail now
- Anything you could not verify, and why
- Open questions, each with the evidence behind it
```

## Notes

- Keep the scope narrow enough that "done" can be checked.
- Point at files. Do not paste them into the brief.
- When asking for a review, give the code and the criteria. Leave out your own conclusion, or the reviewer will hand it back to you confirmed.

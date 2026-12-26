# Where I would start again

If I started again, this is the order I would set things up in. Each step is useful by itself, and each one makes the next safer.

## 1. Write down what agents may do

Before any automation, decide per environment what an agent may do alone and what needs a person. One table is enough. Much of the trouble I had came from a missing answer here.

## 2. Add safeguards for the whole team

- a secret scan on every push;
- a waiting period before adopting new package versions;
- a rule that nobody, human or agent, skips the automatic checks called Git hooks.

These take an afternoon and they apply to the whole team.

## 3. Write one instruction file per repository

Keep it short: how to run the checks, the branch rules, what never to touch. Put longer procedures in separate sets of instructions called skills. Agents load them only when needed. A long instruction file gets skimmed by agents the same way it gets skimmed by people.

## 4. Separate the writer from the verifier

For me this was the cheapest quality gain. The agent that wrote a change does not get to declare it working. A second agent, or a person, runs it against the acceptance criteria.

## 5. Tier your reviews by risk

Decide which parts of the codebase are high-risk and give them more review. Give documentation changes less. Derive the tier from the files touched.

## 6. Give agents a memory

Start with one tracker file per task. Add a decision log when you notice agents asking the same question twice. Add search when the log gets long.

## 7. Then delegate in parallel

Only now add a coordinator with several workers. Parallel agents multiply whatever process you already have, good or bad.

## What I would not copy

Some of my setup fits one person directing many agents, and a team would want to change it.

- A single coordinator session suits one person directing agents. A team needs approvals tied to people and roles.
- My thresholds, such as the 30-minute away rule, come from my own working day.
- Tool choices go stale quickly. The rules above have outlasted several changes of model and platform.

[All pages](../README.md#pages) · Next, [A worked example](08-worked-example.md)

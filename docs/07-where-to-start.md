# Where to start

If your team is new to coding agents, this is the order I would set things up in. Each step is useful by itself, and each one makes the next safer.

## 1. Write down what agents may do

Before any automation, decide per environment what an agent may do alone and what needs a person. One table is enough. Most trouble with agents comes from a missing answer here.

## 2. Add the guards that cost nothing to keep

- a secret scan on every push;
- a waiting period before adopting new package versions;
- a rule that nobody, human or agent, skips Git hooks.

These take an afternoon and they apply to the whole team.

## 3. Write one instruction file per repository

Keep it short: how to run the checks, the branch rules, what never to touch. Put long procedures in separate skills that load only when needed. A long instruction file gets skimmed by agents the same way it gets skimmed by people.

## 4. Separate the writer from the verifier

This is the cheapest quality gain available. The agent that wrote a change does not get to declare it working. A second agent, or a person, runs it against the acceptance criteria.

## 5. Tier your reviews by risk

Decide which parts of the codebase are high-risk and give them more review. Give documentation changes less. Derive the tier from the files touched.

## 6. Give agents a memory

Start with one tracker file per task. Add a decision log when you notice agents asking the same question twice. Add search when the log gets long.

## 7. Then delegate in parallel

Only now add a coordinator with several workers. Parallel agents multiply whatever process you already have, good or bad.

## What I would not copy

Some of my setup fits one person directing many agents, and a team should change it.

- A single coordinator session suits a solo owner. A team needs approvals tied to people and roles.
- My thresholds, such as the 30-minute away rule, come from my own working day.
- Tool choices go stale quickly. The rules above have outlasted several changes of model and platform.

If you are working through this for your own team, I'm glad to compare notes. My contact details are on the [front page](../README.md).

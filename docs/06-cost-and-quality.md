# Cost and quality

I track three costs when agents write code. I pay for model usage and the time automated checks (CI) spend running. I also spend my own time reviewing the work. Here's how I keep those costs down while keeping the same quality requirements.

## The right model for the task

Each worker profile specifies which model to use and how much reasoning effort it should spend. The coordinator picks the least expensive profile that can do the job.

- Routine implementation and wide read-only searches go to a cheaper, faster profile.
- The strongest model handles complex design work, checks that must pass before work can proceed and final judgments.
- Reviews of risky changes use a different model from the one that wrote the code. Two models miss different things.

I check usage against results and change the routing when a cheaper profile does a job just as well.

## Tests that earn their place

Agents readily write tests that repeat how the code works. Those tests can break when I reorganise the code even if its behaviour stays the same.

I add a test only if it protects behaviour someone can observe or a guarantee the code must keep. It must also catch a plausible failure that existing tests would miss. Agents extend an existing test file before creating a new one.

Tests that do not qualify:

- tests that search source code or stylesheets for a string;
- tests that repeat constants, interface copy or fixture data;
- tests tied to one incident or one record.

I run a periodic test audit that looks for low-value tests and for production code that exists only to serve them. Sometimes the audit's answer is that nothing is worth removing, and that is a fine result.

## Smaller fixes, in scope

Agents prefer the smallest coherent change. No unrelated refactors, no new dependency without a reason, no guards for states the code cannot reach. A fix that needs a new mechanism, such as a queue, a retry or a lock, is a design decision and comes to me first.

## Fewer, fuller pull requests

Every merge to the main branch runs the full test suite, so the number of merges drives most of the CI bill. Small changes of the same kind in the same area go into one pull request. Changes stay separate when they differ in risk tier or may need their own revert. A fix that a tester is waiting for is never held back to fill a batch.

## One branch model

I use the same Git rules in every repository. All pull requests target the main branch. Working branches are short-lived. I use squash merges to combine each pull request's changes into a single commit, and a tag marks each release. Agents make fewer mistakes when every repository follows the same rules.

[All pages](../README.md#pages) · Next, [Where I would start again](07-where-to-start.md)

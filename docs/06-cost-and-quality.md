# Cost and quality

Agent work costs money in three places: model usage, CI minutes and my review time. These are the habits that keep all three down without lowering the bar.

## The right model for the task

Each worker profile fixes a model and a reasoning level. The coordinator matches the profile to the job.

- Routine implementation and wide read-only searches go to a cheaper, faster profile.
- Design-heavy work, gates and final judgments go to the strongest model.
- Reviews of risky changes use a different model from the one that wrote the code. Two models miss different things.

I check usage against results and change the routing when a cheaper profile does a job just as well.

## Tests that earn their place

Agents write tests easily, which is the problem. Left alone, a test suite fills with tests that restate the implementation and break on every refactor.

A new test is added only when it protects observable behaviour or a real contract, and when a believable regression would make it fail where existing tests would not. Agents extend an existing test file before creating a new one.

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

All four repositories work the same way: the main branch is the only pull request base, branches are short-lived, merges are squashed, and a release is a tag. Agents make fewer mistakes when every repository follows the same rules.

[How I work](../README.md) · Next, [Where I would start again](07-where-to-start.md)

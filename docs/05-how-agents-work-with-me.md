# How agents work with me

Agents can work around the clock. I can give only a few decisions a day the attention they need. So I ask agents to handle routine choices themselves and make the remaining questions easy to answer.

## How agents ask

- Every question arrives in a panel that notifies me, never buried in a long message.
- Each question gives one recommended option first, then the alternatives, each with its trade-off in a sentence.
- The question names exact targets: the commit, the release tag, the environment.
- Before asking, the agent starts whatever work does not depend on the answer.
- Routine reversible choices are not questions. The agent picks the conventional option and says which.

For higher-risk actions, I get a one-screen summary called a decision packet. The [template](../templates/decision-packet.md) covers the situation, the exact action, what I should check, what could go wrong, how to undo the action and what the agent recommends.

I can talk a decision through before answering. Asking "what could go wrong?" is not approval, and neither is "sounds good". To approve a decision, use the exact words on the "REPLY WITH" line at the end of the packet.

## One firm recommendation

I ask agents for one pick, with their reasons, and to say so plainly when they disagree with me or are unsure. A menu of five options with pros and cons hands the work back to me.

The same goes for audits. An agent recommends a change only when it has evidence of real harm. Otherwise the honest answer is "this is good, leave it".

## While I'm away

If I have not written for 30 minutes during unattended work, the coordinator treats me as away. It stops opening question panels, because a panel pauses the session. It queues each question in the tracker with its recommendation and what is waiting on it, and keeps doing the work that does not need me.

It sends a phone notification only for an incident, or when everything left is waiting on me. When I return, it brings me the questions in batches, highest priority first.

## Reporting

- Progress updates say what was learned, what changed and what remains.
- The final report leads with the outcome, then the changes, the validation and the limits.
- It separates what was tested locally, what the automated checks (CI) confirmed, what is deployed and what was verified live. Those are four different claims.
- If a step was skipped or a test failed, the report says so with the output.

[All pages](../README.md#pages) · Next, [Cost and quality](06-cost-and-quality.md)

# Delegated Technical Decision-Making Policy

Approved by the Project Team Leader on 30 December 2026 (D-51). It replaces the rule that every merge needs the owner's personal authorization (D-38).

**Principle:** the person who owns a task owns its technical decisions. Approval is needed only when a decision reaches beyond the task.

## 1. Decide yourself

The task owner decides alone on:

- implementation details and internal code organization;
- algorithms that meet the approved requirements;
- design patterns that fit the approved architecture;
- trade-offs local to the task;
- testing approaches;
- bug fixes within scope;
- technical decisions that can be reversed;
- minor improvements that do not affect another task or a shared contract.

The owner is accountable for quality, correctness, security and maintainability. AI tools may help compare options; the human owner approves the choice.

Write a decision in the pull request description when a reviewer would otherwise ask "why this way?". No other record is needed.

## 2. Involve others first

| The decision affects | Who must agree before implementation |
|---|---|
| Another member's assigned work | The owner of that task |
| A shared API contract, in a breaking way | Every task owner who uses it |
| A shared database contract that other tasks depend on | Every task owner who uses it |
| Approved architecture, or an approved architecture decision | Team Leader |
| The technology stack | Team Leader |
| Project scope or requirements | Team Leader (and the supervisor where the specification says so) |
| Security or authorization policy | Team Leader |
| Anything irreversible or high-risk | Team Leader, and the affected task owners |

Decisions in the last five rows are project-level: they also follow the change protocol in [AGENTS.md §5](../AGENTS.md#5-change-protocol), with a decision ID and a change record.

**Not sure?** Ask: *if this turns out wrong, does someone else have to change their work, or does an approved document become false?* If yes, use section 2. If no, decide.

## 3. How to ask

Post on the Jira issue or in the pull request: the decision needed, the options with one line of trade-off each, your recommendation, who is affected, and the date you need the answer. Continue with the parts that do not depend on it.

The Team Leader answers project-level questions. Silence is not approval.

## 4. What this does not change

- Every pull request still needs approval from a member other than its author, resolved conversations and passing checks ([CONTRIBUTING.md](../CONTRIBUTING.md)).
- A reviewer checks correctness, not taste. A reviewer who sees a section 2 decision without the needed agreement requests changes.
- The approved scope, architecture and security baseline stay as they are until changed through the protocol.

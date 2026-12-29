# Retiring this agent: refund-bot (made-up example)

What someone needs to know to switch this agent off without leaving access behind.

Never put a key, token or password in this file.
In a public repo, write "see our private records" for Logins, Shared with and Keys.

| What | Answer | Check |
|---|---|---|
| **Owner** | Priya, backup Sam | ARC-01 |
| **Logins** | `refund-bot` service account | ARC-02 |
| **Shared with** | Nothing else uses this login or its key | ARC-03 |
| **Keys** | Kept in `vault://prod/refund-bot` | ARC-05 |
| **Starts from** | Nightly job, Stripe webhook | ARC-06 |
| **If it stops** | Refunds wait in a queue for a person | ARC-06 |
| **Data** | Keep logs 90 days, then delete | ARC-07 |
| **Review by** | 2027-06-30 | |

Last checked: 2026-12-29 by Priya

This is a plan, not proof. When you retire the agent, work through the
[Agent Retirement Checks](https://sundown.sairintechnology.com/agent-retirement-checks.html).

# AI Agent Retirement Kit

**Deleting an AI agent does not remove its access.** Its API key, service identity or schedule can stay live after the agent is gone.

This kit helps you retire an agent in the right order and keep proof that it's gone. It is a checklist, 12 CSV templates, 5 prompts and 5 synthetic failure scenarios. There is nothing to install.

## Checklist

1. **Confirm the owner.** Record one accountable owner and a backup. If nobody will claim the agent, settle that first: someone has to approve what follows.
2. **List every trigger.** Cron jobs, webhooks, queues and event subscriptions. Look in the scheduler and the queue as well as the agent's own config. A trigger can outlive the agent it was built for.
3. **Check for shared credentials.** Find out whether any other agent or service uses the same key or service identity. If one does, move it to its own credential before you revoke anything.
4. **Map dependencies.** List what feeds the agent and what relies on its output. Tell those owners, and agree on how work will drain.
5. **Decide what happens to the data.** Choose purge or archive for logs, memory and stored outputs. Write down the retention window and who approved it.
6. **Freeze, then drain.** Disable triggers and let running tasks finish. Use a temporary disable first, so you can undo it if something unexpected breaks.
7. **Remove dedicated access.** Disable the agent's own service identity and revoke the credentials only it used. Then search the audit logs for anything the agent created itself (OAuth grants, app registrations, keys) and remove that too.
8. **Collect evidence.** After the change, check each system and record what you saw, when, what the check covered and when it goes stale. A ticket saying "revoked" records a request. It does not show the result. Keep watching sign-in logs for the retired identity for a few weeks.
9. **Get independent sign-off.** Have someone other than the person who did the work review the evidence before the agent is marked retired.

If you can't check something, record it as **unknown**. Missing or stale evidence is never a pass.

Shorter tick-box version: [`checklist/`](checklist/) (Markdown and PDF).

## What's inside

| Folder | Contents |
|---|---|
| [`checklist/`](checklist/) | Retirement checklist, Markdown and PDF |
| [`workspace/csv/`](workspace/csv/) | 12 blank templates: agents, owners, identities, credentials, permissions, tools, dependencies, data uses, evidence, findings, reviews, retirements |
| [`examples/synthetic/`](examples/synthetic/) | 5 scenarios, including a shared credential, a live trigger and stale evidence |
| [`prompts/`](prompts/) | 5 prompts for inventory and review notes |

## Start here

Not sure you need this? [Check one retired agent in 2 minutes](https://sundown-kit.vercel.app/how-to-retire-an-ai-agent.html?src=github#check). The same page has a worked example with filled-in records and read-only commands for AWS, Google Cloud, Microsoft Graph and Kubernetes.

1. Pick one agent you have retired, or plan to.
2. Fill in one row each in `blank-agents.csv`, `blank-identities.csv` and `blank-credentials.csv`. Record vault references, **never secret values**.
3. Work through the checklist. Shared credentials are the step to do before revoking anything.

## Background

OWASP lists [improper offboarding](https://owasp.org/www-project-non-human-identities-top-10/2025/1-improper-offboarding/) as NHI1 in its 2025 Non-Human Identities Top 10.

## Help improve it

How do you retire agents today, and what did this checklist miss? Open an issue. Please leave out real credentials, names and tenant details.

## Licence and limits

Templates, samples and prompts are MIT. The checklist and written guidance are CC BY 4.0. See [`LICENSE.txt`](LICENSE.txt). This kit is not a certification, audit opinion or legal advice.

Made by Swati Sonawane. A paid edition that checks your records for blockers is in preparation: [sundown-kit.vercel.app](https://sundown-kit.vercel.app/?src=github).

# AI Agent Retirement Kit

**Deleting an AI agent does not remove its access.** Its API key, service identity or schedule can stay live after the agent is gone.

This kit helps you retire an agent in the right order and keep proof that it's gone. It has eleven numbered checks, a small script that applies them, 20 test cases for your own tools, a checklist, 12 CSV templates, 5 prompts and 5 synthetic failure scenarios.

## Try it in one line

```console
$ uvx --from https://sundown.sairintechnology.com/retire-check.zip retire-check --demo
```

This checks a made-up agent and shows what blocks closing it. It needs [uv](https://docs.astral.sh/uv/). With pipx, use `pipx run --spec https://sundown.sairintechnology.com/retire-check.zip retire-check --demo`.

To check your own agent, print blank records, fill them in, and run it again:

```console
$ uvx --from https://sundown.sairintechnology.com/retire-check.zip retire-check --template AGT-001 > my-agent.json
$ uvx --from https://sundown.sairintechnology.com/retire-check.zip retire-check my-agent.json --agent AGT-001
```

## Is this agent really ready to close?

[`tools/retire_check.py`](tools/retire_check.py) reads the records you filled in and lists what still blocks the retirement. Try it on a synthetic agent that shares its key with a live one:

```console
$ python3 tools/retire_check.py examples/synthetic/scenario-c-shared-credential.json --agent AGT-301 --as-of 2026-12-05
AGT-301, checked as of 2026-12-05

BLOCKED  Identity IDN-301 is also used by live agent AGT-302 [ARC-03]
BLOCKED  Credential CRD-301 is still active and shared [ARC-05]
BLOCKED  Dependency or trigger DEP-301 is not resolved (status: active_blocker) [ARC-06]
BLOCKED  Retirement RTM-301 has status blocked_shared_credential. Set verification_pending when the work is done [ARC-08]
BLOCKED  No independent reviewer has signed off [ARC-09]
UNKNOWN  No evidence is linked to RTM-301 (retirement_ref) [ARC-10]
OK       Owner recorded: OWN-301 [ARC-01]
OK       Identities recorded: IDN-301 [ARC-02]
OK       What happens to the agent's data has been decided [ARC-07]

NOT READY to close: 5 blocked, 1 unknown
This checks what you wrote down, not your live systems. It is not proof that access is gone.
```

If you prefer spreadsheets, fill in the CSV templates and point it at the folder:

```console
$ python3 tools/retire_check.py workspace/csv --agent AGT-001
```

- **One readable file.** Python 3.9 or later, no packages to install, no network access. It only reads your records and changes nothing. Tested on Linux, macOS and Windows by [this workflow](.github/workflows/cases.yml). On Windows, type `py` instead of `python3`.
- **Missing is not a pass.** Anything blank, out of date or unclear is `UNKNOWN`, and the agent stays open.
- **Made for CI too.** Exit code 0 means nothing is blocking, 1 means not ready, 2 means the records couldn't be read. `--json` prints the result for other tools.
- **What it can't see.** It doesn't look for schedules, webhooks or keys nobody wrote down, and it doesn't check permissions or open findings.

## The Agent Retirement Checks

Vendors publish plenty of advice on retiring agents. We couldn't find a shared, testable answer to "is it done?", so we wrote one: [eleven checks with permanent numbers](spec/agent-retirement-checks.md), from `ARC-01` (someone owns it) to `ARC-11` (the proof covers every login and key). Use the numbers in your own tickets, audits and tools.

Already have a script, an agent or a product that closes retirements? Test it on [20 made-up retirements](spec/retirement-cases.json), 19 of which should be refused:

```console
$ python3 spec/run_cases.py -- your-command {file} --agent {agent} --as-of {as_of}
```

These cases found two faults in our own paid tool, both now fixed. This is an open proposal: no standards body has reviewed it.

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
| [`spec/`](spec/) | The eleven checks, 20 test cases and a script to run them on your own tool |
| [`checklist/`](checklist/) | Retirement checklist, Markdown and PDF |
| [`workspace/csv/`](workspace/csv/) | 12 blank templates: agents, owners, identities, credentials, permissions, tools, dependencies, data uses, evidence, findings, reviews, retirements |
| [`tools/`](tools/) | `retire_check.py`, which checks your filled-in templates for blockers |
| [`examples/synthetic/`](examples/synthetic/) | 5 scenarios, including a shared credential, a live trigger and stale evidence |
| [`prompts/`](prompts/) | 5 prompts for inventory and review notes |

## Start here

Not sure you need this? [Check one retired agent in 2 minutes](https://sundown.sairintechnology.com/how-to-retire-an-ai-agent.html?src=github#check). The same page has a worked example with filled-in records and read-only commands for AWS, Google Cloud, Microsoft Graph and Kubernetes.

1. Pick one agent you have retired, or plan to.
2. Fill in one row each in `blank-agents.csv`, `blank-identities.csv` and `blank-credentials.csv`. Record vault references, **never secret values**.
3. Work through the checklist. Shared credentials are the step to do before revoking anything.
4. Add rows for dependencies, evidence and the retirement itself as you go, then run `retire_check.py` before you mark the agent retired.

## Background

OWASP lists [improper offboarding](https://owasp.org/www-project-non-human-identities-top-10/2025/1-improper-offboarding/) as NHI1 in its 2025 Non-Human Identities Top 10.

## Help improve it

Know an agent that would pass all eleven checks and still have access? Open an issue. That's the most useful thing you can send. Please leave out real credentials, names and tenant details.

## Licence and limits

The scripts, test cases, templates, samples and prompts are MIT. The checks, checklist and written guidance are CC BY 4.0. See [`LICENSE.txt`](LICENSE.txt). This kit is not a certification, audit opinion or legal advice.

Made by Swati Sonawane. A paid edition that finds agents in your repos, plans retirements in order and writes reports is in preparation: [sundown.sairintechnology.com](https://sundown.sairintechnology.com/?src=github).

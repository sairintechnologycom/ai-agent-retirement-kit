# Agent Retirement Checks

**Version:** `agent-retirement-checks/1.0` · **Licence:** CC BY 4.0 for this page, MIT for the test cases and script

Eleven checks that decide whether an AI agent is retired or only deleted. Use them in a ticket, an audit, a script or another product.

This is an open proposal from the makers of Sundown. No standards body has issued or reviewed it.

## The rule

Give every check one of three answers:

- **OK:** the records show it.
- **BLOCKED:** the records show it isn't done.
- **UNKNOWN:** nobody checked, the proof is out of date, or the answer isn't clear.

An agent is ready to close only when nothing is BLOCKED and nothing is UNKNOWN. **Unknown is never a pass.**

## The checks

| ID | Check | OK when | Often missed |
|---|---|---|---|
| ARC-01 | Someone owns it | One accountable person is recorded | The owner has left the company |
| ARC-02 | Every login is listed | Each identity the agent ran as is recorded, including any it created | A login unlinked from the agent and left on |
| ARC-03 | Nothing is shared | No other agent or service uses its logins or keys | Revoking a shared key stops a live agent |
| ARC-04 | Its logins are off | Each identity is disabled or deleted | The agent is deleted and its login still works |
| ARC-05 | Its keys are revoked | Each key, token and grant is revoked or disabled | The login is off, but a separate key works |
| ARC-06 | Nothing can start it, nothing needs it | Every schedule, webhook, queue and dependent system is resolved | A nightly job outlives the agent |
| ARC-07 | The data is decided | Someone chose what to keep or delete, and for how long | Chat logs and memory stay forever |
| ARC-08 | The work is finished | One retirement record exists and its work is done | The agent was deleted with no record |
| ARC-09 | Someone else signed off | The reviewer isn't the agent's owner | The owner approves their own work |
| ARC-10 | The proof is current | A check of the real system passed, and hasn't expired | A closed ticket is used as proof |
| ARC-11 | The proof covers everything | The proof names each login and key that was switched off | The proof covers the login and not the key |

If a part of the records is empty, say so. "No keys recorded" is not the same as "no keys".

## Test your own tool

[`retirement-cases.json`](retirement-cases.json) holds 20 made-up retirements. One is finished properly. Each of the others is the same retirement with one thing wrong.

[`run_cases.py`](run_cases.py) runs your command on each case and says which ones it got wrong. Your command should exit with 0 when nothing blocks closing and 1 when the agent isn't ready:

```sh
python3 spec/run_cases.py -- your-command {file} --agent {agent} --as-of {as_of}
```

Each case also lists `must_report`, the checks a good tool names.

If your tool says `NOTHING_BLOCKING` where the case expects `NOT_READY`, it would let someone close an agent that still has access. If it blocks the `finished` case, people will learn to ignore it.

These cases found two faults in our own paid tool. It passed `no-login-recorded` and `login-unlinked-but-on`. Both were fixed in `1.0.0-rc.12`.

The free checker in this kit, `tools/retire_check.py`, passes all 20.

If your tool passes all 20, you can say "passes the Agent Retirement Checks 1.0 test cases". Please don't say "certified": nobody certifies this.

## What this doesn't cover

- It checks records. Someone still has to look at the live systems and write down what they saw.
- It doesn't find agents nobody knows about.
- Turning off a key may not end a session already started with it. Check how long sessions last.
- It isn't a compliance standard, audit opinion or legal advice.

## Related work

- OWASP Non-Human Identities Top 10 lists [improper offboarding](https://owasp.org/www-project-non-human-identities-top-10/2025/1-improper-offboarding/) first in its 2025 list. These checks are one way to test for it.
- The [NIST AI Risk Management Framework 1.0](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/) asks for a process to decommission AI systems safely (GOVERN 1.7). These checks cover the access and proof part.

Neither OWASP nor NIST has reviewed this page.

## Versions and changes

IDs never change meaning. A new check gets a new number and a new version. To suggest one, open an issue with an example of an agent that passed every check and still had access. Leave out real names, keys and tenant details.

To cite it: "Agent Retirement Checks 1.0, Swati Sonawane, CC BY 4.0".

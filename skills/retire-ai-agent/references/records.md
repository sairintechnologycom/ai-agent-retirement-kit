# Filling in the records

The templates are in `assets/templates/`. The checker reads six of them. The other six (owners, permissions, tools, data uses, findings and reviews) are for the user's own notes, and the checker doesn't look at them.

Leave a cell blank if the answer isn't known. Never put a key, token or password in any file.

| File | Column | What the checker accepts |
|---|---|---|
| `agents.csv` | `owner_ref` | An ID for the accountable person |
| `agents.csv` | `lifecycle` | `Sundowned` marks an agent as already retired |
| `identities.csv` | `agent_refs` | Every agent that uses this identity, separated by semicolons |
| `identities.csv` | `enabled` | `true` or `false`. An AWS user has no off switch, so use `false` only when every key is inactive or deleted and it has no console password |
| `credentials.csv` | `sharing_status` | `dedicated` or `shared`. After a live agent has moved to its own key and you have checked that, change this to `dedicated` and take that agent out of `agent_refs` |
| `credentials.csv` | `state` | `active`, `disabled` or `revoked` |
| `dependencies.csv` | `status` | `resolved`, or anything else while it is open. Use this file for schedules and webhooks too |
| `retirements.csv` | `status` | `verification_pending` once the work is done. Until then, anything else, such as `in_progress` |
| `retirements.csv` | `retention_decision` | What happens to the data. Blank or "pending" blocks |
| `retirements.csv` | `verifier`, `sign_off` | The reviewer's ID in both. Not the agent's owner |
| `evidence.csv` | `outcome` | `PASS`, `FAIL` or `UNKNOWN` |
| `evidence.csv` | `scope` | Name every identity and credential ID the check covered |
| `evidence.csv` | `observed_at`, `fresh_until` | UTC dates or times, like `2026-12-18T09:00:00Z`. About 90 days is common for a PASS. Use less if things change quickly |
| `evidence.csv` | `retirement_ref` | The retirement ID |

## A made-up agent that is ready to close

Only the columns that matter are shown. The templates have more, and those can stay blank.

`agents.csv`

```csv
agent_id,name,owner_ref,lifecycle
AGT-1,Refund bot,OWN-1,Verification Pending
```

`identities.csv`

```csv
identity_id,principal_ref,enabled,agent_refs
IDN-1,user/refund-bot,false,AGT-1
```

`credentials.csv`

```csv
credential_id,identity_ref,vault_ref,sharing_status,state
CRD-1,IDN-1,vault://prod/refund-bot,dedicated,revoked
```

`dependencies.csv`

```csv
dependency_id,agent_id,linked_workload,status
DEP-1,AGT-1,Nightly refund schedule,resolved
```

`retirements.csv`

```csv
retirement_id,agent_id,status,retention_decision,verifier,sign_off
RTM-1,AGT-1,verification_pending,Logs kept 90 days then deleted,OWN-2,OWN-2
```

`evidence.csv`

```csv
evidence_id,source,observed_at,fresh_until,scope,outcome,retirement_ref,verifier,limitations
EVD-1,AWS CLI output saved by OWN-3,2026-12-18T09:00:00Z,2027-03-18,IDN-1 disabled and CRD-1 revoked,PASS,RTM-1,OWN-2,One AWS account only
```

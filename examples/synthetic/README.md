# Synthetic Demonstration Fixtures

All files in this directory are **100% synthetic** and contain no real people, organizations, domains, credentials, or production tenants. All domains use `.example.invalid` and all credential references use `vault://synthetic/...` aliases.

| File | Scenario | Key Governance Conditions |
|---|---|---|
| `scenario-a-approved-readonly.json` | **A** | Approved, low-risk, read-only agent with dedicated identity and current evidence. |
| `scenario-b-orphaned-prod-write.json` | **B** | Orphaned production agent with unapproved `admin` scope (`IAM-001` critical override) and expired credential. |
| `scenario-c-shared-credential.json` | **C** | Retiring agent (`AGT-301`) sharing `IDN-301`/`CRD-301` with active `AGT-302` (`IAM-002`, retirement blocker). |
| `scenario-d-retired-live-trigger.json` | **D** | Prematurely `Sundowned` agent (`AGT-401`) with enabled identity and active cron trigger (`RET-001` critical override). |
| `scenario-e-partial-stale-evidence.json` | **E** | `AGT-501` with partial collection and stale evidence (`UNKNOWN`, closure blocked) contrasted with cleanly closed `AGT-502`. |
| `expected-results.json` | — | Expected rule outcomes and closure eligibility for Phase 3–4 verification tests. |

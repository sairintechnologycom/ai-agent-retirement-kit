# Sundown Free AI Agent Retirement Checklist

**Edition:** Community (Free) · **Version:** `1.0.0-rc.13`

Use this checklist before decommissioning any AI agent or non-human service identity.

## Pre-Retirement Checks
- [ ] **Owner Confirmed (`OWN-001`):** Named accountable owner and backup owner recorded.
- [ ] **Triggers Inventoried (`RET-001`):** All cron jobs, webhooks, queues, and event triggers listed.
- [ ] **Shared Credentials Checked (`IAM-002`):** Verified whether any credential is shared with sibling agents. **Never revoke a shared credential without migrating siblings first.**
- [ ] **Dependencies Mapped:** Upstream/downstream workloads notified and drain plan approved.
- [ ] **Data Retention Decision (`DATA-001`):** Purge vs. archive window documented and approved.

## Deprovisioning & Verification
- [ ] **Freeze & Drain:** Triggers disabled; in-flight tasks drained (use temporary disable first).
- [ ] **Dedicated Access Revoked:** Dedicated service principal disabled and dedicated vault credentials revoked outside Sundown.
- [ ] **Agent-Created Access Removed:** Audit logs searched for OAuth consents, refresh tokens, app registrations, API keys and accounts the agent created. Each removed or given an owner. Not checked means `UNKNOWN`.
- [ ] **Verification Evidence (`EVD-001`):** Post-retirement snapshot collected with `observed_at`, `fresh_until`, `scope`, and `limitations`.
- [ ] **Independent Sign-Off:** Reviewer distinct from executor signs off before marking `Sundowned`.
- [ ] **Sign-In Logs Watched:** Sign-in logs checked for a few weeks after closure. A failed sign-in can be a job nobody listed. A successful one means live access: reopen.

> **Upgrade Note:** Need the full 12-tab Excel registry, 8 operational runbooks, 20 prompts, and DPDP readiness guide? See **Sundown Starter** or **Sundown Pro**.

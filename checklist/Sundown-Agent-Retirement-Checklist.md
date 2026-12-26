# Sundown Free AI Agent Retirement Checklist

**Edition:** Community (Free) · **Version:** `1.0.0-rc.11`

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
- [ ] **Verification Evidence (`EVD-001`):** Post-retirement snapshot collected with `observed_at`, `fresh_until`, `scope`, and `limitations`.
- [ ] **Independent Sign-Off:** Reviewer distinct from executor signs off before marking `Sundowned`.

> **Upgrade Note:** Need the full 12-tab Excel registry, 8 operational runbooks, 20 prompts, and DPDP readiness guide? See **Sundown Starter** or **Sundown Pro**.

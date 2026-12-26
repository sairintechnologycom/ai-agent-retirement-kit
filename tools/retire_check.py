#!/usr/bin/env python3
"""Check whether your records say an AI agent is ready to be closed as retired.

    python3 retire_check.py --demo
    python3 retire_check.py FOLDER --agent AGT-301

FOLDER holds your filled-in kit templates (agents.csv or blank-agents.csv, and so on).
A single JSON file with the same tables works too, such as the synthetic scenarios.

It only reads those files. It uses no network, changes nothing and needs no packages.
It cannot see your real systems: it checks what you wrote down, and anything missing,
out of date or unclear is UNKNOWN, never a pass.

Exit codes: 0 nothing blocking in the records, 1 not ready, 2 the input could not be read.

Part of the Sundown Community kit. MIT licence, see LICENSE.txt.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Each table, and the column that must be present for it to be readable.
TABLES = {
    "agents": "agent_id",
    "identities": "identity_id",
    "credentials": "credential_id",
    "dependencies": "dependency_id",
    "retirements": "retirement_id",
    "evidence": "evidence_id",
}
MAX_BYTES = 5_000_000
READY_STATUSES = ("verification_pending", "closed_verified")

# A made-up agent whose key is shared with a live one, for --demo.
DEMO = {
    "agents": [
        {"agent_id": "AGT-1", "owner_ref": "OWN-1", "lifecycle": "Retiring"},
        {"agent_id": "AGT-2", "owner_ref": "OWN-2", "lifecycle": "Approved/Active"},
    ],
    "identities": [{"identity_id": "IDN-1", "agent_refs": "AGT-1;AGT-2", "enabled": "true"}],
    "credentials": [
        {
            "credential_id": "CRD-1",
            "identity_ref": "IDN-1",
            "sharing_status": "shared",
            "state": "active",
        }
    ],
    "dependencies": [{"dependency_id": "DEP-1", "agent_id": "AGT-1", "status": "active_trigger"}],
    "retirements": [],
    "evidence": [],
}


class InputError(Exception):
    """The records could not be read."""


# --- Reading the records -------------------------------------------------------------


def read_text(path):
    try:
        if path.stat().st_size > MAX_BYTES:
            raise InputError(f"{path.name} is larger than 5 MB.")
        return path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise InputError(f"Can't read {path.name}: {exc.strerror}.") from None
    except UnicodeDecodeError:
        raise InputError(f"{path.name} isn't UTF-8. Save it as 'CSV UTF-8'.") from None


def read_csv(path, id_column):
    try:
        reader = csv.DictReader(io.StringIO(read_text(path), newline=""))
        if id_column not in (reader.fieldnames or []):
            raise InputError(
                f"{path.name} has no '{id_column}' column. Keep the template's header row, "
                "and save with commas between columns."
            )
        return [
            row for row in reader if any(isinstance(v, str) and v.strip() for v in row.values())
        ]
    except csv.Error as exc:
        raise InputError(f"{path.name} isn't a valid CSV file: {exc}.") from None


def load(source):
    """Return {table: rows}. A table with no file is None, so it can be reported as unknown."""
    if source.is_dir():
        data = {}
        for table, id_column in TABLES.items():
            found = [
                p for p in (source / f"{table}.csv", source / f"blank-{table}.csv") if p.is_file()
            ]
            filled = [rows for rows in (read_csv(p, id_column) for p in found) if rows]
            if len(filled) > 1:
                raise InputError(f"{table}.csv and blank-{table}.csv both have rows. Keep one.")
            data[table] = filled[0] if filled else ([] if found else None)
        if data["agents"] is None:
            raise InputError(f"No agents.csv or blank-agents.csv in {source}.")
        return data
    try:
        raw = json.loads(read_text(source))
    except (ValueError, RecursionError):
        raise InputError(
            f"{source.name} isn't valid JSON. Pass a folder to check CSV files."
        ) from None
    if not isinstance(raw, dict):
        raise InputError(f"{source.name} should hold tables such as 'agents'.")
    data = {table: raw.get(table) for table in TABLES}
    for table, rows in data.items():
        if rows is not None and not (
            isinstance(rows, list) and all(isinstance(row, dict) for row in rows)
        ):
            raise InputError(f"'{table}' in {source.name} should be a list of records.")
    return data


def text(row, column):
    value = row.get(column)
    return "" if value is None else str(value).strip()


def key(row, column):
    """An ID or status in a form that is safe to compare."""
    return text(row, column).casefold()


def show(value):
    """Cell text that is safe to print: one short line with no control characters."""
    line = "".join(c if c.isprintable() else " " for c in value)
    return (line[:57] + "...") if len(line) > 60 else (line or "blank")


def split_refs(row, column):
    value = row.get(column)
    parts = value if isinstance(value, list) else re.split(r"[;,|]", text(row, column))
    return [str(part).strip() for part in parts if str(part).strip()]


def parse_time(value, end_of_day=False):
    """Read an ISO date or time as UTC. Returns None if it isn't one."""
    try:
        moment = datetime.fromisoformat(re.sub(r"[zZ]$", "+00:00", value))
        if len(value) == 10 and end_of_day:
            moment += timedelta(days=1, seconds=-1)
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone.utc)  # noqa: UP017 (works on Python 3.9)
        return moment.astimezone(timezone.utc)  # noqa: UP017
    except (ValueError, OverflowError):
        return None


# --- The checks ----------------------------------------------------------------------


def check(data, agent_id, now):
    """Return a list of (label, message). Labels: BLOCKED, UNKNOWN, OK, NOTE."""
    results = []

    def add(label, message):
        results.append((label, message))

    wanted = agent_id.strip().casefold()
    agents = [a for a in data["agents"] or [] if key(a, "agent_id") == wanted]
    if not agents:
        raise InputError(f"Agent {show(agent_id)} isn't in the agents records.")
    if len(agents) > 1:
        raise InputError(f"Agent {show(agent_id)} is listed {len(agents)} times. Keep one row.")
    agent = agents[0]
    owner = key(agent, "owner_ref")
    for table, rows in data.items():
        if rows is None:
            add("UNKNOWN", f"No {table} file or table, so that part wasn't checked")

    if owner:
        add("OK", f"Owner recorded: {show(text(agent, 'owner_ref'))}")
    else:
        add("BLOCKED", "No accountable owner is recorded")

    # 1. The agent's identities: not shared with anyone, and switched off
    needs_evidence = []
    lifecycles = {key(a, "agent_id"): key(a, "lifecycle") for a in data["agents"]}
    identities = data["identities"] or []
    mine = [i for i in identities if wanted in [r.casefold() for r in split_refs(i, "agent_refs")]]
    if not mine and data["identities"] is not None:
        add("UNKNOWN", "No identity lists this agent in agent_refs, so its access can't be traced")
    for identity in mine:
        name = f"Identity {show(text(identity, 'identity_id'))}"
        others = [r for r in split_refs(identity, "agent_refs") if r.casefold() != wanted]
        enabled = key(identity, "enabled")
        for other in others:
            state = lifecycles.get(other.casefold())
            kind = (
                "an unlisted agent,"
                if state is None
                else "retired agent"
                if state == "sundowned"
                else "live agent"
            )
            add("BLOCKED", f"{name} is also used by {kind} {show(other)}")
        if others:
            continue
        if enabled in ("true", "yes", "1"):
            add("BLOCKED", f"{name} is still enabled")
        elif enabled in ("false", "no", "0"):
            add("OK", f"{name} is recorded as disabled")
            needs_evidence.append(("Identity", text(identity, "identity_id")))
        else:
            add("UNKNOWN", f"{name}: 'enabled' is {show(enabled)}. Use true or false")

    # 2. The credentials on those identities: not shared, and revoked
    my_ids = {key(i, "identity_id") for i in mine}
    known_ids = {key(i, "identity_id") for i in identities}
    credentials = data["credentials"] or []
    owned = [c for c in credentials if key(c, "identity_ref") in my_ids]
    if not owned and data["credentials"] is not None:
        add("NOTE", "No credentials are recorded for this agent. If it ever had one, add it")
    for credential in credentials:
        if key(credential, "identity_ref") not in known_ids:
            name = show(text(credential, "credential_id"))
            add(
                "UNKNOWN",
                f"Credential {name} points to an identity that isn't listed, so it may be this agent's",
            )
    for credential in owned:
        name = f"Credential {show(text(credential, 'credential_id'))}"
        state, sharing = key(credential, "state"), key(credential, "sharing_status")
        if state == "active":
            add(
                "BLOCKED",
                f"{name} is still active" + (" and shared" if sharing == "shared" else ""),
            )
        elif sharing == "shared":
            add(
                "BLOCKED",
                f"{name} is marked shared. Confirm who else used it, then update the record",
            )
        elif state not in ("revoked", "disabled"):
            add("UNKNOWN", f"{name}: state is {show(state)}. Use revoked, disabled or active")
        elif sharing != "dedicated":
            add("UNKNOWN", f"{name}: sharing_status is {show(sharing)}. Use dedicated or shared")
        else:
            add("OK", f"{name} is recorded as {state}")
            needs_evidence.append(("Credential", text(credential, "credential_id")))

    # 3. Dependencies and triggers: all resolved
    dependencies = [d for d in data["dependencies"] or [] if key(d, "agent_id") == wanted]
    if not dependencies and data["dependencies"] is not None:
        add(
            "NOTE",
            "No dependencies or triggers are recorded. Check schedules, webhooks and queues yourself",
        )
    for dependency in dependencies:
        name = f"Dependency or trigger {show(text(dependency, 'dependency_id'))}"
        status = key(dependency, "status")
        if status == "resolved":
            add("OK", f"{name} is resolved")
        elif status:
            add("BLOCKED", f"{name} is not resolved (status: {show(status)})")
        else:
            add("UNKNOWN", f"{name} has no status")

    # 4. The retirement record: finished, data decided, signed off by someone else
    retirements = [r for r in data["retirements"] or [] if key(r, "agent_id") == wanted]
    if data["retirements"] is not None and len(retirements) != 1:
        add(
            "BLOCKED",
            "No retirement record"
            if not retirements
            else "More than one retirement record. Keep one",
        )
    if len(retirements) != 1:
        return results
    retirement = retirements[0]
    record = show(text(retirement, "retirement_id"))
    status = key(retirement, "status")
    if status not in READY_STATUSES:
        add(
            "BLOCKED",
            f"Retirement {record} has status {show(status)}. Set verification_pending when the work is done",
        )
    retention = key(retirement, "retention_decision")
    if not retention or "pending" in retention:
        add("BLOCKED", "What happens to the agent's data hasn't been decided (retention_decision)")
    verifier, sign_off = key(retirement, "verifier"), key(retirement, "sign_off")
    if not verifier or not sign_off:
        add("BLOCKED", "No independent reviewer has signed off")
    elif verifier == owner:
        add("BLOCKED", "The reviewer is the agent's owner. Someone else has to sign off")
    elif sign_off.split()[0] != verifier:
        add("UNKNOWN", "The sign-off doesn't start with the reviewer named in 'verifier'")
    else:
        add("OK", f"Signed off by {show(text(retirement, 'verifier'))}")

    # 5. Evidence for this retirement: passing, in date, and naming what was switched off
    linked = [
        e
        for e in data["evidence"] or []
        if key(e, "retirement_ref") == key(retirement, "retirement_id")
    ]
    good_scopes = []
    for evidence in linked:
        name = f"Evidence {show(text(evidence, 'evidence_id'))}"
        outcome = key(evidence, "outcome")
        observed = parse_time(text(evidence, "observed_at"))
        expires = parse_time(text(evidence, "fresh_until"), end_of_day=True)
        if outcome == "fail":
            add("BLOCKED", f"{name} recorded a failed check")
        elif outcome != "pass":
            add("UNKNOWN", f"{name} has outcome {show(outcome)}, which is not a pass")
        elif observed is None or expires is None:
            add("UNKNOWN", f"{name} needs observed_at and fresh_until dates like 2026-12-04")
        elif observed > now:
            add("UNKNOWN", f"{name} is dated in the future")
        elif expires < now:
            add("UNKNOWN", f"{name} went out of date on {expires.date()}. Check again")
        else:
            add("OK", f"{name} passed and is in date until {expires.date()}")
            good_scopes.append(key(evidence, "scope"))
    if not linked and data["evidence"] is not None:
        add("UNKNOWN", f"No evidence is linked to {record} (retirement_ref)")
    elif good_scopes:
        for kind, item in needs_evidence:
            whole_id = rf"(?<![\w-]){re.escape(item.casefold())}(?![\w-])"
            if not item or not any(re.search(whole_id, scope) for scope in good_scopes):
                add("UNKNOWN", f"No passing evidence names {kind} {show(item)} in its scope")
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Check whether your records say an AI agent is ready to be closed as retired.",
        epilog="Exit codes: 0 nothing blocking, 1 not ready, 2 the input could not be read.",
    )
    parser.add_argument(
        "source", type=Path, nargs="?", help="folder of filled-in templates, or a JSON file"
    )
    parser.add_argument("--agent", help="agent ID, for example AGT-301")
    parser.add_argument("--demo", action="store_true", help="check a made-up agent, with no files")
    parser.add_argument(
        "--as-of", help="check as of this UTC date, for example 2026-12-05 (default: now)"
    )
    args = parser.parse_args()
    if args.demo and (args.source or args.agent):
        parser.error("--demo doesn't take a folder or an agent")
    if not args.demo and not (args.source and args.agent):
        parser.error("give a folder or JSON file and --agent, or try --demo")
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")  # some terminals can't print every letter
    now = parse_time(args.as_of) if args.as_of else datetime.now(timezone.utc)  # noqa: UP017
    try:
        if now is None:
            raise InputError("--as-of needs a date like 2026-12-05.")
        agent = "AGT-1" if args.demo else args.agent
        results = check(DEMO if args.demo else load(args.source), agent, now)
    except InputError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.demo:
        print("This is a made-up agent. Its key is shared with another agent that is still live.\n")
    print(f"{show(agent.strip())}, checked as of {now.date()}\n")
    for label in ("BLOCKED", "UNKNOWN", "OK", "NOTE"):
        for found, message in results:
            if found == label:
                print(f"{label:<9}{message}")
    blocked = sum(label == "BLOCKED" for label, _ in results)
    unknown = sum(label == "UNKNOWN" for label, _ in results)
    if blocked or unknown:
        print(f"\nNOT READY to close: {blocked} blocked, {unknown} unknown")
    else:
        print("\nNOTHING BLOCKING in these records")
    print(
        "This checks what you wrote down, not your live systems. It is not proof that access is gone."
    )
    return 1 if blocked or unknown else 0


def run():
    """Entry point when installed with uv, pipx or pip."""
    sys.exit(main())


if __name__ == "__main__":
    run()

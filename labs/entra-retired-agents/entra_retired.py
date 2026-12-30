#!/usr/bin/env python3
"""List the AI agents retired in Microsoft Entra, and write a CSV for your CMDB.

    python3 entra_retired.py --demo
    python3 entra_retired.py entra-files
    python3 entra_retired.py entra-files --csv retired-agents.csv
    python3 entra_retired.py entra-files --csv out.csv --rename agent_id=correlation_id

entra-files is the folder made by save_entra_files.ps1. This script only reads that folder.
It uses no network, changes nothing in Entra or your CMDB, and needs no packages.

Review the CSV before you import it. Anything the files can't show is UNKNOWN, never "fine".

Exit codes: 0 nothing needs attention, 1 something does, 2 the files could not be read.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

MAX_BYTES = 50_000_000
UNKNOWN = "UNKNOWN"
DELETIONS = ("remove", "delete")
RESTORE_DAYS = 30
COLUMNS = (
    "agent_id",
    "name",
    "proposed_status",
    "entra_state",
    "retired_at",
    "retired_by",
    "restorable_until",
    "signins_after_retirement",
    "last_signin_after",
    "signins_checked_from",
    "blueprint_id",
    "created_at",
    "checked_at",
    "needs_attention",
)
LIMIT = (
    "This covers Entra only. Keys, connections and schedules in other systems can still work. "
    "Check those separately. Agents already deleted for good may be missing."
)

DEMO = {
    "about": {
        "format": "entra-files/1",
        "savedAt": "2026-12-29T09:00:00Z",
        "logsFrom": "2026-11-29T09:00:00Z",
    },
    "deleted": {
        "agents": [
            {"id": "demo-1", "name": "Invoice Helper", "deletedAt": "2026-12-20T10:00:00Z"},
            {"id": "demo-2", "name": "Ticket Sorter", "deletedAt": "2026-12-22T15:30:00Z"},
        ],
        "otherApps": 3,
    },
    "current": {
        "agents": [
            {"id": "demo-3", "name": "Report Writer", "enabled": False},
            {"id": "demo-4", "name": "HR Assistant", "enabled": True},
        ]
    },
    "audit": {
        "events": [
            {
                "agentId": "demo-1",
                "action": "remove",
                "at": "2026-12-20T10:00:00Z",
                "by": "asha@example.com",
                "result": "success",
            },
            {
                "agentId": "demo-2",
                "action": "remove",
                "at": "2026-12-22T15:30:00Z",
                "by": "asha@example.com",
                "result": "success",
            },
        ]
    },
    "signins": {
        "checked": ["demo-1", "demo-2", "demo-3"],
        "signIns": [
            {
                "agentId": "demo-2",
                "at": "2026-12-27T02:00:00Z",
                "errorCode": 7000112,
                "resource": "Microsoft Graph",
            }
        ],
    },
}


class InputError(Exception):
    """The files could not be read."""


# --- Reading the files ---------------------------------------------------------------


def parse_time(value):
    """Read an ISO time as UTC. Returns None if it isn't one."""
    try:
        text = str(value).strip()
        if text[-1:] in "zZ":
            text = text[:-1] + "+00:00"
        head, dot, rest = text.partition(".")
        if dot:  # Microsoft sends up to 7 decimals, which older Pythons can't read
            text = head + rest.lstrip("0123456789")
        moment = datetime.fromisoformat(text)
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone.utc)  # noqa: UP017 (works on Python 3.9)
        return moment.astimezone(timezone.utc)  # noqa: UP017
    except (ValueError, OverflowError):
        return None


def read_file(folder, name):
    """Return the file's contents, or None if it wasn't saved."""
    path = folder / f"{name}.json"
    try:
        if not path.exists():
            return None
        if path.stat().st_size > MAX_BYTES:
            raise InputError(f"{path.name} is larger than 50 MB.")
        raw = path.read_bytes()
        encoding = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
        data = json.loads(raw.decode(encoding))
    except OSError as exc:
        raise InputError(f"Can't read {path.name}: {exc.strerror}.") from None
    except (ValueError, RecursionError):
        raise InputError(f"{path.name} isn't valid JSON. Save the files again.") from None
    if not isinstance(data, dict):
        raise InputError(f"{path.name} isn't a file made by save_entra_files.ps1.")
    return data


def records(data, name, field):
    """The list of records in a file, each with an agent ID."""
    if data[name] is None:
        return []
    rows = data[name].get(field)
    id_field = "id" if field == "agents" else "agentId"
    if not isinstance(rows, list) or not all(
        isinstance(row, dict) and isinstance(row.get(id_field), str) and row[id_field].strip()
        for row in rows
    ):
        raise InputError(f"{name}.json has no usable '{field}' list. Save the files again.")
    return rows


def load(folder):
    if not folder.is_dir():
        raise InputError(f"{folder} isn't a folder. Make one with save_entra_files.ps1.")
    return {n: read_file(folder, n) for n in ("about", "deleted", "current", "audit", "signins")}


# --- Working out what happened -------------------------------------------------------


def stamp(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ") if moment else UNKNOWN


def clean(value):
    """One line with no control or hidden characters."""
    line = "".join(c if c.isprintable() else " " for c in str(value or ""))
    return " ".join(line.split())


def review(data):
    """Return (rows, notes): one row per agent, and what the files leave out."""
    about = data["about"] or {}
    if about.get("format") != "entra-files/1":
        raise InputError("about.json is missing or from another version. Save the files again.")
    saved, since = parse_time(about.get("savedAt")), parse_time(about.get("logsFrom"))
    if saved is None or since is None or since > saved:
        raise InputError("about.json has no usable dates. Save the files again.")
    if data["deleted"] is None and data["current"] is None and data["audit"] is None:
        raise InputError("No agent lists were saved, so there is nothing to report.")

    deleted = {a["id"]: a for a in records(data, "deleted", "agents")}
    current = {a["id"]: a for a in records(data, "current", "agents")}
    events, sign_ins = {}, {}
    for event in records(data, "audit", "events"):
        event = dict(event, at=parse_time(event.get("at")))
        if event["at"] and event.get("result") == "success":
            events.setdefault(event["agentId"], []).append(event)
    for entry in records(data, "signins", "signIns"):
        sign_ins.setdefault(entry["agentId"], []).append(entry)
    checked = (data["signins"] or {}).get("checked")
    checked = {i for i in checked if isinstance(i, str)} if isinstance(checked, list) else set()

    notes = []
    for name, meaning in (
        ("deleted", "deleted agents may be missing from this list"),
        ("current", "disabled agents may be missing from this list"),
        ("audit", "who retired each agent is unknown"),
        ("signins", "sign-ins after retirement are unknown"),
    ):
        if data[name] is None:
            notes.append(f"{name}.json wasn't saved, so {meaning}")

    rows = []
    for agent_id in sorted({*deleted, *current, *events}):
        agent = deleted.get(agent_id) or current.get(agent_id) or {}
        log = sorted(events.get(agent_id, []), key=lambda e: e["at"])
        attention, retired_at, action = [], None, None
        if agent_id in deleted and agent_id in current:
            state, status = UNKNOWN, UNKNOWN
            attention.append("Listed as both deleted and current. Save the files again")
        elif agent_id in deleted:
            state, status = "deleted", "Retired"
            retired_at = parse_time(agent.get("deletedAt"))
            action = next((e for e in reversed(log) if e.get("action") in DELETIONS), None)
        elif agent_id in current and agent.get("enabled") is True:
            state, status = "enabled", "In use"
        elif agent_id in current and agent.get("enabled") is False:
            state, status = "disabled", "Disabled"
            switches = [e for e in log if isinstance(e.get("enabled"), bool)]
            action = switches[-1] if switches and switches[-1]["enabled"] is False else None
        elif (
            log
            and log[-1].get("action") == "hard delete"
            and data["deleted"] is not None
            and data["current"] is not None
        ):
            state, status = "permanently deleted", "Retired"
            # Entra does this by itself 30 days after a deletion, so it isn't the retirement date.
            restored = [e["at"] for e in log if e.get("action") == "restore"]
            first = [
                e
                for e in log
                if e.get("action") in DELETIONS and (not restored or e["at"] > restored[-1])
            ]
            action = next(iter(first), None)
        else:
            state, status = UNKNOWN, UNKNOWN
            attention.append("Its current state isn't in the files")
        retired_at = retired_at or (action["at"] if action else None)

        after, last = "", ""
        if status in ("Retired", "Disabled"):
            if data["audit"] is not None and not (action and clean(action.get("by"))):
                attention.append(
                    "Who retired it isn't in the audit log. If it was recent, save the files again later"
                )
            after, last = UNKNOWN, UNKNOWN
            times = [
                (parse_time(e.get("at")), e.get("errorCode")) for e in sign_ins.get(agent_id, [])
            ]
            if retired_at is None:
                attention.append("When it was retired isn't in the files")
            elif any(at is None for at, _ in times):
                attention.append("A sign-in has no usable time")
            else:
                later = [(at, code) for at, code in times if at > retired_at]
                complete = agent_id in checked and since <= retired_at
                if later:
                    after, last = str(len(later)), stamp(max(at for at, _ in later))
                    if not complete:
                        after = f"at least {after}"
                    # Only an error code above zero shows that a sign-in failed.
                    if all(type(code) is int and code > 0 for _, code in later):
                        attention.append("Something still tries to sign in as it. All tries failed")
                    else:
                        attention.append("IT SIGNED IN AFTER IT WAS RETIRED. Investigate")
                elif complete:
                    after, last = "0", ""
                elif agent_id not in checked:
                    attention.append("Its sign-ins weren't all checked")
                else:
                    attention.append("It was retired before the saved logs start")
        elif status == "In use":
            action = None

        until = (
            retired_at + timedelta(days=RESTORE_DAYS) if state == "deleted" and retired_at else ""
        )
        name = agent.get("name") or next((e["name"] for e in reversed(log) if e.get("name")), "")
        rows.append(
            {
                "agent_id": clean(agent_id),
                "name": clean(name) or UNKNOWN,
                "proposed_status": status,
                "entra_state": state,
                "retired_at": "" if status == "In use" else stamp(retired_at),
                "retired_by": ""
                if status == "In use"
                else (clean(action.get("by")) if action else "") or UNKNOWN,
                "restorable_until": stamp(until) if until else "",
                "signins_after_retirement": after,
                "last_signin_after": last,
                "signins_checked_from": stamp(since) if agent_id in checked else "",
                "blueprint_id": clean(agent.get("blueprintId")),
                "created_at": stamp(parse_time(agent.get("createdAt")))
                if agent.get("createdAt")
                else "",
                "checked_at": stamp(saved),
                "needs_attention": "; ".join(attention),
            }
        )
    other = (data["deleted"] or {}).get("otherApps")
    if type(other) is int and other > 0:
        notes.append(
            f"{other} other deleted apps aren't shown, because Entra doesn't label them as agents"
        )
    return rows, notes


# --- Output --------------------------------------------------------------------------


def safe_cell(value):
    """Stop a spreadsheet from running a name as a formula."""
    return "'" + value if value[:1] in ("=", "+", "-", "@") else value


def write_csv(path, rows, names):
    try:
        # "x" refuses to replace a file, so an edited CSV isn't lost.
        with path.open("x", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow([names[c] for c in COLUMNS])
            writer.writerows([safe_cell(row[c]) for c in COLUMNS] for row in rows)
    except FileExistsError:
        raise InputError(f"{path} already exists. Choose another name.") from None
    except OSError as exc:
        raise InputError(f"Can't write {path}: {exc.strerror}.") from None


def renamed(pairs):
    names = {c: c for c in COLUMNS}
    for pair in pairs:
        old, _, new = pair.partition("=")
        if old not in names or not new.strip():
            raise InputError(f"--rename {pair} should look like agent_id=correlation_id.")
        names[old] = safe_cell(clean(new))
    if len(set(names.values())) < len(names):
        raise InputError("--rename gives two columns the same name.")
    return names


def report(rows, notes, checked_at):
    print(f"Entra agents, as saved on {checked_at}\n")
    if not rows:
        print("No retired agents in these files.")
    for row in rows:
        print(f"{row['proposed_status'].upper():<10}{row['name']} ({row['agent_id']})")
        if row["proposed_status"] in ("Retired", "Disabled"):
            print(f"          {row['entra_state']} {row['retired_at']} by {row['retired_by']}")
            print(f"          sign-ins since then: {row['signins_after_retirement']}")
        if row["restorable_until"]:
            print(f"          can be restored until {row['restorable_until']}")
        if row["needs_attention"]:
            print(f"          CHECK: {row['needs_attention']}")
    for note in notes:
        print(f"\nNOTE: {note}.")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("folder", type=Path, nargs="?", help="folder from save_entra_files.ps1")
    parser.add_argument("--csv", type=Path, metavar="FILE", help="write the rows to a new CSV file")
    parser.add_argument("--all", action="store_true", help="include agents that are in use")
    parser.add_argument(
        "--rename",
        action="append",
        default=[],
        metavar="OLD=NEW",
        help="rename a CSV column to match your CMDB (repeatable)",
    )
    parser.add_argument("--demo", action="store_true", help="use made-up agents")
    args = parser.parse_args()
    if args.demo == bool(args.folder):
        parser.error("give the folder from save_entra_files.ps1, or try --demo")
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")  # some terminals can't print every letter
    try:
        names = renamed(args.rename)
        data = DEMO if args.demo else load(args.folder)
        rows, notes = review(data)
        if not args.all:
            rows = [row for row in rows if row["proposed_status"] != "In use"]
        if args.csv:
            write_csv(args.csv, rows, names)
    except InputError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    report(rows, notes, stamp(parse_time(data["about"]["savedAt"])))
    if args.csv:
        print(f"\nWrote {len(rows)} rows to {args.csv}. Review them before you import.")
    print(f"\n{LIMIT}")
    missing = any(data[n] is None for n in ("deleted", "current", "audit", "signins"))
    return 1 if missing or any(row["needs_attention"] for row in rows) else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Run any retirement checker against the 20 Agent Retirement Checks test cases.

    python3 spec/run_cases.py -- python3 tools/retire_check.py {file} --agent {agent} --as-of {as_of}

Put your own command after "--". {file} becomes a JSON file with one case's records.
Your command must exit with 0 when nothing blocks closing, and 1 when the agent isn't ready.
Any other exit code counts as a failure, so a crash is never taken for an answer.

Exit codes: 0 every case matched, 1 at least one didn't, 2 no command was given.

Part of the Sundown Community kit. MIT licence, see LICENSE.txt.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

CASES = Path(__file__).resolve().with_name("retirement-cases.json")
EXIT_CODES = {"NOTHING_BLOCKING": 0, "NOT_READY": 1}


def main() -> int:
    if sys.argv[1:2] != ["--"] or len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    document = json.loads(CASES.read_text(encoding="utf-8"))
    wrong = 0
    with tempfile.TemporaryDirectory() as folder:
        for case in document["cases"]:
            path = Path(folder) / f"{case['id']}.json"
            path.write_text(json.dumps(case["records"]), encoding="utf-8")
            values = {"file": str(path), "agent": document["agent"], "as_of": document["as_of"]}
            command = sys.argv[2:]
            for name, value in values.items():
                command = [part.replace("{" + name + "}", value) for part in command]
            # This runs the command you typed, on your own computer.
            done = subprocess.run(command, capture_output=True, text=True, check=False)  # noqa: S603
            matched = done.returncode == EXIT_CODES[case["expected"]]
            wrong += not matched
            print(f"{'PASS' if matched else 'FAIL'}  {case['id']}: {case['why']}")
            if not matched:
                print(f"      expected {case['expected']}, but the exit code was {done.returncode}")
                print("      " + (done.stderr.strip().splitlines() or ["(no error text)"])[-1])
    total = len(document["cases"])
    print(f"\n{total - wrong} of {total} cases matched ({document['spec']})")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())

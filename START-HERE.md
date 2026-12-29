# Sundown Community Edition — Quick Start

**Version:** `1.0.0-rc.12` · **License:** MIT + CC BY 4.0 (see `LICENSE.txt`)

## Included Free Assets
- `checklist/Sundown-Agent-Retirement-Checklist.pdf` (and `.md`)
- `workspace/csv/` — Blank canonical CSV templates
- `retire-md/` — `RETIRE.md`, a one-page shutdown plan to copy into an agent's repo while you build it, and a filled-in example
- `tools/retire_check.py` — Reads your filled-in templates and lists what still blocks a retirement (needs Python 3.9 or later)
- `spec/` — The eleven checks behind that script, and 20 test cases for checking your own tool
- `pyproject.toml` — Lets uv or pipx install that script. You can ignore it otherwise
- `prompts/selected-prompts.json` — 5 selected governance & retirement prompts
- `examples/synthetic/` — Synthetic demonstration scenarios (A–E)

## Try the Checker
Run `python3 tools/retire_check.py --demo` in this folder to see what it reports for a made-up agent. On Windows, type `py` instead of `python3`. If you have [uv](https://docs.astral.sh/uv/), you can also run `uvx --from . retire-check --demo`.

To check your own agent, print blank records with `python3 tools/retire_check.py --template AGT-001 > my-agent.json`, fill them in, then run `python3 tools/retire_check.py my-agent.json --agent AGT-001`.

## Limitations
Community Edition provides checklists, CSV templates, sample fixtures, and a script that checks the records you fill in for one agent at a time. It does **not** include the Starter Playbook, Excel workbooks, 8 runbooks, 20-prompt pack, DPDP guide, or Pro CLI.

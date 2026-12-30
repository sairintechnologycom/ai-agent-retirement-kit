# List the AI agents retired in Microsoft Entra

Two scripts that answer: which agents were retired, who did it, when, and has anything signed in as
them since? The result is a CSV you can keep as a register or import into a CMDB.

**Experimental.** On 2026-12-30 it reported one deleted and one disabled test agent correctly in a
real Entra tenant on the free edition. Not tested: real sign-in logs, which need P1 or P2, a large
tenant, Windows PowerShell 5.1, or an import into a real CMDB. It isn't part of any Sundown edition.

## Try it

    python3 entra_retired.py --demo

This uses made-up agents and needs no sign-in. On Windows, type `py` instead of `python3`.

## Use it

You need PowerShell, Python 3.9 or later, and someone who can approve three read-only Microsoft
Graph permissions: `AgentIdentity.Read.All`, `Application.Read.All` and `AuditLog.Read.All`.
Reading audit and sign-in logs also needs an Entra role such as Reports Reader.

    Install-Module Microsoft.Graph.Authentication -Scope CurrentUser
    ./save_entra_files.ps1 -Folder entra-files
    python3 entra_retired.py entra-files --csv retired-agents.csv

If you sign in with a personal Microsoft account, add `-TenantId` and your tenant's ID or domain.

1. `save_entra_files.ps1` signs you in and saves five small JSON files. It only reads from Entra.
   The sign-in is forgotten when you close PowerShell.
2. `entra_retired.py` reads that folder and writes the report and CSV. It uses no network.

The files name your agents and the people who retired them. Keep them private.

## Load it into a CMDB

Review the CSV first. Neither script updates a CMDB. Rename columns to match yours with, for
example, `--rename agent_id=correlation_id --rename proposed_status=install_status`. Match rows on
`agent_id`, because names can repeat. The status words are ours, so map them to your own.

| `proposed_status` | Meaning |
|---|---|
| Retired | Deleted in Entra |
| Disabled | Switched off, but still there |
| In use | Enabled. Shown only with `--all` |
| UNKNOWN | The files don't settle it. Look before you update anything |

## What it can miss

- **Older retirements.** Entra keeps deleted agents for 30 days. It keeps logs for 30 days on P1
  and P2, and 7 days on the free edition. Run it at least monthly, or weekly on the free edition,
  and keep each CSV.
- **Sign-ins without P1 or P2.** Microsoft needs that licence to download sign-in logs. Without
  them the report says UNKNOWN, not 0.
- **Permanently deleted agents.** Entra's audit log didn't label deleted agents as agents when we
  tested, so once an agent leaves the 30-day deleted list this will probably miss it.
- **Retirements in the last few minutes.** The audit log runs behind the deleted list, so who
  retired an agent can be UNKNOWN at first. Save the files again later.
- **Agents without an Entra agent identity.** Older ones that use an ordinary app registration
  aren't labelled as agents. The report counts deleted apps like these but can't tell which were
  agents.
- **Everything outside Entra.** Keys, connections and schedules elsewhere can still work.

## Tell us what it gets wrong

We can't test real sign-in logs, because our tenant has no P1 or P2 licence. If yours does, compare a
few agents with the audit and sign-in logs in the Entra admin center, then
[open an issue](https://github.com/sairintechnologycom/ai-agent-retirement-kit/issues). This prints
counts and status words only, with no names or IDs:

    python3 -c "import csv,collections as c; [print(n,k) for k,n in c.Counter((r['proposed_status'],r['entra_state'],r['signins_after_retirement'],r['needs_attention']) for r in csv.DictReader(open('retired-agents.csv',encoding='utf-8'))).items()]"

Issues are public. Don't post the CSV, the saved files, or any names, IDs or tenant details.

## Licence

MIT, © 2026 Swati Sonawane. The full text is in the kit's
[`LICENSE.txt`](https://github.com/sairintechnologycom/ai-agent-retirement-kit/blob/main/LICENSE.txt).

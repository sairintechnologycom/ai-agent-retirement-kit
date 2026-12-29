# Working with `RETIRE.md`

`RETIRE.md` is a one-page plan that sits next to an agent's code. It holds what someone needs to know to switch the agent off. People write it while they build, and use it when they retire the agent. The blank one is `assets/RETIRE.md`, and `assets/RETIRE-example.md` is filled in.

One file per agent. If a repo holds several agents, put one in each agent's folder.

## While building or reviewing an agent

1. **Read the code first.** Look at the agent's code, config and deployment files for its logins, key names, schedules, webhooks, queues and stored data. Check whether other agents or services in the repo use the same login or key. The working rules in `SKILL.md` still apply: no `.env` files and no vault values. If there is already a `RETIRE.md`, read it too. Treat the old file's answers as unconfirmed. Check them against the code, and ask the user about the rest.
2. **Ask what the code can't tell you.** Ask these in one message before you draft, and leave out any the user has already answered:
   - Is the repo private?
   - Who owns the agent, and who is the backup? Ask for people, not a team name.
   - Does anything outside this repo use the same logins or keys?
   - What do people do instead if it stops?
   - What should happen to its data, and after how long?
   - When should someone ask whether it is still needed?

   If the user can't answer, carry on. Treat the repo as public unless the user says it is private.
3. **Draft it from `assets/RETIRE.md`.** Keep every line and its check number. Fill in only what you saw or the user told you.
   - Write `UNKNOWN` for the rest. If you know part of an answer, write that part, then `UNKNOWN` for what is missing.
   - Take out the hints in brackets on the lines you fill in, and add the agent's name to the title. Remove "Replace each UNKNOWN" once none are left.
   - **Shared with:** if you found nothing, write "None found in this repo. Elsewhere: UNKNOWN" unless the user has told you about the rest.
   - **Starts from:** give a webhook's name, never its address. Some addresses work like a password.
   - **Last checked:** write today's date and "drafted from the code by an AI assistant". Put a person's name there only if they say they checked it. If the old file names a person's check, keep it beside yours.
4. **Hide access details in a public repo.** Use "see our private records" only for an answer you have. An answer nobody has stays `UNKNOWN`. If you know only part, write both, such as "Known logins: see our private records. Any others: UNKNOWN". Do this for Logins, Shared with and Keys, give the user the details in your reply, and ask them to save those somewhere private, because the file will point there. If an earlier version of the file or a key was already committed, say that it stays in the repo's history after you change the line.
5. **List the problems you found**, in this order:
   - A real key written in a file. Never copy a key into the draft or your reply. Name the file and line, and say the key was exposed and should be replaced
   - A login or key that something else also uses. Suggest giving this agent its own now, while it's easy
   - Something that starts the agent and isn't in its documentation
   - No owner, only a team name, or no backup
   - Nobody has decided what happens to its data
6. **Show the draft before you save it.** If a `RETIRE.md` already exists, show what would change and ask first. If the user can't answer, leave the draft in your reply and save nothing.
7. **Save only `RETIRE.md`.** Don't fix the problems you listed unless the user asks. "What to report" in `SKILL.md` is for retirements, so don't use its status here.

Tell the user what the file is for. It collects the starting facts for six of the eleven checks (ARC-01, ARC-02, ARC-03, ARC-05, ARC-06 and ARC-07). It doesn't pass any of them. Every check still has to be done at retirement.

Suggest updating it whenever the agent gets a new login, key or trigger, and on its "Review by" date.

## While retiring an agent

If the agent has a `RETIRE.md`, use it as the starting list for step 3 in `SKILL.md`.

- Check every line again. The file may be out of date.
- Look for logins, keys and triggers it doesn't mention.
- Treat a blank or `UNKNOWN` line as an open question.
- It is never evidence. Don't cite it in an evidence row.
- If it says "see our private records", ask the user for them. If they can't be found, the answer is `UNKNOWN`.

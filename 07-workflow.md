# 7. Working method: running it as a project with Claude

![A loop of five steps: Claude reads and prepares, you apply, both verify, Claude records. Claude's access is read-only by construction.](images/07-workflow.svg)

The settings are the easy part. What made the difference was treating the home network like a small production system: everything in git, read-only tooling, Claude doing the research and drafting, and a human applying anything that changes state.

## A private git repo as the source of truth

Create it before changing anything (step 0 in [`checklist.md`](checklist.md)). The first weeks produce the most decisions and the most surprises, and they are only on record if the repo already exists.

Suggested layout:

```
CLAUDE.md              working rules for Claude and a map of the docs; start here
README.md              what's where
TODO.md                open follow-ups with dates, decisions still open
log/                   one file per month: what went wrong, the cause, the fix
risk-assessment.md     threats, ratings, actions and their status
docs/playbook/         this playbook
unifi/
  how-it-works.md      the design and the reasons for it
  snapshot/            generated JSON of the live config (secret-free)
  scripts/             snapshot and test scripts
  README.md            rebuild runbook
nas/
  <service>/           one folder per compose project: compose file, .env.example, README
  snapshot/            generated settings export
  REBUILD.md
  scripts/
windows/<pc-name>/     baseline output per PC
tailscale/             access policy (ACL), machine list, settings
home/                  plain-language docs for the family: how to get on Wi-Fi, where files are
.claude/skills/        recurring procedures as skills
```

- **Private**, with 2FA on the git host. Remember who else can read it: the git host, the AI provider whose agent works in it, and every machine with a clone. The repo becomes a complete map of the network, so treat it like a secret, even though it holds none.
- **No secrets in it, ever.** `.env` files are gitignored; each project commits a `.env.example`. Snapshot scripts must strip secrets before writing.
- **GitHub issues** for actions, linked from `risk-assessment.md`, so open work is visible and dated.
- **Commit after each change** with a message saying what and why. The history becomes the change log, so the docs don't have to be one.

## CLAUDE.md: rules and a map

[`starter-kit/CLAUDE.template.md`](starter-kit/CLAUDE.template.md) is a template. Claude reads this file at the start of every session, before it knows what the task is, so every line costs attention each time. Keep it to what applies everywhere:

- **Working rules** at the top: where things run, least privilege, nothing exposed, who applies destructive changes.
- **A map:** each system with its address, how Claude reaches it, and the doc to read before touching it.
- **Deliberate exceptions:** things you've decided to accept, marked "don't flag again". Without this list every audit re-raises them.
- **Lessons that apply everywhere,** one line each. A lesson about one system goes in that system's doc.

Start with everything in this one file; that's fine for the first weeks. When it passes a couple of screens, split it as described next.

## Keeping the docs lean

The repo grows fast, and most of what it grows is history: "done on", "until then", "replaced by". After six weeks ours had a `CLAUDE.md` three times the size it needed to be, a to-do list that was mostly done items, and finished plans sitting beside the docs that described their result. Claude read all of it, every time, and so did we.

Give each kind of fact one home:

| Where | Holds | Read |
| --- | --- | --- |
| `CLAUDE.md` | Rules that apply everywhere, the map, deliberate exceptions | Every session |
| Area docs (`nas/README.md`, `unifi/how-it-works.md`, a notes file per operating system) | How that system is now and why, its own rules and decided questions | When working on that system |
| `log/` | Investigations: the symptom in the words you'd search for, the cause, the fix, the wrong turn | When the symptom comes back (`grep`) |
| `TODO.md` or issues | Open work only | When planning |
| Snapshots | Exact current values | Instead of asking |
| Git history | What changed and when | Rarely |

The rules that keep it that way:

- **A line earns its place in `CLAUDE.md`** only if it applies across systems, or a session would go wrong without it before it knew which doc to read. Its first rule is "read the system's doc before touching or advising on it".
- **Area docs are written in the present tense.** Describe how things are and why. Leave out when it changed and what it replaced: `git log` has that. Keep a date only on a fact that can go stale or a check that is due.
- **The lesson and its story live apart.** When Claude backtracks, the story goes in the log, and one or two lines of rule go in the system's doc. The log entry's heading quotes the error text, because that is what you'll search for next time.
- **Decided questions sit next to the system** as a short "don't suggest changing" list with the reason. They are the lines that save the most time per word.
- **Done items are deleted,** not ticked. The commit message is the record.
- **A plan is deleted when its work is finished.** First move what is still true into the area doc. A finished plan left in place gets read as current, and its "to do" lines get raised again.
- **One home per fact;** everywhere else points to it. Two copies drift, and Claude can't tell which is right.
- **Review on a schedule** ([`08-operating.md`](08-operating.md)): ask Claude to list what in `CLAUDE.md` could move out, what in the area docs is history, and which done items remain. [`starter-kit/prompts.md`](starter-kit/prompts.md) has the prompt.

The trade-off is real: a rule moved out of `CLAUDE.md` is only seen if Claude opens the area doc. That is why the "read first" rule and the map come first, and why the exceptions that audits keep re-raising stay in.

## Snapshots: read-only exports of live config

- A script per system (gateway, NAS, each server or PC) that **only reads**, logs in as a view-only account, strips secrets, and writes stable, sorted JSON or TSV into the repo.
- Run after every change and every update; `git diff` shows exactly what changed, including what you didn't change.
- Claude reads the snapshot first rather than asking you or guessing. Read live state (`docker inspect`, the snapshot) rather than on-disk config files, which drift.

## Runbooks

- `REBUILD.md` per machine: enough to rebuild from scratch with the repo, the backups and the password manager.
- `how-it-works.md` per system: the design and the reasons, so a later decision doesn't undo an earlier one by accident.
- Short, step-by-step, with the commands. Claude writes them as it builds; you check them.

## Claude's access: structural limits

- **SSH as a dedicated read-only user** on servers (a standard account with no admin rights, its own key). Anything needing root is printed for you to run.
- **A custom MCP server** for the NAS, running on the NAS in Docker, exposing only health (SNMP read-only) and container list, inspect, logs, start, stop and restart, through Docker socket proxies that allow only those calls. No create, no exec, no image pulls. Bearer token, bound to the LAN.
- **View-only gateway user** for snapshots and log reads.
- **Permissions in `.claude/settings.json`:** allow the read-only commands you use often; deny anything destructive.
- **Separate projects for untrusted input:** a mail-triage project, say, where Bash is sandboxed with no network, web fetch is blocked by a hook once mail has been read, and the infrastructure MCP servers are denied. User-scope MCP servers load in every project, so deny them where they don't belong.
- **The agent prepares, you apply.** Firewall rules, DNS, deletes, account changes, anything you couldn't easily undo. Claude writes the exact steps and how to verify them; you do it and paste the result back.

## 1Password (or another password manager) integration

- **`op run`** to inject secrets into a process at start, from `op://` references in a committed template. Nothing secret on disk or in the environment of the shell.
- **Service accounts** with read-only access to one dedicated vault, for containers and scheduled jobs. The token is the only secret on the server, in a file readable only by the service.
- **SSH agent:** keys live in the password manager, approved per use; no private key files on disk.
- **CLI for Claude:** Claude can read items you allow with `op read`, but should never print secret values; have it pass them straight to the command that needs them.
- **Never** `op account add` as a workaround when the CLI can't reach the app: that stores the account's Secret Key in a config file. Fix the app integration (on macOS 27, the terminal needs the "Data shared by 1Password" permission) instead.

## Skills for recurring procedures

A skill (`.claude/skills/<name>/SKILL.md`) is a written procedure Claude follows when the trigger comes up. Good first ones:

- **release-impact:** after a gateway or NAS update, run the snapshots, diff, read the release notes, and list the checks that updates have broken before (UPnP, forwards, alarms).
- **container-updates:** check each pinned image for a new release, read its notes, flag security fixes, and prepare the update.
- **audit:** run every snapshot and baseline, compare with `risk-assessment.md`, and report new findings.

## Review and verification

- **Verify claims against upstream docs** before acting on them. Search snippets mix up similar projects; have Claude fetch the actual README or vendor page.
- **Independent review:** for a big change (the firewall matrix, a new MCP server), ask a separate Claude session or a review agent to critique the plan without seeing Claude's own reasoning, and to look for what a compromised device could still reach.
- **Test after each change,** from the zone that's meant to be blocked as well as the one that's meant to work. Restart the affected services before calling it tested: existing connections often survive a new firewall rule.
- **The audit plan as a document:** findings marked "seen" or "to check", phases, who does each step. Work through it over a few weeks.

## Multiple sessions and machines

- If several Claude sessions share one checkout, check the branch right before committing, use separate worktrees for parallel work, and stage only your own hunks.
- MCP registrations are per machine; each Mac or PC that runs Claude needs its own.
- `git pull` before auditing, because another machine may have updated the docs.

## Installed things get their source in the repo

Every agent, daemon, scheduled task or script installed on any machine, by Claude or by hand, gets its source in the repo and a line in that machine's README. Otherwise you find it months later, still running, with nobody knowing why.

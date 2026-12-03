# CLAUDE.md: home network and security

> **Template from the security playbook.** Copy this file to the root of your own repo as `CLAUDE.md` and fill in the TODOs as discovery goes. Delete this note once it's copied.

Context for Claude when helping me run my home network, NAS, cameras and devices. The playbook in `docs/playbook/` explains the approach; this file holds the facts and rules for *this* setup. Facts that can go stale carry a date; update them in the same commit as the change.

This file is read at the start of every session. Once a system's section passes a screen, move it to that system's doc (`nas/README.md`, `unifi/how-it-works.md`) and leave a line here saying what to read first (playbook `07-workflow.md`, "Keeping the docs lean").

## How to work with me here

- **Ask where things run before building.** Long-running services go on **TODO: the NAS, in Docker / another server**. Don't install services or MCP servers on my PCs.
- **Read before you suggest.** Check the current setting (snapshot, live config, `docker inspect`) before proposing a change. On-disk config files can be older than what's running.
- **Least privilege by design.** Prefer structural limits over "be careful": read-only accounts and protocols, scoped proxies, dedicated low-privilege users, allowlists. If something needs admin rights, say so and explain the blast radius.
- **Nothing exposed to the internet.** Remote access goes over Tailscale. Don't suggest port forwards or UPnP. If a feature needs a public endpoint, flag the trade-off and ask. Deliberate exceptions are listed below.
- **Secrets** go in env files (gitignored, with a committed `.env.example`), Docker secrets or the password manager, never in git, images, configs or command-line arguments. Never print a secret's value.
- **I apply changes; you prepare them.** Firewall rules, DNS, deletes, account changes, anything hard to undo: write the exact steps and how to verify them, and let me apply them. Never test with a real installer or state-changing command; use `true`.
- **Menu paths:** don't give UniFi, NAS or Windows menu paths from memory. Take them from this repo or current vendor docs, or ask; record confirmed ones here.
- **Verify claims** about security features against the vendor's or project's own docs, not search snippets.
- **Before blaming a firewall rule,** check the flow logs for blocked attempts from that device at that time.
- **Push back** if a request doesn't make sense or there's a better way. Don't guess at a resource you can't reach; ask for access.
- **Before diagnosing a fault,** search `log/` for the symptom. **When you make a mistake** and have to backtrack, write the story in `log/` and propose a one-line rule: in the system's doc, or in Lessons below if it applies everywhere.
- **Keep the docs lean.** Area docs say how things are now and why, not what changed when. Delete done items from `TODO.md` and delete a plan once its work is finished, after moving what is still true into the area doc. One home per fact.
- **Anything installed** on a machine (scheduled task, service, script, agent) gets its source in this repo and a line in that machine's README.
- **Commits:** one change per commit, saying what and why. Check the branch right before committing.

## Deliberate exceptions

Decided; don't flag these again.

- TODO (e.g. "Plex remote access is on, for the grandparents")

## Accounts that are effectively root

2FA type and recovery route for each. TODO: fill in and date.

| Account | 2FA | Recovery | Sign-in alerts |
| --- | --- | --- | --- |
| Password manager | | | |
| Email used for resets | | | |
| Ubiquiti | | | |
| NAS vendor | | | |
| Microsoft | | | |
| Apple (each adult) | | | |
| Google | | | |
| Registrar / DNS | | | |
| Tailscale, and the identity it signs in with | | | |

## Trusted with limits

Parties relied on that aren't root, and the limit that keeps them so (playbook `01-risks.md`). If a limit changes, move the row up.

| Who | What they hold | The limit |
| --- | --- | --- |
| Claude / Anthropic | The repo; read-only access to TODO | Read-only accounts; I apply changes |
| Git host | The repo | No secrets in it |
| Off-site backup provider | TODO | Client-side encryption |
| Push / monitoring services | Alert text | TODO |
| TODO | | |

## Inventory

### Gateway and network

- **TODO: model** (UniFi Dream Machine …), UniFi OS TODO, Network application TODO. LAN address TODO.
- Snapshot: `unifi/snapshot/`, written by `unifi/scripts/unifi-snapshot.py` as the view-only local user **TODO** (credentials in the password manager, item TODO). Read the config from there first.
- Networks (TODO; current state is one flat network):

  | Network | VLAN | Subnet | Zone | Holds |
  | --- | --- | --- | --- | --- |
  | Default (→ Servers) | none | TODO | | Everything, for now |

- SSIDs: TODO.
- Port forwards: TODO (target: none). UPnP: TODO (target: off).
- Switches and APs: TODO.
- Internet: TODO (ISP, modem mode or not, failover).

### Cameras and doorbells (UniFi Protect)

- Console: TODO (on the gateway, or a separate NVR). Cameras: TODO list with model and location.
- Protect users and roles: TODO.

### NAS

- **TODO: make, model, OS and version.** LAN address TODO. Admin access: TODO (SSH user, key, whether `sudo` asks for a password).
- Shares and who can write to each: TODO.
- Snapshots: TODO (target: daily, immutable 14 days, every share that matters).
- Off-site backup: TODO (provider, client-side encryption, key location).
- Containers: TODO list; compose files in `nas/<name>/`.
- Scheduled tasks: TODO, with what runs as root.

### Windows PCs

| Name | Who | Admin? | BitLocker | Notes |
| --- | --- | --- | --- | --- |
| TODO | | | | |

### Apple devices

- Family Sharing organiser: TODO. Child accounts: TODO with Screen Time state.
- Macs: TODO. iPhones, iPads, Apple TVs: TODO.

### IoT

- TODO: the client list from the gateway, each with owner, purpose, wired or Wi-Fi, how it's controlled (cloud app or local) and target network. Unidentified devices are findings.

### Remote access

- Tailscale: TODO (tailnet name, devices, ACL in `tailscale/`, tailnet lock).

### Monitoring and alerts

- Where alerts go: TODO (Pushover / ntfy / app). Last tested end to end: TODO.
- Heartbeats: TODO.

## Tooling notes for Claude

- TODO: how to reach each machine (SSH user, MCP server registrations, where CLIs live).
- DNS checks: TODO (`dnspython` if `dig` isn't available).

## Lessons

One line each, for rules that apply everywhere: what to check first next time. The story goes in `log/`; a rule about one system goes in that system's doc.

- TODO

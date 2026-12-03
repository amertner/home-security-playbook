# Prompts to get started

Roughly in order, following [`checklist.md`](../checklist.md). Each assumes Claude Code in your repo, with the playbook in `docs/playbook/` and a `CLAUDE.md` at the root; create that repo first (private, 2FA on the git host), before changing anything on the network. Adapt freely; the point of each is the shape: what to read, what not to change, what to produce.

## 0. Setup

> Read `docs/playbook/` and `CLAUDE.md`. Summarise in ten lines how this playbook applies to my setup as you understand it so far, list the facts you need from me before anything else, and point out anything in the playbook you think doesn't fit a Windows-and-Apple household with a UniFi Dream Machine and Protect cameras. Change nothing.

> Help me fill in the TODOs in `CLAUDE.md`. Ask me questions in batches of five, grouped by section, and update the file as I answer. Mark anything you inferred rather than were told.

## 1. Discovery

> I've created a local view-only UniFi user (credentials in 1Password item "UniFi audit"). Write `unifi/scripts/unifi-snapshot.py`: log in to the gateway's local API as that user, read networks, Wi-Fi, firewall zones and policies, port forwards, UPnP, region blocking, IPS and honeypot settings, alarms, switch port profiles and the client list, strip anything secret, and write sorted JSON into `unifi/snapshot/`. Read only: no POST, PUT or DELETE other than the login. Get the credentials with `op read` at run time. Show me the script before running it.

> Using `unifi/snapshot/`, write `unifi/how-it-works.md`: the current networks, Wi-Fi, firewall, forwards and security services, and a table of every client with vendor, hostname, connection, and your guess at what it is. Mark guesses. Then list the findings: anything exposed, anything unexpected, anything unidentified.

> Draft a client inventory in `inventory.md`: one row per device, with owner, purpose, wired or Wi-Fi, how it's controlled (cloud app or local), what it needs to reach on the LAN, and the target network from the playbook's table. Leave blanks for me where you can't tell.

> Write a read-only audit script for the NAS that I'll run once as admin: OS version, accounts and groups (who is admin, who is disabled), SSH settings (`sshd -T`), `authorized_keys` per user, shares and their permissions, snapshot schedules and retention, backup tasks and whether they're encrypted, scheduled tasks with their owner and the owner and mode of every file they run, installed packages, listening ports with process and bind address, firewall rules, containers with their published ports, users, capabilities and mounts. Output to a file with no secrets. Explain each command before I run it.

> Write a read-only PowerShell baseline for my Windows PCs: Windows version and update state, BitLocker and where the recovery key is backed up, Defender and Tamper Protection, Controlled folder access, firewall profiles, local admins, startup items, scheduled tasks not from Microsoft, listening ports, mapped drives and SMB settings, RDP, installed remote-access tools. Write JSON to `windows/<computername>/baseline.json`. It must not change anything.

> List every way into my network and accounts, not only through the gateway: cloud accounts, Tailscale, remote management, vendor relays, saved credentials on PCs, the repo itself. For each, what protects it today and what you'd need to check. Put it in `risk-assessment.md` as a perimeter table.

## 2. Assessment and design

> Using everything in the repo, write `risk-assessment.md`: the threats from `docs/playbook/01-risks.md` rated for my setup, with why; what's already good; the findings, each marked "seen" or "to check"; and a numbered action list in the playbook's order (recover, know, edges, detect, segment, harden, prove). Effort for each. Don't propose anything that exposes a service to the internet.

> Design the segmented network for my house. Give me: the networks with VLAN and subnet; the zone matrix (who may start connections to whom); every allow rule with the device and reason; the gateway-access allowlist for IoT, Servers and Cameras; the Wi-Fi changes; and a migration plan that moves the family's devices to a new Home network a few at a time while the NAS and UniFi devices stay where they are. For each step: what could break, how I'll know, how to roll back. Use only settings that exist in my Network application version; where you're not sure a setting exists, say so.

> Before I build it, have an independent reviewer critique this design: spawn a subagent with only `unifi/how-it-works.md`, `inventory.md` and the proposed design (not your reasoning), and ask it what a compromised laptop, IoT device, camera and NAS container could each still reach, and what would break for the family. Then reconcile its points with your design and show me what changed.

## 3. Implementation

> Prepare step N of the migration plan as a checklist I'll follow in the UniFi UI: exact settings, in order, with the expected result after each, and the test to run afterwards from which device. Don't give menu paths you haven't confirmed; where you're unsure, tell me what to look for. After I've done it, I'll paste the result; then re-run the snapshot, diff it, and update `how-it-works.md` and `CLAUDE.md`.

> Turn on immutable snapshots for every share that matters. First list the shares with size and change rate, propose a schedule and retention, estimate the space, and tell me what "immutable" will and won't protect against. I'll apply it; then help me test a restore.

> Harden the containers on the NAS one at a time. For each compose project: read the running container's config with `inspect` first; propose a pinned image version, a non-root user, `read_only`, `cap_drop`, `no-new-privileges`, ports bound to `127.0.0.1` behind the reverse proxy, and a pinned `/24` network from the table in `nas/docker-networks.md` (create it if missing). Show the diff and what might break. I'll deploy.

> Set up alerting: list every alert source (gateway alarms, NAS security events, backup failures, heartbeats), where each goes today, and a design that sends the important ones to my phone by push, not email. Then give me a test for each alarm that fires it on purpose, and a table to record whether it arrived and how fast.

> Add canaries: propose three (a decoy credential, a decoy document on the NAS, a decoy DNS name), where each goes, what alert it sends, and how to test it. Use canarytokens.org; I'll create them.

## 4. Testing

> Assume a compromised laptop on Home. Write the commands (nmap and curl) to run from it against the NAS, the gateway, IoT and Cameras, with what we expect each to show. I'll run them; then compare the output with the design and add findings to `risk-assessment.md`.

> Assume a compromised container on the NAS. Give me a throwaway container command (no host mounts, no privileges, default bridge network) and a script to run inside it that tests what it can reach: the LAN, the gateway, other containers, the NAS's own services, and the internet. Expected results first.

> Assume a hostile IoT device. Plan a test I can do with a laptop on the IoT Wi-Fi and on a wired IoT port: reach Home, Servers, Cameras, the gateway's login, other IoT devices, and try tagged frames for other VLANs on the wired port. Then read the flow logs as the audit user and tell me what was blocked.

> Prove the perimeter. Write the external scan commands to run from a phone hotspot and from a short-lived cloud VM: all TCP ports and common UDP on my public address. Expected: nothing answers. Also check Shodan and Censys for my address and domains.

## 5. Upkeep

> Write a skill, `.claude/skills/release-impact/`, for after a gateway or NAS update: run the snapshots, diff them, fetch and read the release notes for every version between old and new, and list what to check, starting with UPnP, port forwards, region blocking, IPS, honeypots, alarms, syslog, SSH settings on the NAS and anything the notes say changed. Test it on the last update.

> Monthly review: pull the latest IPS detections, honeypot triggers, blocked flows by rule and failed NAS logins as the read-only users; compare with last month; list anything new or unusual, and anything in `TODO.md` or `risk-assessment.md` that's overdue.

> Container updates: for each pinned image, find the latest release, read the release notes between ours and it, flag security fixes and breaking changes, and prepare the compose changes. Don't compare tags by sorting; read the release list.

> I'm adding a device: <what it is>. Following `docs/playbook/08-operating.md`, tell me which network it belongs on and why, what to change on it before it joins, and what to record. After I've set it up, read the blocked flows for its address and tell me whether it needs any allow rule. Update the inventory and `CLAUDE.md`.

> I'm retiring <device or service>. Search the repo and the snapshots for everything that refers to it or trusts it (reservations, firewall rules and groups, switch ports, tailnet, SSH keys, accounts, shares, backups, heartbeats, tokens, DNS names) and give me the removal checklist in a safe order. After I've done it, re-run the snapshots and confirm nothing still refers to it.

> Quarterly: list every alarm we have and the command that fires each; I'll run them and tell you what arrived. Then check free space and retention for snapshots, off-site backup, syslog and container logs, and list tailnet devices, tokens and allowlist addresses I should confirm are still needed.

> We just had to backtrack on something. Write the story as an entry in this month's file in `log/` (symptom in the words I'd search for, cause, fix, the wrong turn), and propose a one-line rule that would have stopped it, for the system's doc, or for `CLAUDE.md` only if it applies everywhere.

> Review `CLAUDE.md` and the docs it points to against `docs/playbook/07-workflow.md`, "Keeping the docs lean". List, without changing anything yet: lines in `CLAUDE.md` that belong in a system's doc; facts held only in `CLAUDE.md` that would be lost if they were cut; history written into area docs; done items in `TODO.md`; finished plans; and facts that appear in two places. Then propose the edits, with the size of `CLAUDE.md` before and after.

> Walk through `nas/REBUILD.md` with me on paper, assuming the password manager is unavailable. List every step that would fail and what's needed to fix it.

## 6. When something goes wrong

> This alert just arrived: <paste it>. Using only the read-only accounts, tell me which device it was, what else that device did in the hour around it (flows, NAS logs), and whether `docs/playbook/09-when-things-go-wrong.md` says to treat it as real. Change nothing. If I should contain it, tell me exactly what to click.

> I've contained <device or account>. Build a timeline from the gateway flows, the syslog copy and the NAS logs: first sign, what it reached, which accounts were used, what changed. Run the snapshots and diff them against the last commit before the first sign. List what I need to change, restore or rotate, in order.

> Write `<machine>/rebuild.sh` from `<machine>/snapshot/`: for every setting the snapshot records that can be set from the command line, apply it; for the rest, print the manual step. It must have a `--check` mode that changes nothing and prints what differs from the snapshot, and it must be safe to run twice. Secrets come from the password manager at run time. Then update `REBUILD.md` so that it and the script agree.

> I'm replacing <old machine> with <new machine>. Use the old one's snapshot as the target: give me the build order, run the rebuild script in `--check` mode as we go, and at the end diff a snapshot of the new machine against the old and explain every difference.

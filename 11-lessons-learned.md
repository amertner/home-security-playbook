# 11. Lessons learned

Real incidents and surprises from building this, each with the rule it led to. Worth giving to Claude early: most of these are mistakes it made, or would have.

## Settings that changed without warning

- **An update turned UPnP back on.** A Network application update made choosing a network for UPnP compulsory; the main network got picked, and Plex opened its own port forward straight to the media server, bypassing the source allowlist on the one deliberate forward. Tailscale opened forwards too. *Rule: UPnP off, and checked after every gateway update, by diffing a config snapshot.*
- **Alerts that never arrived.** When an old mailbox password was revoked (deliberately), the gateway's emailed threat alerts silently stopped; the webhook meant to replace them didn't deliver threat or honeypot events either; the NAS's security emails had been failing for days. Everything *looked* configured. *Rule: fire every alarm on purpose after any change, and time it.*
- **Slow guessing goes unnoticed by default.** A NAS auto-block of 10 attempts in 5 minutes lets anything slower through with only a log entry, and NAS systems often send no alert for failed logins below the threshold. *Rule: tighten to something like 5 in 60 minutes, and count failed logins in a periodic log check.*

## Gaps that looked closed

- **The vendor's 2FA didn't cover SSH.** The NAS enforced 2FA for admin web logins, but SSH logins with a password never asked for the code. *Rule: SSH key-only.*
- **A root task ran a user-owned script.** A nightly database dump ran as root a script that a normal admin user could edit, so anyone with that user's SSH key could become root. *Rule: root tasks run only root-owned files in root-owned folders.*
- **SSID client isolation only covered one access point.** Devices on the IoT SSID could still reach each other through a different AP, and wired IoT devices weren't covered at all. A second, network-level setting was needed. *Rule: test isolation from devices on different APs and from a wired port.*
- **Isolation quietly broke discovery.** Two days after the network-level isolation went on, a printer showed offline on a Mac, though it answered ping and printed by IP. The gateway's own warning about the switch port was a red herring, and so was a renamed Bonjour service on the printer. A capture on the gateway showed the relay passing the Mac's question onto IoT and no device answering: the switches dropped every multicast answer, so nothing on IoT, speakers and HomeKit accessories included, could be found from Home. *Rule: after turning isolation on, check from Home that the printers, casting targets and HomeKit accessories still appear; when one goes missing, capture mDNS on the gateway before changing settings.* The fix was to replace the predefined setting with switch ACL rules that allow the gateway, broadcast and mDNS answers and block the rest ([`04-unifi.md`](04-unifi.md)).
- **An isolation rule took the whole IoT network offline.** The first set of those ACL rules named the MAC from the gateway's device page, which isn't the one it uses on its networks, and the broadcast rule was saved as a block. Nothing on IoT could reach the gateway or get an address, and the only sign was a laptop that wouldn't join. *Rule: after any change to isolation, ping the devices from another network at once, and read the rules back from the snapshot, not from the names you gave them.*
- **A server quietly joined the IoT Wi-Fi.** A wired Mac server picked up the IoT Wi-Fi password through keychain sync and joined it, putting it on two networks at once. *Rule: Wi-Fi off on wired servers.*
- **The wrong SSH user.** An SSH config entry was missing on one Mac, so a connection meant for a read-only account logged in as an admin with a file key. *Rule: check which user you land as; prefer keys held in the password manager's agent.*
- **The perimeter was wider than the gateway.** The tailnet, the cloud accounts, the Macs that hold the keys and a second site all lead inside without touching the port forward. *Rule: list every way in, not just the firewall.*

## Docker on the NAS

- **Docker ran out of private ranges.** After enough compose projects, Docker's default pool ran out of `172.17–31` and started handing out `192.168.x.0/20` networks, which overlapped the house's VLANs in the NAS's routing table, and had no outbound access. *Rule: pin each compose network to its own `/24` in a range you choose, and keep a table of them.*
- **A firewall change only broke things later.** Narrowing the NAS firewall's Docker allow to a port list seemed fine, because existing connections kept working; two services failed only when their containers next restarted, because traffic between containers on the same Docker network also passes the host firewall. *Rule: restart the affected containers before calling a firewall change tested; include ports containers use to talk to each other.*
- **Container Manager has its own mind.** It ignores `depends_on` and doesn't retry a failed start, so a container that shared a Tailscale sidecar's network came up before the sidecar and stayed down for hours. It also restarts containers it remembers, including renamed old ones. *Rule: no `network_mode: service:<x>`; remove old containers rather than renaming them.*
- **On-disk compose files were older than what ran.** *Rule: read the running container's config (`inspect`) before changing it.*
- **`chmod` destroyed share permissions.** On a Synology share with ACLs, a recursive `chmod` removed the ACLs and left a folder nobody could read. *Rule: fix permissions with the vendor's ACL tool.*
- **Secrets in container environment variables** are visible to anything that can inspect the container, including a monitoring MCP server. *Rule: secrets from files or a secrets manager at start.*

## Claude-specific

- **Menu paths from memory were wrong.** UniFi and Synology move their menus between releases. *Rule: take paths from the repo or the current docs, and record each one once confirmed.*
- **Blaming the wrong rule.** Claude blamed a firewall rule for a TV problem; the flow log showed nothing had been blocked. *Rule: check the logs for blocked attempts at that time before blaming a rule.*
- **Misreading a field.** A policy's `logging` field turned out to be the UI's Syslog Logging, not the Flows Logging the UI shows; Claude reported logging as off when it wasn't. *Rule: when a snapshot field contradicts what the UI shows, dump the raw object before calling it a fault.*
- **Mixing up similar projects.** A search snippet about one email MCP server ("no built-in auth") was attributed to another. *Rule: verify security claims against the project's own README.*
- **A test that changed something.** A dialog test used a real installer as its sample command and reinstalled an app. *Rule: use `/usr/bin/true` (or an equally harmless command) in tests of prompts and permissions.*
- **Wrong conclusions from Wi-Fi gaps.** Disconnects were put down to idle phones; the access point's own log showed it was kicking them off. *Rule: get the reason from the AP's log, and compare against a second client.*
- **Something installed and forgotten.** A monitoring agent installed during one session was found running a month later with no record of it. *Rule: anything installed gets its source in the repo and a line in the machine's README.*
- **The context file filled up with history.** Every fix added a dated paragraph to `CLAUDE.md`, done items stayed in the to-do list, and finished plans stayed beside the docs describing their result. *Rule: rules and a map in `CLAUDE.md`, current state in each system's doc, stories in a log, done items deleted ([`07-workflow.md`](07-workflow.md)).*
- **Parallel sessions.** A commit landed on another session's branch, and another picked up a different session's uncommitted edit. *Rule: check the branch right before committing; worktrees for parallel work; stage only your own hunks.*

## Design decisions that held up

- **Move the clients, not the servers.** Splitting the flat network by creating a new Home network and moving family devices to it, a few at a time, kept every server address stable.
- **Prompt injection separation.** The mail-reading Claude project has no network in Bash, no web fetch after reading mail, and no infrastructure tools. Its worst case is a misleading summary.
- **Recovery first.** Immutable snapshots went on in the first week, before any network change, and made every later mistake low-stakes.
- **Deliberate exceptions written down.** Every audit stopped re-raising decided trade-offs once they were in `CLAUDE.md` with "don't flag again".
- **No mailbox passwords on devices.** Alerts by push webhook instead of email; a mailbox app password opens the whole mailbox and is often the reset route for everything else.

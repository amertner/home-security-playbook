# 2. Principles and trade-offs

## The principles

**Defence in depth.** No single control is trusted to hold. Each layer assumes the one before it has failed: the gateway assumes a device is compromised, the NAS assumes the network is hostile, the snapshots assume the NAS admin account is stolen. The layers should fail for different reasons, so one mistake doesn't take out two of them.

**Assume compromise.** Design as if one device, one container or one account is already in an attacker's hands, and ask what it can reach. Then test exactly that ([`starter-kit/prompts.md`](starter-kit/prompts.md), "assume compromise" tests). This is the question that finds the real gaps; "is the perimeter strong?" rarely does.

**Prevent, detect, recover: set up in the reverse order.** Recovery is cheapest and protects you while you work on the rest. Detection tells you prevention failed. Prevention is the most work and never complete.

**Least privilege, enforced by structure.** Prefer controls that make the wrong thing impossible over rules that say "be careful":

- a read-only protocol (SNMP read-only, a view-only admin user) rather than an admin login used carefully;
- a proxy that only allows named operations rather than a full API token;
- a dedicated low-privilege account per service rather than your own;
- a firewall that blocks by default rather than one that blocks known-bad.

This applies to Claude too: give it read-only access by design, not instructions not to change things.

**Default deny between zones; allow by exception, with a reason.** Every allow rule is written down with why it exists. An allow without a reason gets removed.

**Direction matters more than reachability.** "The servers can answer the family's devices but never start a connection to them" is a much stronger and easier rule than a list of ports. Decide, for each pair of zones, who may start a connection.

**Nothing exposed to the internet by default.** Remote access goes through an overlay network (Tailscale or the gateway's own WireGuard). Every public endpoint is a deliberate, written-down exception with a source allowlist.

**Alerts must reach a person, and be proven to.** An alert that goes to an unread mailbox, or that was configured but never fires, is worse than none, because it makes you think you're covered. Fire every alarm on purpose and time it.

**Write it down, in git.** The configuration, the reasons, the exceptions, the runbooks. A setup that only lives in UIs can't be reviewed, diffed or rebuilt, and Claude can't reason about it.

**Changes are prepared by the agent and applied by you.** Firewall, DNS, deletes, account changes: Claude researches, drafts and verifies; the human clicks. The cost is a few minutes; the benefit is that a misunderstanding never becomes an outage or a lockout.

## Trade-offs worth making deliberately

| Decision | Stronger option | Easier option | Usually right for a family |
| --- | --- | --- | --- |
| Remote access | Overlay network only (Tailscale) | Port forward with a login | Tailscale. Exceptions only for things that genuinely need the public internet (sharing Plex with other households), with a source-address allowlist |
| Family devices to servers | Port allowlist | Allow all, servers can't start connections back | Start with allow-all one way plus logging, narrow later from the logs |
| IoT to the internet | Allowlist each device's cloud | Allow all outbound, block all to the LAN | Block to the LAN first; outbound limits only for devices that don't need a cloud (cameras on a local console) |
| Cameras | No internet; local console only | Cloud features on | No internet for the cameras themselves; the console handles remote viewing |
| Kids' devices | Their own network with DNS filtering | Same network as adults, Screen Time only | Screen Time plus a DNS filter profile on the device; a separate network only if there are shared devices you can't manage |
| Backup encryption | Client-side, key in the password manager | Provider-side | Client-side for anything personal. Decide at creation; it often can't be added later |
| Auto-updates | Manual, after reading release notes | Automatic | Automatic for phones, PCs and apps; scheduled and reviewed for the gateway and NAS, because updates there have reset security settings |
| Detection | SIEM, log shipping, per-event alerts | IPS and honeypot alerts to a phone | Phone push for a few high-signal events; logs kept somewhere the attacker can't delete them |
| Convenience exceptions | None | Many | A few, written in `CLAUDE.md` as "deliberate exceptions, don't flag again", so they're decided once |

## What each control costs

Every step has a price, mostly paid by the family rather than by you. Knowing it beforehand is the difference between "you broke the TV" and "that's the thing you said might happen".

| Control | What you get | What it costs |
| --- | --- | --- |
| Separate networks | A compromised device reaches only its own network | Traffic between networks now goes through the gateway, so copies to the NAS are limited by the gateway's routing and inspection speed (measure before and after), and the gateway being down stops the NAS being reachable, not just the internet. Discovery (casting, AirPlay, printers, speakers) needs mDNS relay and still fails for some devices |
| Device isolation on IoT | IoT devices can't attack each other | Devices that talk to each other directly stop: speaker groups, some hubs and their bulbs. On UniFi the predefined network-level setting also stops discovery from Home, mDNS relay or not: printers, AirPlay and Chromecast targets and HomeKit accessories disappear. Isolating with your own switch ACL rules, with an allow for mDNS answers, avoids that ([`04-unifi.md`](04-unifi.md)). Setting up a new device may need isolation off for a few minutes |
| UPnP off | Apps can't open their own port forwards | Games consoles report a strict or moderate NAT type, and some multiplayer and voice chat gets worse. Decide whether that's acceptable before the kids find out |
| Intrusion prevention, blocking | Known-bad traffic is stopped and reported | Lower throughput on some gateways, and the occasional false positive that blocks something legitimate until you find the category |
| Immutable snapshots | Files come back whatever happens to the live copy | Deleted and changed data keeps its space until the lock expires; a nearly full volume can fill. You can't free space in a hurry |
| Client-side backup encryption | The provider can't read your files | Lose the key and the backup is gone. It must be somewhere that survives the NAS and the house |
| Passkeys and 2FA everywhere | A stolen password is useless | Losing a phone becomes a recovery exercise. Recovery routes have to be set up and tested first |
| Standard user accounts | Malware runs without admin rights | An admin password prompt for every install; children ask you more often |
| Nothing exposed | No service of yours can be attacked from the internet | Everyone who needs remote access needs Tailscale on their device, including relatives |
| Everything in git, changes applied by hand | Reviewable, rebuildable, no agent mistakes going live | Every change takes a few minutes longer, and the docs go stale if you skip them once |
| The whole setup | One problem stays one problem | One person understands it. Plan for when that person isn't there ([`08-operating.md`](08-operating.md)) |

## Where to stop

![A scale from too few controls to too many, with the signs of each end and the aim in the middle.](images/02-where-to-stop.svg)

The aim is that one mistake or one compromised device stays one problem. Beyond that, extra controls cost more family friction than they buy. Signs you've gone too far: people find workarounds (a phone hotspot for the TV), you stop reading alerts, or you're afraid to update anything. Signs you haven't gone far enough: you can't say what a compromised laptop could reach, or you've never seen an alert arrive.

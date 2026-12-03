# 8. Operating: staying in a good state

![Six recurring jobs from each alert to yearly, and a device's life in three stages: add, run, remove.](images/08-operating.svg)

Building this takes weeks; keeping it true takes about ten minutes a week and an hour a month, if the routine is written down. This chapter is the planned work; the unplanned is in [`09-when-things-go-wrong.md`](09-when-things-go-wrong.md). Without one, the setup decays quietly: an update resets a setting, an alert route breaks, a forgotten device stays trusted, a backup stops.

Two things carry most of it: **the snapshot diff** (what changed, including what you didn't change) and **heartbeats** (what stopped). Put the recurring items below in a calendar, or as dated lines in `TODO.md`.

## Routine

| When | Do | Check |
| --- | --- | --- |
| **When an alert arrives** | Look at it the same day ([`09-when-things-go-wrong.md`](09-when-things-go-wrong.md)) | Every alert ends as "explained", "fixed" or "tuned out", never "ignored" |
| **After any gateway or NAS update** | Run the release-impact routine ([`04-unifi.md`](04-unifi.md), "After every update"): snapshots, diff, release notes | UPnP still off, forwards unchanged, IPS and honeypots on, alarms still deliver, NAS SSH still key-only |
| **Weekly** (10 min) | Container update check: new releases for pinned images, notes read, security fixes applied | Heartbeat dashboard all green; last night's backup and snapshot succeeded |
| **Monthly** (1 hour) | The monthly review prompt ([`starter-kit/prompts.md`](starter-kit/prompts.md)): IPS detections, honeypot hits, blocked flows by rule, failed logins, compared with last month. Run every snapshot and commit. Go through the client list for anything new or unnamed | Nothing unknown on any network; NAS volume, snapshot and backup space have headroom; `TODO.md` has nothing overdue |
| **Quarterly** | Fire every alarm on purpose. Restore one file from a snapshot and one from off-site. Re-run the workstation baselines. Review who is admin where, and the devices trusted by each "effectively root" account. Prune (below) | Each alarm arrived, with the time noted. Both restores opened. No admin or trusted device you can't name |
| **Yearly** | Walk through each `REBUILD.md`. Have your backup person get into the password manager. Scan from outside. Assume-compromise test from each network. Review deliberate exceptions and source allowlists: still needed, addresses still right? List devices that no longer get updates. Check the UPS battery with a real cut | Domains and certificates renew automatically and the card on file is valid; recovery codes and contacts are current |

If that's too much, keep the first three rows and the quarterly alarm and restore tests. Those catch the failures in [`11-lessons-learned.md`](11-lessons-learned.md).

## Adding a device

The aim is that a new device is on the right network, known, and updated before anyone forgets it exists.

1. **Choose the network from what it is**, not from which Wi-Fi password is to hand: computers, phones, tablets and media players on Home; everything else on IoT; cameras on Cameras; anything a visitor brings on Guest. When in doubt, IoT.
2. **Before it joins:** change the default password, update the firmware, and turn off features you won't use (its own remote access, UPnP, cloud relay).
3. **Setting it up:** many IoT apps find a new device only from a phone on the same network, and device isolation blocks that. Join the phone to the IoT Wi-Fi for the setup; if that isn't enough, turn isolation off for the few minutes it takes and back on, and check the snapshot diff afterwards to prove it's back on.
4. **Record it:** a row in the inventory (owner, purpose, network, how it's controlled). Name it in the gateway's client list. Give it a fixed address only if a firewall rule or another device refers to it.
5. **Allow only what it turns out to need.** Use it for a day, look at the blocked flows for its address, and add a named allow rule only for something that's really broken. Most devices need none.
6. **A computer** also gets: a standard user for daily use, disk encryption with the key in the password manager, automatic updates, the baseline script run and committed, and its own backup. Join it to Tailscale only if it needs remote access to the house, and sign it there.
7. **A new service or container:** its own service account, a pinned image, its compose file and README in the repo, a heartbeat if it runs on a schedule, and a line in `CLAUDE.md`.
8. Run the snapshot and commit, so the change is on record.

## Removing a device

A device you no longer own that is still signed in is an open door. Removal is the step most often skipped, so keep this as a checklist.

1. **Sign it out before wiping it:** Apple account (Find My off), Microsoft or Google account, the password manager, Tailscale, and the vendor's cloud app for an IoT device (remove it from the account, or the next owner inherits your link to it).
2. **Wipe it:** factory reset; for a computer, erase with encryption on. A dead drive that can't be wiped is destroyed, not recycled.
3. **Remove what trusted it:** its entry in the tailnet, in each account's trusted-device list, its SSH public key from every `authorized_keys`, its NAS account or share permissions, its backup destination (decide whether to keep the last backup, and for how long), and any MCP registration or API token it held.
4. **Remove what referred to it:** its fixed address, its client entry on the gateway, any firewall rule or address group naming it, its switch port (back to disabled or the restricted network), and its monitoring checks and heartbeats.
5. **Update the repo:** inventory, `CLAUDE.md`, the machine's folder (keep it, marked retired with the date, if the history is useful). Run the snapshot and commit.
6. **A retired service** is the same in miniature: stop and remove the container, its reverse-proxy entry, its firewall port, its account, its secrets in the password manager, its heartbeat, its DNS name. Keep its data backup for a set time, then delete it.

The same list works when **a person leaves** (a lodger, an au pair, a child moving out): their accounts on the NAS, cameras and Wi-Fi, their devices on the tailnet, and a Wi-Fi password change if they knew the main one. And when **a device is lost or stolen**, do steps 1 and 3 remotely, straight away, starting with the password manager and the Apple, Microsoft or Google account.

## Pruning

Most of this prunes itself if set up with a limit. The quarterly job is to check the limits exist and are holding.

| What | Prunes itself? | What to do |
| --- | --- | --- |
| **NAS snapshots** | Yes, by the retention policy | Watch free space: every changed or deleted file holds its space until the lock expires, so big churn (media libraries, backups of backups) fills a volume. Snapshot those shares less, or not at all. Never delete snapshots by hand from the shell |
| **Off-site backup** | Only if rotation is on | Set version rotation at creation. Check the stored size against the plan quarterly, and run the backup's integrity check |
| **Per-device backups** (Time Machine, Windows backup tools) | Time Machine yes, when the destination fills; check the setting on anything else | Give each a quota, so one laptop can't fill the NAS. Delete the backups of retired devices after a set time |
| **Syslog from the gateway** | Only with a retention rule | Set one (a year is plenty) and send only the categories you read. With everything selected the volume is large and nobody looks |
| **Flow and IPS logs on the gateway** | Yes, a short rolling window | Nothing to prune; if you need longer history, that's what the syslog copy is for |
| **Container logs** | No, by default | Set a size limit per container (`max-size`, `max-file` in the compose file's `logging:`), or they grow until the disk is full |
| **Old container images** | No | After each update round, keep the previous version for a month as the rollback, then remove unused images |
| **Camera recordings** | Yes, the console overwrites the oldest | Set retention by choice, not by disk size: how far back do you want footage of your own house to exist? |
| **Gateway config backups** | Yes, the gateway keeps a fixed number | Check the copy off the gateway is recent |
| **Scheduled-task and script logs** | No | Rotate or delete by age in the script itself |
| **The repo's docs** | No | Monthly, have Claude review them ([`07-workflow.md`](07-workflow.md), "Keeping the docs lean"): move system detail out of `CLAUDE.md`, delete done items and finished plans, rewrite history as current state. A stale fact misleads Claude, and a long file gets skimmed. Snapshot JSON is small and needs nothing |
| **Access** | No | Quarterly: tailnet devices, trusted devices and app passwords on each key account, API tokens, SSH keys, guest and source-address allowlists, Wi-Fi passwords handed out, unused accounts in the password manager |

## When something goes wrong

Alerts you can't explain, damaged files, a taken-over account and rebuilding a machine are in [`09-when-things-go-wrong.md`](09-when-things-go-wrong.md). Read it once before you need it.

## If you're not there

One person usually runs all this, which makes that person the single point of failure.

- Name a **backup person** who can get into the password manager in an emergency, and test that they can.
- Keep a **plain-language page for the family** (`home/` in the repo layout, printed if need be): which Wi-Fi is for what, what to do if the internet is down, what to restart and what never to unplug, who to call.
- Make sure **the network degrades safely**: if nobody touches it for six months, updates still install, backups still run, and domains, certificates and subscriptions still renew.

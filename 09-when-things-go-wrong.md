# 9. When things go wrong

![An alert leads to five minutes of explaining it. If it can't be explained: contain, investigate, recover, learn. If it can: note it and tune the alarm.](images/09-when-things-go-wrong.svg)

The page to open when an alert fires, something looks wrong, or a machine has to be rebuilt. Read it once now, while nothing is happening, and decide the containment steps in advance: you should know how to block a device from your phone before you need to.

Three rules for all of it:

- **Contain first, understand second.** Taking a device off the network for an hour costs little. Leaving it on while you investigate can cost everything it can reach.
- **Write down times** as you go: when the alert came, what you did, what you saw. The timeline is what makes sense of it afterwards.
- **Work from a device you trust**, and keep the agent read-only. Claude is good at building the timeline from logs and snapshots; the blocking, wiping and password changes are yours.

## What an alert usually means

Most alerts are your own devices. This table is for telling which ones aren't.

| Alert | Usually | Check first | Treat as real when |
| --- | --- | --- | --- |
| **Honeypot touched** | A phone app or computer scanning the network to find printers or speakers; your own test | Which device, and what else it tried at that time (flow log) | It's a device you can't name, a server, an IoT device or a camera, or it keeps happening |
| **Intrusion prevention detection** | A false positive on ordinary traffic; a blocked probe from the internet | Direction. Inbound and blocked is background noise. Outbound from one of your devices deserves a look: which device, which signature, to where | A device of yours is contacting something flagged as malware, or the same device triggers again |
| **Failed logins, auto-block** | A device with an old saved password, after a password change | The source address. Inside: which device. Outside: how is the login reachable at all? | Many different usernames, a source with no reason to log in, or any success after the failures |
| **Sign-in or new-device alert on a cloud account** | You, on a new device or browser | Was it you, at that time, from that place? | It wasn't. Go straight to "An account is taken over" |
| **Canary used, decoy file changed** | Almost never innocent. Indexing or a preview can open a decoy document | What touched it and from where | Always, until explained |
| **Heartbeat missed** | A job failed, or the NAS or the internet was down | The job's own log | Backup or snapshot jobs stop with no error, or were disabled |
| **Unknown device on the network** | A new gadget, or a phone using a fresh random address | Vendor, hostname, which access point or switch port | It's on Home or Servers and nobody claims it. Block it; if it used Wi-Fi, change that password |
| **Config changed that you didn't change** (snapshot diff) | An update reset something | Release notes, and when the change happened | No update explains it, or it's a new admin, forward or rule |

**Scans and login attempts from the internet** are constant for every address and need nothing done, provided nothing of yours answers. If you do have a public service and it is being hammered, check its log for a *successful* login, and narrow its source allowlist.

Every alert ends one of three ways: explained and noted, fixed, or tuned so it doesn't repeat. An alarm you've learned to ignore is worse than none.

## If you can't explain it

### A device is misbehaving or compromised

1. **Cut it off:** block the client on the gateway, or pull its cable or power. For a computer, disconnect the network but leave it on if you want to look at it.
2. **See what it reached:** the flow log for its address, and the NAS's connection and file logs for the accounts used on it.
3. **Assume every password typed or saved on it is known.** From another device: change them, starting with email and the password manager, and sign out other sessions.
4. **Wipe and reinstall** rather than clean. A smart device gets a factory reset and a firmware update, or goes in the bin.
5. **Restore its data** from a backup taken before the first sign of trouble.
6. Let it back on the network, and watch its flows for a week.

### Files on the NAS are encrypted, deleted or changed

1. **Disconnect the device doing it,** and disable the NAS account it was using.
2. **Don't restore yet, and don't delete anything** to make room. Confirm the snapshots are there and still locked.
3. **Find when it started:** the first changed files, the tripwire or canary time, the NAS log.
4. **Check the off-site backup** hasn't replaced good versions with damaged ones; if it's versioned, note the last good version.
5. **Restore** each share from the last snapshot before the start. Then treat the source as a compromised device, above.

### An account is taken over

From a device you trust:

1. **Change the password** and sign out every other session and device.
2. **Check what the intruder may have left to get back in:** recovery email and phone, forwarding rules and filters in a mailbox, app passwords, API tokens, added passkeys or 2FA devices, new users.
3. **Check what the account controls:** new admins, port forwards and remote access on the gateway account; DNS records and nameservers at the registrar; devices in the tailnet.
4. **Then the accounts that reset through it:** anything whose password reset goes to that mailbox.

### The gateway or NAS itself may be compromised

A login you didn't make, an admin you didn't create, a setting no update explains.

1. **Run the config snapshot and diff it** against the last commit you trust. That shows exactly what was changed.
2. **Turn off remote management** and any forward to it. Change the admin passwords; check admins, SSH keys, scheduled tasks and forwards.
3. If you can account for every difference, put each back and watch. **If you can't, rebuild it** (below) rather than hope.

### The agent did something unexpected

Stop the session. Read its transcript for what it ran and what it read. Rotate anything it could have read, undo what it changed, and add the rule that would have prevented it to `CLAUDE.md`. If it had been reading untrusted content (mail, web pages), treat instructions it followed from there as an attack.

A **lost or stolen device** is the removal checklist in [`08-operating.md`](08-operating.md), done remotely and at once.

## Afterwards

- Write the timeline and the cause into the repo. What would have stopped it, or caught it sooner? That becomes a rule, a test or an alarm.
- Tell the people affected: the family, anyone whose address is on an allowlist, a bank if money or cards could be involved.
- Re-run the alarm tests. An incident is often how you learn that one wasn't delivering.

## Rebuilding a system

Whether a machine died, was compromised or is being replaced, the method is the same, and it's the reason for keeping config snapshots: **the snapshot is the specification, and an empty diff is the proof you're done.**

**What you need,** all of it reachable without the machine being rebuilt: the repo, the password manager, the backups with their encryption keys, and for the gateway its own backup file. Check that list before you need it; the classic trap is a key that only existed on the thing that died.

**The order:** gateway, then the NAS, then servers and services, then computers. Each needs the one before.

**Three ways to put settings back,** from most to least automatic:

| Kind of setting | How it comes back |
| --- | --- |
| **Already code in the repo:** compose files, scripts, scheduled-task sources, the Tailscale policy, package lists | Deployed as it was the first time. This is the reason to keep them there |
| **Scriptable from the snapshot:** users and groups, shares and permissions, installed packages, firewall rules on a server, workstation settings | A rebuild script that reads the snapshot and applies it, written with Claude and kept beside the runbook. Give it a `--check` mode that changes nothing and prints what differs from the snapshot; run that first, and again at the end |
| **Only in a vendor's UI:** most gateway settings, some NAS settings | The vendor's own backup file if you trust it, otherwise by hand from the snapshot, in the order the runbook gives |

The snapshot is a read-only export, not a backup you can load. Its job is to tell you, or a script, what the system should look like, and to check the result.

**Steps:**

1. Install the base system and the minimum to reach it (network address, admin account, SSH key).
2. Apply settings in the three ways above. Secrets come from the password manager at this point, never from the repo.
3. Restore the data from backup.
4. **Run the snapshot script on the rebuilt system and diff it against the commit you're rebuilding to.** What's left in the diff is your remaining work. Hardware serial numbers and dates will differ; settings shouldn't.
5. Fire the alarms and run the reachability tests, as after any change.

**After a compromise, three differences:**

- Rebuild to **the last commit you trust**, not the latest, and don't load a vendor backup file made after the trouble started: it restores the intruder's changes with yours.
- Restore **data from before the incident**.
- **Replace every secret that lived on the machine:** passwords, API tokens, SSH host and user keys, service-account tokens.

A **new system** (a replacement NAS, a new laptop) is the same procedure with a snapshot of the old one as the target. It's also the cheapest way to test the runbook: the old machine is still there if a step turns out to be missing.

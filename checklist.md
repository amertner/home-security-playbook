# Checklist: what to do, in order

![Nine phases in order with rough durations, from setting up the project to operating.](images/checklist-phases.svg)

Every action in the playbook, once, in the order to do it, each with the check that proves it worked. The numbered chapters explain why and how; this page is the only one you need open while working. Tick items off in your own copy.

Each row is something **you** apply. Claude prepares it, reads the result back and runs the check where it can.

## 0. Set up the project (an evening)

| Do | Check | More |
| --- | --- | --- |
| A password manager, if there isn't one, with 2FA and a printed emergency kit | You can sign in on a second device | `06` |
| A **private git repo**, 2FA on the git host. Copy this playbook in, and `starter-kit/CLAUDE.template.md` to the root as `CLAUDE.md` | Claude answers the first prompt in `starter-kit/prompts.md` from it | `07` |
| Fill in what you already know in `CLAUDE.md`; start `TODO.md` | Committed | `07` |

Everything after this is recorded in the repo as it's done. Starting the repo later means reconstructing what you changed and why.

## 1. Recover (a weekend, plus upload time)

| Do | Check | More |
| --- | --- | --- |
| List the accounts that are effectively root; passkey or 2FA, recovery route and sign-in alerts on each | The table in `CLAUDE.md` is complete; recovery codes are in the password manager | `01`, `06` |
| The mail service, for everyone: second factor required, POP off, IMAP and app passwords only where there's a named reason, sign-in countries limited, forwarding out of the domain reviewed | A mail client with only a mailbox password is refused, over IMAP and POP | `06` |
| Each family member: password manager with their own printed kit, a generated mailbox password, a second factor, recovery routes, filters read | Each signs in to the password manager on a second device without help | `06` |
| Immutable daily snapshots on every NAS share that matters | Restore a file from yesterday's snapshot; try to delete a locked snapshot and fail | `03`, Recovery |
| Off-site backup, encrypted on the client, key in the password manager | Restore a folder from it to a different machine. The first upload can take days | `03`, `05` |
| A backup for each computer | Restore one file from each | `10` |
| Gateway backup file and NAS config export, stored off the device | The files exist somewhere else, dated | `04` |

## 2. Know what you have (a weekend)

| Do | Check | More |
| --- | --- | --- |
| A view-only gateway user; a read-only snapshot script | Snapshot JSON committed, no secrets in it; a second run shows an empty diff | `07`, Snapshots |
| Client inventory: every device, owner, purpose, target network | No unidentified devices left, or each one is a written finding | `03` |
| NAS audit and workstation baselines (read-only scripts) | Output committed | `05` |
| `risk-assessment.md`: findings and a numbered action list | You agree with the order | `starter-kit/prompts.md` |

## 3. Close the edges (an hour or two)

| Do | Check | More |
| --- | --- | --- |
| Tailscale for remote access, on the devices that need it | You reach the NAS from a phone on mobile data | `03`, Remote access |
| UPnP off; port forwards removed, or each limited to named source addresses | Scan from a phone hotspot: nothing answers. The gateway lists only the forwards you expect | `04` |
| Vendor relays and remote admin off (NAS relay, printer and camera clouds you don't use) | The NAS login page doesn't load from outside | `05` |
| Inbound region blocking | In the snapshot | `04` |

## 4. Detect (a day)

| Do | Check | More |
| --- | --- | --- |
| A push service (Pushover, ntfy) and the gateway's and NAS's alerts sent to it | A test message arrives on your phone | `03`, Detection |
| Intrusion prevention in blocking mode on every network | Fire the test signature; the push arrives. Compare a large file copy before and after | `04` |
| A honeypot on each network | Connect to it from a device on that network; the push arrives | `04` |
| NAS login alerts and tighter auto-block | Fail a login on purpose; the push arrives | `05` |
| Heartbeats on backups, snapshots and scheduled checks | Stop one job; the alert arrives when the ping is missed | `03` |
| Canaries: a decoy credential, a decoy document | Use each once; the alert arrives | `03` |
| Gateway logs copied to the NAS, with a retention limit | Yesterday's entries are there | `04`, `08` |

Write each result in a table: alarm, how it was fired, arrived or not, how long it took.

## 5. Segment (one to two weeks, a device at a time)

| Do | Check | More |
| --- | --- | --- |
| Tell the family what's changing and when; write the matrix of who may start connections to whom | Reviewed, ideally by a second Claude session | `03`, Firewall design |
| Create the networks, Wi-Fi names and zones; leave the servers where they are | Snapshot diff shows only what you meant | `04` |
| Pilot: one of your own devices on Home for a few days | Files, backup, casting, printing and streaming all work; throughput to the NAS is acceptable | `04` |
| Move the family's devices to Home, then IoT devices, then cameras, one camera first | Each person's usual things work the same evening | `04`, `05` |
| Limit IoT, the servers and cameras to the gateway services they need; device isolation on IoT and Guest | From IoT: no gateway login, no other IoT device, no Home or Servers. From Home: the printers and casting targets still appear | `04` |
| Switch ports: one network each, tagged VLANs blocked, unused ports off | A laptop on a spare port gets the restricted network or nothing | `04` |

## 6. Harden inside (ongoing, one item at a time)

| Do | Check | More |
| --- | --- | --- |
| NAS: built-in admin off, 2FA, SSH key-only, per-person shares, unused services off | Password SSH is refused; a normal user can't open another's share | `05` |
| NAS: root scheduled tasks run only root-owned files | Audit output shows none owned by a user | `05` |
| Containers: pinned versions, non-root, bound to localhost, pinned subnets, no secrets in the environment | `inspect` shows it; the service still works after a restart | `03` |
| Computers: standard users, disk encryption, automatic updates, firewall | Baseline re-run shows it | `05` |
| Every phone and computer signed in to mail or the password manager: screen lock, updates, find-and-erase, theft protection | Seen on each device; no device left that can't be updated | `06` |
| Kids' accounts and devices | A child account can't install or buy without approval | `05` |

## 7. Prove it (a day)

| Do | Check | More |
| --- | --- | --- |
| Assume-compromise test from Home, IoT, Cameras, Guest and a NAS container | Results match the matrix; every surprise is a finding | `starter-kit/prompts.md` |
| Scan from outside: phone hotspot and a short-lived cloud VM | Nothing answers that shouldn't | `03` |
| Write down what you accept | Listed as deliberate exceptions in `CLAUDE.md` | `07` |

## 8. Operate (ten minutes a week)

| Do | Check | More |
| --- | --- | --- |
| Put the routine in a calendar | The first monthly review happened | `08` |
| Write the release-impact skill | Tested on the last update | `07` |
| Read `09-when-things-go-wrong.md` once, calmly | You can block a device on the gateway from your phone; everything a rebuild needs is reachable without the NAS | `09` |
| Name a backup person; write the family's page | They've signed in to the password manager once; the page has the six habits from `06` | `06`, `08` |

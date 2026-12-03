# Home network security playbook

I run a home network that has grown fairly complex over time, centred on UniFi network equipment. This guide is what I learned securing it, and my approach to defence in depth for systems like mine: UniFi network equipment, a NAS, some cameras, IoT devices, a mix of Macs and PCs, iPhones and so on, all starting out on one network.

I did the work over about six weeks, with Claude Code doing most of the legwork. The guide is written to be handed over: read it yourself, then give it to your Claude as context.

It describes principles, techniques, tools and approaches, not specific configurations.

## The end state

![Five networks that meet only at the gateway: Servers, Home, IoT, Cameras and Guest. Home may start connections to Servers and IoT; IoT and Guest reach only the internet; cameras reach only their console.](images/end-state-networks.svg)

Each group of devices has its own network, and the gateway decides who may start a connection to whom. A compromised smart plug can reach its vendor's cloud and nothing in the house; a compromised laptop can still reach the servers, but that traffic is now inspected and logged, nothing can reach back into the laptop's network, and the cameras are out of its reach.

![Three layers: prevent, detect, recover. Detection sends a push notification to a phone; recovery rests on immutable snapshots, an off-site backup, configuration in git and an account recovery plan.](images/end-state-layers.svg)

Segmentation is only the top layer. Underneath it, a handful of alarms that reach a phone, and backups that an attacker (or a mistake) can't delete.

**What it costs:** a few weeks of evenings to build, about ten minutes a week to keep, and some friction for the family ([`02-principles.md`](02-principles.md) lists it: slower setup of new gadgets, the occasional thing that stops casting, a stricter NAT type on games consoles).

## Who it's for

- **You, the reader:** read [`01`](01-risks.md) and [`02`](02-principles.md) for why, then work from [`checklist.md`](checklist.md), which has every action in order with the check that proves it. The other chapters are reference: open them when the checklist points there.
- **Your Claude:** give it this whole folder. [`starter-kit/CLAUDE.template.md`](starter-kit/CLAUDE.template.md) is a template for your own repo's `CLAUDE.md`, and [`starter-kit/prompts.md`](starter-kit/prompts.md) has prompts to start with. Claude should treat this playbook as a source of ideas and questions, not as facts about your network: every device, setting and menu path has to be checked against your own equipment.

## Contents

| File | What it covers |
| --- | --- |
| [`checklist.md`](checklist.md) | **Every action, in order, with its check.** The page to work from |
| [`01-risks.md`](01-risks.md) | What can go wrong on a flat network, ranked by likelihood rather than drama |
| [`02-principles.md`](02-principles.md) | Defence in depth, assume compromise, prevent–detect–recover, and the trade-offs that come with each |
| [`03-techniques.md`](03-techniques.md) | The toolbox: segmentation, firewall design, immutable snapshots, canaries, honeypots, container isolation, alerting and more |
| [`04-unifi.md`](04-unifi.md) | UniFi settings, network by network and page by page, including Protect cameras |
| [`05-devices.md`](05-devices.md) | The NAS, Windows PCs, Apple devices and kids' accounts, cameras and doorbells, IoT |
| [`06-accounts.md`](06-accounts.md) | The mailbox and the password manager: what the admin sets for the whole family, what each person does, and the devices that hold both |
| [`07-workflow.md`](07-workflow.md) | How to run this as a project with Claude: a git repo, snapshots, runbooks, MCP servers, 1Password, review |
| [`08-operating.md`](08-operating.md) | Staying in a good state: the routine, adding and removing devices, pruning |
| [`09-when-things-go-wrong.md`](09-when-things-go-wrong.md) | What an alert usually means, what to do when it's real, and rebuilding a system from its snapshot |
| [`10-tools.md`](10-tools.md) | Services and tools worth knowing about, with what each is for |
| [`11-lessons-learned.md`](11-lessons-learned.md) | Things that went wrong or were surprising, and the rule each one led to |
| [`glossary.md`](glossary.md) | The terms used here, a line each |
| [`images/`](images) | The figures; [`figures.py`](images/figures.py) regenerates the chapter ones |
| [`starter-kit/CLAUDE.template.md`](starter-kit/CLAUDE.template.md) | A template `CLAUDE.md` to start your own repo with |
| [`starter-kit/prompts.md`](starter-kit/prompts.md) | Prompts for discovery, design, implementation, testing and upkeep |

## Order of work

The order matters more than any single setting. The repo comes first, so that everything after it is recorded as it's done; recovery comes next, because it is cheap and makes every later mistake survivable. [`checklist.md`](checklist.md) has the detail.

0. **Set up the project:** a password manager, a private git repo with this playbook and a `CLAUDE.md` in it.
1. **Recover:** two-factor sign-in on every account that is effectively root, the family's mailboxes and password manager set up properly ([`06-accounts.md`](06-accounts.md)), immutable snapshots on the NAS, an off-site encrypted backup, and a tested restore.
2. **Know what you have:** a read-only snapshot of the gateway's config, a list of every client and what it is for.
3. **Close the edges:** UPnP off, no port forwards, remote access over Tailscale, admin interfaces off the internet.
4. **Detect:** intrusion prevention, honeypots, alerts that reach your phone, tested by firing each one.
5. **Segment:** servers, family devices, IoT, cameras and guests on separate networks.
6. **Harden inside:** NAS accounts and shares, containers, computers, kids' devices.
7. **Prove it:** test each network as if it were compromised, scan from outside, and write down what you accept.
8. **Operate:** a short routine that keeps it true ([`08-operating.md`](08-operating.md)), and a page for the day something goes wrong ([`09-when-things-go-wrong.md`](09-when-things-go-wrong.md)).

Steps 0–4 fit in two or three weekends, not counting the first off-site upload, which can run for days. Step 5 is the big one, and goes best a device at a time over a week or two. Expect about six weeks end to end.

**If you only do five things:** 2FA on the root accounts, immutable snapshots, a tested off-site backup, UPnP and port forwards off, and guests and IoT on their own networks. That is most of the benefit for a fraction of the work.

## Sharing it

The folder is self-contained Markdown, with no links into the rest of this repo. Copy it into the new repo (as `docs/playbook/`, say), copy [`starter-kit/CLAUDE.template.md`](starter-kit/CLAUDE.template.md) to the root as `CLAUDE.md` (it has a different name here so that Claude doesn't load it as instructions while working in this repo), and fill in its TODOs as discovery goes.

Written 18 Nov 2026. UniFi, Synology and Apple menus move between versions; check names against the current release before relying on them.

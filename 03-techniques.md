# 3. Techniques

Grouped by layer, roughly in the order you'd build them. UniFi specifics are in [`04-unifi.md`](04-unifi.md), device specifics in [`05-devices.md`](05-devices.md).

## Recovery

- **Immutable snapshots on the NAS.** Daily read-only snapshots of every share that matters, locked for 14 days so that even the NAS admin can't delete them early (Synology calls this immutable or WORM snapshots, in Snapshot Replication; other vendors have similar). This is the single best defence against ransomware and mistakes, and it takes an hour. It needs free space (changed and deleted data stays until the lock expires), and it doesn't cover the NAS itself being lost, stolen or dead; that's the off-site copy's job.
- **Off-site backup, encrypted on the client.** 3-2-1: three copies, two kinds of media, one off-site. Put the encryption key in the password manager, and make sure the off-site copy can't be deleted from the NAS admin account alone (versioning or object lock at the provider, or a separate account).
- **Decide what not to back up.** Anything that is a plaintext copy of something sensitive (a mail mirror, a password export) should stay out of off-site backups.
- **Test a restore** from each kind of backup: a file from a snapshot, a folder from off-site, a whole Mac or PC (which needs a backup tool that can do that: Time Machine on a Mac, an image backup on Windows; File History alone only covers files). A backup that has never been restored is a hope.
- **Rebuild runbooks.** A `REBUILD.md` per machine: what is installed, in what order, with which settings. Walk through it on paper once with the password manager assumed unavailable, and note every step that fails.
- **Config backups:** the gateway's backup file, the NAS's config export, and the compose files, all copied off the device they describe.
- **Power:** a UPS on the NAS and network gear, with the NAS set to shut down cleanly after a few minutes on battery. Test it with a real cut.

## Knowing what you have

- **A client inventory**: every device on the network with its owner, purpose, wired or Wi-Fi, and which network it should end up on. The UniFi client list is the starting point; unidentified devices are findings in themselves.
- **Read-only config snapshots**: scripts that read the gateway's and NAS's settings through a view-only account and write them as JSON into the repo. Run them after every change and every update, and diff. This catches the settings that updates reset (UPnP, port forwards, alerting).
- **Listening ports**: on each server, what listens where, mapped to the process and bind address, compared with the firewall.

## Network segmentation

- **Separate networks (VLANs)** for groups with different trust and different needs. A good set for a family:

  | Network | Holds | May start connections to |
  | --- | --- | --- |
  | Servers | NAS, any always-on server, UniFi devices themselves | The internet; a few named IoT devices if needed |
  | Home | Family computers, phones, tablets, Apple TVs, consoles | Servers, IoT (to cast and print), the internet |
  | IoT | Smart plugs, lights, thermostats, TVs, printers, appliances | The internet; the gateway for DHCP, DNS, NTP only |
  | Cameras | Cameras, doorbells, chimes, viewers | The Protect console only; no internet if the console is local. Nothing connects to a camera directly, Home included: viewing goes through the console |
  | Guest | Visitors | The internet only, clients isolated from each other |

  Optional: a **Kids** network if you want DNS filtering by network, and a **Work** network for work laptops that shouldn't see the house. If device isolation on IoT stops Home finding devices there, and your switches can't make an exception for discovery ([`04-unifi.md`](04-unifi.md) has one for UniFi), you can split off a **Home devices** network without isolation for the things the family finds and uses from their phones and computers: printers, AirPlay and casting targets, HomeKit accessories, hubs with a local app. Home may start connections to it, and it reaches only the internet. Its devices can reach each other, which is the price of discovery, so keep it to devices you chose and use.
- **Move the clients, not the servers.** When splitting a flat network, it's usually easiest to leave the servers (and the UniFi devices) on the existing network and move the family's devices to a new one, a device at a time. The servers keep their addresses, so nothing that points at them breaks.
- **One zone per network** where the firewall allows it, so rules read as "Home → Servers" rather than exceptions inside a shared zone.
- **Client isolation** on IoT and Guest: devices on the same network can't reach each other. On UniFi this takes two settings ([`04-unifi.md`](04-unifi.md)); test it from devices on different access points. It can also break discovery from other networks (below), so list the devices that need to be found before you turn it on, and check them afterwards.
- **mDNS relay** only between the networks that need discovery (Home ↔ IoT for casting and printing, Home ↔ Servers for file shares), not everywhere. It covers AirPlay, Chromecast and most printers; devices that find each other by other means (some speaker systems, DLNA) may need to stay on the same network as the things that control them. A relay needs the devices' answers, and devices answer discovery by multicast: isolation that drops multicast drops those answers too, so nothing on that network is found from elsewhere unless the isolation lets the mDNS multicast address through.
- **Measure before you move.** Time a large file copy to the NAS before segmenting and again from the pilot device; afterwards that traffic is routed and inspected by the gateway.
- **Switch port hygiene:** access ports carry only their own network and block tagged VLANs, so a device plugged into a wall port can't jump to another network. Unused ports are disabled or put on a restricted network.
- **Servers wired only.** Turn Wi-Fi off on wired servers; a synced Wi-Fi password can silently join them to a second network.

## Firewall design

![A matrix of five networks against seven destinations, each cell marked allow, limited or blocked. Home may start connections to Servers and IoT; IoT and Guest reach only the internet; cameras reach only their console.](images/03-zone-matrix.svg)

- **Write the matrix first:** for each pair of zones, allow, block, or "answer only" (established/related). Then build it.
- **Default deny into anything sensitive**, with a block rule at the end that logs.
- **IoT and Servers to the gateway:** allow DHCP, DNS, NTP, mDNS and ICMP; block the rest, which is the gateway's admin login and SSH. Match the servers by address, not the whole network, if the UniFi switches and access points live there too: they need to reach their controller.
- **Allows above blocks,** each named after the flow it permits and why ("Printer can syslog to NAS").
- **Containers on the NAS:** if the NAS has its own firewall, allow the Docker range only the ports containers actually use, not everything.
- **Outbound:** region blocking and IPS for everything; an outbound allowlist only for devices with a known, small set of destinations.
- **No UPnP.** Apps use it to open their own port forwards, bypassing every rule you write. The cost is a stricter NAT type on games consoles.
- **IPv6:** either off, or every rule written for both. A rule set that is IPv4-only with IPv6 on has a hole.

## Remote access and the edge

- **Tailscale** (or the gateway's WireGuard server) for all remote access. Keep the Tailscale access policy in the repo, give each device a tag, and allow by tag. Tailnet lock means a new device has to be signed by one of yours before it can join.
- **No admin interface on the internet:** gateway, NAS, cameras, printers. Vendor relays (Synology QuickConnect and similar) count as exposure.
- **If something must be public** (sharing media with another household): one port, a reverse proxy, a source-address allowlist, region blocking, external uptime monitoring, and a written record of who each allowed address belongs to.
- **Scan from outside** to prove it: from a phone hotspot, from an allowed address, and from a cloud VM in a blocked country.

## Detection

- **Intrusion prevention (IPS)** on the gateway, in block mode, on every network. It only sees traffic that crosses the gateway, which is a reason to segment.
- **Honeypots:** a decoy address on each network that nothing legitimate ever touches. Anything that connects to it is scanning, so the alert is nearly always meaningful. UniFi has these built in.
- **Canaries:** decoy credentials and files that alert when used.
  - A fake cloud API key in a `.env` file or a password manager note, from canarytokens.org.
  - A decoy document or folder on the NAS share most likely to be browsed ("Passwords", "Tax 2025"), which alerts when opened.
  - A decoy DNS name in a config file.
  Each costs minutes. Credentials and DNS names have almost no false positives; a decoy document can be set off by anything that opens files for you (indexing, antivirus, previews), and only alerts when it's opened in an app that can reach the internet. To catch files being changed rather than read, a scheduled checksum of a few decoy files with a heartbeat does the job.
- **Login alerts:** NAS failed logins and auto-block, gateway admin logins, sign-in alerts on every cloud account.
- **Heartbeats (dead man's switches):** every scheduled job that matters pings a monitoring service when it succeeds, and you get an alert when the ping doesn't arrive. That covers backups, snapshots, log checks and certificate renewals.
- **Certificate transparency monitoring** for your domains: an alert when anyone issues a certificate for them. Use a hosted service; watching the logs yourself is a constant stream that kept a NAS CPU at 20–50%.
- **Logs off the device they describe:** the gateway's syslog to the NAS, the NAS's logs to a share with immutable snapshots or off-site. An attacker on the NAS shouldn't be able to erase the record.
- **A periodic log check:** a small script on a schedule that counts failed logins, new admin sessions and blocked flows, and alerts on change. That's enough SIEM for a household.
- **Push notifications, not email:** Pushover, ntfy or the vendor's app. Email alerting means storing a mailbox password on a device, and a mailbox password opens far more than alerts.
- **Fire every alarm** after setting it up and after any change: scan the honeypot, fail a login, trigger a known IPS test signature, stop a heartbeat. Write down which arrived, where and how fast.

## Servers and containers

- **One service account per service**, with no login shell, no admin rights, and access only to the shares it needs.
- **Containers:**
  - Pin image versions; update on a routine (weekly check, read release notes), not with an auto-updater.
  - Run as a non-root user (`user:` or the image's `PUID`/`PGID`).
  - `read_only: true`, `cap_drop: [ALL]` and `security_opt: [no-new-privileges:true]` where the image allows, adding back only what it needs.
  - Bind published ports to `127.0.0.1` and put a reverse proxy with TLS in front, rather than publishing on every interface.
  - Pin each compose project's network to its own `/24` from a range you choose, so Docker never picks a range that overlaps your VLANs.
  - Never mount the Docker socket into an app. If something needs Docker access, put a socket proxy in between that allows only the calls it needs (list, inspect, restart), read-only where possible.
  - Secrets from files or a secrets manager at start (`op run`, Docker secrets), not `environment:`, which `docker inspect` shows to anyone who can inspect.
- **Root scheduled tasks** must only run files that only root can write. A root task running a script a normal user owns is a privilege escalation.
- **SSH key-only,** with a short list of accounts allowed. Check that the vendor's 2FA covers SSH; on Synology it doesn't.
- **Disable what isn't used:** old file protocols (SMB1, AFP, FTP, WebDAV), packages, DLNA, unused shares and exports. Before calling a service unused, search your repo and scripts for its client command, not just its port.

## Workstations

- A **standard account** for daily use; admin rights on a separate account or through elevation prompts.
- **Disk encryption,** with the recovery key in the password manager.
- **Automatic updates** for the OS, browsers and apps, through a package manager where possible (winget, Homebrew).
- **Firewall on,** with incoming connections refused unless an app needs them.
- **A baseline script** that reads these settings and records them in the repo, per machine, so drift is visible.
- **NAS access from PCs:** avoid permanently mapped drives with write access to everything; give each person access to their own shares, and keep backup destinations out of reach of normal accounts.

## AI agents

- **Separate untrusted input from privileged tools.** A session that reads email or web pages shouldn't also hold SSH keys, infrastructure MCP servers or network access. Prompt injection turns "read this email" into "run this command".
- **MCP servers with structural limits:** read-only protocols, allowlists of operations, bearer tokens, LAN or tailnet only.
- **Claude Code permissions:** deny lists in the project's `.claude/settings.json`, sandboxed Bash for sessions with untrusted input, and hooks that block network tools after untrusted content has been read.

## Accounts and secrets

The mailbox and password manager settings, person by person, are in [`06-accounts.md`](06-accounts.md).

- **A password manager** for everything, with a unique password per account and passkeys where offered.
- **A recovery plan:** who can get into the password manager if you can't, and how. Written down, tested.
- **Secrets never in git, images, configs or command lines.** `.env` files gitignored, with a `.env.example` committed beside them.
- **Service accounts with read-only scope** for automation (1Password service accounts, a view-only UniFi user, a DNS API key limited to one domain).
- **No mailbox passwords on devices.** If a device must send mail, give it a send-only SMTP login at a transactional mail service.

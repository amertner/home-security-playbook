# 5. Devices

![Six cards with the settings that matter most for the NAS, Windows PCs, Apple devices and kids, cameras and doorbells, IoT and printers.](images/05-devices.svg)

What to check and set on each kind of device. Claude should read each setting's current state before suggesting a change, and record it in the repo.

## The NAS

Brand-neutral where possible; Synology specifics noted, since that's what this playbook was learned on. If the NAS is a Windows machine, most of the Windows section applies to it as well, plus the share and backup items here.

**Accounts**
- Disable the built-in `admin` account; use a named admin with 2FA enforced.
- Admin rights only for people who administer it; everyone else is a normal user. A backup admin can have an account that stays deactivated until needed.
- One account per service (backup client, media apps, containers), with no login, no applications, and No Access on shares it doesn't need.
- Auto-block on failed logins: something like 5 attempts in 60 minutes. The default (10 in 5 minutes) lets a slow guesser through.
- Alerts for failed and abnormal logins, auto-block and security advisories, to a push service.

**Shares and file access**
- Immutable daily snapshots on every share that matters ([`03-techniques.md`](03-techniques.md)).
- Per-person shares, so one compromised account doesn't reach everyone's files. Review who has write access to the shared ones.
- SMB2 minimum (SMB1 off), guest access off, encryption on where clients support it.
- Turn off what isn't used: AFP, FTP, WebDAV, NFS exports, DLNA, vendor relays (QuickConnect).
- Synology: don't `chmod` share folders to fix access; it strips the ACLs. Use File Station or `synoacltool`.

**SSH**
- Key-only (`PasswordAuthentication no`). Synology's 2FA covers the web login only, not SSH. DSM has no setting for this, so it's an edit to `sshd_config`, to recheck after DSM updates.
- Only your own account has an `authorized_keys` file.

**Scheduled tasks**
- Every task that runs as root must run a file only root can write, in a folder only root can write. Paste short scripts into the task itself.
- Have each important task ping a heartbeat service when it succeeds.

**Packages and updates**
- List installed packages; remove what isn't used. Third-party package sources are a supply-chain risk.
- Update DSM (or equivalent) on a schedule, after reading the release notes, and re-run the config snapshot afterwards.

**Docker**
- See [`03-techniques.md`](03-techniques.md), "Servers and containers". On Synology: the Docker CLI isn't on the SSH `PATH` (it's under `/var/packages/ContainerManager/`); Container Manager restarts containers it knows about and ignores `depends_on`; and stopping containers through Docker rather than Container Manager triggers "stopped unexpectedly" alerts.
- The NAS firewall usually trusts the whole Docker range. Narrow that to the ports containers really use.

**Backups**
- Off-site backup encrypted on the client, with the key in the password manager. On Synology Hyper Backup, encryption can't be added to an existing task; it means a new task.
- Keep the backup provider's credentials out of reach of the NAS admin if the provider allows it (object lock, versioning, a separate account).

## Windows PCs

- **Accounts:** daily use as a standard user; a separate local admin, or a Microsoft account with admin used only for elevation. Kids never admin.
- **BitLocker** on, recovery key saved in the password manager as well as the Microsoft account.
- **Microsoft Defender** with Tamper Protection, cloud protection and **Controlled folder access** (ransomware protection for Documents, Pictures and other chosen folders; expect it to block some games and older apps from saving until you allow each one). Smart App Control where available; how it can be switched on has changed between Windows releases.
- **Windows Update** automatic; **winget** for apps (`winget upgrade --all`; many upgrades need elevation, so on a standard account this is a monthly job you run as admin rather than a silent schedule).
- **Backup:** an image backup to the NAS, not only File History, so a whole PC can be restored; the backup's NAS account can write only to its own share.
- **Kids on Windows:** child accounts in a Microsoft family group (the Windows counterpart of Screen Time), standard users.
- **Firewall** on for all profiles; mark home networks Private and everything else Public.
- **SMB:** SMB1 off. Avoid permanently mapped drives with write access to shared NAS folders; a mapped drive is the first thing ransomware encrypts after the local disk.
- **Remote access:** RDP off unless needed, and then only over Tailscale. Don't install remote-support tools that stay running.
- **Browser:** a password manager extension rather than the browser's own password store; extensions reviewed and kept few.
- **Gaming PCs** (mods, launchers, cheats) are the most likely source of malware in a household. Treat them as untrusted: standard user, no NAS write access, possibly on their own network.
- **Baseline script:** a read-only PowerShell script that records BitLocker, Defender, firewall, update, local admins, startup items, scheduled tasks, listening ports and shares, and writes it to the repo per PC. Re-run after changes and compare.

## Apple devices and the kids

- **Family Sharing** with child accounts for the kids: Screen Time, Ask to Buy, content and privacy restrictions, and a Screen Time passcode only parents know.
- **Automatic updates** on (iOS, iPadOS, macOS, and App Store apps).
- **Stolen Device Protection** on every iPhone.
- **Passkeys and 2FA** for Apple accounts; recovery contacts set; a recovery key only if you're sure you can store it safely.
- **Advanced Data Protection** (end-to-end encrypted iCloud) is a trade-off: stronger privacy, but Apple can't help you recover data. Decide per person.
- **Private Wi-Fi address:** "Fixed" on the home networks, so UniFi recognises the device.
- **DNS filtering** per device with a NextDNS (or similar) configuration profile, which follows the device off the home network and can be set per child.
- **Macs:** FileVault on, firewall on, standard user for kids, automatic updates; Homebrew with `brew autoupdate` for command-line tools and apps, if used.
- **Apple TVs and HomePods** go on Home, not IoT, if they need to reach the Macs and the NAS (AirPlay, home sharing); they're kept updated by Apple.

## Cameras and doorbells

- On their own network, blocked from the internet and from everything except the console ([`04-unifi.md`](04-unifi.md)).
- Firmware updated through the console.
- Accounts on the console per person, least privilege.
- Think about where cameras point indoors and who can view recordings.

## IoT

- Everything that isn't a computer, phone, tablet, media player or server goes on IoT.
- Before moving each device, note how it's controlled (app over the cloud, or local), so you know whether it needs to reach anything at home.
- Devices that need the local network (printers, casting targets) work across networks with mDNS relay and a Home → IoT allow, but not on a network whose device isolation drops their discovery answers. Isolate with rules that let mDNS through ([`04-unifi.md`](04-unifi.md)); failing that, add them by IP or move them to a Home devices network without isolation ([`03-techniques.md`](03-techniques.md)).
- Replace devices that stop getting updates; there's no hardening a device that doesn't patch.
- Unidentified devices are findings: identify them from the MAC vendor, DHCP hostname and the traffic they make, or block them.

## Printers

- On IoT, reachable from Home. Disable unused protocols (FTP, Telnet, SNMP v1/v2 write). Firmware updated. Change the admin password.

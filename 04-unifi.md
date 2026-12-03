# 4. UniFi settings

For a UniFi gateway (Dream Machine, Cloud Gateway or similar) on a recent Network application with the **zone-based firewall**. Menu names move between releases: Claude should take paths from the current UI or Ubiquiti's docs, never from memory, and record each one in the repo once confirmed.

## Before changing anything

- **Back up the config** and download the backup file. Keep it off the gateway.
- **Create a local view-only admin** (for example `audit`) for scripts and Claude. It can read every setting through the local API and change nothing. A snapshot script that logs in as it and writes the config as JSON to the repo is the foundation for everything else.
- **Write down the client list** with owner and intended network.
- **Keep a way back in:** a wired port on the management network, and the Ubiquiti account's 2FA codes to hand.

## Accounts and management

- Ubiquiti account: passkey or authenticator-app 2FA, unique password, sign-in alerts.
- Remote management through unifi.ui.com: a deliberate choice. It's convenient and it makes the Ubiquiti account a full admin from anywhere. If you keep it, that account is in the "effectively root" list.
- Local admins: only the people who need them; view-only for everyone else.
- Gateway SSH: off unless in use. Device SSH (for the APs and switches): a strong unique password, or off.
- Teleport and the built-in VPN server: off if Tailscale does the job.

## Networks

- Create Home, IoT, Cameras and Guest as VLANs (see the table in [`03-techniques.md`](03-techniques.md)). Leave the existing default network as Servers, holding the NAS and UniFi devices.
- Give each network its own subnet, sized with room to grow, and the gateway as its only DNS server.
- Longer DHCP leases (a week) so devices keep addresses through absences; reservations for anything a rule refers to.
- **Device isolation:** for IoT, Cameras and Guest. On UniFi there are two settings, and on IoT you need both: **Client Device Isolation** on the SSID only stops clients on the *same access point* from talking; **Device Isolation (ACL)**, a network-level setting on the Networks page, covers clients on different APs and wired ones. Test with two devices on different APs. Expect to switch both off briefly when a new device's app has to find it from a phone on the same network, and expect devices that talk to each other directly (speaker groups, some hubs) to need a different answer. Device Isolation (ACL) also stops Home finding anything on that network: the gateway's mDNS relay repeats Home's question, but the switches drop the devices' multicast answers. A printer added by its Bonjour name shows as offline, and adding a printer finds nothing, while ping and printing by IP still work. The way to have both is to leave IoT out of Device Isolation (ACL) and isolate it with your own switch ACL rules (Settings → Policy Engine → Policy Table → Create New Policy → ACL; type MAC, all switches, the IoT network), in this order:

  | # | Action | Source | Destination | For |
  |---|---|---|---|---|
  | 1 | Allow | The gateway's MAC | Any | Everything routed in, and the mDNS relay's questions |
  | 2 | Allow | Any | The gateway's MAC | Everything routed out, DNS, the honeypot |
  | 3 | Allow | Any | `ff:ff:ff:ff:ff:ff` | Broadcast: DHCP and ARP |
  | 4 | Allow | Any | `01:00:5e:00:00:fb` | mDNS answers |
  | 5 | Block | Any | Any | Device to device |

  The gateway's MAC here is the one it answers with on that network (`arp -n` for the gateway's address, from a device on IoT), which is not the one on its device page. Create the allows first and the block last: with a wrong MAC or a missing broadcast rule, the block takes the whole network off the gateway, and nothing on it gets an address. Straight afterwards, ping a few IoT devices from Home, join a device to the IoT Wi-Fi to prove DHCP, and run the isolation test again. IoT devices will hear each other's announcements but can't connect to each other. ACL rules don't apply between devices plugged into the gateway's own ports. If that isn't possible, add such devices by IP, or put them on a network without isolation ([`03-techniques.md`](03-techniques.md), Home devices).
- **mDNS** relay only between Home, IoT and Servers, as needed for casting, printing and file shares.
- **IGMP snooping** on networks with TVs and cameras.

![Two panels. With only the Wi-Fi isolation setting, a plug is blocked from another plug on the same access point but still reaches a TV on a second access point and a wired printer. With the network-level setting added, all three are blocked.](images/04-device-isolation.svg)

## Wi-Fi

| SSID | Network | Security | Notes |
| --- | --- | --- | --- |
| Main | Home | WPA3, or WPA2/WPA3 transition only while something needs it | The family's devices |
| IoT | IoT | WPA2 with PMF optional | Many IoT devices can't do WPA3. Client isolation on |
| IoT 2.4 (optional, hidden) | IoT | WPA2, PMF off, Enhanced IoT Connectivity | For awkward devices (some cars, cheap plugs) |
| Guest | Guest | WPA2/WPA3 | Client isolation on. A QR code by the door |

- Don't give guests the main password. Once on the main network they're inside, and their randomised MAC addresses fill the DHCP pool and confuse the client list.
- If a device needs to be on IoT but joined the main SSID, move it to the IoT SSID rather than using a per-client network override, which is easy to forget.
- Apple devices use a private Wi-Fi address per network; set it to **Fixed** (not Rotating) on the home networks, or UniFi sees a new client every so often and reservations stop working.

## Firewall (zone-based)

Build the matrix, then the policies. The built-in zones (Internal, External, Gateway, Hotspot, Dmz, Vpn) can't be renamed; create custom zones so each network can be addressed on its own.

1. **Home** zone: Home → Servers, IoT and the internet allowed to start with; Home → Cameras blocked, because people watch cameras through the console, never by connecting to a camera; nothing → Home (built-in block, with Flows Logging on).
2. **Servers** zone (or a group inside Internal): may answer Home; blocked from starting connections to Home and IoT except named allows.
3. **IoT** zone: to the internet only; blocked to Servers, Home and Cameras, with logging.
4. **Cameras** zone: to the Protect console only. If Protect runs on the gateway itself, that means Cameras → Gateway on the ports Protect needs, and block the rest, including the internet. Check Ubiquiti's current port list and the flow logs rather than guessing, and move one camera first.
5. **IoT, Servers and Cameras → Gateway:** allow DHCP (UDP 67), DNS (TCP/UDP 53), NTP (UDP 123), mDNS (UDP 5353) and ICMP, then block. That keeps the gateway's login and SSH out of their reach. Two traps:
   - **UniFi switches and access points must keep reaching the gateway**, which is their controller. If they share a network with the servers, match the servers by an IP group, not by network or zone, or you cut your own devices off.
   - **mDNS replies** go from source port 5353 to a high port; without an allow for that, the gateway's mDNS relay gets no answers and names like `nas.local` stop resolving from Home.
6. **Guest:** the built-in Hotspot zone already blocks everything inside.
7. An **"allow established and related"** policy at the top of zone pairs that block, so replies get through.
8. **Order matters:** allows must sit above the blocks.
9. **Logging:** a policy's **Flows Logging** shows blocked attempts in the UI and is what you'll use most. Syslog Logging is separate. In the API, `report_flow` is Flows Logging and `logging` is Syslog Logging.

Before blaming a rule for something that broke, check the flows for blocked attempts from that device at that time. A rule that looks wrong may never have been hit.

## Internet and the edge

- **UPnP: off** (Settings → Internet). Check again after every Network update; an update can make a network choice compulsory and turn it back on, and apps (Plex, Tailscale, consoles) then open their own forwards.
- **Port forwards: none**, or each one limited to a source IP group and the primary uplink, with a note of who each address is.
- **Region blocking:** inbound, limited to the countries you actually need. It's evaluated before the zone firewall, so an allow rule can't let a blocked country through. It doesn't limit outbound traffic.
- **IPv6:** off, unless you're ready to write every rule for it too.
- **Dynamic DNS:** if you need it, do it from a server with an API key scoped to one domain, not with credentials on the gateway.

## Security services

- **Intrusion prevention:** Notify and Block on every network, all categories on to start with; turn individual categories off only for a specific false positive. It lowers the gateway's maximum throughput (the model's data sheet gives the figure), which after segmentation applies to traffic between your own networks too. CyberSecure (paid) adds a larger, daily-updated signature set.
- **Honeypot** on Servers, Home and IoT: an unused address on each.
- **Content filtering / ad blocking** per network if wanted (Kids, Guest). DNS filtering on the devices themselves (NextDNS profiles) is often more flexible.
- **Encrypted DNS** at the gateway is optional; know that it can conflict with per-device DNS like NextDNS and with Tailscale's MagicDNS.

## Alerts and logs

- **Alarm Manager** (Network → Alarm Manager → Create Alarm): create alarms for Threat Detected, Honeypot Triggered, admin login, and device offline. Send them to a push service by webhook (Pushover, ntfy) or the UniFi app.
- **Test each alarm:** scan the honeypot from one device per network (`nc` or `nmap` to a few ports), and trigger an IPS signature. `curl -A "BlackSun" http://example.com/` matches a long-standing Emerging Threats user-agent rule; older test sites like testmynids.org have lapsed. An alarm that exists but doesn't deliver is common.
- **Syslog / SIEM:** send the gateway's logs to the NAS (or another server), into a folder that has immutable snapshots. Choose the categories; everything at once is a flood, and a console update has switched categories back on before. Set a retention limit on the receiving side.
- **Flow logging:** on for all blocks.

## Switching

- **Port profiles:** every access port gets one native network and **blocks tagged VLANs**. Only uplinks and AP ports carry tagged VLANs.
- **Unused ports:** disabled, or native on a restricted network, by choice.
- Wired IoT devices: put their ports on the IoT network.

## Protect (cameras and doorbells)

- Cameras and doorbells on the Cameras network, wired where possible. If the console is a separate recorder on another network rather than the gateway itself, cameras can't discover it across networks without extra adoption steps; check Ubiquiti's current guidance before choosing.
- Move one camera first, confirm Protect still sees it, live view and recordings work, the doorbell's ring reaches phones, then the rest.
- Block cameras from the internet; remote viewing goes through the console, not the camera. Check the doorbell's features (ring notifications, chime, two-way talk) after doing it.
- Protect users: separate accounts for family members with the least role that works; no shared admin.
- Recording retention and storage: know where recordings live and who can delete them; consider what's recorded indoors.
- Smart detections and cloud features: each is a data-sharing decision.

## After every update

Updates to UniFi OS, the Network application and device firmware have changed security settings before. After each one:

1. Re-run the config snapshot and diff it.
2. Check UPnP, port forwards, region blocking, IPS state, honeypots, alarms, and the SIEM destination.
3. Read the release notes for anything security-related or any renamed setting.

A Claude skill that does these steps (see [`07-workflow.md`](07-workflow.md)) is well worth the hour it takes to write.

# Glossary

The terms this playbook uses, a line each. Two words to watch: **snapshot** means two different things here, and **blocked** never stops replies.

| Term | Meaning here |
| --- | --- |
| **Access point (AP)** | The Wi-Fi radio on the ceiling. A house has several; a device moves between them |
| **Assume compromise** | Design and test as if one device or account is already in an attacker's hands |
| **Blocked / answer only** | A network that is blocked from another can't *start* a connection to it. Replies to connections the other side started still get back |
| **Canary** | A decoy file, credential or name that nobody should touch and that alerts when someone does |
| **Client-side encryption** | A backup encrypted on your own device before upload, so the provider holds data it can't read |
| **Compose project** | One service's containers, described in one file, started and stopped together |
| **Config snapshot** | A read-only export of a system's settings as text files in the repo, so changes show up as a diff. Not the same as a NAS snapshot |
| **Default deny** | Everything is blocked unless a rule allows it, rather than allowed unless a rule blocks it |
| **Device isolation** | Devices on the same network can't reach each other, only the gateway |
| **Effectively root** | An account that, on its own, gives control of the network or of other accounts |
| **Flat network** | One network for everything, where every device can reach every other |
| **Heartbeat** | A scheduled job reports in each time it succeeds; the alert comes when it stops reporting |
| **Honeypot** | A decoy address on a network. Nothing legitimate connects to it, so anything that does is scanning |
| **Immutable (WORM) snapshot** | A NAS snapshot locked for a set time, which nobody can delete early, admin included |
| **IPS** | Intrusion prevention: the gateway matches traffic against known attack patterns and blocks it |
| **Least privilege** | Each account, service and tool gets only the access its job needs |
| **mDNS** | How devices find each other by name on a network (AirPlay, casting, printers). It doesn't cross between networks without a relay on the gateway |
| **MCP server** | A small service that gives an AI assistant a fixed set of operations on a system, instead of a login |
| **NAS snapshot** | A point-in-time copy of a shared folder kept on the NAS itself, for getting files back |
| **Passkey** | A sign-in that can't be phished, held by a device or the password manager in place of a password and code |
| **Port forward** | A gateway rule that lets the internet reach one device inside. Each one is an exposure |
| **Reverse proxy** | One front door, with encryption, for several services behind it |
| **Service account** | An account for a program rather than a person: no login, access to one thing |
| **SSID** | A Wi-Fi network name. Each one is tied to a network (VLAN) |
| **Syslog / SIEM** | Copying a device's logs to another machine, where an intruder on the first can't erase them |
| **Tailscale, tailnet** | A private encrypted network between your own devices wherever they are; the tailnet is your set of devices. Used here in place of port forwards |
| **3-2-1** | Three copies of your data, on two kinds of storage, one of them away from the house |
| **UPnP** | Lets a device ask the gateway to open a port forward for it, without asking you |
| **VLAN** | A separate network sharing the same switches and access points. "Network" in this playbook means a VLAN |
| **Zone** | UniFi's name for a group of networks that firewall rules apply to. One network per zone keeps the rules readable |

# 10. Tools and services

![The tools in five groups by job: get in safely, find out, get it back, stay current, prove it.](images/10-tools.svg)

What each is for here. Free tiers are enough for most of them at household scale. Check current pricing and features before signing up; this list is from November 2026.

## Remote access and identity

| Tool | Use |
| --- | --- |
| **Tailscale** | Remote access to everything without port forwards. Keep the access policy (ACL) in the repo; use tags; turn on tailnet lock; set key expiry. MagicDNS gives every device a name. Runs on Windows, macOS, iOS, Synology and in containers |
| **1Password** (or Bitwarden) | Passwords, passkeys, SSH keys and the agent, secure notes for recovery codes. CLI `op` and service accounts for automation |
| **Hardware keys / passkeys** | Phishing-resistant 2FA for the accounts that are effectively root |

## Monitoring and alerting

| Tool | Use |
| --- | --- |
| **updown.io** | External uptime checks for anything public, and **pulse** (heartbeat) monitors: a scheduled job pings a URL when it succeeds, and you're alerted when it stops. Cheap, pay-as-you-go. Healthchecks.io does heartbeats too |
| **Pushover** | Push notifications to phones from webhooks: the gateway's alarms, the NAS, scripts. One-off purchase per platform. **ntfy** is a free, self-hostable alternative |
| **canarytokens.org** | Free decoy credentials, documents and DNS names that alert when touched |
| **Thinkst Canary** | The paid version: hardware or virtual honeypots that look like a NAS or Windows server. Optional |
| **Cert Spotter** (hosted) | Certificate transparency monitoring for your domains, with alerts. crt.sh is for looking up by hand; it doesn't alert. Self-hosting the open-source `certspotter` was too heavy for a NAS |
| **Have I Been Pwned** | Domain and email breach notifications |
| **UniFi CyberSecure** | Larger, daily-updated IPS signature set on the gateway (subscription) |

## DNS

| Tool | Use |
| --- | --- |
| **NextDNS** | Filtering DNS per device or per profile, with logs: malware and tracker blocking, kids' filtering, per-device profiles on iPhones, Macs and Windows. Can be Tailscale's global nameserver so every tailnet device uses it. Keep browsers on "OS default" for secure DNS, or tailnet names stop resolving |
| **dnspython** | For Claude to check DNS records from scripts, including querying the authoritative servers directly |

## Package managers and updates

| Tool | Use |
| --- | --- |
| **winget** | Windows app updates from the command line; schedule `winget upgrade --all` |
| **Homebrew** + `brew autoupdate` | macOS command-line tools and apps, updated on a schedule |
| **Pinned container images** | Version tags in compose files, updated on a routine after reading release notes. Avoid auto-updaters like Watchtower (abandoned upstream, and they update without review) |

## Containers and servers

| Tool | Use |
| --- | --- |
| **Docker / compose** | Services on the NAS, one compose project per service |
| **docker-socket-proxy** (Tecnativa) | Lets a container use the Docker API with only the operations you allow. Note its deny rules come before its allow rules, so a read-only and a start/stop instance have to be separate |
| **acme.sh** | Certificates through DNS validation, for a reverse proxy, if you have a domain |
| **A UPS with NUT** | Clean shutdown on power loss; most NAS systems can be the NUT server for other machines |

## Backup

| Tool | Use |
| --- | --- |
| **NAS snapshots** | Immutable, daily, on every share |
| **Off-site:** Synology C2, Backblaze B2, or similar | Encrypted on the client, ideally with versioning or object lock |
| **Time Machine**; on Windows an image backup tool (Synology's Active Backup for Business is free with the NAS) | Per-device backups to the NAS, each with its own account limited to its own share and a quota |

## Testing

| Tool | Use |
| --- | --- |
| **nmap** | Scans from each zone (assume-compromise tests) and from outside (phone hotspot, a short-lived cloud VM) |
| **nc / curl** | Quick reachability and honeypot tests; `curl -A "BlackSun" http://example.com/` for a known IPS signature |
| **WiFiman** | Ubiquiti's phone app for Wi-Fi signal per AP |
| **Shodan / Censys** | See what the internet sees at your public address |

## Claude Code itself

| Feature | Use |
| --- | --- |
| **CLAUDE.md** | Persistent context and rules ([`starter-kit/CLAUDE.template.md`](starter-kit/CLAUDE.template.md)) |
| **MCP servers** | Structured, limited access to the NAS, mail or other systems; register per machine |
| **Skills** | Recurring procedures (release impact, container updates, audits) |
| **Hooks** | Enforce rules in code: block web fetches after untrusted content, block a `cd` prefix that bypasses allow-rules, and so on |
| **Permissions and sandbox** | Allow lists for read-only commands, deny lists for destructive ones, sandboxed Bash for untrusted sessions |
| **Subagents / review** | Independent critique of a plan, read-only exploration of a large repo |

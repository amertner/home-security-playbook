# 1. Risks of doing nothing

![On a flat network one compromised device reaches the NAS, backups, cameras, gateway login, other computers and smart devices. Beside it, seven threats ranked by likelihood, from malware on a computer down to physical access.](images/01-risks.svg)

On a flat network every device can reach every other device, on every port, and nothing in between looks at that traffic. The gateway only sees traffic going to and from the internet. So the question isn't whether an attacker can get in from outside (with no port forwards, usually not), but what happens once **anything** inside is compromised.

## Ranked by likelihood

| Threat | How it happens | What a flat network allows | Typical damage |
| --- | --- | --- | --- |
| **Malware on a PC or laptop** | A download, a game mod, a cracked app, a malicious browser extension, a poisoned package | Reaches every NAS share the user can write to, every admin page, every camera | Ransomware encrypts the NAS through the mapped drive, then the backups if they're reachable |
| **Stolen or phished accounts** | Password reuse, a fake login page, an MFA-fatigue prompt, SIM swap | The cloud accounts that control the network: Ubiquiti, the NAS vendor, Microsoft, Apple, Google, the password manager, the domain registrar | Someone else with admin rights on the gateway, the cameras or the NAS, from anywhere |
| **A compromised IoT device** | Unpatched firmware, cloud-side breach of the vendor, default credentials | A foothold that is never inspected, never updated and never rebooted, sitting next to the NAS | Scanning, pivoting, a permanent listening post; camera feeds |
| **Bad data and mistakes** | A sync client deletes everything, a script runs in the wrong folder, a bad update | The mistake reaches everything the account can touch | Lost files, often found weeks later, after the backup has rotated |
| **Supply chain and AI agents** | A container image or package gets a malicious update; an agent reads a web page or email that tells it to do something | Whatever the image, package or agent can reach | Same as malware, but delivered by something you trusted |
| **The internet, directly** | Port forwards, UPnP, an exposed NAS login (QuickConnect and similar relays), a vulnerable VPN | One exposed service is enough | Usually the most feared and, with no forwards, the least likely |
| **Physical and guests** | A visitor's laptop on the main Wi-Fi, an unused wall port, a stolen device | Everything on the flat network | As for malware |

The pattern: the internet is the threat people plan for, but the likely problems start inside, on a device or an account you already trust.

## Accounts that are effectively root

Write this list early; it's the real perimeter. For a setup like this it's usually:

- The **password manager** (it holds everything else).
- The **email account** used for password resets.
- The **Ubiquiti account** (remote admin of the gateway and Protect: cameras, doorbells, recordings).
- The **NAS vendor account** (remote access, cloud backup).
- **Microsoft, Apple, Google** accounts (devices, backups, Find My, Family Sharing for the kids).
- The **domain registrar and DNS host**, if you own a domain (whoever controls DNS can get certificates and mail for it).
- The **Tailscale login**, and the identity it signs in with (often GitHub, Google or Microsoft): whoever holds it can add a device to your network.

Each should have a phishing-resistant second factor (passkey or hardware key) where offered, an up-to-date recovery route, and sign-in alerts on. These matter as much as anything on the network. The first two, and the family's part in them, have their own chapter: [`06-accounts.md`](06-accounts.md).

## Trusted with limits

A second list, for parties you rely on that are *not* root, because something structural limits what they hold. It's worth writing down for the same reason as the first: so you notice when one of them is about to be promoted.

| Who | What they see or can do | What keeps them off the root list |
| --- | --- | --- |
| **The AI assistant and its provider** (Claude, Anthropic) | Reads the repo, which is a full map of the network; reads configs and logs; drafts every change | Read-only accounts, no admin credentials, and a person applies each change |
| **The git host** | Holds that map, and its history | No secrets in the repo; 2FA on the account |
| **The off-site backup provider** | Holds a copy of everything; could lose or delete it | Encrypted before upload; the NAS's own snapshots are a separate copy |
| **Push and monitoring services** | See the text of every alert and your public names; can fail silently | Nothing secret in alert text; heartbeats and a quarterly alarm test show when they stop |
| **A filtering DNS service** | Sees every name your devices look up; could misdirect them | Certificates still have to match; it's set per device and can be switched off |
| **IoT and camera vendors' clouds** | Control their own devices in your house | The device's network lets it reach nothing else |
| **Automation tokens** (a password-manager service account, a view-only API user) | Read what they're scoped to | Read-only, one vault or one system each |
| **Your backup person** | Can become you in an emergency | Chosen for it; the emergency route is one you'd notice being used |

Any of these joins the root list the day its limit goes: an admin token handed to the assistant "just this once", a secret committed to the repo, a backup stored unencrypted, changes applied without being read. For each, ask the assume-compromise question: if they were breached tomorrow, what would the attacker hold?

## What "nothing" costs in practice

- **Ransomware:** a flat network plus a NAS share mapped as a drive letter with write access means one bad download can encrypt the household's files. Without immutable snapshots, a backup that the same NAS admin can delete may go too.
- **Cameras:** a compromised device on the same network can often reach camera streams and the console's login page. A breach of the cloud account reaches them from anywhere.
- **Silent persistence:** with no alerts, the first sign is usually the damage itself.

## What the work buys

After the steps in this playbook, the same scenarios end differently:

- Malware on a PC can still damage that PC and the shares that user can write to, but files come back from a snapshot it couldn't delete, and the honeypot or IPS tells you within minutes if it starts scanning.
- A compromised IoT device or camera can talk to its own cloud and nothing else on the LAN.
- A stolen password alone opens nothing that matters.
- Mistakes are recoverable for at least two weeks.

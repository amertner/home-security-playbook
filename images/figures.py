#!/usr/bin/env python3
"""Writes the chapter figures as SVG, next to this file.

    python3 images/figures.py

The two README figures (end-state-*.svg) are hand-written and not made here.
Standard library only. Edit the text below and re-run; don't edit the
generated files by hand.
"""
import html
import os

W = 1100
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
COL = {  # name: (strong, tint)
    "blue": ("#0969da", "#ddf4ff"),
    "green": ("#1a7f37", "#dafbe1"),
    "amber": ("#9a6700", "#fff8c5"),
    "purple": ("#8250df", "#fbefff"),
    "grey": ("#57606a", "#f6f8fa"),
    "red": ("#cf222e", "#ffebe9"),
}
INK, SOFT, MUTE, DARK = "#1f2328", "#424a53", "#57606a", "#24292f"


def esc(s):
    return html.escape(s, quote=False)


def wrap(s, width, size):
    maxc = max(4, int(width / (size * 0.5)))
    lines, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > maxc:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def text(x, y, s, size=12.5, fill=SOFT, weight=None, anchor=None, style=None):
    a = ""
    if weight:
        a += f' font-weight="{weight}"'
    if anchor:
        a += f' text-anchor="{anchor}"'
    if style:
        a += f' font-style="{style}"'
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{a}>{esc(s)}</text>\n'


def para(x, y, s, width, size=12.5, fill=SOFT, **k):
    """Wrapped text. Returns (svg, height used)."""
    lh = round(size * 1.36)
    lines = wrap(s, width, size)
    return "".join(text(x, y + i * lh, l, size, fill, **k) for i, l in enumerate(lines)), len(lines) * lh


def bullets(x, y, items, width, size=12.5, fill=SOFT, dot=MUTE, gap=5):
    out = ""
    for it in items:
        out += f'<circle cx="{x + 3}" cy="{y - 4}" r="2.2" fill="{dot}"/>\n'
        p, h = para(x + 13, y, it, width - 13, size, fill)
        out += p
        y += h + gap
    return out, y


def rect(x, y, w, h, fill, stroke=None, rx=6, sw=1.5):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{s}/>\n'


def card(x, y, w, h, title, body, col, tint=False, tag=None):
    """A card with a bold title and either a paragraph or a list of bullets."""
    strong, light = COL[col]
    out = rect(x, y, w, h, light if tint else "#ffffff", strong)
    ty = y + 26
    if tag:
        tw = len(tag) * 6.6 + 16
        out += rect(x + 12, y + 12, tw, 20, strong, rx=10)
        out += text(x + 12 + tw / 2, y + 26, tag, 11, "#ffffff", 700, "middle")
        ty = y + 54
    out += text(x + 12, ty, title, 14, INK, 700)
    if isinstance(body, str):
        out += para(x + 12, ty + 22, body, w - 24)[0]
    else:
        out += bullets(x + 12, ty + 22, body, w - 24, dot=strong)[0]
    return out


def header_card(x, y, w, h, title, items, col):
    """A card with a coloured header strip and bullets."""
    strong, light = COL[col]
    out = rect(x, y, w, h, light, strong, rx=8)
    out += f'<path d="M{x} {y + 34}V{y + 8}a8 8 0 0 1 8-8h{w - 16}a8 8 0 0 1 8 8v26z" fill="{strong}"/>\n'
    out += text(x + w / 2, y + 23, title, 15, "#ffffff", 700, "middle")
    out += bullets(x + 14, y + 58, items, w - 28, fill=INK, dot=strong)[0]
    return out


def arrow(x1, y1, x2, y2, col="grey", sw=2.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{COL[col][0]}" '
            f'stroke-width="{sw}"{d} marker-end="url(#a-{col})"/>\n')


def doc(name, h, title, desc, body, foot=None):
    markers = "".join(
        f'<marker id="a-{n}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" '
        f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c[0]}"/></marker>'
        for n, c in COL.items())
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" font-family="{FONT}" '
           f'role="img" aria-labelledby="t d">\n<title id="t">{esc(title)}</title>\n'
           f'<desc id="d">{esc(desc)}</desc>\n<defs>{markers}</defs>\n'
           + rect(0, 0, W, h, "#ffffff", rx=0)
           + text(20, 36, title, 20, INK, 700) + body
           + (text(20, h - 18, foot, 12.5, MUTE) if foot else "") + "</svg>\n")
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    with open(path, "w") as f:
        f.write(svg)


# ---------------------------------------------------------------- 01 risks
def fig_risks():
    b = text(20, 70, "A flat network: one compromised device reaches everything", 14, INK, 700)
    b += rect(20, 84, 540, 392, COL["red"][1], COL["red"][0], rx=8)
    targets = [("NAS shares", 40, 104), ("Backups", 215, 104), ("Cameras", 390, 104),
               ("Gateway login", 40, 412), ("Other computers", 215, 412), ("Smart devices", 390, 412)]
    hub = (205, 252, 170, 56)
    for name, x, y in targets:
        cx = x + 75
        sx = hub[0] + hub[2] / 2 + (cx - 290) * 0.35
        if y < 200:
            b += arrow(sx, hub[1], cx, y + 50, "red")
        else:
            b += arrow(sx, hub[1] + hub[3], cx, y - 6, "red")
        b += rect(x, y, 150, 44, "#ffffff", COL["grey"][0])
        b += text(cx, y + 27, name, 13.5, INK, 600, "middle")
    b += rect(*hub, COL["red"][0], rx=8)
    b += text(290, 276, "Compromised laptop", 14, "#ffffff", 700, "middle")
    b += text(290, 295, "or plug, or camera, or guest", 12, "#ffffff", None, "middle")

    b += text(600, 70, "What goes wrong, most likely first", 14, INK, 700)
    rows = [("Malware on a computer", "a download, a game mod, a browser extension"),
            ("Stolen or phished accounts", "a reused password, a fake login page"),
            ("A compromised smart device", "unpatched firmware, a breach at the vendor"),
            ("Mistakes and bad data", "a sync client or script deletes the wrong thing"),
            ("Supply chain and AI agents", "a poisoned update, an injected instruction"),
            ("The internet, directly", "port forwards, UPnP, an exposed login"),
            ("Physical and guests", "a visitor's laptop, a spare wall port")]
    for i, (t, s) in enumerate(rows):
        y = 84 + i * 56
        shade = COL["red"][0] if i < 2 else COL["amber"][0] if i < 5 else COL["grey"][0]
        b += rect(600, y, 480, 48, "#ffffff", "#d0d7de", sw=1)
        b += f'<circle cx="626" cy="{y + 24}" r="14" fill="{shade}"/>\n'
        b += text(626, y + 29, str(i + 1), 14, "#ffffff", 700, "middle")
        b += text(652, y + 21, t, 13.5, INK, 700)
        b += text(652, y + 38, s, 12, SOFT)
    doc("01-risks.svg", 520,
        "The risk of doing nothing",
        "On a flat network a single compromised device can reach the NAS shares, backups, cameras, gateway "
        "login, other computers and smart devices. Threats ranked by likelihood: malware on a computer, stolen "
        "accounts, a compromised smart device, mistakes, supply chain and AI agents, the internet directly, "
        "physical access and guests.",
        b, "The internet is the threat people plan for. The likely problems start inside, on a device or account you already trust.")


# ----------------------------------------------------------- 02 principles
def fig_principles():
    b = arrow(20, 76, 1078, 76, "grey", 2)
    b += text(20, 66, "fewer controls", 12, MUTE)
    b += text(1080, 66, "more controls", 12, MUTE, None, "end")
    zones = [("amber", "Not far enough",
              ["You can't say what a compromised laptop could reach",
               "You've never seen an alert arrive",
               "No backup has ever been restored"]),
             ("green", "The aim",
              ["One mistake or one compromised device stays one problem",
               "A few alerts, and every one gets read",
               "Exceptions decided once and written down"]),
             ("purple", "Too far",
              ["People find workarounds: a phone hotspot for the TV",
               "You stop reading alerts",
               "You're afraid to update anything"])]
    for i, (c, t, items) in enumerate(zones):
        b += header_card(20 + i * 360, 96, 340, 136, t, items, c)
    doc("02-where-to-stop.svg", 276,
        "Where to stop",
        "A scale from too few controls to too many. Not far enough: you can't say what a compromised laptop "
        "could reach, and you've never seen an alert arrive. The aim: one mistake stays one problem. Too far: "
        "people find workarounds, you stop reading alerts, you're afraid to update.",
        b, "Past the middle, each extra control costs the family more than it protects them.")


# ------------------------------------------------------------- 03 matrix
def fig_matrix():
    cols = ["Servers", "Home", "IoT", "Cameras", "Guest", "Internet", "Gateway"]
    A, L, B = "Allow", "Limited", "Blocked"
    rows = [
        ("Servers", "blue", [(A, "same network"), (B, "answers only"), (L, "named devices"), (B, ""), (B, ""), (A, ""), (L, "DHCP, DNS, NTP")]),
        ("Home", "green", [(A, ""), (A, "same network"), (A, "cast, print"), (B, "via the console"), (B, ""), (A, ""), (A, "admin from here")]),
        ("IoT", "amber", [(B, ""), (B, ""), (B, "isolated"), (B, ""), (B, ""), (A, ""), (L, "DHCP, DNS, NTP")]),
        ("Cameras", "purple", [(B, ""), (B, ""), (B, ""), (B, "isolated"), (B, ""), (B, "no internet"), (L, "console only")]),
        ("Guest", "grey", [(B, ""), (B, ""), (B, ""), (B, ""), (B, "isolated"), (A, ""), (L, "DHCP, DNS")]),
    ]
    style = {A: ("green", "#ffffff"), L: ("amber", "#ffffff"), B: ("#eaeef2", MUTE)}
    x0, y0, cw, ch = 190, 112, 126, 62
    b = text(20, 74, "FROM", 11, MUTE, 700)
    b += text(x0, 74, "TO: who may start a connection", 11, MUTE, 700)
    for j, c in enumerate(cols):
        b += text(x0 + j * cw + (cw - 8) / 2, 100, c, 13.5, INK, 700, "middle")
    for i, (name, col, cells) in enumerate(rows):
        y = y0 + i * ch
        b += rect(20, y, 158, ch - 8, COL[col][0])
        b += text(99, y + 33, name, 14.5, "#ffffff", 700, "middle")
        for j, (state, note) in enumerate(cells):
            f, ink = style[state]
            fill = COL[f][0] if f in COL else f
            x = x0 + j * cw
            b += rect(x, y, cw - 8, ch - 8, fill)
            b += text(x + (cw - 8) / 2, y + (25 if note else 33), state, 13.5, ink, 700, "middle")
            if note:
                b += text(x + (cw - 8) / 2, y + 43, note, 11.5, ink, None, "middle")
    ly = y0 + 5 * ch + 22
    for k, (state, label) in enumerate([(A, "may start a connection"),
                                        (L, "only the named ports or devices"),
                                        (B, "can't start one; replies to the other side's connections still get back")]):
        f, _ = style[state]
        fill = COL[f][0] if f in COL else f
        lx = [20, 250, 540][k]
        b += rect(lx, ly - 13, 22, 16, fill, rx=4)
        b += text(lx + 30, ly, label, 12.5, INK)
    doc("03-zone-matrix.svg", 500,
        "Write the matrix first: who may start a connection to whom",
        "A grid of five networks against seven destinations. Home may start connections to Servers, IoT and the "
        "internet. Servers reach the internet and a few named IoT devices, and only answer Home. IoT and Guest "
        "reach the internet only. Cameras reach only their console. Servers, IoT, Cameras and Guest reach the "
        "gateway only for DHCP, DNS and NTP.",
        b, "A starting point, not a prescription. Fill in your own before building a single rule.")


# ---------------------------------------------------------- 04 isolation
def fig_isolation():
    b = ""
    panels = [(20, "Wi-Fi setting alone: Client Device Isolation",
               "Blocks clients on the same access point. Everything else on the network is still reachable.",
               [False, True, True]),
              (570, "Plus the network setting: Device Isolation (ACL)",
               "Enforced by the switches, so it also covers other access points and wired devices.",
               [False, False, False])]
    for px, title, cap, reach in panels:
        b += rect(px, 60, 510, 406, COL["grey"][1], COL["grey"][0], rx=8)
        b += text(px + 20, 88, title, 14, INK, 700)
        boxes = [("Access point 1", px + 30, 210), ("Access point 2", px + 270, 100), ("Switch port", px + 390, 100)]
        for name, x, w in boxes:
            b += rect(x, 108, w, 38, DARK)
            b += text(x + w / 2, 132, name, 12.5, "#ffffff", 600, "middle")
        clients = [("Plug A", px + 30), ("Plug B", px + 140), ("TV C", px + 270), ("Printer D", px + 390)]
        for name, x in clients:
            b += f'<line x1="{x + 50}" y1="146" x2="{x + 50}" y2="196" stroke="{MUTE}" stroke-width="1.5"/>\n'
            col = "amber" if name == "Plug A" else "grey"
            b += rect(x, 196, 100, 40, "#ffffff", COL[col][0], sw=2 if col == "amber" else 1.5)
            b += text(x + 50, 221, name, 13, INK, 600, "middle")
        ax = px + 80
        for k, (name, x) in enumerate(clients[1:]):
            tx, depth = x + 50, 46 + k * 44
            ok = reach[k]
            col = COL["red"][0] if ok else "#8c959f"
            dash = "" if ok else ' stroke-dasharray="5 5"'
            mark = ' marker-end="url(#a-red)"' if ok else ""
            b += (f'<path d="M{ax + k * 6} 238 C{ax + k * 6} {238 + depth * 1.5} {tx} {238 + depth * 1.5} {tx} 242" '
                  f'fill="none" stroke="{col}" stroke-width="2.5"{dash}{mark}/>\n')
            my = 238 + depth * 1.12
            mx = (ax + tx) / 2
            lab = "still reachable" if ok else "blocked"
            lw = len(lab) * 6.6 + 14
            b += rect(mx - lw / 2, my - 12, lw, 20, "#ffffff", col, rx=10, sw=1)
            b += text(mx, my + 2.5, lab, 11.5, COL["red"][0] if ok else MUTE, 600, "middle")
        b += para(px + 20, 432, cap, 470, 12.5, SOFT)[0]
    doc("04-device-isolation.svg", 506,
        "Device isolation on UniFi takes two settings",
        "Two panels showing four IoT devices: two on one access point, one on a second access point and one "
        "wired. With only the Wi-Fi setting, Plug A is blocked from Plug B on the same access point but can "
        "still reach the TV on the other access point and the wired printer. With the network-level setting "
        "added, all three are blocked.",
        b, "Test it from devices on different access points and from a wired port, not from two phones side by side.")


# ------------------------------------------------------------ 05 devices
def fig_devices():
    cards = [
        ("The NAS", "blue", ["Named admin with 2FA; built-in admin off", "SSH by key only",
                             "Immutable snapshots and an off-site backup", "One account per service"]),
        ("Windows PCs", "grey", ["Standard user for daily use", "BitLocker, key in the password manager",
                                 "Defender with Tamper Protection", "No mapped drive that can write to everything"]),
        ("Apple devices and kids", "green", ["Family Sharing with child accounts", "Automatic updates; FileVault on Macs",
                                             "Stolen Device Protection", "Private Wi-Fi address: Fixed at home"]),
        ("Cameras and doorbells", "purple", ["Their own network, no internet", "Firmware through the console",
                                             "An account per person, least role that works"]),
        ("IoT", "amber", ["Anything that isn't a computer, phone, tablet or media player",
                          "Internet only, isolated from each other", "Replace what no longer gets updates"]),
        ("Printers", "grey", ["On IoT, reachable from Home", "Admin password changed", "Unused protocols off"]),
    ]
    b = ""
    for i, (t, c, items) in enumerate(cards):
        b += header_card(20 + (i % 3) * 360, 60 + (i // 3) * 166, 340, 150, t, items, c)
    doc("05-devices.svg", 420,
        "The few settings that matter most on each kind of device",
        "Six cards. NAS: named admin with 2FA, SSH by key, immutable snapshots, one account per service. "
        "Windows: standard user, BitLocker, Defender, no all-access mapped drives. Apple and kids: Family "
        "Sharing, automatic updates, Stolen Device Protection, fixed private Wi-Fi address. Cameras: own "
        "network, no internet. IoT: internet only and isolated. Printers: on IoT, admin password changed.",
        b, "Read each setting's current state before changing it, and record it in the repo.")


# ----------------------------------------------------------- 06 workflow
def fig_workflow():
    steps = [("Claude", "blue", "1 Read", "Snapshots and live state, through read-only accounts"),
             ("Claude", "blue", "2 Prepare", "Exact steps, what could break, how to check, how to roll back"),
             ("You", "green", "3 Apply", "Firewall, DNS, deletes, accounts: a person clicks"),
             ("Both", "purple", "4 Verify", "Re-run the snapshot, read the diff, test from the blocked side"),
             ("Claude", "blue", "5 Record", "Commit what and why; update CLAUDE.md and the runbook")]
    b = ""
    for i, (who, col, t, s) in enumerate(steps):
        x = 20 + i * 216
        b += card(x, 62, 196, 150, t, s, col, tint=True, tag=who)
        if i < 4:
            b += arrow(x + 198, 137, x + 214, 137, "grey", 3)
    b += (f'<path d="M982 212 V246 H118 V218" fill="none" stroke="{COL["grey"][0]}" stroke-width="2.5" '
          f'stroke-dasharray="6 5" marker-end="url(#a-grey)"/>\n')
    b += rect(470, 235, 160, 22, "#ffffff", rx=0)
    b += text(550, 251, "the next change", 12.5, MUTE, None, "middle")
    b += rect(20, 280, 1060, 46, DARK, rx=8)
    b += text(550, 308, "Read-only by construction: a view-only gateway user · a standard SSH user with no admin rights · "
              "an MCP server that allows only named operations", 12.5, "#ffffff", None, "middle")
    doc("06-workflow.svg", 370,
        "One change, five steps: Claude prepares, you apply",
        "A loop of five steps. Claude reads the current state through read-only accounts and prepares the exact "
        "steps. You apply them. Both verify by re-running the snapshot and testing. Claude records the change in "
        "git. Claude's access is read-only by construction.",
        b, "The repo is the memory: what was changed, why, and what the config looked like before and after.")


# ---------------------------------------------------------- 07 operating
def fig_operating():
    b = text(20, 72, "THE RHYTHM", 11, MUTE, 700)
    beats = [("Each alert", "Explained, fixed or tuned the same day", "red"),
             ("After an update", "Snapshot, diff, release notes", "amber"),
             ("Weekly", "Container updates; heartbeats green", "blue"),
             ("Monthly", "Logs, client list, free space", "blue"),
             ("Quarterly", "Fire every alarm, test a restore, prune", "blue"),
             ("Yearly", "Rebuild walk-through, outside scan", "blue")]
    for i, (t, s, c) in enumerate(beats):
        x = 20 + i * 178
        b += rect(x, 84, 170, 88, COL[c][1], COL[c][0])
        b += text(x + 12, 108, t, 14, INK, 700)
        b += para(x + 12, 128, s, 150, 12, SOFT)[0]
    b += text(20, 208, "A DEVICE'S LIFE", 11, MUTE, 700)
    life = [("Add", "green", ["Network chosen from what it is; IoT when in doubt",
                              "Default password changed, firmware updated",
                              "A row in the inventory, a name in the client list",
                              "Allow rules only for what proves to be broken"]),
            ("Run", "blue", ["Updates install by themselves", "It shows up as expected in the monthly review",
                             "Its backup and its alarms are in the quarterly tests"]),
            ("Remove", "red", ["Signed out of every account, then wiped",
                               "Trust removed: tailnet, keys, shares, tokens",
                               "References removed: rules, reservations, ports",
                               "Inventory and CLAUDE.md updated"])]
    for i, (t, c, items) in enumerate(life):
        x = 20 + i * 360
        b += header_card(x, 220, 340, 190, t, items, c)
        if i < 2:
            b += arrow(x + 342, 315, x + 357, 315, "grey", 3)
    doc("07-operating.svg", 462,
        "Operating: a rhythm, and a way in and out for every device",
        "Top: six recurring jobs, from handling each alert the same day to a yearly rebuild walk-through. "
        "Bottom: a device's life in three stages. Add: right network, default password changed, recorded. Run: "
        "updates, reviews and tests. Remove: signed out, wiped, trust and references removed.",
        b, "Removal is the step most often skipped: a device you no longer own that is still signed in is an open door.")


# -------------------------------------------------------------- 08 tools
def fig_tools():
    cols = [("Get in safely", "blue", ["Tailscale", "A password manager", "Passkeys and hardware keys"]),
            ("Find out", "amber", ["Gateway IPS and honeypots", "A push service: Pushover, ntfy",
                                   "Heartbeats and uptime: updown.io", "Canary tokens"]),
            ("Get it back", "green", ["NAS snapshots, immutable", "Off-site backup, encrypted",
                                      "A backup per computer", "A UPS for a clean shutdown"]),
            ("Stay current", "purple", ["winget, Homebrew", "Pinned container images, updated on a routine",
                                        "Filtering DNS per device"]),
            ("Prove it", "grey", ["nmap from each network and from outside", "nc and curl to fire alarms",
                                  "Shodan and Censys"])]
    b = ""
    for i, (t, c, items) in enumerate(cols):
        b += header_card(20 + i * 214, 60, 204, 196, t, items, c)
    doc("09-tools.svg", 298,
        "The tools, by the job each one does",
        "Five groups. Get in safely: Tailscale, a password manager, passkeys. Find out: IPS and honeypots, a push "
        "service, heartbeats, canary tokens. Get it back: snapshots, off-site backup, per-computer backups, a UPS. "
        "Stay current: package managers, pinned images, filtering DNS. Prove it: nmap, nc and curl, Shodan.",
        b, "Free tiers cover most of this at household scale.")


# ------------------------------------------------------- 08 exceptions
def fig_exceptions():
    steps = [("Alert", "grey", "Something odd", "Note the time. Which device, which network, what did it try?"),
             ("5 minutes", "amber", "Explain it", "The client list and the flow log usually answer it"),
             ("If you can't", "red", "Contain", "Block or unplug the device. No explanation, no network"),
             ("Then", "purple", "Investigate", "What did it reach? Which accounts were used on it?"),
             ("Then", "green", "Recover", "Wipe and rebuild. Restore from before. Change the passwords"),
             ("Always", "blue", "Learn", "A rule, a test or an alarm, written into the repo")]
    b = ""
    for i, (tag, col, t, s) in enumerate(steps):
        x = 20 + i * 180
        b += card(x, 62, 160, 158, t, s, col, tint=True, tag=tag)
        if i < 5:
            b += arrow(x + 162, 141, x + 178, 141, "grey", 3)
    b += arrow(280, 220, 280, 250, "green", 2.5)
    b += rect(20, 252, 520, 40, COL["green"][1], COL["green"][0], rx=20)
    b += text(280, 277, "Explained: note it, and tune the alarm so it doesn't repeat", 13, INK, 600, "middle")
    doc("08-when-things-go-wrong.svg", 336,
        "When something goes wrong: contain first, understand second",
        "A flow of six steps. An alert arrives; spend five minutes explaining it. If it is explained, note it "
        "and tune the alarm. If not: contain the device, investigate what it reached, recover by wiping, "
        "restoring and changing passwords, and learn by writing a rule into the repo.",
        b, "Most alerts end at the green box. The rest of the row is for the ones that don't.")


# ---------------------------------------------------------- checklist
def fig_phases():
    ph = [("0", "Set up", "an evening", "grey"), ("1", "Recover", "a weekend, plus upload", "green"),
          ("2", "Know", "a weekend", "grey"), ("3", "Close the edges", "an hour or two", "blue"),
          ("4", "Detect", "a day", "amber"), ("5", "Segment", "one to two weeks", "blue"),
          ("6", "Harden", "ongoing", "blue"), ("7", "Prove", "a day", "grey"),
          ("8", "Operate", "ten minutes a week", "grey")]
    b = ""
    for i, (n, t, d, c) in enumerate(ph):
        x = 20 + i * 118
        b += rect(x, 60, 110, 108, COL[c][1], COL[c][0])
        b += f'<circle cx="{x + 55}" cy="86" r="15" fill="{COL[c][0]}"/>\n'
        b += text(x + 55, 91, n, 15, "#ffffff", 700, "middle")
        tl = wrap(t, 100, 13.5)
        for k, l in enumerate(tl):
            b += text(x + 55, 122 + k * 17, l, 13.5, INK, 700, "middle")
        dl = wrap(d, 104, 11.5)
        for k, l in enumerate(dl):
            b += text(x + 55, 122 + len(tl) * 17 + 2 + k * 14, l, 11.5, SOFT, None, "middle")
    for k, (c, label) in enumerate([("green", "recover"), ("amber", "detect"), ("blue", "prevent"),
                                    ("grey", "the project around them")]):
        lx = 20 + k * 130
        b += rect(lx, 186, 18, 14, COL[c][1], COL[c][0], rx=3, sw=1.2)
        b += text(lx + 25, 198, label, 12.5, INK)
    doc("checklist-phases.svg", 216,
        "Nine phases, in order",
        "A row of nine phases with rough durations: 0 set up, an evening; 1 recover, a weekend plus upload; "
        "2 know what you have, a weekend; 3 close the edges, an hour or two; 4 detect, a day; 5 segment, one to "
        "two weeks; 6 harden, ongoing; 7 prove, a day; 8 operate, ten minutes a week.",
        b)


if __name__ == "__main__":
    for f in (fig_risks, fig_principles, fig_matrix, fig_isolation, fig_devices, fig_workflow,
              fig_operating, fig_exceptions, fig_tools, fig_phases):
        f()

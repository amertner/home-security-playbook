# 6. Accounts: mail, the password manager and the devices that hold them

The accounts in [`01-risks.md`](01-risks.md) are the perimeter the gateway doesn't guard. Two of them unlock the rest: the mailbox that password resets go to, and the password manager. This chapter is what to set on those two, for everyone in the house, and on the phones and computers signed in to them.

It assumes the common family arrangement: one person (the admin) runs the mail service for the family's own domain and the password manager's family account, and everyone else has a mailbox and a vault in them. If each person has a separate consumer mailbox instead, there is no admin console, and everything under "The mail service" becomes part of "Each mailbox".

Settings differ by provider and plan, and the consoles change. Treat each item as a question to put to your own provider: is there a setting for this, and what is it set to now?

## Who does what

| | The admin, once, for everyone | Each person, for their own account |
| --- | --- | --- |
| **Mail** | The domain's DNS records; sign-in policy; which protocols are on; app passwords; where sign-ins may come from; forwarding out of the domain | A password from the password manager; a second factor; recovery routes; a look through sessions, filters and connected apps |
| **Password manager** | The family account, a second organiser, who recovers whom; shared vaults | A strong account password; their own emergency kit; the app and browser extension on their devices |
| **Devices** | The settings in [`05-devices.md`](05-devices.md); kids' devices | A screen lock; updates left on; telling the admin when one is lost |

The left column is worth doing first: a policy set in the console holds for a family member who never gets round to their own list.

Claude can't see most of this. It can check the domain's public DNS records from outside, and it can prepare the list and record the results, but the consoles are yours to read. Record methods, counts and dates in the repo, never a secret.

## The mail service (the admin)

**The domain**
- The registrar and DNS host are root accounts for mail too: whoever can change the MX records receives every password reset. Secure them like the mailbox itself.
- **SPF, DKIM and DMARC** published, so that others can't send as your domain. Start DMARC at `p=none` with reports going somewhere you read, find every legitimate sender in the reports (the provider, a newsletter service, a device's send-only login), then tighten to `quarantine` and `reject`. Tightening before the list is complete loses real mail.
- No catch-all address unless it's wanted, and a short list of who has which alias.

**Sign-in policy**
- A second factor **required** for every mailbox, not merely offered. Allow passkeys, hardware keys and authenticator apps; turn off SMS and email codes where the console lets you.
- A minimum password length the policy enforces (16 or more costs nothing when a password manager types it). No forced expiry: it pushes people towards patterns.
- Sign-in alerts on, going to the person and, for a child, to the admin as well.

**Protocols and app passwords**
- **POP off** for everyone. Nothing current needs it.
- **IMAP off** for anyone who uses only the provider's own apps and web mail; on per person, with the reason written down, where a mail client needs it.
- **App passwords off** for the whole organisation if the console allows. If not, list every one with its owner and its use, and revoke the rest. An app password is a full key to the mailbox over IMAP and SMTP with no second factor, and it never expires, so it is the first thing to look for and the last thing to hand out. None on a server, a NAS or a gadget ([`03-techniques.md`](03-techniques.md), "Accounts and secrets").
- Prefer mail apps that sign in through the provider's own page (OAuth) over ones that store a password.

**Where sign-ins may come from**
- Where the provider offers it, limit sign-ins and IMAP to the countries the family is actually in (Zoho calls this geofencing; business plans elsewhere have conditional access; consumer mailboxes mostly have nothing). It removes most of the world's password guessing at no daily cost.
- The trade-off is travel: someone abroad is locked out until the country is added, and only the admin can add it. Put "tell me before you travel" on the family's page, and make sure a second admin can do it when you are the one on the plane.

**Forwarding and sharing**
- Automatic forwarding to addresses outside the domain off, or reviewed: a forwarding rule is how an intruder keeps reading mail after the password is changed.
- Delegated and shared mailboxes listed, each with a reason.

**The admin role**
- Two admins, so that one locked-out account doesn't lock out the family; no more than that.
- The admin console's own sign-in has the strongest factor available, and its recovery codes are in the password manager and on paper.
- Read the admin audit log and the sign-in report in the monthly review ([`08-operating.md`](08-operating.md)).

**When someone leaves** (or a child outgrows an address): change the password, sign out all sessions, remove app passwords and forwarding, then decide between an alias on another mailbox and deletion. Other accounts still reset through that address; find them first.

## Each mailbox (each person)

Ten minutes each. Sit with the kids for theirs.

- **Password:** generated by the password manager, unique to this account, never typed anywhere else.
- **Second factor:** a passkey or hardware key if offered, otherwise an authenticator app. Two of them, so a lost phone isn't a lockout.
- **Recovery:** the recovery email and phone are current and belong to that person (or to a parent, for a child). Recovery codes are in the password manager.
- **Sessions and devices:** sign out everything not recognised or no longer owned.
- **Filters and forwarding:** read every rule. One that forwards, deletes or marks as read needs a reason you remember.
- **Connected apps:** remove any third-party app with access to mail, contacts or calendar that isn't in use.
- **App passwords:** none, or each one named.

## The password manager

**The admin**
- A **family account** rather than separate personal ones, so that an organiser can start recovery for a member who forgets their password.
- **Two organisers.** With one, the organiser's own lockout has no way back.
- A second factor on every member's account.
- **The emergency route works end to end.** A printed emergency kit and the account password are not enough if a new device also asks for a second factor, and an authenticator code stored inside the manager only helps on a device that is already signed in. Keep a hardware key, or printed recovery codes, with the kit. Then have the backup person actually sign in ([`08-operating.md`](08-operating.md), "If you're not there").
- **Shared vaults** for what the family shares (Wi-Fi, streaming, the alarm code), so that nobody sends a password by message. Kids see only the vaults they need.
- Trusted devices and browser extensions pruned in the quarterly access review.

**Each person**
- **The account password** is the one password nobody generates: long, memorable (four or five random words), used nowhere else, never typed into anything but the manager.
- **Their own emergency kit,** printed and kept where a second adult knows.
- The app on their phone and computer, unlocked by fingerprint or face, locking again after a short idle time and when the device sleeps.
- The **browser extension** in place of the browser's own password store: move saved passwords across, then turn the browser's saving off and delete what it held.
- Work through the manager's own report of reused, weak and breached passwords, mailbox and Apple, Google or Microsoft account first.
- It also holds the 2FA codes and recovery codes for their other accounts.

## The devices that hold them

A phone or computer signed in to mail and the password manager is a key to both. Platform settings are in [`05-devices.md`](05-devices.md); this is the minimum for any device that holds either.

- **Screen lock** with a passcode of six digits or more, plus fingerprint or face, and a short auto-lock. A four-digit passcode read over a shoulder, plus the phone, is the whole account.
- **Automatic updates** on, for the system and the apps.
- **Disk encryption:** on by default on phones; FileVault or BitLocker on computers.
- **Find and erase** switched on (Find My, Find My Device), and each person knows it can be done from another device.
- **Theft protection** where offered (Stolen Device Protection on iPhone), so the passcode alone can't change the account password.
- **Their own user account** on a shared computer. No family login that everyone knows.
- **No sign-in on a device you don't own:** a school, work or friend's computer. If it can't be avoided, a private window, and sign that session out from your own device afterwards.
- **Old devices** signed out and erased before they are sold or handed down ([`08-operating.md`](08-operating.md), "Removing a device"). A lost one is the same list, done at once.

A device that can no longer be updated shouldn't hold either account.

## What everyone needs to know

For the family's page, in their words. Short enough to be read.

- **Nobody needs your password or a sign-in code.** Not the bank, not the provider, not the admin. Anyone asking is the attack.
- **A sign-in prompt you didn't start: deny it,** then say so. It means someone has the password.
- **Let the password manager fill passwords in.** If it doesn't offer to on a page that looks right, the page is probably wrong. Stop and ask.
- **Say so early.** A lost phone, a link you wish you hadn't clicked, a password typed in the wrong place: an hour matters and nobody is in trouble.
- **Tell the admin before travelling abroad,** if sign-ins are limited by country.
- **Don't let anyone connect to your screen** or install a "support" tool because a caller or a pop-up says to.

## Checks

A setting in a console proves less than a refused sign-in. From a device that isn't already signed in:

| Check | Expect |
| --- | --- |
| Set up a mail client over IMAP with a mailbox's password alone | Refused |
| The same over POP | Refused |
| Sign in through a VPN exit in a country not on the list | Refused, and a sign-in alert arrives |
| Sign in to web mail with only the password | Asked for the second factor; no SMS or email fallback offered |
| Send a test message to a mail-tester service, and look up the domain's SPF, DKIM and DMARC records | All three pass and align |
| Each person signs in to the password manager on a second device, using only their kit, their password and their second factor | They get in, without the admin's help |
| The backup person does the same for the admin's account | They get in |
| Ask the password manager for its report | No reused or breached passwords on the root accounts |

Keep the results as a table in the repo, one row per account, with the date. Re-run the list quarterly with the access review, and whenever a person or a device joins or leaves.

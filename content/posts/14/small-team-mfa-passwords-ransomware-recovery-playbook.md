---
title: "Small-Team Password Policy, Phishing-Resistant MFA & Ransomware Response Playbook"
date: "2026-12-17"
lane: "14"
slug: "small-team-mfa-passwords-ransomware-recovery-playbook"
author: "AllieCat Productions"
description: "A small-team playbook: 15-character password floor, breach-list screening, phishing-resistant MFA, offline backups, and first-hour ransomware triage."
tags: ["passwords", "mfa", "ransomware", "small-team", "backups"]
draft: false
categories: ["Small-Team Security"]
review_passes: 3
---

# Small-Team Password Policy, Phishing-Resistant MFA & Ransomware Response Playbook

> *Educational checklists only -- not legal or compliance advice.*


Small teams rarely have a dedicated security staff, so the policy has to be boring, checkable, and cheap to run. This guide builds that policy from primary public standards only: NIST SP 800-63B (fourth draft) for password and MFA mechanics, and CISA's published guidance for the day-to-day steps. Every URL below returned HTTP 200 when it was checked on 2026-12-17. No invented breach statistics, no vendor pitches -- just what the standards actually say.

## Sources (primary, public)

| Source | Exact URL | Accessed |
|---|---|---|
| NIST SP 800-63B (fourth draft), Digital Identity Guidelines: Authentication and Lifecycle Management | https://pages.nist.gov/800-63-4/sp800-63b.html | 2026-12-17 |
| CISA Secure Our World: Turn On MFA | https://www.cisa.gov/secure-our-world/turn-mfa | 2026-12-17 |
| CISA Secure Our World: Use Strong Passwords | https://www.cisa.gov/secure-our-world/use-strong-passwords | 2026-12-17 |
| CISA #StopRansomware Guide (September 2023; joint CISA + MS-ISAC + NSA + FBI guidance) | https://www.cisa.gov/stopransomware/ransomware-guide | 2026-12-17 |

Scope note: both Secure Our World pages carry CISA's "Archived Content" banner at the top of the page -- "In an effort to keep CISA.gov current, the archive contains outdated information that may not reflect current policy or programs." As this guide's own editorial judgment (not a CISA instruction), treat those two archived pages as legacy guidance and prefer the #StopRansomware Guide where the two overlap. The #StopRansomware Guide is dated September 2023 and maps its recommendations to CISA's Cross-Sector Cybersecurity Performance Goals (CPGs), cited inline below. Edition note: the 15-character single-factor floor and the 8-character MFA-only floor come from the fourth draft of NIST SP 800-63B; the earlier third edition set an 8-character minimum for single-factor passwords, so older sources citing "8 characters" may be referencing that third edition. Where this guide labels an item a "practical small-team convention, not a NIST/CISA requirement", that scope applies to the four documents above.

## Quick Copy-Paste Summary / Deliverable

### One-Page Small-Team Password & MFA Policy (paste it, adapt it, sign it)

1. Password floor: 15 characters minimum for any password used as a single authentication factor; passwords used only inside an MFA process may be shorter but must be at least 8 characters. Source: NIST SP 800-63B (fourth draft), Sec. 3.1.1.2, Password Verifiers.
2. No composition rules: do not force symbol/digit/uppercase mixtures. Source: NIST SP 800-63B (fourth draft), Sec. 3.1.1.2 ("SHALL NOT impose other composition rules").
3. No calendar rotation: change a password only when there is evidence it was compromised, not on a 30/60/90-day timer. Source: NIST SP 800-63B (fourth draft), Sec. 3.1.1.2.
4. Breach-list screening: new passwords get checked against a blocklist of commonly used, expected, or compromised values; if one is hit, pick a different password. Source: NIST SP 800-63B (fourth draft), Sec. 3.1.1.2 (see also Sec. 3.1.1.1, which cross-references the blocklist requirement).
5. Length over complexity in practice: aim for 16+ characters (CISA says "At least 16 characters--longer is stronger"), built either as a random string or a passphrase of 4-7 unrelated words. Source: CISA Use Strong Passwords.
6. Unique per account, manager-held: one strong password per account, stored in a password manager; the only password people memorize is the manager's own passphrase. Source: CISA Use Strong Passwords.
7. MFA everywhere it exists: turn on MFA for every account or app that offers it -- banking, email, social, business tools. Source: CISA Turn On MFA.
8. Phishing-resistant MFA for the crown jewels: phishing-resistant MFA for all services, particularly email, VPNs, and accounts that access critical systems. Source: CISA #StopRansomware Guide (CPG 2.H).
9. Admin surfaces get keys: FIDO2/WebAuthn hardware keys (or platform authenticators) for email and every admin console; app-based OTP as the fallback where a service cannot do keys. Source: NIST SP 800-63B (fourth draft), Sec. 3.2.5 and AAL2 requirements; fallback framing is a practical small-team convention, not a NIST/CISA requirement.
10. Account hygiene: change default admin usernames and passwords; keep admin accounts separate from day-to-day user accounts; enforce lockout after a set number of failed logins and log login attempts. Source: CISA #StopRansomware Guide (CPG 2.A, 2.E, 2.G).

### First-Hour Ransomware Triage Checklist (CISA #StopRansomware Guide, Part 2)

CISA says to move through the first three steps in sequence. Run this drill before you need it -- a rehearsed sequence beats a panicked one (the rehearsal cadence is a practical small-team convention, not a NIST/CISA requirement).

1. Determine which systems were impacted, and immediately isolate them. If several systems or subnets appear impacted, take the network offline at the switch level; if that is not possible, unplug the affected devices or drop them off Wi-Fi.
2. Prioritize isolating the critical systems that daily operations depend on.
3. For cloud resources, snapshot volumes to get a point-in-time copy for later forensic review.
4. Communicate out of band (phone calls, not the impacted network) so the actors do not realize they have been detected and widen the damage before containment.
5. Power down devices only if you cannot disconnect them from the network -- note this costs you volatile memory artifacts, so prefer disconnection first.
6. Triage impacted systems for restoration: identify and prioritize critical systems for rebuild on a clean network, using a predefined critical-asset list (health and safety, revenue generation, or other critical services).
7. Examine antivirus, EDR, IDS, and logs to find earlier-stage malware; look for precursor "dropper" malware such as Bumblebee, Dridex, Emotet, QakBot, or Anchor.
8. Threat hunt for: newly created AD accounts or escalated privileges, anomalous VPN logins, misuse of bcdedit.exe, fsutil.exe, vssadmin.exe, wbadmin.exe, or wmic.exe (shadowcopy/shadowstorage), Cobalt Strike indicators, unexpected RMM software, unexpected PowerShell execution, Mimikatz/NTDSutil credential dumping, and abnormal outbound data flows.
9. Report and notify: follow your incident response plan, keep leadership updated, and report to CISA (cisa.gov/report), your local FBI field office, the FBI Internet Crime Complaint Center (ic3.gov), or your local U.S. Secret Service field office.
10. Contain and eradicate: kill or disable known ransomware binaries, identify the systems and accounts involved in the initial breach (mass credential exfiltration is common), disable VPN/remote access/SSO resources if needed, then rebuild from pre-configured golden images or infrastructure-as-code templates.
11. Reset passwords for all affected systems once the environment is cleaned and rebuilt, and update customer-managed encryption keys as needed. Source: CISA #StopRansomware Guide.
12. Recover: reconnect systems and restore data from offline, encrypted backups based on critical-service priority; make sure clean systems added to a recovery VLAN stay clean; document lessons learned and share indicators with CISA or your sector ISAC.

## Exact Configuration / Step-by-Step Walkthrough

### NIST/CISA Baseline Table

| Area | Documented baseline | Source |
|---|---|---|
| Single-factor password minimum | 15 characters (SHALL); MFA-only passwords may be shorter but at least 8 characters (SHALL) | NIST SP 800-63B (fourth draft), Sec. 3.1.1.2 |
| Maximum password length | Permit at least 64 characters (SHOULD) | NIST SP 800-63B (fourth draft), Sec. 3.1.1.2 |
| Composition rules | No mandatory character-type mixtures (SHALL NOT impose) | NIST SP 800-63B (fourth draft), Sec. 3.1.1.2 |
| Periodic rotation | No calendar-based forced changes; force a change only on evidence of compromise | NIST SP 800-63B (fourth draft), Sec. 3.1.1.2 |
| Breached-password screening | Blocklist of commonly used, expected, or compromised values; rejected passwords must be replaced | NIST SP 800-63B (fourth draft), Sec. 3.1.1.2 (see also Sec. 3.1.1.1) |
| Character acceptance | Accept all printing ASCII plus space (SHOULD); Unicode accepted with each code point counted as one character (SHOULD) | NIST SP 800-63B (fourth draft), Sec. 3.1.1.2 |
| Password hints | No hints accessible to an unauthenticated claimant (SHALL NOT permit) | NIST SP 800-63B (fourth draft), Sec. 3.1.1.2 |
| MFA coverage | Enable MFA on every account or app that offers it | CISA Turn On MFA |
| Phishing-resistant MFA | Required for all services, particularly email, VPNs, and critical-system accounts (CPG 2.H); verifiers SHALL offer at least one phishing-resistant option at AAL2 | CISA #StopRansomware Guide; NIST SP 800-63B (fourth draft), Sec. 3.2.5 |
| Phishing-resistance mechanics | Passwords, OTP, out-of-band, and look-up secrets are each labeled "not phishing-resistant"; phishing resistance requires single- or multi-factor cryptographic authentication | NIST SP 800-63B (fourth draft), Sec. 3.1 (authenticator types) and Sec. 3.2.5 |
| Password strength in practice | Long (at least 16 characters), random (string or 4-7-word passphrase), unique per account; password manager recommended | CISA Use Strong Passwords |
| Remote access | Do not expose RDP on the web; MFA on all VPN connections; if MFA is not implemented, teleworkers use passwords of 15 or more characters | CISA #StopRansomware Guide |
| Backups | Offline, encrypted backups of critical data; regularly test availability and integrity; golden images of critical systems; incident response plan with a hard copy and an offline version | CISA #StopRansomware Guide (CPG 2.R, 2.O, 2.S) |

### Documented guidance vs. practical convention

Documented (NIST/CISA, quoted or paraphrased from the four sources above): the 15/8-character floors, the 64-character maximum, no composition rules, no calendar rotation, breach-list screening, MFA on every offering service, phishing-resistant MFA for email/VPN/critical systems, offline encrypted backups with regular restore testing, RDP/VPN handling, and the first-hour triage sequence.

Practical small-team conventions (not NIST/CISA requirements): quarterly re-audit of the full policy and baseline table (the quarterly account audit itself is CISA guidance -- see step 5); SMS codes treated as a weak fallback acceptable only where keys are unsupported; recovery codes printed and stored offline per account; running the first-hour drill twice a year; naming conventions for golden images. These are ops habits layered on top of the standards -- adopt or drop them based on team size.

### Step-by-step: stand up the policy in five moves

1. Set the password floor and screening. Require 15 characters for single-factor logins (8 minimum inside MFA flows; NIST SP 800-63B fourth-draft floors), allow 64+, accept spaces, drop composition rules, and screen new passwords against a breached-password blocklist. Deploy a password manager for everyone.
2. Enroll MFA. Turn on MFA for every service that supports it. Issue FIDO2/WebAuthn keys for email and every admin surface; fall back to authenticator-app OTP only where a service cannot do keys.
3. Stand up backups. Keep at least one copy offline and encrypted, test the restore regularly, and maintain golden images of critical systems so a rebuild is fast.
4. Wire the incident path. Keep a one-page incident response plan with a hard copy and an offline version, a phone tree for out-of-band communication during an incident, and the CISA/FBI/IC3 reporting paths bookmarked.
5. Audit on a cadence. Re-check accounts quarterly (the CISA #StopRansomware Guide recommends auditing user and admin accounts for inactive or unauthorized accounts quarterly), re-run the first-hour drill, and re-test the backup restore.

## Common Failure Modes & Practical Fixes

| Failure mode | Why it bites | Practical fix | Source |
|---|---|---|---|
| Mandatory 90-day rotation | Calendar pressure drives predictable patterns (Password1, Password2...) and paper notes; NIST says periodic changes are not required and should only be forced on evidence of compromise | Drop calendar rotation; change passwords only on compromise evidence; enforce the 15-character floor plus the password manager so long secrets stay usable | This guide (NIST SP 800-63B (fourth draft), Sec. 3.1.1.2) |
| SMS-only MFA | NIST labels out-of-band authentication and OTP "not phishing-resistant"; SMS rides on the phone network and is exposed to SIM-swap and real-time phishing relays | Put FIDO2/WebAuthn keys on email and admin surfaces; keep app OTP as the fallback where keys are unsupported | This guide (NIST SP 800-63B fourth draft; CISA Turn On MFA) |
| Online-only backups | Ransomware variants hunt for accessible backups and delete or encrypt them to force a ransom; a backup that lives on the same always-on network as the endpoints dies with them | Keep at least one copy offline and encrypted; use delete protection/object lock or immutable storage where supported (with the caveats CISA notes); test the restore regularly | This guide (CISA #StopRansomware Guide) |
| Unprinted 2FA recovery codes | Recovery codes exist only on-screen at enrollment; lose the phone or the authenticator and the account is locked out mid-incident | Print recovery codes or store them in the team password manager entry per account; verify one login with them at enrollment time. For the password manager's own account, keep its 2FA recovery codes offline or printed too -- never solely inside that same manager -- and do the same for the primary email/IdP that gates the manager | This guide (practical convention layered on CISA MFA steps) |
| RDP exposed to the web with no MFA | Threat actors gain initial access through exposed, poorly secured remote services, then traverse the network with the native RDP client | Do not expose RDP publicly; where it must be exposed, apply compensating controls, enforce MFA, account lockout, and log login attempts | This guide (CISA #StopRansomware Guide) |
| Default or shared admin logins | Default admin usernames and passwords are the first thing attackers try; shared accounts erase who did what | Change default admin usernames and passwords; separate admin accounts from day-to-day user accounts; audit AD for excessive privileges | This guide (CISA #StopRansomware Guide, CPG 2.A/2.E) |

## Downloadable Kit / Next Steps

- Copy the one-page policy and the first-hour triage checklist into your team wiki as the standing reference; date-stamp each revision.
- CISA offers no-cost help worth using: vulnerability scanning and assessments (cisa.gov/cyber-resource-hub), tabletop exercise packages, and the CSET Ransomware Readiness Assessment (RRA) for a tiered self-check of ransomware readiness.
- Reporting paths for an incident: cisa.gov/report, the FBI field office locator, and ic3.gov.
- Re-run the whole baseline table as an audit once per quarter (cadence is a practical small-team convention, not a NIST/CISA requirement) and record what changed.

*Published by AllieCat Productions (online digital publishing & tools).*

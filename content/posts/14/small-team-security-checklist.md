---
title: "Small-Team Security Baseline Checklist: MFA, Passkeys, Backups & Patching (Zero-Fluff Setup)"
date: "2026-12-16"
lane: "14"
slug: "small-team-security-checklist"
author: "AllieCat Productions"
description: "A zero-fluff small-team security baseline: a 10-item onboarding audit table, 3-2-1 backup rules, phishing-resistant MFA, and a patching cadence."
tags: ["security", "mfa", "passkeys", "backups", "small-team"]
draft: false
categories: ["Small-Team Security"]
review_passes: 3
---

# Small-Team Security Baseline Checklist: MFA, Passkeys, Backups & Patching (Zero-Fluff Setup)

> *Educational checklists only — not legal or compliance advice.*

Small teams usually have no dedicated security staff, so the baseline has to be boring, checkable, and cheap to run. This guide builds that baseline from primary public standards only: NIST SP 800-63B for password and MFA mechanics, and CISA's published guidance for the day-to-day steps. No invented breach statistics, no vendor pitches — just what the standards actually say, with URLs and access dates.

## Sources (primary, public)

| Source | Exact URL | Accessed |
|---|---|---|
| NIST SP 800-63B (Digital Identity Guidelines: Authentication and Lifecycle Management) | https://pages.nist.gov/800-63-3/sp800-63b.html | 2026-12-16 |
| CISA Cybersecurity Awareness Month (successor page for the old "Secure Our World" campaign path; `https://www.cisa.gov/secure-our-world` redirects here as of 2026-12-16) | https://www.cisa.gov/cybersecurity-awareness-month | 2026-12-16 |
| CISA Stop Ransomware | https://www.cisa.gov/stopransomware | 2026-12-16 |
| CISA Stop Ransomware — Ransomware Guide (backup practices, quoted verbatim below) | https://www.cisa.gov/stopransomware/ransomware-guide | 2026-12-16 |
| CISA "Protecting Against Ransomware" (US-CERT security tip page) | https://www.cisa.gov/news-events/news/protecting-against-ransomware | 2026-12-16 |

*Scope note: where this guide labels a cadence a "team convention, not a literal NIST/CISA mandate" or notes "3-2-1" is not a CISA term, that scope applies to the five NIST/CISA documents cited above (accessed 2026-12-16).*

## Quick Copy-Paste Summary / Deliverable

The 10-item team onboarding/audit checklist. Run it once when a teammate joins, then re-run it quarterly as an audit. (The quarterly re-run cadence is a practical team convention, not a literal NIST/CISA mandate.)

| # | Item | What "done" looks like | Source |
|---|---|---|---|
| 1 | Unique account per person, no shared logins | Every teammate authenticates as themselves; admin actions trace to one named account | NIST SP 800-63B (per-subscriber authentication model) |
| 2 | Minimum password length enforced | Verifier requires at least 8 characters for subscriber-chosen secrets; passphrases encouraged | NIST SP 800-63B §5.1.1.1 |
| 3 | Password manager standardized | One manager for the whole team; no secrets in spreadsheets or chat | CISA Cybersecurity Awareness Month (core step) |
| 4 | Breach-list screening on new passwords | New memorized secrets checked against a blacklist of compromised values; rejected if listed | NIST SP 800-63B §5.1.1.1 |
| 5 | No forced arbitrary rotation | Passwords changed only on evidence of compromise, not on a calendar timer | NIST SP 800-63B §5.1.1.2 |
| 6 | MFA on every service that supports it | Multifactor authentication enabled everywhere, paired with the password manager | CISA Cybersecurity Awareness Month (core step) |
| 7 | Phishing-resistant MFA for email and admin | FIDO2/WebAuthn hardware keys or platform authenticators bound to the relying party | NIST SP 800-63B §5.2.5 (verifier impersonation resistance) and §5.2.8 (replay resistance) — two distinct requirements, kept separate below; do not collapse them into "AAL2 = phishing-resistant" |
| 8 | 3-2-1 backups exist | Three copies, two media types, one offsite; at least one copy offline and encrypted. "3-2-1" is a widely used industry backup pattern, not a CISA term; CISA Stop Ransomware backs the substance: "Maintain offline, encrypted backups of critical data" (Ransomware Guide, verbatim) | CISA Stop Ransomware Ransomware Guide |
| 9 | Backups restore-tested | A restore is actually run and timed, not assumed | CISA Stop Ransomware Ransomware Guide ("regularly test the availability and integrity of backups"; "Test backup procedures on a regular basis" — verbatim) |
| 10 | Patching, logging, reporting, IR plan wired | Auto-updates on; logs enabled; a phishing report path exists; a one-page incident response plan is on file | CISA Cybersecurity Awareness Month (core + additional steps) |

## Exact Configuration / Step-by-Step Walkthrough

### Decision table: 3-2-1 backups and phishing-resistant MFA

"3-2-1" below is the widely used industry backup pattern (three copies, two media types, one offsite); the offline + encrypted + regularly-tested requirements come from CISA Stop Ransomware.

| Decision point | Option A | Option B | Pick when | Source |
|---|---|---|---|---|
| Copy #1 location | Primary machine's local disk | Network-attached storage on the LAN | You want zero extra setup; accept that one machine failure loses this copy | CISA Stop Ransomware |
| Copy #2 media | External USB drive kept disconnected | Second NAS or a different cloud bucket | You want media diversity (the "2" in the 3-2-1 industry pattern); offline drive also helps against ransomware | CISA Stop Ransomware (offline, encrypted backups) |
| Copy #3 location | Offsite cloud storage | Rotating offline encrypted drive kept off-premises | You need a copy that survives a site-level event; CISA emphasizes offline + encrypted | CISA Stop Ransomware |
| Email MFA factor | SMS one-time codes | FIDO2/WebAuthn key (hardware or platform) | Pick the key: it binds cryptographically to the relying party, so a fake login page cannot replay it. Two distinct NIST properties: §5.2.5 verifier impersonation resistance and §5.2.8 replay resistance — keep them separate, do not collapse into "AAL2 = phishing-resistant" | NIST SP 800-63B §5.2.5, §5.2.8 |
| Admin/console MFA factor | App-based OTP | Hardware security key | Pick the hardware key for AAL2-style high assurance; OTP is acceptable fallback where keys are unsupported. AAL2 requires two different factors with at least one replay resistant (§5.2.8); verifier impersonation resistance (§5.2.5) is a separate requirement — do not treat AAL2 replay resistance as a synonym for phishing resistance | NIST SP 800-63B (AAL2: two different factors, at least one replay resistant) |
| Password minimum | 8 characters (NIST floor) | 12+ character passphrase | Both meet the standard; passphrases are easier to remember and screen cleanly against breach lists | NIST SP 800-63B §5.1.1.1, §5.1.1.2 |
| Rotation policy | Force change every 30/60/90 days | Change only on evidence of compromise | NIST says do not force arbitrary periodic changes; force a change when compromise is evidenced | NIST SP 800-63B §5.1.1.2 |
| Paste in password fields | Disable paste | Allow paste | Allow it: paste support lets people use password-manager-generated secrets | NIST SP 800-63B §5.1.1.2 |

### Step-by-step: stand up the baseline in five moves

1. **Identity first.** Create one unique account per teammate. Turn on breach-list screening for new passwords. Set the minimum to 8 characters (or more) and allow 64+. Accept spaces and Unicode. Drop calendar-based rotation; force a change only when there is evidence of compromise.
2. **MFA second.** Enroll FIDO2/WebAuthn keys for email and every admin surface. Where a service cannot do keys, fall back to an authenticator app, never to SMS alone for admin access (a practical team convention, not a literal NIST/CISA mandate).
3. **Backups third.** Stand up three copies across two media types, one offsite — the "3-2-1" industry backup pattern. Keep at least one copy offline and encrypted (CISA Stop Ransomware). Schedule a quarterly restore test and record the result (quarterly cadence is a practical team convention, not a literal NIST/CISA mandate).
4. **Patching fourth.** Enable automatic updates for the OS and the handful of apps the team actually lives in. Assign one person to review pending updates monthly (monthly cadence is a practical team convention, not a literal NIST/CISA mandate).
5. **Wiring last.** Turn on logging. Create a one-click phishing report path (a report alias or button). Write the one-page incident response plan: who decides, who communicates, where the offline backup key lives.

## Common Failure Modes & Practical Fixes

| Symptom | Practical fix | Source |
|---|---|---|
| Everyone shares one admin login | Split into per-person accounts plus a separate named admin account | NIST SP 800-63B (per-subscriber model); CISA Cybersecurity Awareness Month |
| Users append a number to passwords every month because rotation is forced | Drop arbitrary rotation; force change only on evidence of compromise | NIST SP 800-63B §5.1.1.2 |
| SMS codes are the only MFA on email and admin | Move email and admin to FIDO2/WebAuthn keys bound to the relying party | NIST SP 800-63B §5.2.5, §5.2.8 |
| Backups sit on the same NAS as production | Add an offsite copy and keep at least one copy offline and encrypted | CISA Stop Ransomware |
| Backups have never been restored | Run a quarterly restore test and time it (quarterly cadence is a practical team convention, not a literal NIST/CISA mandate) | CISA Stop Ransomware |
| Updates are "pending" for months | Enable auto-updates; assign a monthly patch review (monthly cadence is a practical team convention, not a literal NIST/CISA mandate) | CISA Cybersecurity Awareness Month; CISA Stop Ransomware |
| Password policy blocks paste or symbols | Allow paste, accept 64+ characters, accept spaces and Unicode | NIST SP 800-63B §5.1.1.2 |
| Phishing emails get ignored | Create a one-click report path and log submissions | CISA Cybersecurity Awareness Month |

*Published by AllieCat Productions (online digital publishing & tools).*

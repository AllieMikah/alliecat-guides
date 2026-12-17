---
title: "3-2-1 Backup Verification & Restore-Drill Checklist: Quarterly Tests for Small Teams"
date: "2026-12-16"
lane: "14"
slug: "backup-restore-drill-checklist"
author: "AllieCat Productions"
description: "Quarterly 4-class restore-drill checklist for small teams: pass/fail criteria, RTO and RPO measurement, sha256sum and Get-FileHash integrity checks."
tags: ["backups", "restore-drill", "3-2-1", "disaster-recovery", "small-team"]
draft: false
categories: ["Small-Team Security"]
review_passes: 3
---

# 3-2-1 Backup Verification & Restore-Drill Checklist: Quarterly Tests for Small Teams

> *Educational checklists only -- not legal or compliance advice.*

Small teams do not usually fail at backups because they never make copies. They fail because nobody restores one until the day it matters. CISA's Ransomware Guide says it plainly: "Test backup procedures on a regular basis," and "Maintain offline, encrypted backups of critical data, and regularly test the availability and integrity of backups in a disaster recovery scenario." This guide turns that instruction into one quarterly drill you can copy-paste and run, with checksum checks and measured RTO/RPO numbers instead of vibes.

## Sources (primary, public)

| Source | Exact URL | Accessed |
|---|---|---|
| CISA Stop Ransomware (campaign hub) | https://www.cisa.gov/stopransomware | 2026-12-16 |
| CISA Ransomware Guide (backup practices quoted below) | https://www.cisa.gov/stopransomware/ransomware-guide | 2026-12-16 |
| NIST SP 800-34 Rev. 1, Contingency Planning Guide for Federal Information Systems (landing page) | https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final | 2026-12-16 |
| NIST SP 800-34 Rev. 1 (full PDF) | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-34r1.pdf | 2026-12-16 |

All four URLs returned HTTP 200 on 2026-12-16. In the CISA Ransomware Guide, the bracketed "[CPG ...]" tags refer to CISA's Cross-Sector Cybersecurity Performance Goals (CPGs) -- a minimum set of practices developed by CISA and NIST -- and the guide's backup recommendation carries the tag [CPG 2.R]. NIST SP 800-34 Rev. 1 is a separate document: the federal Contingency Planning Guide for Federal Information Systems, cited here on its own merits for contingency planning and testing guidance.

*Scope note:* CISA says "regularly" and NIST SP 800-34 Rev. 1 frames contingency planning and testing generally. The specific quarterly cadence, the 4-class drill split, and the "3-2-1-1-0" naming used below are practical operations conventions for small teams, not compliance requirements written into those documents.

## Quick Copy-Paste Summary / Deliverable

The quarterly restore drill. Run one class per quarter minimum (or one class per session if time is tight). Time every restore; the numbers below turn a drill into measured RTO/RPO instead of opinions.

| Class | What you restore | Pass criteria | Fail criteria | RTO measurement | RPO measurement | Checksum check |
|---|---|---|---|---|---|---|
| Database dump | Latest dump restored into a scratch instance | Dump restores clean; row counts match the pre-dump snapshot within tolerance | Restore errors, truncation, or schema mismatch | Elapsed time from drill start to the scratch instance serving queries | Timestamp gap between the dump artifact and the newest production write | sha256sum of the dump vs the manifest recorded at backup time |
| Config/secrets vault | Config files plus the secrets vault | Vault unlocks, every secret decrypts, services start with restored config | Vault opens but keys fail, or services refuse to start | Elapsed time from vault unlock to all services healthy | Gap between the config backup and the latest config change | Get-FileHash -Algorithm SHA256 vs manifest |
| File archive | A sampled file tree (e.g. acme-docs) | Sampled files restore byte-identical; permissions intact | Missing files, zero-byte files, or permission loss | Elapsed time to restore the sampled subset, then the full archive | Age of the oldest restored file vs the expected latest version | sha256sum per file vs manifest |
| Offsite cold copy | Pull from offsite/cloud storage, restore onto a clean host | Copy downloads intact and restores with zero LAN dependency | Copy unreachable, corrupt, or only reachable from the same LAN | Full pull plus restore elapsed time | Age of the offsite copy vs production | Get-FileHash or sha256sum vs manifest, checked before and after transfer |

Checksum commands, copy-paste:

Linux:

```bash
sha256sum /tmp/restore-drill/acmedocs.sql.gz > acmedocs.sha256
sha256sum -c acmedocs.sha256
```

macOS:

```bash
shasum -a 256 /tmp/restore-drill/acmedocs.sql.gz
```

Windows PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 C:\drills\acmedocs.sql.gz
```

Generic dump example (swap in your real engine):

```bash
pg_dump acmedocs > /tmp/restore-drill/acmedocs.sql
```

## Exact Configuration / Step-by-Step Walkthrough

### How to measure RTO and RPO in the drill

1. RTO: record the drill start time and the moment the restored system is actually usable. Elapsed time is the measured RTO for that class. Compare it against the RTO your team claims in its plan. If the drill exceeds the claim, the plan is wrong -- fix the claim or the pipeline, not the stopwatch.
2. RPO: record the timestamp embedded in the backup artifact (dump header, archive entry time, manifest line) and the timestamp of the newest production change before the drill. The gap between them is your measured RPO exposure -- the most you could lose if the incident happened at drill time.

### The 3-2-1-1-0 backup layers

| Number | Layer | Generic example | How you verify it |
|---|---|---|---|
| 3 copies | At least three copies of anything you cannot recreate | live acme-docs tree, a local copy, a cloud copy | Quarterly inventory count checked against the asset list |
| 2 media | Two different media types so one failure domain does not take everything | laptop disk, NAS, cloud object storage | Confirm no two copies share the same physical failure domain |
| 1 offsite | One copy physically offsite | cloud bucket in a different region | Offsite pull exercised in the quarterly drill |
| 1 immutable/offline | One copy ransomware cannot touch | WORM bucket or air-gapped external drive | Offline restore tested; drive unplugged when not in use |
| 0 errors | Zero errors after verification | checksum manifests match on every restore | sha256sum -c or Get-FileHash compared against the manifest |

*Convention note:* "3-2-1" and "3-2-1-1-0" are practitioner mnemonics. The CISA and NIST documents above describe the same ideas -- multiple copies, offline and encrypted backups, tested restoration -- without using these exact labels.

### One quarter, run sheet

1. Pick a date and a named owner. Put it on the calendar.
2. Rotate the class: Q1 database dump, Q2 config/secrets vault, Q3 file archive, Q4 offsite cold copy.
3. Before restoring, compare artifact timestamps against production writes so you grade the drill on current data, not a stale snapshot.
4. Restore into a clean location (/tmp/restore-drill/ on Linux, a scratch VM on Windows).
5. Checksum everything against the manifest recorded at backup time.
6. Measure and log RTO and RPO per class. A drill with no numbers is a rehearsal, not a test.
7. Fix what failed before the next quarter, then re-run that class.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Backups only get tested during a real disaster | Calendar the quarterly drill with a named owner; run at least one class per quarter | This guide |
| No checksum manifest recorded at backup time | Write a manifest file next to every backup; compare on every restore | This guide |
| "Offsite" copy is actually on the same LAN | Test the offsite pull from a machine with the LAN unplugged; keep one cloud or air-gapped copy | This guide |
| Ransomware deletes or encrypts reachable backups | Keep one offline or immutable copy; CISA notes many ransomware variants delete or encrypt accessible backups | CISA Ransomware Guide |
| RTO/RPO claimed but never measured | Stopwatch every drill; log elapsed restore time and the data-age gap | This guide |
| Secrets restore but are expired or rotated | Test vault unlock plus one real service login during the drill | This guide |
| All cloud-to-cloud backups sit under one vendor | CISA suggests considering a multi-cloud solution to avoid vendor lock-in | CISA Ransomware Guide |
| Drill graded on a stale snapshot nobody noticed | Compare artifact timestamps against production writes before scoring | This guide |

*Published by AllieCat Productions (online digital publishing & tools).*

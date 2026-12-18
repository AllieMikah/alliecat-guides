---
title: "Anki Syncing Guide: AnkiWeb Sync, Conflicts, Media & Self-Hosted Sync Server"
date: "2026-12-18"
lane: "17"
slug: "anki-self-hosted-sync-server-syncing-conflicts-setup-guide"
author: "AllieCat Productions"
description: "Copy-paste Anki sync guide: initial upload vs download, conflict merging, media sync, and the self-hosted sync server with env vars and HTTPS."
tags: ["anki", "sync", "self-hosted", "conflict-resolution", "media-sync"]
draft: false
categories: ["Study Systems"]
review_passes: 3
---

# Anki Syncing Guide: AnkiWeb Sync, Conflicts, Media & Self-Hosted Sync Server

Everything below comes from the official Anki manual: the "Syncing with AnkiWeb" page and the "Self-Hosted Sync Server" page, both fetched 2026-12-18. Quoted sentences are the manual's documented behavior, verbatim. Anything called out as a convention is practical usage the manual does not spell out in those words.

## Quick Copy-Paste Summary

| Item | Fact |
|---|---|
| Manual sync | Click the sync button (top right on the main screen) or press Y |
| First sync | Anki asks Upload or Download; different cards on both sides means manual merging work |
| Automatic sync | Syncs each time the collection is closed or opened; can be disabled in preferences |
| Button color | Blue when a normal sync is required, red when a full sync is required |
| Media edits | Edits to existing files are not noticed; add, remove or replace a file to trigger sync |
| Server users | SYNC_USER1 must be set; SYNC_USER2, SYNC_USER3... optional for more accounts |
| Server storage | Defaults to ~/.syncserver; change with the SYNC_BASE env var |
| Bind address | SYNC_HOST and SYNC_PORT change what the server binds to |
| Upload limit | Standard AnkiWeb limit applies by default; MAX_SYNC_PAYLOAD_MEGS above 100 raises it |

## How AnkiWeb Sync Works

To start syncing, click the sync button (the top right one on the main screen) or press Y on your keyboard, then enter your AnkiWeb ID and password.

On the first sync, Anki asks you to upload or download:

- Cards on your computer, AnkiWeb empty: choose **Upload**.
- Cards on AnkiWeb, computer empty: choose **Download** to replace the empty local collection.
- Different cards on both devices: "more work is required to avoid losing data" -- see the merging steps below.

"Once the initial one-way sync is completed, Anki will be able to merge changes from multiple locations with a few exceptions."

Multiple profiles on one machine each need their own AnkiWeb account. "If you attempt to synchronize multiple profiles with a single AnkiWeb account, you will lose data."

Once syncing is enabled, Anki syncs automatically each time your collection is closed or opened. Manual-only syncing is available by disabling automatic syncing in preferences. The sync button turns blue when a normal sync is required and red when a full sync is required.

## Media Syncing

"Anki will synchronize any sounds and images used by your notes." Anki notices when media has been added, removed or replaced in your media folder, "but will not notice if you have made edits to existing files. To get your edits synced, you need to add, remove or replace a file as well."

One-way syncs (where you are prompted to upload or download) have no influence over how media syncs -- "media changes are always merged."

Deletions only sync to other devices if they are made after media is fully in sync. If you delete files before your device is fully in sync, and the deleted files are already on AnkiWeb, they will be downloaded the next time you sync.

To restore accidentally deleted media: open the preferences and log out. The next time you sync, Anki will restore any deleted files, if they are available.

## Conflicts & Merging

Under normal circumstances, reviews and note edits merge: "If the same card has been reviewed in two different locations, both reviews will be marked in the revision history, and the card will be kept in the state it was when it was most recently answered."

Changes Anki cannot merge mainly relate to note format: things like adding a new field, or removing a card template. Anki warns you and offers to abort; if you continue, you are asked at the next sync whether to keep the local copy or the AnkiWeb copy.

If problems are detected while syncing, Anki forces a one-way sync:

- **Upload**: local content is sent to AnkiWeb; sync your other devices and choose **Download** to grab a copy.
- **Download**: replaces any local changes with the data on AnkiWeb.

"Once all devices are in sync, future syncs will return to the normal behaviour of merging changes from both ends."

### Manual merge procedure (two devices with different content)

1. Take a backup on each device/profile: use **File > Export** ("all decks" with scheduling information and media files included). On AnkiMobile, the Add/Export button on the decks list screen exports all decks with media.
2. If one device is mobile, synchronize it first; on a conflict, choose **Upload** to overwrite AnkiWeb with the mobile device's data. If both are on the computer, synchronize the profile with the most decks first.
3. On the other device/profile, cancel the upload/download popup, then click the cog icon next to the first deck and choose **Export** (scheduling information and media included). Repeat for each top-level deck, saving each `.apkg`.
4. Click the sync button and choose **Download** to overwrite local content with the other device's content.
5. Use **File > Import** to import the exported `.apkg` files, merging everything into one place.

## Self-Hosted Sync Server

Things to be aware of, per the manual:

- It is an advanced feature; "the expectation is you can resolve any setup/network/firewall issues you run into yourself, and use of this is entirely at your own risk."
- "Newer clients may depend on changes to the sync protocol, so syncing may stop working if you update your Anki clients without also updating the server."
- Third-party sync servers are not recommended because they tend to lag behind sync protocol changes.
- Messages inside Anki still use the term "AnkiWeb" even with a custom server configured (e.g. "Cannot connect to AnkiWeb" when your server is down).

### Install options

The sync server is bundled with the desktop version of Anki as of version 2.1.57+:

```cmd
set SYNC_USER1=user:pass
"\Program Files\anki\anki-console" --syncserver
```

macOS (Terminal.app):

```bash
SYNC_USER1=user:pass /Applications/Anki.app/Contents/MacOS/anki --syncserver
```

Replace 'anki' with 'launcher' for versions 25.07 to 25.09.4 -- this applies to the macOS bundle binary above, i.e. run /Applications/Anki.app/Contents/MacOS/launcher instead.

Or on Linux:

```bash
SYNC_USER1=user:pass anki --syncserver
```

A standalone server without the GUI dependencies (Python 3.9+ required):

```bash
python3 -m venv ~/syncserver
~/syncserver/bin/pip install anki
SYNC_USER1=user:pass ~/syncserver/bin/python -m anki.syncserver
```

A Rust implementation is available from Anki 2.1.66+ (protoc must be installed):

```bash
cargo install --locked --git https://github.com/ankitects/anki.git --tag 25.02.5 anki-sync-server
SYNC_USER1=user:pass anki-sync-server
```

Replace the tag with whatever the latest Anki version is. A user-contributed Dockerfile also exists in the Anki repository under docs/syncserver.

### Users, passwords, storage, binding

"`SYNC_USER1` declares the first user and password, and must be set. You can optionally declare `SYNC_USER2`, `SYNC_USER3` and so on, if you wish to set up multiple accounts."

For hashed passwords, set `PASSWORDS_HASHED` to 1 (or any other value); SYNC_USER variables then use username:password_hash format, where the hash is in PHC Format.

Storage: the server stores a copy of your collection and media, by default in `~/.syncserver`; "you can change this by defining a `SYNC_BASE` environment variable." Two hard rules: it "must not be the same location as your normal Anki data folder, as the server and client must store separate copies", and "You must sync your data to the server, not manually copy files into the server folder."

"The server listens on an unencrypted HTTP connection, so it's not a good idea to expose it directly to the internet." Either restrict usage to your local network, or put encryption in front: a VPN such as Tailscale, or a HTTPS reverse proxy. "You can define `SYNC_HOST` and `SYNC_PORT` to change the host and port that the server binds to."

### Client setup

Point each Anki client at the server address in the preferences, e.g. `http://sync.example.com:8080/`. Put your user credential in the **AnkiWeb account** section of the preferences: the username and password values you configured in `SYNC_USER1` (for example `user:pass`), not the literal variable name.

On AnkiMobile, if you cannot connect to a server on your local network, go into iOS settings, locate Anki near the bottom, and toggle "Allow Anki to access local network" off and then on again.

Older desktop clients required separate endpoints: `SYNC_ENDPOINT` (e.g. `http://sync.example.com:8080/sync/`) and `SYNC_ENDPOINT_MEDIA` (e.g. `http://sync.example.com:8080/msync/`). AnkiDroid clients before 2.16 require separate configuration for the two endpoints.

### Reverse proxies & HTTPS

When a reverse proxy provides HTTPS and binds to a subpath (e.g. `http://example.com/custom/` -> `http://localhost:8080/`), "you must make sure to include a trailing slash when configuring Anki. If you put `http://example.com/custom` instead, it will not work."

With Caddy, increase the http read buffer size to avoid connection problems when downloading media files:

```caddyfile
reverse_proxy http://127.0.0.1:8080 {
  transport http {
    read_buffer 512k
  }
}
```

On iOS, TLS 1.3 is not supported, so your reverse proxy needs TLS 1.2 enabled, or you will get "error code -9836".

Upload limits: "The standard AnkiWeb limit on uploads is applied by default. You can optionally set `MAX_SYNC_PAYLOAD_MEGS` to something greater than 100 if you wish to increase the limit." If you use a reverse proxy, you may need to adjust the limit there as well.

## Common Failure Modes & Practical Fixes

| Symptom | Cause | Fix |
|---|---|---|
| "Cannot connect to AnkiWeb" on a custom server | In-app messages say "AnkiWeb" even with a custom server configured | The server is down or unreachable; check host/port and firewall |
| Media edits never sync | Edits to existing files are not noticed | Add, remove or replace the file to trigger the sync |
| Deleted files reappear | Deletions only sync after media is fully in sync | Re-delete once media is fully synced; or log out of the account in preferences to restore |
| Subpath proxy URL fails | Missing trailing slash | Configure the client URL with a trailing slash |
| Large media downloads fail through proxy | Default proxy read buffer too small | Set Caddy read_buffer 512k (or equivalent) |
| iOS error code -9836 | Proxy only supports TLS 1.3 | Enable TLS 1.2 on the reverse proxy |
| Syncing stops after a client update | Sync protocol changed | Update the sync server alongside your Anki clients |
| Two profiles lose data | Multiple profiles sharing one AnkiWeb account | Give each profile its own AnkiWeb account |

## Sources

- [Syncing with AnkiWeb](https://raw.githubusercontent.com/ankitects/anki-manual/main/src/syncing.md) (accessed 2026-12-18)
- [Self-Hosted Sync Server](https://raw.githubusercontent.com/ankitects/anki-manual/main/src/sync-server.md) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*

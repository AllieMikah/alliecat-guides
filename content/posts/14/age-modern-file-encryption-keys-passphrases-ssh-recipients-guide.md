---
title: "Modern File Encryption with age: Identity Keys, Passphrases, SSH Recipients and Multiple Recipients"
date: "2026-12-17"
lane: "14"
slug: "age-modern-file-encryption-keys-passphrases-ssh-recipients-guide"
author: "AllieCat Productions"
description: "Encrypt files with age: generate age1 keys, use passphrases, target multiple recipients or existing SSH keys, and armor output for pipelines."
tags: ["age", "encryption", "age-keygen", "passphrases", "ssh-keys"]
draft: false
categories: ["Small-Team Security"]
review_passes: 3
---

# Modern File Encryption with age: Identity Keys, Passphrases, SSH Recipients and Multiple Recipients

> *Educational guide with generic configuration examples -- not legal or compliance advice.*

`age` ("Actually Good Encryption") encrypts files with simple `age1...` public keys, passphrases, or existing SSH public keys. Everything below comes from the official `FiloSottile/age` README, the `age(1)` and `age-keygen(1)` man pages, and the `scrypt.go` source file, linked in Sources below. Placeholder keys like `age1pq167[...]` are copied from the official documentation examples.

## Quick copy-paste summary

```bash
age-keygen -o key.txt
age -r age1pq167[...] report.pdf -o report.pdf.age
age -d -i key.txt report.pdf.age -o report.pdf
```

The `age-keygen -o key.txt` run prints your public key (for example `Public key: age1pq1cd[...]`); replace the placeholder recipient below with that value.

## Generating identity files with age-keygen

`age-keygen` generates a new native age key pair and outputs the identity to standard output or to the file given with `-o`. From the `age-keygen(1)` man page:

> "age-keygen generates a new native age(1) post-quantum hybrid ML-KEM-768 + X25519 key pair, and outputs the identity to standard output or to the OUTPUT file. The output includes the public key and the current time as comments."

Current default generation is the post-quantum hybrid; pass `-pq=false` for the classic key:

> "-pq=false Generate a traditional X25519 key pair, instead of a post-quantum hybrid ML-KEM-768 + X25519 one."

Both generations share the same file shapes:

| Generation | Recipient prefix | Identity prefix |
| --- | --- | --- |
| Classic X25519 (`-pq=false`) | `age1` | `AGE-SECRET-KEY-1` |
| Post-quantum hybrid (default) | `age1pq1` | `AGE-SECRET-KEY-PQ-1` |

Two caveats straight from the man page:

> "If OUTPUT already exists, it is not overwritten."

> "Traditional key pairs are not secure against future quantum computers."

The README adds context on legacy keys:

> "age v1.4.0 warns about any use of legacy non-PQ keys. Future versions of age will block encrypting with legacy non-PQ keys."

Convert an identity file back to its public recipient with `-y`:

```bash
age-keygen -y key.txt
```

> "-y Read an identity file from INPUT or from standard input and output the corresponding recipient(s), one per line, with no comments."

## Encrypting and decrypting files

The man page defines the core flags:

> "-r, --recipient=RECIPIENT Encrypt to the explicitly specified RECIPIENT."

> "-o, --output=OUTPUT Write encrypted or decrypted file to OUTPUT instead of standard output. If OUTPUT exists, it will be overwritten."

> "-d, --decrypt Decrypt INPUT to OUTPUT."

`-e/--encrypt` is the default mode, so plain `age -r ... file -o file.age` already encrypts. Two behaviors worth knowing:

> "If encrypting without --armor, age will refuse to output binary to a TTY. This can be forced by specifying - as OUTPUT."

> "age encrypted files are binary and not malleable, with around 200 bytes of overhead per recipient, plus 16 bytes every 64KiB of plaintext."

ASCII-armored output with `-a/--armor`:

> "-a, --armor Encrypt to an ASCII-only "armored" encoding."

> "age armor is a strict version of PEM with type AGE ENCRYPTED FILE, canonical "strict" Base64, no headers, and no support for leading and trailing extra data."

> "Decryption transparently detects and decodes ASCII armoring."

```bash
age -a -r age1pq167[...] notes.txt -o notes.txt.age
age -d -i key.txt notes.txt.age -o notes.txt
```

Stream any producer straight into age, using the man page example shape:

```bash
tar cvz ~/data | age -r age1pq167[...] > data.tar.gz.age
age -d -o data.tar.gz -i key.txt data.tar.gz.age
```

When `--encrypt` is specified explicitly, `-i` can also be used in encryption mode: it encrypts to the recipients corresponding to the identities listed in the identity file at PATH, equivalent to converting that file with `age-keygen -y` and passing the result to `-R/--recipients-file` -- public-key encryption to your own identity, not a symmetric cipher. The man page reminds you:

> "-e/--encrypt must be explicitly specified when using -i/--identity in encryption mode to avoid confusion."

## Multiple recipients

> "Files can be encrypted to multiple recipients by repeating `-r/--recipient`. Every recipient will be able to decrypt the file."

```bash
age -o example.jpg.age -r age1pq167[...] -r age1pq1e3[...] example.jpg
```

Recipient files listed one per line work with `-R/--recipients-file`:

> "-R, --recipients-file=PATH Encrypt to the RECIPIENTS listed in the file at PATH, one per line. Empty lines and lines starting with # are ignored as comments."

```bash
cat <<'EOF' > recipients.txt
# Alice
age1pq167[...]
# Bob
age1pq1e3[...]
EOF

age -R recipients.txt example.jpg > example.jpg.age
```

Standard input is accepted too:

> "If PATH is -, the recipients are read from standard input. In this case, the INPUT argument must be specified."

GitHub profiles publish their SSH keys at a `.keys` URL (the `benjojo` handle in the example below is the official README's own example):

> "Combining SSH key support and `-R`, you can easily encrypt a file to the SSH keys listed on a GitHub profile."

```bash
curl https://github.com/benjojo.keys | age -R - example.jpg > example.jpg.age
```

At decrypt time, pass multiple `-i` identities. The man page:

> "This option can be repeated. Identities are tried in the order in which are provided, and the first one matching one of the file's recipients is used. Unused identities are ignored, but it is an error if the INPUT file is passphrase-encrypted and -i/--identity is specified."

```bash
age -d -i key.txt -i key.age secrets.txt.age > secrets.txt
```

## Passphrase encryption

> "-p, --passphrase Encrypt with a passphrase, requested interactively from the terminal. age will offer to auto-generate a secure passphrase."

> "This option can't be used with other recipient flags."

The README documents the autogenerated-passphrase flow:

> "By default age will automatically generate a secure passphrase. Passphrase protected files are automatically detected at decrypt time."

```text
$ age -p secrets.txt > secrets.txt.age
Enter passphrase (leave empty to autogenerate a secure one):
Using the autogenerated passphrase "release-response-step-brand-wrap-ankle-pair-unusual-sword-train".
$ age -d secrets.txt.age > secrets.txt
Enter passphrase:
```

Key derivation is scrypt, implemented in `scrypt.go` in the official repository. Its own doc comment states the constraint:

> "If a ScryptRecipient is used, it must be the only recipient for the file: it can't be mixed with other recipient types and can't be used multiple times for the same file."

The encryption work factor defaults to `18` (comment in source: `// 1s on a modern machine`), and decryption accepts work factors up to `22` (source comment: `// 15s on a modern machine`). The key itself is derived with:

```go
k, err := scrypt.Key(r.password, salt, 1<<logN, 8, 1, chacha20poly1305.KeySize)
```

A passphrase can also protect the identity file itself:

> "If an identity file passed to `-i` is a passphrase encrypted age file, it will be automatically decrypted."

```bash
age-keygen | age -p > key.age
age -r age1pq1cd[...] secrets.txt > secrets.txt.age
age -d -i key.age secrets.txt.age > secrets.txt
```

The README notes when this is worth doing:

> "Passphrase-protected identity files are not necessary for most use cases, where access to the encrypted identity file implies access to the whole system. However, they can be useful if the identity file is stored remotely."

## Encrypting to existing SSH keys

> "As a convenience feature, age also supports encrypting to `ssh-rsa` and `ssh-ed25519` SSH public keys, and decrypting with the respective private key file. (`ssh-agent` is not supported.)"

```bash
age -R ~/.ssh/id_ed25519.pub example.jpg > example.jpg.age
age -d -i ~/.ssh/id_ed25519 example.jpg.age > example.jpg
```

The man page adds the format rules and caveats:

> "As a convenience feature, age also supports encrypting to RSA or Ed25519 ssh(1) keys. RSA keys must be at least 2048 bits. This feature employs more complex cryptography, and should only be used when a native key is not available for the recipient. Note that SSH keys might not be protected long-term by the recipient, since they are revokable when used only for authentication."

> "A RECIPIENT encoding is an SSH public key in authorized_keys format (see the AUTHORIZED_KEYS FILE FORMAT section of sshd(8)), starting with ssh-rsa or ssh-ed25519, like the following:"

```text
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQDULTit0KUehbi[...]GU4BtElAbzh8=
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIH9pO5pz22JZEas[...]l1uZc31FGYMXa
```

> "The comment at the end of the line, if present, is ignored."

> "In recipient files passed to -R/--recipients-file, unsupported but valid SSH public keys are ignored with a warning, to facilitate using authorized_keys or GitHub .keys files."

The identity side is an SSH private key file:

> "An SSH private key file, in PKCS#1, PKCS#8, or OpenSSH format. If the private key is password-protected, the password is requested interactively only if the SSH identity matches the file."

> "Note that keys held on hardware tokens such as YubiKeys or accessed via ssh-agent(1) are not supported."

Two tracking-related facts, one from each source:

> "Note that SSH key support employs more complex cryptography, and embeds a public key tag in the encrypted file, making it possible to track files that are encrypted to a specific public key."

> "An encrypted file can be linked to the SSH public key it was encrypted to. This is so that age can identify the correct SSH private key before requesting its password, if any."

And the README's practical warning:

> "Keep in mind that people might not protect SSH keys long-term, since they are revokable when used only for authentication, and that SSH keys held on YubiKeys can't be used to decrypt files."

## Inspecting encrypted files

> "The `age-inspect` command can display metadata about an encrypted file without decrypting it, including the recipient types, whether it uses post-quantum encryption, and the payload size."

For machine-readable output, the README notes:

> "Tip: for machine-readable output, use --json."

## Sources

- [age README (FiloSottile/age)](https://raw.githubusercontent.com/FiloSottile/age/main/README.md) (accessed 2026-12-17)
- [age(1) man page](https://raw.githubusercontent.com/FiloSottile/age/main/doc/age.1) (accessed 2026-12-17)
- [age-keygen(1) man page](https://raw.githubusercontent.com/FiloSottile/age/main/doc/age-keygen.1) (accessed 2026-12-17)
- [scrypt.go source](https://raw.githubusercontent.com/FiloSottile/age/main/scrypt.go) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*

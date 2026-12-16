---
permalink: bella-brain/blog-publish-repo/readme
title: README
type: note
---

# AllieCat Guides

Static technical and creator guides site published by **AllieCat Productions** (online publication).

## Architecture (`$0/mo`)
- **Static generator:** Hugo (`v0.139.3+`) with custom zero-JS theme `alliecat-minimal`
- **CI quality & privacy gate:** `scripts/ci_privacy_gate.py` runs on every push and pull request before build or deploy
- **Hosting:** Cloudflare Pages (`*.pages.dev` when `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` secrets are configured) or GitHub Pages (`$0/mo` zero-config fallback)

## Local Verification
```bash
python3 scripts/ci_privacy_gate.py
hugo --minify --gc
```

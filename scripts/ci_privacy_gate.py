#!/usr/bin/env python3
"""ci_privacy_gate.py — Deterministic Public-Repo CI Gate for AllieCat Guides.

Runs on every push/PR BEFORE Hugo builds or deploys:
1. Scans every published post under content/posts/, plus hugo.toml, content/_index.md,
   content/about.md, and theme templates.
2. Enforces strict UTF-8 (no BOM), Unix LF newlines, required Hugo frontmatter,
   `draft: false`, `review_passes: 3`, and `author: "AllieCat Productions"`.
3. Enforces the Hard Location-Privacy Law (residence phrases, street addresses,
   all 50 US states + DC state-ZIP / bio-origin patterns, RFC1918 LAN IPs,
   Tailscale CGNAT IPs, private LAN hostnames, optional BLOG_PRIVACY_BLOCKLIST env).
4. Blocks leaked internal HTML comments (`<!-- ... -->`), leaked local paths
   (`/Users/`, `D:\\`, `C:\\Users\\`), internal infrastructure tokens, and banned
   absolute-claim words (`proven`, `mathematically best`, `guaranteed`, `guarantee`).
5. Verifies zero GPS/EXIF markers on any image under static/ or content/.

Exit 0 = PASS; non-zero = BLOCKED (deploy MUST NOT proceed).
"""
from __future__ import annotations
import os, pathlib, re, shutil, subprocess, sys

US_STATES_FULL = (
    "Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|"
    "District\\s+of\\s+Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|"
    "Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|"
    "Mississippi|Missouri|Montana|Nebraska|Nevada|New\\s+Hampshire|New\\s+Jersey|"
    "New\\s+Mexico|New\\s+York|North\\s+Carolina|North\\s+Dakota|Ohio|Oklahoma|"
    "Oregon|Pennsylvania|Rhode\\s+Island|South\\s+Carolina|South\\s+Dakota|"
    "Tennessee|Texas|Utah|Vermont|Virginia|Washington|West\\s+Virginia|Wisconsin|Wyoming"
)

US_STATES_ABBR = (
    "AL|AK|AZ|AR|CA|CO|CT|DE|DC|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|"
    "MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY"
)

STREET_FALSE_PREFIXES = {
    "per", "forces", "is", "are", "of", "the", "a", "an", "to", "in", "by", "with", "at", "for", "on", "as",
}

RESIDENCE_PATTERNS = [
    (r"\b(based|located|residing|reside)\s+in\s+([A-Za-z][A-Za-z0-9'-]*)", "residence-phrase", False),
    (r"\b(living|live)\s+in\s+([A-Za-z][A-Za-z0-9'-]*)", "live-in-phrase", True),
    (r"\b(i|we)\s+live\s+in\s+([A-Za-z][A-Za-z0-9'-]*)", "personal-live-in-phrase", True),
    (r"\b(my\s+hometown|our\s+office|home\s+base|headquarters|hq\s+in)\b", "personal-location-phrase", False),
    (r"\bshipping\s+from(?:\s+([A-Za-z][A-Za-z0-9'-]*))?", "origin-location-phrase", False),
    (r"\b\d{1,5}\s+([A-Z][a-zA-Z]+)\s+(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Boulevard|Ln|Lane|Dr|Drive|Ct|Court|Way|Terrace|Place|Circle|Trail|Parkway|Square|Highway)\b", "street-address", False),
    (rf"(?<![-\w])({US_STATES_ABBR}|{US_STATES_FULL})\s+\d{{5}}(?:-\d{{4}})?\b", "state-zip", False),
    (r"\b(?:ZIP|Postal\s+Code)\s*[:=]?\s*\d{5}(?:-\d{4})?\b", "zip-context", False),
    (r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})\b", "rfc1918-lan-ip", False),
    (r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b", "tailscale-cgnat-ip", False),
    (r"(?<![a-z0-9_-])(?!(?:jail|customisation|paths-[a-z0-9_-]+)\.local\b)[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.(?:local|home(?![.-])|lan|internal)\b", "lan-hostname", False),
    (rf"\b(?:from|in|to)\s+(?:{US_STATES_FULL})\b", "state-in-bio-or-origin", False),
]

BANNED_WORDS = [
    r"\bproven\b",
    r"\bmathematically\s+best\b",
    r"\bguaranteed\b",
    r"\bguarantee\b",
]

INTERNAL_LEAK_PATTERNS = [
    (r"<!--[\s\S]*?-->", "html-comment"),
    (r"/Users/[A-Za-z0-9_.-]+", "macos-home-path"),
    (r"[A-Za-z]:\\Users\\[A-Za-z0-9_.-]+", "windows-home-path"),
    (r"trio-library", "internal-repo-name"),
    (r"bella_final", "internal-review-field"),
    (r"ALLIESPC", "internal-hostname"),
    (r"blog-staging", "internal-staging-path"),
    (r"bella-brain", "internal-memory-permalink"),
    (r"trio-ops|trio-filings", "internal-ops-permalink"),
    (r"(?m)^##\s+(?:WORK|CLOSE)\b", "internal-filing-appendix"),
    (r"\bdiscrepancy-log\.md\b", "internal-discrepancy-log"),
]


def load_allowlist(path: pathlib.Path) -> set[str]:
    if not path.exists():
        return set()
    return {
        ln.strip().lower()
        for ln in path.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    }


def is_allowlisted(snippet: str, allowlist: set[str]) -> bool:
    low = snippet.lower()
    if low in allowlist:
        return True
    return any(re.search(r"\b" + re.escape(t) + r"\b", low) for t in allowlist)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fm: dict[str, str] = {}
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
        if ":" in lines[i]:
            k, v = lines[i].split(":", 1)
            fm[k.strip()] = v.strip()
    if end is None:
        return None
    return fm, "\n".join(lines[end + 1 :])


def scan_text(path: pathlib.Path, rel: str, allowlist: set[str], blocklist: set[str], is_post: bool) -> list[str]:
    errs: list[str] = []
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errs.append(f"{rel}: UTF8_BOM_FORBIDDEN")
    if b"\r\n" in raw:
        errs.append(f"{rel}: CRLF_FORBIDDEN (must use Unix LF)")
    bad_ctrl = sorted({b for b in raw if b < 32 and b not in (9, 10, 13)})
    if bad_ctrl:
        errs.append(f"{rel}: CONTROL_BYTE_FORBIDDEN ({bad_ctrl})")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        return [f"{rel}: INVALID_UTF8 ({e})"]

    low = text.lower()
    for term in sorted(blocklist):
        if term and re.search(r"\b" + re.escape(term) + r"\b", low):
            errs.append(f"{rel}: BLOCKLIST_HIT")

    for pat, label, req_upper in RESIDENCE_PATTERNS:
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            if req_upper:
                tok = m.group(2) if m.lastindex and m.lastindex >= 2 else ""
                if not (tok and tok[0].isupper()):
                    continue
            if label == "street-address":
                st_word = m.group(1) if m.lastindex and m.lastindex >= 1 else ""
                if st_word.lower() in STREET_FALSE_PREFIXES or not (st_word and st_word[0].isupper()):
                    continue
            if label == "state-zip":
                st_tok = m.group(1) if m.lastindex and m.lastindex >= 1 else ""
                if len(st_tok) == 2 and not st_tok.isupper():
                    continue
            snippet = m.group(0)
            if not is_allowlisted(snippet, allowlist):
                errs.append(f"{rel}: PRIVACY_{label.upper()} matched {snippet!r}")

    for pat, label in INTERNAL_LEAK_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            errs.append(f"{rel}: INTERNAL_LEAK_{label.upper()}")

    if is_post:
        for pat in BANNED_WORDS:
            m = re.search(pat, text, flags=re.IGNORECASE)
            if m:
                errs.append(f"{rel}: BANNED_WORD {m.group(0)!r}")

        parsed = parse_frontmatter(text)
        if not parsed:
            errs.append(f"{rel}: MISSING_YAML_FRONTMATTER")
        else:
            fm, _ = parsed
            for req in ("title", "date", "lane", "slug", "author", "description", "tags"):
                if not fm.get(req):
                    errs.append(f"{rel}: MISSING_FRONTMATTER_{req.upper()}")
            if fm.get("draft", "").lower() != "false":
                errs.append(f"{rel}: DRAFT_MUST_BE_FALSE (got {fm.get('draft')!r})")
            if fm.get("review_passes", "") != "3":
                errs.append(f"{rel}: REVIEW_PASSES_MUST_BE_3 (got {fm.get('review_passes')!r})")
            if "AllieCat Productions" not in fm.get("author", ""):
                errs.append(f"{rel}: AUTHOR_MUST_BE_ALLIECAT_PRODUCTIONS")
            desc = fm.get("description", "").strip().strip('"').strip("'")
            if not (110 <= len(desc) <= 165):
                errs.append(f"{rel}: DESCRIPTION_LEN_OUT_OF_RANGE ({len(desc)} chars)")

    return errs


def check_images(root: pathlib.Path) -> list[str]:
    errs: list[str] = []
    exts = {".jpg", ".jpeg", ".png", ".webp", ".tiff", ".tif", ".avif", ".heic"}
    exiftool = shutil.which("exiftool")
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        rel = str(p.relative_to(root))
        if exiftool:
            r = subprocess.run([exiftool, "-GPS:all", "-Location:all", "-s3", str(p)], capture_output=True, text=True)
            if r.stdout.strip():
                errs.append(f"{rel}: IMAGE_GPS_EXIF_LEAK")
        else:
            data = p.read_bytes()
            if b"GPSInfo" in data or b"GPSLatitude" in data:
                errs.append(f"{rel}: IMAGE_GPS_MARKER_FOUND")
    return errs


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent.parent
    allowlist = load_allowlist(root / "scripts" / "city-allowlist.txt")
    blocklist = {x.strip().lower() for x in os.environ.get("BLOG_PRIVACY_BLOCKLIST", "").split(",") if x.strip()}

    errs: list[str] = []
    posts = sorted((root / "content" / "posts").rglob("*.md"))
    if not posts:
        print("FAIL: no published posts found under content/posts/", file=sys.stderr)
        return 1

    for post in posts:
        errs.extend(scan_text(post, str(post.relative_to(root)), allowlist, blocklist, is_post=True))

    site_files = [
        root / "hugo.toml",
        root / "content" / "_index.md",
        root / "content" / "about.md",
    ]
    site_files.extend(sorted((root / "themes").rglob("*.html")))
    for sf in site_files:
        if sf.exists():
            errs.extend(scan_text(sf, str(sf.relative_to(root)), allowlist, blocklist, is_post=False))

    errs.extend(check_images(root))

    if errs:
        print(f"CI_GATE_BLOCKED ({len(errs)} error(s)):")
        for e in errs:
            print(f"  - {e}")
        return 1

    print(f"CI_GATE_PASS: {len(posts)} posts + {len(site_files)} site files verified (0 privacy hits, 0 banned words, 0 internal leaks, 0 EXIF GPS)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

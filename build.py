#!/usr/bin/env python3
"""COSVO production build for GitHub Pages.

COSVO is plain static HTML/CSS/JavaScript: no framework and no bundler. "Building" therefore means:

  1. copy only the files the live site needs into  _site/
  2. --self-host   download Three.js and the Google Fonts into _site/public/ so the live
                   site makes no third-party requests (falls back to the CDNs if a download fails)
  3. --base-url    add absolute URLs for social previews (og:image, og:url, canonical)
  4. verify that every local file the pages refer to really exists (the build fails if not)

Usage:
    python3 scripts/build.py                                   # plain copy + verification
    python3 scripts/build.py --self-host                       # also self-host Three.js and fonts
    python3 scripts/build.py --base-url https://USER.github.io/cosvo-universe --self-host

Needs Python 3.8+ and nothing else (standard library only).
"""
import argparse
import json
import pathlib
import re
import shutil
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
INCLUDE = ["index.html", "404.html", "favicon.ico", "manifest.webmanifest", "robots.txt", ".nojekyll", "public"]
THREE_URL = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"
THREE_LOCAL = "public/vendor/three.r128.min.js"
OG_IMAGE = '<meta property="og:image" content="public/assets/icons/icon-512.png">'
FONT_LINK = re.compile(r'<link[^>]*href="(https://fonts\.googleapis\.com/css2[^"]+)"[^>]*>')
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"


def log(message):
    print(message, flush=True)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=40) as response:
        return response.read()


def copy_site():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for name in INCLUDE:
        source = ROOT / name
        if not source.exists():
            sys.exit(f"BUILD FAILED: required file is missing: {name}")
        if source.is_dir():
            shutil.copytree(source, OUT / name)
        else:
            shutil.copy2(source, OUT / name)


def self_host_three(html):
    if THREE_URL not in html:
        return html
    try:
        committed = ROOT / THREE_LOCAL  # a copy you committed yourself wins over the download
        data = committed.read_bytes() if committed.exists() else fetch(THREE_URL)
        if len(data) < 100_000 or b"REVISION" not in data:
            raise ValueError("unexpected file contents")
    except Exception as error:
        log(f"  ! Three.js was not self-hosted ({error}); the site will load it from cdnjs instead")
        return html
    target = OUT / THREE_LOCAL
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    log(f"  Three.js r128 self-hosted ({len(data) // 1024} KB)")
    return html.replace(THREE_URL, THREE_LOCAL)


def self_host_fonts(html):
    match = FONT_LINK.search(html)
    if not match:
        return html
    try:
        css = fetch(match.group(1)).decode("utf-8")
        urls = sorted(set(re.findall(r"url\((https://fonts\.gstatic\.com/[^)]+\.woff2)\)", css)))
        if not urls:
            raise ValueError("the stylesheet lists no font files")
        folder = OUT / "public" / "fonts"
        folder.mkdir(parents=True, exist_ok=True)
        for url in urls:
            data = fetch(url)
            if data[:4] != b"wOF2":
                raise ValueError(f"not a WOFF2 file: {url}")
            name = url.rsplit("/", 1)[1]
            (folder / name).write_bytes(data)
            css = css.replace(url, "public/fonts/" + name)
    except Exception as error:
        log(f"  ! Fonts were not self-hosted ({error}); the site will load them from Google Fonts instead")
        return html
    html = re.sub(r'<link[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*', "", html)
    banner = "/* Self-hosted at build time: Inter, Orbitron, Space Grotesk (SIL Open Font License) */\n"
    log(f"  {len(urls)} font files self-hosted")
    return html.replace("<style>", "<style>\n" + banner + css + "\n", 1)


def inject_urls(html, base):
    base = base.rstrip("/")
    if OG_IMAGE not in html:
        log("  ! og:image tag not found; social-preview URLs were not added")
        return html
    absolute = (f'<meta property="og:image" content="{base}/public/assets/icons/icon-512.png">'
                f'<meta property="og:url" content="{base}/"><link rel="canonical" href="{base}/">')
    log(f"  social-preview URLs point to {base}/")
    return html.replace(OG_IMAGE, absolute)


def verify(html):
    missing = []
    refs = set(re.findall(r'(?:src|href)="([^"]+)"', html)) | set(re.findall(r'content="(public/[^"]+)"', html))
    for ref in refs:
        if ref.startswith(("#", "http:", "https:", "data:", "mailto:", "//")) or "${" in ref:
            continue
        if not (OUT / ref.split("?")[0]).exists():
            missing.append(ref)
    manifest = json.loads((OUT / "manifest.webmanifest").read_text(encoding="utf-8"))
    for icon in manifest.get("icons", []):
        if not (OUT / icon["src"]).exists():
            missing.append("manifest icon " + icon["src"])
    return sorted(missing)


def main():
    parser = argparse.ArgumentParser(description="Build the COSVO site into _site/")
    parser.add_argument("--base-url", help="public site URL, e.g. https://USER.github.io/cosvo-universe")
    parser.add_argument("--self-host", action="store_true", help="self-host Three.js and the Google Fonts")
    args = parser.parse_args()
    log("Building COSVO ...")
    copy_site()
    page = OUT / "index.html"
    html = page.read_text(encoding="utf-8")
    if args.self_host:
        html = self_host_fonts(self_host_three(html))
    if args.base_url:
        html = inject_urls(html, args.base_url)
    page.write_text(html, encoding="utf-8")
    missing = verify(html)
    if missing:
        sys.exit("BUILD FAILED: these files are referenced but missing:\n  " + "\n  ".join(missing))
    if 'const YT="https://www.youtube.com/"' in html:
        log("  note: the YouTube link still points to youtube.com. Set the YT constant in index.html to your channel URL.")
    files = [p for p in OUT.rglob("*") if p.is_file()]
    log(f"Done: {len(files)} files, {sum(p.stat().st_size for p in files) // 1024} KB in {OUT.name}/ (all local references verified)")


if __name__ == "__main__":
    main()

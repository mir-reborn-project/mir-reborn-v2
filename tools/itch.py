"""Downloads a free file from an itch.io page the way a browser does (T114: the Quaternius packs the heroes and
townsfolk are made of were unpacked by hand, so the Kaggle page could not render characters; now any fresh clone
fetches them). Standard library only: the Kaggle page's venv has just bpy and Pillow.

    from itch import download
    download("https://quaternius.itch.io/universal-base-characters", "Universal Base Characters[Standard].zip",
             "tools/.cache/q_ubc.zip")

The steps (CLAUDE.md "Hard-won gotchas"): the page's csrf_token, POST <page>/download_url, GET that link (the
download page lists the files), then POST <page>/file/<upload id>?source=view_game with the download page's
csrf_token, which answers with a short-lived link to the file. itch.io answers 429 to bursts: one request at a
time, a pause between them, a longer one on 429.
"""
import html
import http.cookiejar
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

AGENT = "Mozilla/5.0 (game-asset-fetch)"     # a generic agent: itch.io's pages refuse Python's default one
PAUSE = 2.0


def _opener():
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    op.addheaders = [("User-Agent", AGENT)]
    return op


def _fetch(op, url, form=None, tries=5):
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    for k in range(tries):
        time.sleep(PAUSE)
        try:
            return op.open(urllib.request.Request(url, data=data), timeout=120)
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1:
                raise
            time.sleep(10 * (k + 1))


def _csrf(page_html):
    m = re.search(r'name="csrf_token"\s+value="([^"]+)"', page_html)
    if not m:
        raise RuntimeError("itch.io: no csrf_token on the page (has its layout changed?)")
    return html.unescape(m.group(1))


def uploads(page_html):
    """upload id -> file name, from a download page (its attributes come in any order)."""
    out = {}
    for m in re.finditer(r'data-upload_id="(\d+)"', page_html):
        nxt = page_html.find("data-upload_id=", m.end())
        chunk = page_html[m.end():nxt if nxt > 0 else len(page_html)]
        name = re.search(r'class="name"[^>]*\btitle="([^"]*)"', chunk) or re.search(r'class="name"[^>]*>([^<]*)<', chunk)
        if name:
            out[m.group(1)] = html.unescape(name.group(1)).strip()
    return out


def download(page, name, dest):
    """Saves the file called `name` (as the download page lists it) of the free itch.io game at `page` to dest."""
    page = page.rstrip("/")
    op = _opener()
    with _fetch(op, page) as r:
        tok = _csrf(r.read().decode("utf-8", "replace"))
    with _fetch(op, page + "/download_url", {"csrf_token": tok}) as r:
        dl_page = json.loads(r.read())["url"]
    with _fetch(op, dl_page) as r:
        h = r.read().decode("utf-8", "replace")
    files = uploads(h)
    ids = [i for i, n in files.items() if n == name]
    if not ids:
        raise RuntimeError("itch.io: %s lists no %r (it lists %s)" % (page, name, sorted(files.values())))
    with _fetch(op, "%s/file/%s?source=view_game" % (page, ids[0]), {"csrf_token": _csrf(h)}) as r:
        link = json.loads(r.read())["url"]
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    part = dest + ".part"
    with _fetch(op, link) as r, open(part, "wb") as f:
        while True:
            block = r.read(1 << 20)
            if not block:
                break
            f.write(block)
    os.replace(part, dest)
    print("itch.io: %s (%.0f MB)" % (name, os.path.getsize(dest) / 1e6), flush=True)
    return dest

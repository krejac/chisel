#!/usr/bin/env python3
"""Turn public Pinboard bookmarks with a given tag into linked posts.

    uv run pinboard.py TAG

Needs your Pinboard API token (pinboard.in/settings/password), in the form
username:HEX, from the PINBOARD_TOKEN environment variable or from the file
.pinboard-token next to this script (ignored by git).

Fetches every bookmark with the tag through the API and keeps the ones that are
public and not marked "to read". Rewrites posts/pinboard/ from scratch: one post
per bookmark, titled with the bookmark's title, linking to its URL, dated with
the day it was saved (Copenhagen time), with the bookmark's notes as the body.

posts/pinboard/ belongs to this script: hand edits there are lost on the next
run. Edit the bookmark on pinboard.in instead.
"""
import html, json, os, re, shutil, sys
import urllib.error, urllib.parse, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

POSTS = "./posts/"
DESTINATION = POSTS + "pinboard/"
TOKEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".pinboard-token")
TIMEZONE = ZoneInfo("Europe/Copenhagen") # from chisel.py
ENTRY_TIME_FORMAT = "%d-%m-%Y" # from chisel.py
RATE_LIMITED = 75 # exit code when Pinboard says "try again later"; the workflow retries on it

def token():
    value = os.environ.get("PINBOARD_TOKEN", "").strip()
    if not value and os.path.isfile(TOKEN_FILE):
        with open(TOKEN_FILE, encoding="utf-8") as f:
            value = f.read().strip()
    if not value:
        sys.exit("No Pinboard token: set PINBOARD_TOKEN or put it in .pinboard-token "
                 "(find it at https://pinboard.in/settings/password)")
    return value

def fetch(tag):
    """Every bookmark with the tag; the API has no limit on how many"""
    query = urllib.parse.urlencode({'tag': tag, 'format': 'json', 'auth_token': token()})
    request = urllib.request.Request("https://api.pinboard.in/v1/posts/all?" + query,
                                     headers={'User-Agent': 'chisel'})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        # Never show the URL: it holds the token
        if e.code in (401, 500):
            # Pinboard answers an invalid token with 500, not only 401
            sys.exit("Pinboard API error (HTTP %d): check the token in PINBOARD_TOKEN or .pinboard-token" % e.code)
        if e.code == 429:
            print("Pinboard rate limit (HTTP 429): the full list may be fetched once every 5 minutes. "
                  "Keeping the links already in %s" % DESTINATION, file=sys.stderr)
            sys.exit(RATE_LIMITED)
        sys.exit("Pinboard API error: HTTP %d" % e.code)
    except urllib.error.URLError as e:
        sys.exit("Could not reach Pinboard: %s" % e.reason)

def slugify(title):
    title = title.lower()
    for a, b in (("æ", "ae"), ("ø", "oe"), ("å", "aa")):
        title = title.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", title).strip("-")[:80].strip("-") or "link"

def existing_names():
    """Filenames (without extension) of the hand-written posts, to avoid clashing URLs"""
    names = set()
    for root, ds, fs in os.walk(POSTS):
        if os.path.abspath(root).startswith(os.path.abspath(DESTINATION)):
            continue
        names.update(os.path.splitext(name)[0] for name in fs)
    return names

def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: uv run pinboard.py TAG")
    tag = sys.argv[1]
    bookmarks = [b for b in fetch(tag) if b.get('shared') == "yes" and b.get('toread') != "yes"]
    # Oldest first, so a new bookmark with the same title as an old one gets the "-2" URL
    bookmarks.sort(key=lambda b: b['time'])

    if os.path.isdir(DESTINATION):
        shutil.rmtree(DESTINATION)
    os.makedirs(DESTINATION)

    taken = existing_names()
    for bookmark in bookmarks:
        title = " ".join(bookmark['description'].split()) or bookmark['href']
        saved = datetime.fromisoformat(bookmark['time'].replace("Z", "+00:00")).astimezone(TIMEZONE)
        slug = base = slugify(title)
        n = 2
        while slug in taken:
            slug = "%s-%d" % (base, n)
            n += 1
        taken.add(slug)
        # Titles are HTML in chisel (the feed unescapes them); notes are plain text on Pinboard
        notes = html.escape(bookmark['extended'].strip(), quote=False)
        with open(DESTINATION + slug + ".md", "w", encoding="utf-8") as f:
            f.write("\n".join([html.escape(title), saved.strftime(ENTRY_TIME_FORMAT), bookmark['href'], "", notes, ""]))

    print("Wrote %d linked posts to %s" % (len(bookmarks), DESTINATION))

if __name__ == "__main__":
    main()

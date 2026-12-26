#!/usr/bin/env python3.11
"""Check that every article in wiki.py exists on English Wikipedia.

usage: check_wiki.py
Prints each title that is missing, and each that is a redirect with
its target. Exit status 1 if any is missing.
"""
import json
import sys
import urllib.parse
import urllib.request

from wiki import WIKI


def main():
    titles = sorted(set(WIKI.values()))
    missing, moved = [], {}
    for i in range(0, len(titles), 40):
        query = urllib.parse.urlencode({
            "action": "query", "format": "json", "redirects": 1,
            "titles": "|".join(titles[i:i + 40])})
        req = urllib.request.Request(
            "https://en.wikipedia.org/w/api.php?" + query,
            headers={"User-Agent": "label-link-check/1.0"})
        with urllib.request.urlopen(req, timeout=30) as f:
            q = json.load(f)["query"]
        for r in q.get("redirects", []):
            moved[r["from"]] = r["to"]
        for n in q.get("normalized", []):
            moved.setdefault(n["from"], n["to"])
        missing += [p["title"] for p in q["pages"].values()
                    if "missing" in p or "invalid" in p]
    for a, b in sorted(moved.items()):
        print(f"redirect: {a} -> {b}")
    for t in missing:
        print(f"MISSING: {t}")
    print(f"{len(titles)} titles, {len(missing)} missing")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())

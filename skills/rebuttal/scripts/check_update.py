#!/usr/bin/env python3
"""Notify once per new stable release. Use --check for a live status report."""

import argparse
import json
import os
import re
import sqlite3
import time
from contextlib import closing
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen


SKILL_DIR = Path(__file__).resolve().parents[1]
REPO = "Jurio0304/Rebuttal-Skills"
WEEK = 7 * 24 * 60 * 60
CHECK_ERRORS = (OSError, HTTPException, ValueError, RuntimeError)


def parse_version(tag):
    """Accept stable tags only, and compare their components numerically."""
    number = r"(?:0|[1-9][0-9]*)"
    if not isinstance(tag, str) or not re.fullmatch(fr"v{number}\.{number}\.{number}", tag):
        raise ValueError("Expected a stable version tag in vX.Y.Z format")
    return tuple(map(int, tag[1:].split(".")))


def latest_release():
    # Only the public repository URL is sent. Keep release prose out of tool output.
    try:
        with urlopen(f"https://api.github.com/repos/{REPO}/releases/latest", timeout=3) as response:
            data = json.loads(response.read(1024 * 1024))
    except HTTPError as error:
        if error.code == 404:
            return None
        raise
    if not isinstance(data, dict) or data.get("draft") or data.get("prerelease"):
        raise ValueError("Expected a published stable GitHub release")
    tag = data.get("tag_name")
    parse_version(tag)
    return tag


def weekly_update(installed):
    root = Path(os.environ.get("XDG_CACHE_HOME") or "")
    if not root.is_absolute():
        root = Path.home() / ".cache"
    cache = root / "paper-skills" / (REPO.split("/")[-1] + ".sqlite3")
    cache.parent.mkdir(parents=True, exist_ok=True)

    # Concurrent invocations skip a busy cache. Commit the reminder before printing.
    with closing(sqlite3.connect(cache, timeout=0)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS latest (id INTEGER PRIMARY KEY, stamp REAL, tag TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS notified (tag TEXT PRIMARY KEY)")
        row = db.execute("SELECT stamp, tag FROM latest WHERE id = 1").fetchone()
        now = time.time()
        if row and 0 <= now - row[0] < WEEK:
            tag = row[1]
        else:
            # Rate-limit failed attempts too. An explicit --check always bypasses this.
            try:
                tag = latest_release()
            except CHECK_ERRORS:
                tag = None
            db.execute("REPLACE INTO latest VALUES (1, ?, ?)", (now, tag))

        if tag and parse_version(tag) > installed:
            if db.execute("INSERT OR IGNORE INTO notified VALUES (?)", (tag,)).rowcount:
                return tag
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="query GitHub now, bypassing the cache")
    manual = parser.parse_args().check
    if not manual and os.environ.get("PAPER_SKILLS_NO_UPDATE_CHECK") == "1":
        return
    try:
        current = (SKILL_DIR / "VERSION").read_text(encoding="utf-8").strip()
        installed = parse_version(current)
        tag = latest_release() if manual else weekly_update(installed)
        if tag:
            status = "Update available" if parse_version(tag) > installed else "No upgrade needed"
            print(f"{status} for {REPO} (installed {current}, latest {tag}) "
                  f"https://github.com/{REPO}/releases/tag/{tag}")
        elif manual:
            print(f"{REPO} (installed {current}) has no published stable release.")
    except (sqlite3.Error, TypeError, *CHECK_ERRORS) as error:
        if manual:
            parser.exit(1, f"Unable to check {REPO} for updates: {error}\n")


if __name__ == "__main__":
    main()

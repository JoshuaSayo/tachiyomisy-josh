#!/usr/bin/env python3
"""Adds Josh's change to a fresh TachiyomiSY checkout: sync the moment you leave the reader.

TachiyomiSY normally sends your page only when you open a chapter, finish one, or start or
resume the app. This hooks the spot where the reader saves history on pause (back, home,
screen off) and starts a sync there, when "Sync on chapter read" is on.

It finds its place by one anchor line instead of a diff, so upstream edits around it don't
break it. If the anchor is gone, it exits non-zero and no build is published.
"""
import re
import sys
from pathlib import Path

MARK = "// Josh: sync on leaving reader"
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

# Older releases (1.13.2) pin FlexibleAdapter to a JitPack build that JitPack can no longer
# produce, so the build can't download it. Upstream master uses the same library from Maven
# Central (same package, same API); point old releases there too.
libs = root / "gradle/libs.versions.toml"
if libs.exists():
    toml = libs.read_text()
    fixed = toml.replace('"com.github.arkon.FlexibleAdapter:flexible-adapter"', '"eu.davidea:flexible-adapter"')
    fixed = re.sub(r'^flexibleAdapter = "c8013533"$', 'flexibleAdapter = "5.1.0"', fixed, flags=re.M)
    if fixed != toml:
        libs.write_text(fixed)
        print("FlexibleAdapter: using eu.davidea:flexible-adapter:5.1.0 from Maven Central")

path = root / "app/src/main/java/eu/kanade/tachiyomi/ui/reader/ReaderViewModel.kt"
src = path.read_text()

if MARK in src:
    print("already applied")
    sys.exit(0)

anchor = re.search(r"^(?P<indent>[ \t]*)upsertHistory\.await\(HistoryUpdate\(.*\)\)[ \t]*$", src, re.M)
if not anchor:
    sys.exit("anchor 'upsertHistory.await(HistoryUpdate(...))' not found; upstream changed the reader")

# Reuse whatever context argument this version of the file already passes to SyncDataJob.
ctx = re.search(r"SyncDataJob\.startNow\((?P<arg>[^()]*(?:\([^()]*\))?)\)", src)
if not ctx:
    sys.exit("no existing SyncDataJob.startNow(...) call to copy the context from")
start = f"SyncDataJob.startNow({ctx['arg']})"

# Newer versions queue the page write on a mutex. Taking it waits for that write to land.
if re.search(r"\bprogressWrites\b", src):
    start = f"progressWrites.withLock {{ {start} }}"

i = anchor["indent"]
block = (
    f"\n{i}{MARK}\n"
    f"{i}if (syncPreferences.isSyncEnabled() && syncPreferences.getSyncTriggerOptions().syncOnChapterRead) {{\n"
    f"{i}    {start}\n"
    f"{i}}}"
)
src = src[: anchor.end()] + block + src[anchor.end():]
path.write_text(src)
print(f"applied: {start}")

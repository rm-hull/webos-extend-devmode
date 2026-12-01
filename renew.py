#!/usr/bin/env python3
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

BASE = "https://developer.lge.com/secure"
INTERVAL = int(os.environ.get("CHECK_INTERVAL_SECONDS", "86400"))
MIN_OK_HOURS = int(os.environ.get("MIN_OK_HOURS", "990"))


def parse_tokens() -> dict:
    """LG_SESSION_TOKENS='livingroom:abc123,bedroom:def456'"""
    raw = os.environ.get("LG_SESSION_TOKENS", "").strip()
    tokens = {}
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        name, sep, token = item.partition(":")
        if not sep or not token:
            print(f"Bad entry in LG_SESSION_TOKENS (expected name:token): {name!r}", file=sys.stderr)
            sys.exit(1)
        tokens[name.strip()] = token.strip()
    return tokens


def log(name: str, msg: str) -> None:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"{ts} [{name}] {msg}", flush=True)


def call(endpoint: str, token: str) -> dict:
    # URL contains the token, so it is never logged
    url = f"{BASE}/{endpoint}.dev?sessionToken={token}"
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def safe_call(name: str, endpoint: str, token: str):
    try:
        return call(endpoint, token)
    except Exception as exc:
        log(name, f"{endpoint} failed: {type(exc).__name__}: {exc}")
        return None


def remaining_hours(data):
    if not data or data.get("result") != "success":
        return None
    try:
        return int(str(data.get("errorMsg", "")).split(":")[0])
    except ValueError:
        return None


def run_once(name: str, token: str) -> None:
    before = safe_call(name, "CheckDevModeSession", token)
    log(name, f"check (before): {before}")

    reset = safe_call(name, "ResetDevModeSession", token)
    log(name, f"reset: {reset}")

    after = safe_call(name, "CheckDevModeSession", token)
    log(name, f"check (after): {after}")

    hours = remaining_hours(after)
    if hours is None:
        log(name, "WARNING: could not read remaining time; token may be invalid or displaced by another sign-in")
    elif hours < MIN_OK_HOURS:
        log(name, f"WARNING: only {hours}h remaining after reset; reset may not be working")
    else:
        log(name, f"OK: {hours}h remaining")


def main() -> None:
    tokens = parse_tokens()
    if not tokens:
        print("LG_SESSION_TOKENS is not set", file=sys.stderr)
        sys.exit(1)

    while True:
        for name, token in tokens.items():
            run_once(name, token)
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
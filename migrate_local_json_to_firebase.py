#!/usr/bin/env python3
"""One-time, non-destructive import of legacy REXXGLORY JSON files into Firebase."""
import base64
import glob
import json
import os
from pathlib import Path
import firebase_store as fb

ROOT = Path(__file__).resolve().parent

def read_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as stream:
            return json.load(stream)
    except FileNotFoundError:
        return default
    except Exception as exc:
        print(f"SKIP {path}: {exc}")
        return default

def merge_missing(path, incoming):
    current = fb.get(path)
    if current is None:
        fb.set(path, incoming)
        print(f"IMPORTED {path}")
        return
    if isinstance(current, dict) and isinstance(incoming, dict):
        missing = {k: v for k, v in incoming.items() if k not in current}
        if missing:
            fb.update(path, missing)
            print(f"MERGED {len(missing)} records into {path}")
        else:
            print(f"UNCHANGED {path}")
    else:
        print(f"KEPT EXISTING {path}; target already contains data")

def import_accounts():
    data = read_json(ROOT / "accounts.json", [])
    if isinstance(data, list):
        for row in data:
            if isinstance(row, dict):
                uid = str(row.get("uid") or row.get("login_uid") or "")
                if uid:
                    merge_missing(f"accounts/by_uid/{uid}", row)

def import_devices():
    data = read_json(ROOT / "devices.json", {})
    if isinstance(data, dict):
        merge_missing("devices", data)

def import_users():
    data = read_json(ROOT / "users.json", {})
    if isinstance(data, dict):
        safe = {
            base64.urlsafe_b64encode(str(name).encode()).decode().rstrip("="): record
            for name, record in data.items()
        }
        merge_missing("users", safe)

def import_teams():
    folder = ROOT / "teams"
    if folder.is_dir():
        for path in sorted(folder.glob("group_*.json")):
            row = read_json(path)
            if isinstance(row, dict):
                gid = str(row.get("group_id") or path.stem[6:])
                merge_missing(f"teams/{gid}", row)

def import_simple_files():
    mapping = {
        "token_cache.json": "token_cache",
        "glory.json": "glory",
        "clan_history.json": "clan_history",
        "coupons.json": "coupons",
        "notices.json": "notices",
        "clan_state.json": "clan_state/joined_uids",
    }
    for filename, node in mapping.items():
        data = read_json(ROOT / filename)
        if data is not None:
            merge_missing(node, data)

def import_generated_accounts():
    folder = ROOT / "ff_account"
    if not folder.is_dir():
        return
    for path in folder.glob("*.json"):
        data = read_json(path, [])
        if isinstance(data, list):
            category = path.stem
            for row in data:
                if isinstance(row, dict):
                    uid = str(row.get("login_uid") or row.get("uid") or row.get("game_uid") or "")
                    if uid:
                        merge_missing(f"generated_accounts/{category}/{uid}", row)

def main():
    fb.initialize()
    import_accounts()
    import_devices()
    import_users()
    import_teams()
    import_simple_files()
    import_generated_accounts()
    print("Legacy import finished. Original local files were not deleted.")

if __name__ == "__main__":
    main()

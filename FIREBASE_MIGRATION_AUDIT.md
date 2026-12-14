# REXXGLORY Firebase Migration Audit

## Source inventory
Inspected all 24 files in the supplied `REXXGLORY-main.zip`:
- Dockerfile, Procfile, nixpacks.toml, railway.json, requirements.txt
- app.py, br_engine.py, guest_generator.py
- protobuf/helper modules: JXEFF_pb2.py, JXETeam_pb2.py, JXE_X.py, JXE_X2.py, StartMatch_pb2.py, infoClan_pb2.py, message_ids.py, protobuf_patch.py, reqClan_pb2.py, thunderFF_pb2.py
- templates: admin.html, dashboard.html, index.html, login.html

The ZIP did not include live data JSON files or a teams data directory; it contained application source and templates only.

## Persistent stores discovered and migrated
| Original store / mechanism | Firebase Realtime Database path |
|---|---|
| users.json | `/users` (username keys URL-safe-base64 encoded) |
| accounts.json | `/accounts/by_uid/{uid}` |
| devices.json | `/devices/{uid}` |
| token_cache.json | `/token_cache` |
| glory.json | `/glory` |
| clan_history.json | `/clan_history` |
| clan_state.json | `/clan_state/joined_uids` |
| teams/group_*.json | `/teams/{group_id}` |
| coupons.json | `/coupons` |
| notices.json | `/notices` |
| guest_generator generated account JSON | `/generated_accounts/...` |
| working_proxies.txt | `/proxy_cache/working` |

Read/write/update/delete paths in `app.py` and `br_engine.py` were changed to use the shared `firebase_store.py` helper. Generated account records and working proxy cache writes in `guest_generator.py` now use Firebase. The legacy import script merges missing records and does not delete local source files.

## Intentionally retained
- Static template reads (`templates/*.html`) and static assets are still filesystem reads; they are application resources, not database records.
- Runtime state such as active sockets, asyncio tasks, locks, in-memory bot state, match counters and sessions remains in memory.
- Browser localStorage in `templates/login.html` and `templates/dashboard.html` still holds the browser installation ID; dashboard localStorage also holds dismissed notice titles. These are client-side state and are a known remaining local-persistence exception.
- `guest_generator.py` still creates its former output directory but no longer writes generated account JSON/TXT or proxy cache files there.

## Changed / added files
- Modified: `app.py`, `br_engine.py`, `guest_generator.py`, `requirements.txt`
- Added: `firebase_store.py`, `migrate_local_json_to_firebase.py`, `FIREBASE_MIGRATION_README.md`, `FIREBASE_MIGRATION_AUDIT.md`

## Validation
- All 15 Python source files compile successfully.
- All 9 embedded `exec(compile(...))` blocks in `br_engine.py` compile successfully.
- `app.py` has one embedded block that also fails compilation in the untouched original ZIP (embedded block 8, line 29: unexpected character after line continuation). The same failure exists in the original source and was not introduced by this migration.
- Static inspection found no remaining active JSON/file database read/write calls in `app.py` or `br_engine.py`; remaining `open()` calls in `app.py` read static HTML templates.
- `guest_generator.py` no longer reads or writes persistent local files for generated account/proxy data.

## Not verified / manual requirements
- Firebase Admin SDK is not installed in this execution environment, and no service-account credential was provided. Therefore a live Firebase connection, read/write, restart-persistence test, and full end-to-end workflow test could not be performed.
- The provided web `apiKey` is not a server credential. The project requires a private Firebase service-account JSON configured securely as `FIREBASE_SERVICE_ACCOUNT_JSON` or a mounted file referenced by `GOOGLE_APPLICATION_CREDENTIALS` on both Render and Railway.
- No live legacy JSON records were present in the ZIP. Run `migrate_local_json_to_firebase.py` against the old deployment files before discarding their persistent disk/volume.
- Client-side browser localStorage remains as listed above; therefore this is not a claim that every browser-side persisted value has been moved.

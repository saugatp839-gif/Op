# REXXGLORY Firebase Realtime Database migration

## Storage behavior
The original application and account-generation flow are the baseline. Persistent application records are stored in Firebase Realtime Database; the app does not write its application data to local JSON files. Static templates and transient in-memory runtime state remain local/by design.

The Realtime Database URL is configured directly in `firebase_store.py` as `DATABASE_URL`. It is currently set to `https://tempmail-57378-default-rtdb.firebaseio.com`. Railway environment variables are not required for the database URL.

## Required server credential (cannot be replaced by the web API key)
The supplied Firebase `apiKey` is a public client configuration value. It does not authorize a trusted Python server to write protected database data.

This project uses the Firebase Admin SDK. Create a service-account private key in Firebase Console > Project settings > Service accounts > Generate new private key. Keep it private.

Open `firebase_store.py` and paste the complete downloaded service-account JSON into the `SERVICE_ACCOUNT_JSON` setting. The code includes a clearly marked place for it. Do not use the Firebase Web API key as a substitute.

Never commit the service-account JSON into the ZIP or source repository. The Admin SDK bypasses Realtime Database security rules, so protect this credential and keep authorization checks in the Python application. A service-account key embedded in source code is a secret: do not publish this ZIP or commit the filled-in file to a public GitHub repository. Restrict access to the ZIP and rotate the key if it is exposed.

## Firebase database rules
Do not make the database publicly readable or writable. The Python Admin SDK authenticates with the service account. Set database rules to deny unauthenticated client access, and expose data only through the existing authenticated server routes.

## Deployment
1. Open `firebase_store.py`.
2. Paste the complete Firebase Admin SDK service-account JSON into `SERVICE_ACCOUNT_JSON`.
3. Save the file and deploy this ZIP.
4. Check startup logs for Firebase credential or permission errors.
5. If you have legacy JSON files on an existing persistent disk/container, place/run `migrate_local_json_to_firebase.py` in that same application directory while those files are still available. The importer merges only missing records and never deletes the old files.
6. Confirm the records in Firebase Console > Realtime Database.

## Database paths
- `/users` (username keys are URL-safe base64 encoded)
- `/accounts/by_uid/{uid}`
- `/devices/{uid}`
- `/token_cache/{uid}`
- `/glory`
- `/clan_history`
- `/clan_state/joined_uids`
- `/teams/{group_id}`
- `/coupons`
- `/notices`
- `/generated_accounts/by_uid/{uid}`
- `/generated_accounts/{category}/{uid}`
- `/proxy_cache/working/{sha256}`

## Important limitations / validation
- No legacy runtime JSON data files were included in the supplied ZIP. The ZIP contained source code only, so existing live Render/Railway data cannot be imported from this ZIP. Use the included importer against the old files while they are still accessible.
- Firebase Admin SDK credentials were not supplied, and no live database connection/write/read/restart test could be performed here.
- The browser's installation identifier and dismissed-notice list in `templates/login.html` and `templates/dashboard.html` remain in browser `localStorage`. They are client-local identity/UI state and were not converted in this migration. This is a known remaining local persistence item.
- Generated account JSON records and proxy cache are stored in Firebase. The former plaintext `.txt` export files are no longer written; do not rely on local text exports.
- Static HTML templates/assets and transient in-memory runtime state remain local/by design.

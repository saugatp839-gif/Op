# Central Firebase Realtime Database storage for REXXGLORY.
# Firebase configuration is kept here so Railway variables are not required.
import json
import os
import threading
import firebase_admin
from firebase_admin import credentials, db

# ---------------------------------------------------------------------------
# FIREBASE CONFIGURATION
# ---------------------------------------------------------------------------

# Realtime Database URL supplied by the project owner.
DATABASE_URL = "https://tempmail-57378-default-rtdb.firebaseio.com"

# Paste the COMPLETE Firebase Admin SDK service-account JSON between the
# triple quotes below. Keep the JSON exactly as downloaded from Firebase.
#
# Example format (replace with your real downloaded JSON):
# # Set FIREBASE_SERVICE_ACCOUNT_JSON in Railway Variables to the complete
# service-account JSON (one-line JSON is recommended). Do not commit private keys.
SERVICE_ACCOUNT_JSON = os.environ.get("FIREBASE_SERVICE_ACCOUNT_JSON", "")

# ---------------------------------------------------------------------------

_ROOT = None
_LOCK = threading.RLock()

def initialize():
    global _ROOT
    with _LOCK:
        if _ROOT is not None:
            return _ROOT

        database_url = DATABASE_URL.strip()
        if not database_url.startswith("https://") or (
            "firebaseio.com" not in database_url
            and "firebasedatabase.app" not in database_url
        ):
            raise RuntimeError("DATABASE_URL in firebase_store.py must be a valid Firebase Realtime Database URL")

        existing = firebase_admin._apps.get("[DEFAULT]")
        if existing:
            app = existing
            configured_url = app.options.get("databaseURL")
            if configured_url and configured_url.rstrip("/") != database_url.rstrip("/"):
                raise RuntimeError("Firebase Admin is already initialized with a different database URL")
        else:
            raw = SERVICE_ACCOUNT_JSON.strip()
            if not raw:
                raise RuntimeError(
                    "Firebase service account is missing. Open firebase_store.py and paste "
                    "the complete Firebase Admin service-account JSON into SERVICE_ACCOUNT_JSON."
                )
            try:
                info = json.loads(raw)
            except Exception as exc:
                raise RuntimeError(
                    "SERVICE_ACCOUNT_JSON in firebase_store.py is not valid JSON. "
                    "Paste the complete original service-account JSON."
                ) from exc
            try:
                cred = credentials.Certificate(info)
            except Exception as exc:
                raise RuntimeError(
                    "The JSON in SERVICE_ACCOUNT_JSON is not a valid Firebase service-account credential."
                ) from exc
            app = firebase_admin.initialize_app(cred, {"databaseURL": database_url})

        _ROOT = db.reference("/", app=app)
        return _ROOT

def _ref(path=""):
    initialize()
    clean = str(path or "").strip("/")
    return db.reference("/" + clean if clean else "/", app=firebase_admin.get_app())

def get(path, default=None):
    value = _ref(path).get()
    return default if value is None else value

def set(path, value):
    _ref(path).set(value)
    return value

def update(path, values):
    _ref(path).update(values)
    return True

def delete(path):
    _ref(path).delete()
    return True

def push(path, value):
    return _ref(path).push(value).key

def transaction(path, updater):
    return _ref(path).transaction(updater)

def increment(path, amount=1, minimum=None):
    def change(current):
        value = (current or 0) + amount
        return max(minimum, value) if minimum is not None else value
    return transaction(path, change)

def list_children(path):
    value = get(path, {})
    return value if isinstance(value, dict) else {}

def health_check():
    # A read confirms that credentials, URL and database rules permit access.
    _ref(".info/connected").get()
    return True

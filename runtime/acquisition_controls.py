"""Shared, fail-closed controls for acquisition workflows.

Uses only the Python standard library. All agents must use the same SQLite
database path for suppression and lifecycle events.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

CUSTOMER_TRANSITIONS = {
    "discovered": {"researched", "review_needed", "rejected"},
    "researched": {"enriched", "review_needed", "rejected"},
    "enriched": {"verified", "review_needed", "rejected"},
    "verified": {"qualified", "review_needed", "rejected"},
    "qualified": {"reviewed", "rejected"},
    "review_needed": {"researched", "enriched", "verified", "qualified", "rejected"},
    "reviewed": {"drafted", "approved", "rejected"},
    "drafted": {"approved", "rejected"},
    "approved": {"contacted", "sent", "opportunity", "lost"},
    "contacted": {"replied", "opportunity", "lost"},
    "sent": {"replied", "opportunity", "lost"},
    "replied": {"opportunity", "lost"},
    "opportunity": {"won", "lost"},
    "rejected": set(), "won": set(), "lost": set(),
}
WORKFORCE_TRANSITIONS = {
    "discovered": {"researched", "review_needed", "rejected"},
    "researched": {"enriched", "review_needed", "rejected"},
    "enriched": {"verified", "review_needed", "rejected"},
    "verified": {"qualified", "review_needed", "rejected"},
    "qualified": {"reviewed", "rejected"},
    "review_needed": {"researched", "enriched", "verified", "qualified", "rejected"},
    "reviewed": {"drafted", "approved", "rejected"},
    "drafted": {"approved", "rejected"},
    "approved": {"contacted", "sent"},
    "contacted": {"replied", "offered", "withdrawn"},
    "sent": {"replied", "offered", "withdrawn"},
    "replied": {"offered", "withdrawn"},
    "offered": {"hired", "declined", "withdrawn"},
    "rejected": set(), "hired": set(), "declined": set(), "withdrawn": set(),
}
BLOCKING_STATES = {"suppressed", "opted_out"}
VALID_TARGETS = {"customer", "workforce"}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _connect(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(path), timeout=30)
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("""CREATE TABLE IF NOT EXISTS suppression (
        key_hash TEXT PRIMARY KEY, reason TEXT NOT NULL, scope TEXT NOT NULL,
        created_at TEXT NOT NULL, source_record_id TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS lifecycle_events (
        event_id INTEGER PRIMARY KEY AUTOINCREMENT, record_id TEXT NOT NULL,
        target_type TEXT NOT NULL, from_status TEXT NOT NULL, to_status TEXT NOT NULL,
        actor TEXT NOT NULL, reason TEXT NOT NULL, occurred_at TEXT NOT NULL)""")
    return db


def initialize_controls_store(db_path: str | Path) -> None:
    """Explicitly initialize the shared workspace control database."""
    with _connect(db_path):
        pass


def _identity_values(record: dict) -> set[str]:
    values = set()
    rid = record.get("id")
    if isinstance(rid, str) and rid.strip():
        values.add("id:" + rid.strip().lower())
    email = record.get("business_email")
    if isinstance(email, str) and email.strip():
        values.add("email:" + email.strip().lower())
    phone = record.get("public_business_phone")
    if isinstance(phone, str) and phone.strip():
        digits = re.sub(r"\D", "", phone)
        if digits:
            values.add("phone:" + digits)
    profile = record.get("public_professional_url")
    if isinstance(profile, str) and profile.strip():
        values.add("profile:" + profile.rstrip("/").lower())
    website = record.get("website")
    if isinstance(website, str):
        host = (urlparse(website).hostname or "").lower().removeprefix("www.")
        if host:
            values.add("domain:" + host)
    return values


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def add_suppression(db_path: str | Path, record: dict, reason: str,
                    scope: str = "global") -> int:
    """Add durable suppression. Global scope covers every campaign and channel."""
    if scope != "global":
        raise ValueError("Only global cross-campaign/channel suppression is supported")
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("A suppression reason is required")
    keys = _identity_values(record)
    if not keys:
        raise ValueError("Cannot persist suppression without a stable identifier")
    with _connect(db_path) as db:
        for key in keys:
            db.execute("INSERT OR IGNORE INTO suppression VALUES (?, ?, ?, ?, ?)",
                       (_hash(key), reason.strip(), scope, _now(), str(record.get("id", ""))))
        return len(keys)


def suppression_matches(db_path: str | Path, record: dict) -> bool:
    keys = _identity_values(record)
    if not keys:
        return True  # no reliable identity: fail closed
    with _connect(db_path) as db:
        for key in keys:
            row = db.execute("SELECT 1 FROM suppression WHERE key_hash=? LIMIT 1",
                             (_hash(key),)).fetchone()
            if row:
                return True
    return False


def contact_block_reason(record: dict, channel: str, db_path: str | Path) -> str | None:
    """Return a block reason, or None only when every mandatory gate passes."""
    if not isinstance(record, dict) or record.get("target_type") not in VALID_TARGETS:
        return "invalid_or_missing_target_type"
    if record.get("status") in BLOCKING_STATES or record.get("contact_status") in BLOCKING_STATES:
        return "record_is_suppressed_or_opted_out"
    if not channel or not isinstance(channel, str):
        return "channel_not_specified"
    approval = record.get("contact_approval")
    if not isinstance(approval, dict):
        return "explicit_contact_approval_missing"
    if not all(isinstance(approval.get(k), str) and approval[k].strip()
               for k in ("approved_by", "approved_at", "campaign_id")):
        return "contact_approval_incomplete"
    try:
        dt = datetime.fromisoformat(approval["approved_at"].replace("Z", "+00:00"))
        if dt.tzinfo is None:
            return "contact_approval_timestamp_invalid"
    except ValueError:
        return "contact_approval_timestamp_invalid"
    if approval["campaign_id"] != record.get("campaign_id"):
        return "approval_campaign_mismatch"
    channels = approval.get("channels")
    if not isinstance(channels, list) or any(not isinstance(x, str) for x in channels):
        return "contact_approval_channels_invalid"
    if channel not in channels:
        return "channel_not_approved"
    endpoint_fields = {"email": "business_email", "phone": "public_business_phone",
                       "linkedin": "public_professional_url", "website": "website"}
    endpoint = endpoint_fields.get(channel)
    if endpoint is None or not isinstance(record.get(endpoint), str) or not record[endpoint].strip():
        return "approved_channel_endpoint_missing_or_unsupported"
    if record.get("status") not in {"approved", "contacted"}:
        return "record_not_in_contact_eligible_stage"
    if record.get("contact_status") not in {"approved", "contacted"}:
        return "contact_status_not_approved"
    if not Path(db_path).is_file():
        return "suppression_store_unavailable"
    try:
        if suppression_matches(db_path, record):
            return "suppression_match_or_identity_unverifiable"
    except (OSError, sqlite3.Error):
        return "suppression_store_unavailable"
    return None


def transition_status(db_path: str | Path, record: dict, new_status: str,
                      actor: str, reason: str) -> dict:
    """Validate a path-specific transition and append its immutable audit event."""
    if not isinstance(record, dict) or record.get("target_type") not in VALID_TARGETS:
        raise ValueError("Record target_type must be customer or workforce")
    if not all(isinstance(x, str) and x.strip() for x in (actor, reason, new_status)):
        raise ValueError("actor, reason and new_status are required")
    if not Path(db_path).is_file():
        raise ValueError("Shared controls database is unavailable; lifecycle update blocked")
    old = record.get("status")
    graph = CUSTOMER_TRANSITIONS if record["target_type"] == "customer" else WORKFORCE_TRANSITIONS
    if old not in graph:
        raise ValueError(f"Unknown {record['target_type']} lifecycle state: {old}")
    if old in BLOCKING_STATES:
        raise ValueError("Suppressed and opted-out records are terminal")
    if new_status not in BLOCKING_STATES and new_status not in graph[old]:
        raise ValueError(f"Illegal {record['target_type']} transition: {old} -> {new_status}")
    if new_status in {"contacted", "sent"}:
        raise ValueError("Contact states require the separate contact approval gate")
    decision_states = {"approved", "rejected", "opportunity", "won", "lost",
                       "offered", "hired", "declined", "withdrawn"}
    if new_status in decision_states:
        decision = record.get("lifecycle_approval")
        if not isinstance(decision, dict) or decision.get("decision") != new_status:
            raise ValueError(f"Human lifecycle approval for '{new_status}' is required")
        if not all(isinstance(decision.get(k), str) and decision[k].strip()
                   for k in ("approved_by", "approved_at", "evidence_ref")):
            raise ValueError("Lifecycle approval requires approver, timestamp, and evidence_ref")
        try:
            approved_at = datetime.fromisoformat(decision["approved_at"].replace("Z", "+00:00"))
            if approved_at.tzinfo is None:
                raise ValueError
        except ValueError:
            raise ValueError("Lifecycle approval timestamp must be ISO-8601 with timezone")
    with _connect(db_path) as db:
        db.execute("INSERT INTO lifecycle_events "
                   "(record_id,target_type,from_status,to_status,actor,reason,occurred_at) "
                   "VALUES (?,?,?,?,?,?,?)",
                   (str(record.get("id", "")), record["target_type"], old, new_status,
                    actor.strip(), reason.strip(), _now()))
    updated = dict(record)
    updated["status"] = new_status
    updated["updated_at"] = _now()
    return updated



def record_contact_event(db_path: str | Path, record: dict, new_status: str,
                         channel: str, actor: str, reason: str,
                         evidence_ref: str) -> dict:
    """Record an already-approved external contact; this function never sends."""
    if new_status not in {"contacted", "sent", "replied"}:
        raise ValueError("Contact event must be contacted, sent, or replied")
    if not all(isinstance(x, str) and x.strip()
               for x in (actor, reason, evidence_ref)):
        raise ValueError("actor, reason, and evidence_ref are required")
    old = record.get("status")
    allowed = {"approved": {"contacted", "sent"},
               "contacted": {"sent", "replied"},
               "sent": {"replied"}}
    if new_status not in allowed.get(old, set()):
        raise ValueError(f"Illegal contact event: {old} -> {new_status}")
    if new_status in {"contacted", "sent"}:
        block = contact_block_reason(record, channel, db_path)
        if block:
            raise ValueError(f"Contact blocked: {block}")
    if not Path(db_path).is_file():
        raise ValueError("Shared controls database is unavailable; contact event blocked")
    with _connect(db_path) as db:
        db.execute("INSERT INTO lifecycle_events "
                   "(record_id,target_type,from_status,to_status,actor,reason,occurred_at) "
                   "VALUES (?,?,?,?,?,?,?)",
                   (str(record.get("id", "")), record["target_type"], old, new_status,
                    actor.strip(), f"{reason.strip()} | evidence={evidence_ref.strip()}", _now()))
    updated = dict(record)
    updated["status"] = new_status
    updated["contact_status"] = "replied" if new_status == "replied" else "contacted"
    updated["updated_at"] = _now()
    return updated


def suppress_record(db_path: str | Path, record: dict, reason: str,
                    opted_out: bool = False, actor: str = "system") -> dict:
    """Persist a global suppression and append a terminal lifecycle event."""
    add_suppression(db_path, record, reason, scope="global")
    old = str(record.get("status", "unknown"))
    new = "opted_out" if opted_out else "suppressed"
    with _connect(db_path) as db:
        db.execute("INSERT INTO lifecycle_events "
                   "(record_id,target_type,from_status,to_status,actor,reason,occurred_at) "
                   "VALUES (?,?,?,?,?,?,?)",
                   (str(record.get("id", "")), str(record.get("target_type", "")),
                    old, new, actor, reason.strip(), _now()))
    updated = dict(record)
    updated["status"] = new
    updated["contact_status"] = new
    updated["updated_at"] = _now()
    return updated


def lifecycle_history(db_path: str | Path, record_id: str) -> list[dict]:
    with _connect(db_path) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT record_id,target_type,from_status,to_status,actor,reason,occurred_at "
                          "FROM lifecycle_events WHERE record_id=? ORDER BY event_id",
                          (record_id,)).fetchall()
        return [dict(row) for row in rows]


def filter_contactable(records: list[dict], channel: str, db_path: str | Path) -> tuple[list[dict], list[dict]]:
    allowed, blocked = [], []
    for record in records:
        reason = contact_block_reason(record, channel, db_path)
        (allowed if reason is None else blocked).append(
            record if reason is None else {"id": record.get("id"), "reason": reason})
    return allowed, blocked

"""Owner-configured, account-wide outreach controls.

This module is a policy and audit layer, not a mail transport. A host must expose
its owner-verification callback and provider sender through a trusted boundary.
No message limit or time window is supplied by this module.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _stamp(value: datetime | None = None) -> str:
    return (value or _now()).isoformat()


def _required_text(value: str, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} is required")
    return value.strip()


def _db(path: str | Path) -> sqlite3.Connection:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(target), timeout=30, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS outreach_account_settings (
      account_id TEXT PRIMARY KEY,
      message_limit INTEGER NOT NULL CHECK(message_limit > 0),
      window_seconds INTEGER NOT NULL CHECK(window_seconds > 0),
      updated_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS outreach_campaigns (
      account_id TEXT NOT NULL,
      campaign_id TEXT NOT NULL,
      enabled INTEGER NOT NULL CHECK(enabled IN (0,1)),
      updated_at TEXT NOT NULL,
      PRIMARY KEY(account_id,campaign_id)
    );
    CREATE TABLE IF NOT EXISTS outreach_pauses (
      account_id TEXT NOT NULL,
      scope TEXT NOT NULL CHECK(scope IN ('account','campaign','prospect')),
      scope_id TEXT NOT NULL,
      paused INTEGER NOT NULL CHECK(paused IN (0,1)),
      reason TEXT NOT NULL,
      updated_at TEXT NOT NULL,
      PRIMARY KEY(account_id,scope,scope_id)
    );
    CREATE TABLE IF NOT EXISTS outbound_attempts (
      account_id TEXT NOT NULL,
      message_key TEXT NOT NULL,
      campaign_id TEXT NOT NULL,
      prospect_id TEXT NOT NULL,
      agent_id TEXT NOT NULL,
      recipient_email TEXT,
      status TEXT NOT NULL CHECK(status IN ('reserved','sent','failed','cancelled_before_send')),
      created_at TEXT NOT NULL,
      sent_at TEXT,
      provider_message_id TEXT,
      evidence_ref TEXT,
      PRIMARY KEY(account_id,message_key)
    );
    CREATE INDEX IF NOT EXISTS outbound_window_idx
      ON outbound_attempts(account_id,created_at,status);
    CREATE TABLE IF NOT EXISTS outbound_recipients (
      account_id TEXT NOT NULL,
      message_key TEXT NOT NULL,
      recipient_email TEXT NOT NULL,
      PRIMARY KEY(account_id,message_key,recipient_email),
      FOREIGN KEY(account_id,message_key)
        REFERENCES outbound_attempts(account_id,message_key) ON DELETE CASCADE
    );
    CREATE INDEX IF NOT EXISTS outbound_recipient_idx
      ON outbound_recipients(account_id,recipient_email);
    CREATE TABLE IF NOT EXISTS outreach_events (
      event_id INTEGER PRIMARY KEY AUTOINCREMENT,
      account_id TEXT NOT NULL,
      campaign_id TEXT NOT NULL,
      prospect_id TEXT NOT NULL,
      event_type TEXT NOT NULL,
      evidence_ref TEXT NOT NULL,
      details_json TEXT NOT NULL,
      occurred_at TEXT NOT NULL,
      UNIQUE(account_id,event_type,evidence_ref)
    );
    CREATE TABLE IF NOT EXISTS outreach_settings_history (
      history_id INTEGER PRIMARY KEY AUTOINCREMENT,
      account_id TEXT NOT NULL,
      setting_type TEXT NOT NULL,
      setting_key TEXT NOT NULL,
      setting_json TEXT NOT NULL,
      changed_at TEXT NOT NULL
    );
    CREATE TRIGGER IF NOT EXISTS outreach_settings_history_no_update
      BEFORE UPDATE ON outreach_settings_history BEGIN
        SELECT RAISE(ABORT, 'outreach_settings_history is append-only');
      END;
    CREATE TRIGGER IF NOT EXISTS outreach_settings_history_no_delete
      BEFORE DELETE ON outreach_settings_history BEGIN
        SELECT RAISE(ABORT, 'outreach_settings_history is append-only');
      END;
    CREATE TRIGGER IF NOT EXISTS outreach_events_no_delete
      BEFORE DELETE ON outreach_events BEGIN
        SELECT RAISE(ABORT, 'outreach_events is append-only');
      END;
    CREATE TRIGGER IF NOT EXISTS outreach_events_no_update
      BEFORE UPDATE ON outreach_events BEGIN
        SELECT RAISE(ABORT, 'outreach_events is append-only');
      END;
    CREATE TRIGGER IF NOT EXISTS outbound_attempts_no_delete
      BEFORE DELETE ON outbound_attempts BEGIN
        SELECT RAISE(ABORT, 'outbound_attempts is append-only');
      END;
    CREATE TRIGGER IF NOT EXISTS outbound_recipients_no_delete
      BEFORE DELETE ON outbound_recipients BEGIN
        SELECT RAISE(ABORT, 'outbound_recipients is append-only');
      END;
    CREATE TRIGGER IF NOT EXISTS outbound_attempts_status_guard
      BEFORE UPDATE OF status ON outbound_attempts
      WHEN NOT (OLD.status='reserved' AND NEW.status IN ('sent','failed','cancelled_before_send'))
      BEGIN
        SELECT RAISE(ABORT, 'invalid outbound_attempts status transition');
      END;
    CREATE TRIGGER IF NOT EXISTS outbound_attempts_status_audit_guard
      BEFORE UPDATE OF status ON outbound_attempts
      WHEN OLD.status='reserved' AND NEW.status IN ('sent','failed','cancelled_before_send')
       AND NOT EXISTS (
         SELECT 1 FROM outreach_events e
         WHERE e.account_id=OLD.account_id
           AND e.campaign_id=OLD.campaign_id
           AND e.prospect_id=OLD.prospect_id
           AND e.evidence_ref=NEW.evidence_ref
           AND e.event_type=CASE NEW.status
             WHEN 'sent' THEN 'first_touch_sent'
             WHEN 'failed' THEN 'first_touch_failed'
             WHEN 'cancelled_before_send' THEN 'first_touch_cancelled_before_send'
           END
       )
      BEGIN
        SELECT RAISE(ABORT, 'outbound_attempts status transition requires matching audit event');
      END;
    CREATE TABLE IF NOT EXISTS inbound_processing (
      account_id TEXT NOT NULL,
      message_id TEXT NOT NULL,
      thread_id TEXT NOT NULL,
      campaign_id TEXT,
      prospect_id TEXT,
      status TEXT NOT NULL CHECK(status IN ('received','draft_pending','drafted','ignored','failed')),
      draft_id TEXT,
      evidence_ref TEXT NOT NULL,
      updated_at TEXT NOT NULL,
      PRIMARY KEY(account_id,message_id)
    );
    """)
    outbound_columns = {row[1] for row in db.execute("PRAGMA table_info(outbound_attempts)")}
    if "recipient_email" not in outbound_columns:
        db.execute("ALTER TABLE outbound_attempts ADD COLUMN recipient_email TEXT")
    return db


def _verify_owner(verifier: Callable[..., bool] | None, action: str, **context: str) -> None:
    if not callable(verifier):
        raise PermissionError("Trusted host-side owner verification is unavailable")
    try:
        valid = verifier(action=action, **context)
    except Exception as exc:
        raise PermissionError("Owner verification failed closed") from exc
    if valid is not True:
        raise PermissionError("Owner authorization was not verified")


def _verify_provider(verifier: Callable[..., bool] | None, action: str, **context: str) -> None:
    if not callable(verifier):
        raise PermissionError("Trusted provider evidence verifier is unavailable")
    try:
        valid = verifier(action=action, **context)
    except Exception as exc:
        raise PermissionError("Provider evidence verification failed closed") from exc
    if valid is not True:
        raise PermissionError("Provider evidence was not verified")


def configure_account_limit(
    db_path: str | Path, account_id: str, message_limit: int,
    window_seconds: int, *, owner_verifier: Callable[..., bool] | None = None,
) -> dict:
    """Set a user's limit/window. No default or universal cap is defined."""
    account_id = _required_text(account_id, "account_id")
    if isinstance(message_limit, bool) or not isinstance(message_limit, int) or message_limit <= 0:
        raise ValueError("message_limit must be a positive integer chosen by the owner")
    if isinstance(window_seconds, bool) or not isinstance(window_seconds, int) or window_seconds <= 0:
        raise ValueError("window_seconds must be a positive integer chosen by the owner")
    _verify_owner(owner_verifier, "configure_account_limit", account_id=account_id)
    with _db(db_path) as db:
        db.execute(
            """INSERT INTO outreach_account_settings VALUES (?,?,?,?)
               ON CONFLICT(account_id) DO UPDATE SET
               message_limit=excluded.message_limit,
               window_seconds=excluded.window_seconds,updated_at=excluded.updated_at""",
            (account_id, message_limit, window_seconds, _stamp()),
        )
        db.execute(
            "INSERT INTO outreach_settings_history(account_id,setting_type,setting_key,setting_json,changed_at) VALUES (?,?,?,?,?)",
            (account_id, "account_limit", account_id,
             json.dumps({"message_limit": message_limit, "window_seconds": window_seconds}, sort_keys=True), _stamp()),
        )
    return get_account_policy(db_path, account_id)


def get_account_policy(db_path: str | Path, account_id: str) -> dict | None:
    with _db(db_path) as db:
        row = db.execute(
            "SELECT account_id,message_limit,window_seconds,updated_at "
            "FROM outreach_account_settings WHERE account_id=?", (account_id,)
        ).fetchone()
        return dict(row) if row else None


def set_campaign_enabled(
    db_path: str | Path, account_id: str, campaign_id: str, enabled: bool,
    *, owner_verifier: Callable[..., bool] | None = None,
) -> None:
    account_id = _required_text(account_id, "account_id")
    campaign_id = _required_text(campaign_id, "campaign_id")
    if not isinstance(enabled, bool):
        raise ValueError("enabled must be a boolean")
    _verify_owner(owner_verifier, "set_campaign_enabled",
                  account_id=account_id, campaign_id=campaign_id)
    with _db(db_path) as db:
        db.execute(
            """INSERT INTO outreach_campaigns VALUES (?,?,?,?)
               ON CONFLICT(account_id,campaign_id) DO UPDATE SET
               enabled=excluded.enabled,updated_at=excluded.updated_at""",
            (account_id, campaign_id, int(enabled), _stamp()),
        )
        db.execute(
            "INSERT INTO outreach_settings_history(account_id,setting_type,setting_key,setting_json,changed_at) VALUES (?,?,?,?,?)",
            (account_id, "campaign_enabled", campaign_id, json.dumps({"enabled": enabled}, sort_keys=True), _stamp()),
        )


def set_pause(
    db_path: str | Path, account_id: str, scope: str, scope_id: str = "",
    *, paused: bool, reason: str,
    owner_verifier: Callable[..., bool] | None = None,
) -> None:
    account_id = _required_text(account_id, "account_id")
    if scope not in {"account", "campaign", "prospect"}:
        raise ValueError("scope must be account, campaign, or prospect")
    if scope == "account":
        scope_id = ""
    else:
        scope_id = _required_text(scope_id, "scope_id")
    if not isinstance(paused, bool):
        raise ValueError("paused must be a boolean")
    reason = _required_text(reason, "reason")
    _verify_owner(owner_verifier, "set_pause", account_id=account_id,
                  scope=scope, scope_id=scope_id, paused=str(paused))
    with _db(db_path) as db:
        db.execute(
            """INSERT INTO outreach_pauses VALUES (?,?,?,?,?,?)
               ON CONFLICT(account_id,scope,scope_id) DO UPDATE SET
               paused=excluded.paused,reason=excluded.reason,updated_at=excluded.updated_at""",
            (account_id, scope, scope_id, int(paused), reason, _stamp()),
        )
        db.execute(
            "INSERT INTO outreach_settings_history(account_id,setting_type,setting_key,setting_json,changed_at) VALUES (?,?,?,?,?)",
            (account_id, "pause", scope + ":" + scope_id,
             json.dumps({"paused": paused, "reason": reason}, sort_keys=True), _stamp()),
        )


def pause_reason(db: sqlite3.Connection, account_id: str,
                 campaign_id: str, prospect_id: str) -> str | None:
    scopes = [("account", ""), ("campaign", campaign_id), ("prospect", prospect_id)]
    for scope, scope_id in scopes:
        row = db.execute(
            "SELECT reason FROM outreach_pauses WHERE account_id=? AND scope=? "
            "AND scope_id=? AND paused=1", (account_id, scope, scope_id)
        ).fetchone()
        if row:
            return f"paused:{scope}:{row['reason']}"
    return None


def _suppressed(db_path: str | Path, record: dict) -> bool:
    try:
        from .acquisition_controls import suppression_matches, normalize_email
    except ImportError:
        try:
            from acquisition_controls import suppression_matches, normalize_email
        except ImportError as exc:
            raise RuntimeError("Suppression control is unavailable; sending blocked") from exc
    if not Path(db_path).is_file() or suppression_matches(db_path, record):
        return True
    return False


def reserve_first_touch(
    db_path: str | Path, *, account_id: str, message_key: str,
    campaign_id: str, prospect_id: str, agent_id: str, record: dict,
    channel: str, sent_sync_evidence_ref: str,
    owner_verifier: Callable[..., bool] | None = None,
    provider_verifier: Callable[..., bool] | None = None,
    now: datetime | None = None,
) -> dict:
    """Atomically reserve one first-touch slot across all agents on this account.

    The host verifier must establish the owner's campaign/send authorization.
    A reservation consumes allowance until confirmed failed or reconciled.
    """
    account_id = _required_text(account_id, "account_id")
    message_key = _required_text(message_key, "message_key")
    campaign_id = _required_text(campaign_id, "campaign_id")
    prospect_id = _required_text(prospect_id, "prospect_id")
    agent_id = _required_text(agent_id, "agent_id")
    if not isinstance(record, dict) or str(record.get("id", "")) != prospect_id:
        raise ValueError("record identity does not match prospect_id")
    if record.get("campaign_id") != campaign_id:
        raise ValueError("record campaign does not match campaign_id")
    if record.get("target_type") not in {"customer", "workforce"}:
        raise ValueError("record target_type is invalid")
    if record.get("status") not in {"approved", "contacted"}:
        raise PermissionError("Prospect is not in an owner-approved contact stage")
    if record.get("contact_status") not in {"approved", "contacted"}:
        raise PermissionError("Prospect contact status is not approved")
    if not isinstance(record.get("business_email"), str) or not record["business_email"].strip():
        raise ValueError("A verified email endpoint is required")
    if channel != "email":
        raise ValueError("This first-touch sender currently supports email only")
    _verify_owner(owner_verifier, "send_first_touch", account_id=account_id,
                  campaign_id=campaign_id, prospect_id=prospect_id, channel=channel)
    if _suppressed(db_path, record):
        raise PermissionError("Recipient is suppressed or suppression cannot be verified")
    instant = now or _now()
    if instant.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    with _db(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        if _suppressed(db_path, record):
            raise PermissionError("Recipient is suppressed or suppression cannot be verified")
        prior = db.execute(
            "SELECT status FROM outbound_attempts WHERE account_id=? AND message_key=?",
            (account_id, message_key),
        ).fetchone()
        if prior:
            raise ValueError(f"Duplicate message key already exists ({prior['status']})")
        campaign = db.execute(
            "SELECT enabled FROM outreach_campaigns WHERE account_id=? AND campaign_id=?",
            (account_id, campaign_id),
        ).fetchone()
        if not campaign or campaign["enabled"] != 1:
            raise PermissionError("Campaign is not explicitly enabled by the owner")
        blocked = pause_reason(db, account_id, campaign_id, prospect_id)
        if blocked:
            raise PermissionError(blocked)
        already_contacted = db.execute(
            """SELECT 1 FROM outbound_recipients r
               JOIN outbound_attempts a
                 ON a.account_id=r.account_id AND a.message_key=r.message_key
               WHERE r.account_id=? AND r.recipient_email=?
                 AND a.status IN ('reserved','sent') LIMIT 1""",
            (account_id, normalize_email(record["business_email"])),
        ).fetchone()
        if already_contacted:
            raise PermissionError("This recipient already has a reserved or confirmed outbound message on this account")
        policy = db.execute(
            "SELECT message_limit,window_seconds FROM outreach_account_settings WHERE account_id=?",
            (account_id,),
        ).fetchone()
        if not policy:
            raise PermissionError("Owner has not configured a sending-account limit and window")
        sent_sync_evidence_ref = _required_text(
            sent_sync_evidence_ref, "sent_sync_evidence_ref"
        )
        _verify_provider(
            provider_verifier, "verify_sent_mailbox_sync",
            account_id=account_id, window_seconds=str(policy["window_seconds"]),
            evidence_ref=sent_sync_evidence_ref,
        )
        _event(db, account_id, "__account__", "__account__",
               "sent_mailbox_reconciled", sent_sync_evidence_ref,
               {"window_seconds": policy["window_seconds"]})
        cutoff = _stamp(instant - timedelta(seconds=policy["window_seconds"]))
        used = db.execute(
            """SELECT COUNT(*) AS n FROM outbound_attempts
               WHERE account_id=? AND (
                 (status='reserved' AND created_at>=?) OR
                 (status='sent' AND COALESCE(sent_at,created_at)>=?)
               )""",
            (account_id, cutoff, cutoff),
        ).fetchone()["n"]
        if used >= policy["message_limit"]:
            raise PermissionError("Owner-configured rolling sending limit reached")
        db.execute(
            """INSERT INTO outbound_attempts
               (account_id,message_key,campaign_id,prospect_id,agent_id,recipient_email,status,created_at)
               VALUES (?,?,?,?,?,?,'reserved',?)""",
            (account_id, message_key, campaign_id, prospect_id, agent_id,
             normalize_email(record["business_email"]), _stamp(instant)),
        )
        db.execute(
            "INSERT INTO outbound_recipients VALUES (?,?,?)",
            (account_id, message_key, normalize_email(record["business_email"])),
        )
        return {"account_id": account_id, "message_key": message_key,
                "campaign_id": campaign_id, "prospect_id": prospect_id,
                "status": "reserved", "used_before_reservation": used,
                "limit": policy["message_limit"], "window_seconds": policy["window_seconds"]}


def confirm_sent(
    db_path: str | Path, account_id: str, message_key: str,
    provider_message_id: str, evidence_ref: str,
    *, provider_verifier: Callable[..., bool] | None = None,
) -> None:
    provider_message_id = _required_text(provider_message_id, "provider_message_id")
    evidence_ref = _required_text(evidence_ref, "evidence_ref")
    _verify_provider(provider_verifier, "verify_sent_message",
                     account_id=account_id, provider_message_id=provider_message_id,
                     evidence_ref=evidence_ref)
    with _db(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT campaign_id,prospect_id,status FROM outbound_attempts "
            "WHERE account_id=? AND message_key=?", (account_id, message_key)
        ).fetchone()
        if not row or row["status"] != "reserved":
            raise ValueError("Only an existing reserved send can be confirmed")
        _event(db, account_id, row["campaign_id"], row["prospect_id"],
               "first_touch_sent", evidence_ref,
               {"provider_message_id": provider_message_id})
        db.execute(
            """UPDATE outbound_attempts SET status='sent',sent_at=?,
               provider_message_id=?,evidence_ref=?
               WHERE account_id=? AND message_key=?""",
            (_stamp(), provider_message_id, evidence_ref, account_id, message_key),
        )


def fail_send(db_path: str | Path, account_id: str, message_key: str,
              evidence_ref: str, *,
              provider_verifier: Callable[..., bool] | None = None) -> None:
    """Release allowance only after trusted provider verification of a failure."""
    evidence_ref = _required_text(evidence_ref, "evidence_ref")
    _verify_provider(provider_verifier, "verify_failed_send",
                     account_id=account_id, message_key=message_key,
                     evidence_ref=evidence_ref)
    with _db(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT campaign_id,prospect_id,status FROM outbound_attempts "
            "WHERE account_id=? AND message_key=?", (account_id, message_key)
        ).fetchone()
        if not row or row["status"] != "reserved":
            raise ValueError("Only an existing reserved send can be failed")
        _event(db, account_id, row["campaign_id"], row["prospect_id"],
               "first_touch_failed", evidence_ref, {})
        db.execute(
            "UPDATE outbound_attempts SET status='failed',evidence_ref=? "
            "WHERE account_id=? AND message_key=?",
            (evidence_ref, account_id, message_key),
        )


def record_external_sent(
    db_path: str | Path, account_id: str, provider_message_id: str,
    occurred_at: datetime, evidence_ref: str, recipient_email: str | None = None,
    *, recipient_emails: list[str] | None = None,
    provider_verifier: Callable[..., bool] | None = None,
) -> None:
    """Import a sent message made outside this runtime into the shared account counter."""
    provider_message_id = _required_text(provider_message_id, "provider_message_id")
    evidence_ref = _required_text(evidence_ref, "evidence_ref")
    _verify_provider(provider_verifier, "verify_sent_message",
                     account_id=account_id, provider_message_id=provider_message_id,
                     evidence_ref=evidence_ref)
    if occurred_at.tzinfo is None:
        raise ValueError("occurred_at must be timezone-aware")
    key = "provider:" + provider_message_id
    recipients = set()
    if recipient_email is not None:
        recipients.add(normalize_email(_required_text(recipient_email, "recipient_email")))
    if recipient_emails is not None:
        if not isinstance(recipient_emails, list):
            raise ValueError("recipient_emails must be a list")
        recipients.update(normalize_email(_required_text(item, "recipient_email"))
                          for item in recipient_emails)
    with _db(db_path) as db:
        db.execute(
            """INSERT OR IGNORE INTO outbound_attempts
               (account_id,message_key,campaign_id,prospect_id,agent_id,recipient_email,status,
                created_at,sent_at,provider_message_id,evidence_ref)
               VALUES (?,?,'__external__','__external__','provider_sync',?,'sent',?,?,?,?)""",
            (account_id, key, recipient_email, _stamp(occurred_at), _stamp(occurred_at),
             provider_message_id, evidence_ref),
        )
        for recipient in recipients:
            db.execute(
                "INSERT OR IGNORE INTO outbound_recipients VALUES (?,?,?)",
                (account_id, key, recipient),
            )


def _event(db: sqlite3.Connection, account_id: str, campaign_id: str,
           prospect_id: str, event_type: str, evidence_ref: str,
           details: dict) -> None:
    db.execute(
        """INSERT OR IGNORE INTO outreach_events
           (account_id,campaign_id,prospect_id,event_type,evidence_ref,details_json,occurred_at)
           VALUES (?,?,?,?,?,?,?)""",
        (account_id, campaign_id, prospect_id, event_type, evidence_ref,
         json.dumps(details, ensure_ascii=False, sort_keys=True), _stamp()),
    )


def record_outreach_event(
    db_path: str | Path, *, account_id: str, campaign_id: str,
    prospect_id: str, event_type: str, evidence_ref: str,
    details: dict | None = None,
    evidence_verifier: Callable[..., bool] | None = None,
) -> None:
    allowed = {
        "prospect_qualified", "draft_created", "inbound_received",
        "reply_analyzed", "reply_draft_created", "user_reply_sent",
        "follow_up_drafted", "negotiation", "offer_made",
        "offer_accepted", "offer_rejected", "deal_won", "deal_lost",
    }
    if event_type not in allowed:
        raise ValueError("Unsupported outreach event type")
    evidence_ref = _required_text(evidence_ref, "evidence_ref")
    if not isinstance(details or {}, dict):
        raise ValueError("details must be an object")
    _verify_provider(evidence_verifier, "verify_outreach_event",
                     account_id=account_id, campaign_id=campaign_id,
                     prospect_id=prospect_id, event_type=event_type,
                     evidence_ref=evidence_ref)
    with _db(db_path) as db:
        _event(db, account_id, campaign_id, prospect_id,
               event_type, evidence_ref, details or {})


def register_inbound(
    db_path: str | Path, *, account_id: str, message_id: str,
    thread_id: str, evidence_ref: str, campaign_id: str | None = None,
    prospect_id: str | None = None,
    provider_verifier: Callable[..., bool] | None = None,
) -> bool:
    """Register a provider message once. Returns False for an already-seen ID."""
    account_id = _required_text(account_id, "account_id")
    message_id = _required_text(message_id, "message_id")
    thread_id = _required_text(thread_id, "thread_id")
    evidence_ref = _required_text(evidence_ref, "evidence_ref")
    _verify_provider(provider_verifier, "verify_inbound_message",
                     account_id=account_id, message_id=message_id,
                     thread_id=thread_id, evidence_ref=evidence_ref)
    with _db(db_path) as db:
        cursor = db.execute(
            """INSERT OR IGNORE INTO inbound_processing
               (account_id,message_id,thread_id,campaign_id,prospect_id,status,
                evidence_ref,updated_at) VALUES (?,?,?,?,?,'received',?,?)""",
            (account_id, message_id, thread_id, campaign_id, prospect_id,
             evidence_ref, _stamp()),
        )
        if cursor.rowcount:
            _event(db, account_id, campaign_id or "__unmatched__",
                   prospect_id or "__unmatched__", "inbound_received",
                   evidence_ref, {"message_id": message_id, "thread_id": thread_id})
            return True
        return False


def record_inbound_draft_candidate(db_path: str | Path, account_id: str,
                                   message_id: str, draft_id: str) -> None:
    """Persist the returned draft ID before verification to prevent duplicate drafts."""
    draft_id = _required_text(draft_id, "draft_id")
    with _db(db_path) as db:
        row = db.execute(
            "SELECT status,draft_id FROM inbound_processing "
            "WHERE account_id=? AND message_id=?", (account_id, message_id)
        ).fetchone()
        if not row:
            raise ValueError("Inbound message must be registered before draft creation")
        if row["status"] in {"draft_pending", "drafted"}:
            if row["draft_id"] != draft_id:
                raise ValueError("A different draft is already linked to this inbound message")
            return
        if row["status"] != "received":
            raise ValueError("Inbound message is not in a draftable state")
        db.execute(
            "UPDATE inbound_processing SET status='draft_pending',draft_id=?,updated_at=? "
            "WHERE account_id=? AND message_id=?",
            (draft_id, _stamp(), account_id, message_id),
        )


def mark_inbound_drafted(db_path: str | Path, account_id: str,
                         message_id: str, draft_id: str, *,
                         provider_verifier: Callable[..., bool] | None = None) -> None:
    draft_id = _required_text(draft_id, "draft_id")
    _verify_provider(provider_verifier, "verify_gmail_draft",
                     account_id=account_id, message_id=message_id, draft_id=draft_id)
    with _db(db_path) as db:
        row = db.execute(
            "SELECT campaign_id,prospect_id,status,draft_id FROM inbound_processing "
            "WHERE account_id=? AND message_id=?", (account_id, message_id)
        ).fetchone()
        if not row:
            raise ValueError("Inbound message must be registered before draft completion")
        if row["status"] == "drafted":
            if row["draft_id"] != draft_id:
                raise ValueError("A different draft is already linked to this inbound message")
            return
        if row["status"] != "draft_pending" or row["draft_id"] != draft_id:
            raise ValueError("The exact Gmail draft must be recorded before verification")
        db.execute(
            "UPDATE inbound_processing SET status='drafted',updated_at=? "
            "WHERE account_id=? AND message_id=?",
            (_stamp(), account_id, message_id),
        )
        _event(db, account_id, row["campaign_id"] or "__unmatched__",
               row["prospect_id"] or "__unmatched__", "reply_draft_created",
               "gmail-draft:" + draft_id, {"inbound_message_id": message_id})


def inbound_state(db_path: str | Path, account_id: str, message_id: str) -> dict | None:
    with _db(db_path) as db:
        row = db.execute(
            "SELECT * FROM inbound_processing WHERE account_id=? AND message_id=?",
            (account_id, message_id),
        ).fetchone()
        return dict(row) if row else None


def outreach_history(db_path: str | Path, account_id: str,
                     prospect_id: str | None = None) -> list[dict]:
    query = "SELECT * FROM outreach_events WHERE account_id=?"
    params: list[str] = [account_id]
    if prospect_id:
        query += " AND prospect_id=?"
        params.append(prospect_id)
    query += " ORDER BY event_id"
    with _db(db_path) as db:
        return [dict(row) for row in db.execute(query, params).fetchall()]

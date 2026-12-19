"""Host-neutral Gmail orchestration helpers.

A real host must inject authenticated Gmail operations and trusted verifiers.
This module never stores credentials and does not create its own scheduler.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Callable

try:
    from .outreach_policy import (
        get_account_policy, record_external_sent, reserve_first_touch,
        confirm_sent, fail_send, register_inbound, inbound_state,
        mark_inbound_drafted, record_inbound_draft_candidate,
    )
except ImportError:
    from outreach_policy import (
        get_account_policy, record_external_sent, reserve_first_touch,
        confirm_sent, fail_send, register_inbound, inbound_state,
        mark_inbound_drafted, record_inbound_draft_candidate,
    )


def send_first_touch(
    db_path, *, gmail, account_id: str, message_key: str,
    campaign_id: str, prospect_id: str, agent_id: str, record: dict,
    to: str, subject: str, body: str,
    owner_verifier: Callable[..., bool],
    provider_verifier: Callable[..., bool],
    now: datetime | None = None,
) -> dict:
    """Reconcile Sent, reserve the shared allowance, then send one first-touch.

    Gmail adapter contract:
      list_sent_since(cutoff_iso) -> {
        complete: bool, evidence_ref: str,
        messages: [{id, internal_date, evidence_ref}, ...]
      }
      send_message(to=..., subject=..., body=...) -> {
        status: 'sent'|'failed'|'unknown', id?: str,
        definitive?: bool, evidence_ref?: str
      }

    Unknown outcomes retain the reservation. They must be reconciled before retry.
    """
    instant = now or datetime.now(timezone.utc)
    if instant.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    if not isinstance(to, str) or to.strip().lower() != str(record.get("business_email", "")).strip().lower():
        raise PermissionError("First-touch recipient must match the prospect's approved email")
    policy = get_account_policy(db_path, account_id)
    if not policy:
        raise PermissionError("Owner has not configured a sending-account limit and window")
    cutoff = instant - timedelta(seconds=policy["window_seconds"])
    sent_scan = gmail.list_sent_since(cutoff.isoformat())
    if not isinstance(sent_scan, dict) or sent_scan.get("complete") is not True:
        raise PermissionError("Sent mailbox could not be completely reconciled; sending blocked")
    messages = sent_scan.get("messages")
    if not isinstance(messages, list):
        raise PermissionError("Sent mailbox scan did not return a verified message list")
    for item in messages:
        if not isinstance(item, dict):
            raise PermissionError("Sent mailbox scan contains an invalid message record")
        message_id = item.get("id")
        internal_date = item.get("internal_date")
        evidence_ref = item.get("evidence_ref")
        recipients = item.get("recipients")
        if not all(isinstance(x, str) and x.strip()
                   for x in (message_id, internal_date, evidence_ref)):
            raise PermissionError("Sent mailbox message lacks provider evidence")
        if not isinstance(recipients, list) or not recipients or any(
            not isinstance(value, str) or not value.strip() for value in recipients
        ):
            raise PermissionError("Sent mailbox recipient details are incomplete")
        try:
            occurred_at = datetime.fromisoformat(internal_date.replace("Z", "+00:00"))
        except ValueError as exc:
            raise PermissionError("Sent mailbox timestamp is invalid") from exc
        record_external_sent(
            db_path, account_id, message_id, occurred_at, evidence_ref,
            recipient_emails=recipients, provider_verifier=provider_verifier,
        )
    sync_evidence_ref = sent_scan.get("evidence_ref")
    if not isinstance(sync_evidence_ref, str) or not sync_evidence_ref.strip():
        raise PermissionError("Sent mailbox scan evidence is missing")
    reservation = reserve_first_touch(
        db_path, account_id=account_id, message_key=message_key,
        campaign_id=campaign_id, prospect_id=prospect_id, agent_id=agent_id,
        record=record, channel="email", sent_sync_evidence_ref=sync_evidence_ref,
        owner_verifier=owner_verifier, provider_verifier=provider_verifier,
        now=instant,
    )
    try:
        result = gmail.send_message(to=to, subject=subject, body=body)
    except Exception:
        # A transport exception may happen after Gmail accepted the message.
        # Keep the reservation occupied until Sent-folder reconciliation.
        raise
    if not isinstance(result, dict):
        raise RuntimeError("Gmail send outcome is unknown; reservation retained for reconciliation")
    if result.get("status") == "failed" and result.get("definitive") is True:
        failure_evidence = result.get("evidence_ref")
        if not isinstance(failure_evidence, str) or not failure_evidence.strip():
            raise RuntimeError("Definitive failure evidence is missing; reservation retained")
        fail_send(db_path, account_id, message_key, failure_evidence,
                  provider_verifier=provider_verifier)
        raise RuntimeError("Gmail confirmed that the message was not sent")
    provider_message_id = result.get("id") or result.get("messageId")
    if result.get("status") != "sent" or not isinstance(provider_message_id, str) or not provider_message_id.strip():
        raise RuntimeError("Gmail send outcome is unknown; reservation retained for reconciliation")
    evidence_ref = result.get("evidence_ref")
    if not isinstance(evidence_ref, str) or not evidence_ref.strip():
        raise RuntimeError("Sent message evidence is missing; reservation retained for reconciliation")
    confirm_sent(
        db_path, account_id, message_key, provider_message_id, evidence_ref,
        provider_verifier=provider_verifier,
    )
    return {**reservation, "status": "sent", "provider_message_id": provider_message_id}


def prepare_inbox_replies(
    db_path, *, gmail, account_id: str, messages: list[dict],
    match_thread: Callable[[dict], dict | None],
    build_reply: Callable[[dict, dict], dict | None],
    provider_verifier: Callable[..., bool],
) -> list[dict]:
    """Create one verified Gmail draft per new inbound provider message.

    Each message item must contain id, threadId, and evidence_ref. The host's
    match_thread returns campaign_id/prospect_id or None. build_reply returns
    to, subject, body, and replyToMessageId. No reply is ever sent.
    """
    results = []
    for message in messages:
        if not isinstance(message, dict):
            results.append({"status": "blocked", "reason": "invalid_message"})
            continue
        message_id = message.get("id")
        thread_id = message.get("threadId")
        evidence_ref = message.get("evidence_ref")
        if not all(isinstance(x, str) and x.strip()
                   for x in (message_id, thread_id, evidence_ref)):
            results.append({"status": "blocked", "reason": "missing_provider_message_identity"})
            continue
        thread = gmail.get_thread(thread_id)
        match = match_thread(thread)
        campaign_id = match.get("campaign_id") if isinstance(match, dict) else None
        prospect_id = match.get("prospect_id") if isinstance(match, dict) else None
        created = register_inbound(
            db_path, account_id=account_id, message_id=message_id,
            thread_id=thread_id, evidence_ref=evidence_ref,
            campaign_id=campaign_id, prospect_id=prospect_id,
            provider_verifier=provider_verifier,
        )
        state = inbound_state(db_path, account_id, message_id)
        if state and state.get("status") == "drafted":
            results.append({"message_id": message_id, "status": "already_drafted",
                            "draft_id": state.get("draft_id")})
            continue
        if state and state.get("status") == "draft_pending":
            mark_inbound_drafted(
                db_path, account_id, message_id, state["draft_id"],
                provider_verifier=provider_verifier,
            )
            results.append({"message_id": message_id, "status": "drafted_after_verification",
                            "draft_id": state["draft_id"]})
            continue
        if not created and (not state or state.get("status") != "received"):
            results.append({"message_id": message_id, "status": "already_processed"})
            continue
        if not isinstance(match, dict) or not campaign_id or not prospect_id:
            results.append({"message_id": message_id, "status": "needs_review",
                            "reason": "prospect_or_campaign_not_matched"})
            continue
        draft_data = build_reply(thread, match)
        if not isinstance(draft_data, dict):
            results.append({"message_id": message_id, "status": "needs_review",
                            "reason": "reply_not_ready"})
            continue
        required = ("to", "subject", "body", "replyToMessageId")
        if any(not isinstance(draft_data.get(k), str) or not draft_data[k].strip()
               for k in required):
            results.append({"message_id": message_id, "status": "blocked",
                            "reason": "reply_draft_fields_missing"})
            continue
        draft = gmail.create_draft(
            to=draft_data["to"], subject=draft_data["subject"],
            body=draft_data["body"], replyToMessageId=draft_data["replyToMessageId"],
        )
        draft_id = draft.get("id") if isinstance(draft, dict) else None
        if not isinstance(draft_id, str) or not draft_id.strip():
            results.append({"message_id": message_id, "status": "draft_outcome_unknown"})
            continue
        record_inbound_draft_candidate(db_path, account_id, message_id, draft_id)
        mark_inbound_drafted(
            db_path, account_id, message_id, draft_id,
            provider_verifier=provider_verifier,
        )
        results.append({"message_id": message_id, "status": "drafted",
                        "draft_id": draft_id, "created_new": created})
    return results

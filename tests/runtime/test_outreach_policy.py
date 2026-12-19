import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from runtime.outreach_policy import (
    configure_account_limit, get_account_policy, set_campaign_enabled, set_pause,
    reserve_first_touch, confirm_sent, fail_send, record_external_sent,
    register_inbound, record_inbound_draft_candidate, mark_inbound_drafted, inbound_state,
    record_outreach_event, outreach_history,
)
from runtime.acquisition_controls import initialize_controls_store, normalize_email


def owner_ok(**_kwargs):
    return True


def provider_ok(**_kwargs):
    return True


def prospect():
    return {
        "id": "prospect-1", "campaign_id": "campaign-1",
        "target_type": "customer", "status": "approved",
        "contact_status": "approved", "business_email": "person@example.test",
        "website": "https://example.test",
    }


class OutreachPolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "shared.sqlite3"
        initialize_controls_store(self.db)
        self.account = "mailbox@example.test"
        self.now = datetime.now(timezone.utc)
        self.record = prospect()

    def tearDown(self):
        self.temp.cleanup()

    def configure(self, limit=2, window=86400):
        configure_account_limit(
            self.db, self.account, limit, window, owner_verifier=owner_ok
        )
        set_campaign_enabled(
            self.db, self.account, "campaign-1", True, owner_verifier=owner_ok
        )

    def reserve(self, message_key, agent="agent-a"):
        return reserve_first_touch(
            self.db, account_id=self.account, message_key=message_key,
            campaign_id="campaign-1", prospect_id="prospect-1",
            agent_id=agent, record=self.record, channel="email",
            owner_verifier=owner_ok, provider_verifier=provider_ok,
            sent_sync_evidence_ref="gmail:sent-search/complete", now=self.now,
        )

    def test_no_universal_default_and_missing_limit_blocks(self):
        self.assertIsNone(get_account_policy(self.db, self.account))
        set_campaign_enabled(
            self.db, self.account, "campaign-1", True, owner_verifier=owner_ok
        )
        with self.assertRaisesRegex(PermissionError, "not configured"):
            self.reserve("message-1")

    def test_owner_configuration_requires_trusted_verifier(self):
        with self.assertRaisesRegex(PermissionError, "verification is unavailable"):
            configure_account_limit(self.db, self.account, 100, 86400)
        self.configure(limit=17, window=3600)
        self.assertEqual(get_account_policy(self.db, self.account)["message_limit"], 17)
        self.assertEqual(get_account_policy(self.db, self.account)["window_seconds"], 3600)

    def test_limit_is_shared_across_agents_on_same_account(self):
        self.configure(limit=1)
        self.reserve("first", "agent-one")
        other = dict(self.record, id="prospect-2", business_email="other@example.test")
        with self.assertRaisesRegex(PermissionError, "limit reached"):
            reserve_first_touch(
                self.db, account_id=self.account, message_key="second",
                campaign_id="campaign-1", prospect_id="prospect-2",
                agent_id="agent-two", record=other, channel="email",
                sent_sync_evidence_ref="gmail:sent-search/complete",
                owner_verifier=owner_ok, provider_verifier=provider_ok,
                now=self.now,
            )

    def test_failed_provider_send_releases_reserved_slot(self):
        self.configure(limit=1)
        self.reserve("first")
        fail_send(self.db, self.account, "first", "provider-error-confirmed",
                  provider_verifier=provider_ok)
        self.assertEqual(self.reserve("second")["status"], "reserved")

    def test_duplicate_message_key_cannot_be_reserved_twice(self):
        self.configure()
        self.reserve("same-message")
        with self.assertRaisesRegex(ValueError, "Duplicate message key"):
            self.reserve("same-message", "agent-two")

    def test_account_campaign_and_prospect_pauses_block(self):
        self.configure()
        set_pause(self.db, self.account, "campaign", "campaign-1",
                  paused=True, reason="owner pause", owner_verifier=owner_ok)
        with self.assertRaisesRegex(PermissionError, "paused:campaign"):
            self.reserve("paused-campaign")
        set_pause(self.db, self.account, "campaign", "campaign-1",
                  paused=False, reason="owner resume", owner_verifier=owner_ok)
        set_pause(self.db, self.account, "prospect", "prospect-1",
                  paused=True, reason="stop this person", owner_verifier=owner_ok)
        with self.assertRaisesRegex(PermissionError, "paused:prospect"):
            self.reserve("paused-prospect")

    def test_account_pause_is_shared_by_every_campaign_and_agent(self):
        self.configure()
        set_pause(self.db, self.account, "account", paused=True,
                  reason="freeze all outreach", owner_verifier=owner_ok)
        with self.assertRaisesRegex(PermissionError, "paused:account"):
            self.reserve("paused-account")

    def test_campaign_must_be_explicitly_enabled(self):
        configure_account_limit(
            self.db, self.account, 5, 86400, owner_verifier=owner_ok
        )
        with self.assertRaisesRegex(PermissionError, "not explicitly enabled"):
            self.reserve("not-enabled")

    def test_send_confirmation_requires_provider_evidence(self):
        self.configure()
        self.reserve("first")
        with self.assertRaisesRegex(PermissionError, "provider evidence verifier"):
            confirm_sent(self.db, self.account, "first", "gmail-msg-1", "gmail:sent/1")
        confirm_sent(
            self.db, self.account, "first", "gmail-msg-1", "gmail:sent/1",
            provider_verifier=provider_ok,
        )
        event_types = [item["event_type"] for item in outreach_history(self.db, self.account)]
        self.assertIn("first_touch_sent", event_types)

    def test_external_sends_are_counted_only_with_provider_verification(self):
        with self.assertRaisesRegex(PermissionError, "provider evidence verifier"):
            record_external_sent(
                self.db, self.account, "gmail-msg-outside", self.now, "gmail:sent/outside"
            )
        record_external_sent(
            self.db, self.account, "gmail-msg-outside", self.now, "gmail:sent/outside",
            provider_verifier=provider_ok,
        )
        self.configure(limit=1)
        with self.assertRaisesRegex(PermissionError, "limit reached"):
            self.reserve("after-external-send")

    def test_manual_sent_to_prospect_blocks_duplicate_first_touch(self):
        record_external_sent(
            self.db, self.account, "manual-sent-1", self.now,
            "gmail:sent/manual-sent-1", recipient_email="person@example.test",
            provider_verifier=provider_ok,
        )
        self.configure(limit=20)
        with self.assertRaisesRegex(PermissionError, "already has a reserved or confirmed"):
            self.reserve("duplicate-after-manual-send")

    def test_suppression_blocks_even_when_owner_and_campaign_are_enabled(self):
        self.configure()
        from runtime.acquisition_controls import add_suppression
        suppressed = dict(self.record, business_email="person@example.test")
        add_suppression(self.db, suppressed, "unsubscribe")
        self.record["business_email"] = "person+campaign@example.test"
        with self.assertRaisesRegex(PermissionError, "suppressed"):
            self.reserve("suppressed")

    def test_inbound_message_is_idempotent_and_draft_is_linked(self):
        first = register_inbound(
            self.db, account_id=self.account, message_id="in-1",
            thread_id="thread-1", evidence_ref="gmail:message/in-1",
            campaign_id="campaign-1", prospect_id="prospect-1",
            provider_verifier=provider_ok,
        )
        second = register_inbound(
            self.db, account_id=self.account, message_id="in-1",
            thread_id="thread-1", evidence_ref="gmail:message/in-1",
            campaign_id="campaign-1", prospect_id="prospect-1",
            provider_verifier=provider_ok,
        )
        self.assertTrue(first)
        self.assertFalse(second)
        record_inbound_draft_candidate(self.db, self.account, "in-1", "draft-1")
        mark_inbound_drafted(
            self.db, self.account, "in-1", "draft-1",
            provider_verifier=provider_ok,
        )
        self.assertEqual(inbound_state(self.db, self.account, "in-1")["status"], "drafted")
        self.assertEqual(inbound_state(self.db, self.account, "in-1")["draft_id"], "draft-1")

    def test_inbound_and_draft_records_fail_without_provider_verifier(self):
        with self.assertRaisesRegex(PermissionError, "provider evidence verifier"):
            register_inbound(
                self.db, account_id=self.account, message_id="in-2",
                thread_id="thread-2", evidence_ref="unverified",
            )
        with self.assertRaisesRegex(PermissionError, "provider evidence verifier"):
            mark_inbound_drafted(self.db, self.account, "in-2", "draft-2")

    def test_unverified_draft_candidate_is_reused_instead_of_duplicated(self):
        register_inbound(
            self.db, account_id=self.account, message_id="in-pending",
            thread_id="thread-pending", evidence_ref="gmail:message/in-pending",
            campaign_id="campaign-1", prospect_id="prospect-1",
            provider_verifier=provider_ok,
        )
        record_inbound_draft_candidate(
            self.db, self.account, "in-pending", "draft-pending"
        )
        with self.assertRaisesRegex(PermissionError, "not verified"):
            mark_inbound_drafted(
                self.db, self.account, "in-pending", "draft-pending",
                provider_verifier=lambda **_kwargs: False,
            )
        self.assertEqual(inbound_state(self.db, self.account, "in-pending")["status"],
                         "draft_pending")
        mark_inbound_drafted(
            self.db, self.account, "in-pending", "draft-pending",
            provider_verifier=provider_ok,
        )
        self.assertEqual(inbound_state(self.db, self.account, "in-pending")["status"],
                         "drafted")

    def test_general_events_require_evidence_verification(self):
        with self.assertRaisesRegex(PermissionError, "provider evidence verifier"):
            record_outreach_event(
                self.db, account_id=self.account, campaign_id="campaign-1",
                prospect_id="prospect-1", event_type="negotiation",
                evidence_ref="invented",
            )
        record_outreach_event(
            self.db, account_id=self.account, campaign_id="campaign-1",
            prospect_id="prospect-1", event_type="negotiation",
            evidence_ref="gmail:thread/123", evidence_verifier=provider_ok,
            details={"summary": "Price discussion"},
        )
        self.assertEqual(outreach_history(self.db, self.account)[0]["event_type"],
                         "negotiation")

    def test_unapproved_prospect_state_blocks_reservation(self):
        self.configure()
        self.record["contact_status"] = "not_reviewed"
        with self.assertRaisesRegex(PermissionError, "contact status is not approved"):
            self.reserve("unreviewed")


class EmailNormalizationRegressionTests(unittest.TestCase):
    def test_plus_tags_are_removed_for_all_domains(self):
        self.assertEqual(normalize_email(" Victim+promo@Example.com "), "victim@example.com")

    def test_gmail_dots_and_googlemail_alias_are_canonicalized(self):
        self.assertEqual(normalize_email("vic.tim+tag@gmail.com"), "victim@gmail.com")
        self.assertEqual(normalize_email("victim@googlemail.com"), "victim@gmail.com")

    def test_case_variants_share_a_key(self):
        self.assertEqual(normalize_email("Person@Example.com"),
                         normalize_email("person+sales@example.com"))

class AppendOnlyAuditRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "audit.sqlite3"
        initialize_controls_store(self.db)
        self.account = "audit@example.test"
        self.now = datetime.now(timezone.utc)
        configure_account_limit(self.db, self.account, 3, 3600, owner_verifier=owner_ok)
        set_campaign_enabled(self.db, self.account, "campaign-1", True, owner_verifier=owner_ok)
        reserve_first_touch(
            self.db, account_id=self.account, message_key="attempt-1",
            campaign_id="campaign-1", prospect_id="prospect-1", agent_id="agent",
            record=prospect(), channel="email", sent_sync_evidence_ref="sent-scan",
            owner_verifier=owner_ok, provider_verifier=provider_ok,
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_outbound_attempt_delete_is_rejected(self):
        import sqlite3
        with sqlite3.connect(self.db) as db, self.assertRaises(sqlite3.IntegrityError):
            db.execute("DELETE FROM outbound_attempts WHERE message_key='attempt-1'")

    def test_outbound_recipient_delete_is_rejected(self):
        import sqlite3
        with sqlite3.connect(self.db) as db, self.assertRaises(sqlite3.IntegrityError):
            db.execute("DELETE FROM outbound_recipients WHERE message_key='attempt-1'")

    def test_outreach_event_update_and_delete_are_rejected(self):
        import sqlite3
        record_outreach_event(
            self.db, account_id=self.account, campaign_id="campaign-1",
            prospect_id="prospect-1", event_type="test_event",
            evidence_ref="evidence-1", evidence_verifier=provider_ok,
        )
        with sqlite3.connect(self.db) as db:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE outreach_events SET details_json='{}' WHERE evidence_ref='evidence-1'")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM outreach_events WHERE evidence_ref='evidence-1'")

    def test_settings_changes_are_recorded_append_only(self):
        import sqlite3
        with sqlite3.connect(self.db) as db:
            rows = db.execute("SELECT setting_type FROM outreach_settings_history ORDER BY history_id").fetchall()
        self.assertIn(("account_limit",), rows)
        self.assertIn(("campaign_enabled",), rows)

    def test_settings_history_cannot_be_updated_or_deleted(self):
        import sqlite3
        with sqlite3.connect(self.db) as db:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE outreach_settings_history SET setting_json='{}'")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM outreach_settings_history")

    def test_status_transition_requires_matching_audit_event(self):
        import sqlite3
        with sqlite3.connect(self.db) as db:
            with self.assertRaisesRegex(sqlite3.IntegrityError, "requires matching audit event"):
                db.execute(
                    "UPDATE outbound_attempts SET status='sent',evidence_ref='evidence-no-event' "
                    "WHERE account_id=? AND message_key='attempt-1'", (self.account,)
                )

    def test_status_transition_and_audit_event_are_atomic(self):
        import sqlite3
        from runtime.outreach_policy import _db, _event
        evidence = "gmail:sent/atomic-test"
        with _db(self.db) as db:
            db.execute("BEGIN IMMEDIATE")
            _event(db, self.account, "campaign-1", "prospect-1",
                   "first_touch_sent", evidence, {"provider_message_id": "gmail-atomic"})
            db.execute(
                "UPDATE outbound_attempts SET status='sent',evidence_ref=? "
                "WHERE account_id=? AND message_key='attempt-1'",
                (evidence, self.account),
            )
        with sqlite3.connect(self.db) as db:
            status = db.execute(
                "SELECT status FROM outbound_attempts WHERE message_key='attempt-1'"
            ).fetchone()[0]
            event_count = db.execute(
                "SELECT COUNT(*) FROM outreach_events WHERE evidence_ref=?", (evidence,)
            ).fetchone()[0]
        self.assertEqual(status, "sent")
        self.assertEqual(event_count, 1)


if __name__ == "__main__":
    unittest.main()

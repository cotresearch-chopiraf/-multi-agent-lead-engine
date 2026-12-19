import tempfile
import unittest
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "runtime"))

from acquisition_controls import (
    add_suppression, contact_block_reason, filter_contactable,
    lifecycle_history, transition_status, suppress_record, suppression_matches, record_contact_event,
    save_record, get_record, list_records,
)


class AcquisitionControlTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "controls.sqlite3"
        # Explicitly initialize the shared control store.
        add_suppression(self.db, {"id": "seed", "website": "https://seed.example"}, "seed")
        self.record = {
            "id": "customer-1", "workspace_id": "ws-a", "target_type": "customer",
            "campaign_id": "camp-a", "entity_kind": "organization",
            "display_name": "Example Co", "status": "discovered", "contact_status": "not_reviewed",
            "customer_fit": {"segment": "SMB"}, "workforce_fit": None,
            "sources": [{"url": "https://example.com/about",
                         "observed_at": "2026-12-18T10:00:00Z",
                         "claim": "Company profile", "verification_status": "source_observed"}],
            "created_at": "2026-12-18T10:00:00Z", "updated_at": "2026-12-18T10:00:00Z",
            "business_email": "sales@example.com", "public_business_phone": "+212600000000", "website": "https://example.com",
            "contact_approval": {
                "approved_by": "human-reviewer", "approved_at": "2026-12-18T10:00:00Z",
                "campaign_id": "camp-a", "channels": ["email"]
            },
            "lifecycle_approval": {
                "approved_by": "human-reviewer", "approved_at": "2026-12-18T10:00:00Z",
                "decision": "approved", "evidence_ref": "review-1"
            }
        }
        save_record(self.db, self.record)

    def tearDown(self):
        self.temp.cleanup()

    def stored_record(self):
        return {
            "id": "persist-1", "workspace_id": "ws-1", "campaign_id": "camp-1",
            "target_type": "customer", "entity_kind": "organization",
            "display_name": "Example Ltd", "website": "https://example.com",
            "public_professional_url": None, "business_email": "sales@example.com",
            "public_business_phone": "+212600000000", "location": "Morocco",
            "professional_summary": None, "customer_fit": {"segment": "SMB"},
            "workforce_fit": None, "status": "discovered", "contact_status": "not_reviewed",
            "sources": [{"url": "https://example.com/about",
                         "observed_at": "2026-12-18T10:00:00Z",
                         "claim": "Company profile", "verification_status": "source_observed"}],
            "created_at": "2026-12-18T10:00:00Z", "updated_at": "2026-12-18T10:00:00Z"
        }

    def test_persistent_record_store_and_pipeline_filtering(self):
        item = self.stored_record()
        save_record(self.db, item)
        self.assertEqual(get_record(self.db, "ws-1", "persist-1")["status"], "discovered")
        self.assertEqual(len(list_records(self.db, "ws-1", "customer")), 1)
        self.assertEqual(list_records(self.db, "ws-other"), [])

    def test_imported_optout_record_seeds_global_suppression(self):
        item = self.stored_record()
        item["status"] = "opted_out"
        item["contact_status"] = "opted_out"
        item["suppression_reason"] = "previous opt-out"
        save_record(self.db, item)
        self.assertEqual(get_record(self.db, "ws-1", "persist-1")["status"], "opted_out")
        self.assertTrue(suppression_matches(self.db, item))
        self.assertEqual(contact_block_reason(item, "email", self.db),
                         "record_is_suppressed_or_opted_out")

    def test_imported_approved_state_requires_lifecycle_approval(self):
        item = self.stored_record()
        item["status"] = "approved"
        item["lifecycle_approval"] = {
            "approved_by": "reviewer", "approved_at": "2026-12-18T10:00:00Z",
            "decision": "approved", "evidence_ref": "review-1"
        }
        with self.assertRaisesRegex(ValueError, "must start as discovered"):
            save_record(self.db, item)

    def test_new_terminal_customer_and_workforce_states_are_rejected(self):
        customer = self.stored_record()
        customer["status"] = "won"
        customer["lifecycle_approval"] = {
            "approved_by": "reviewer", "approved_at": "2026-12-18T10:00:00Z",
            "decision": "won", "evidence_ref": "contract-1"
        }
        with self.assertRaisesRegex(ValueError, "must start as discovered"):
            save_record(self.db, customer)

        candidate = self.stored_record()
        candidate.update({
            "id": "candidate-1", "target_type": "workforce", "entity_kind": "person",
            "customer_fit": None, "workforce_fit": {"skills": ["Python"]},
            "status": "offered",
            "lifecycle_approval": {
                "approved_by": "reviewer", "approved_at": "2026-12-18T10:00:00Z",
                "decision": "offered", "evidence_ref": "offer-1"
            }
        })
        with self.assertRaisesRegex(ValueError, "must start as discovered"):
            save_record(self.db, candidate)

    def test_persistent_store_rejects_direct_status_edits(self):
        item = self.stored_record()
        save_record(self.db, item)
        item["status"] = "qualified"
        with self.assertRaisesRegex(ValueError, "Direct status edits"):
            save_record(self.db, item)

    def test_sqlite_blocks_direct_status_and_history_mutation(self):
        connection = sqlite3.connect(str(self.db))
        try:
            with self.assertRaisesRegex(sqlite3.IntegrityError, "status changes require a lifecycle event"):
                connection.execute(
                    "UPDATE prospects SET status='researched' WHERE workspace_id='ws-a' AND id='customer-1'"
                )
            with self.assertRaisesRegex(sqlite3.IntegrityError, "append-only"):
                connection.execute("UPDATE lifecycle_events SET reason='forged' WHERE record_id='customer-1'")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "append-only"):
                connection.execute("DELETE FROM lifecycle_events WHERE record_id='customer-1'")
            add_suppression(self.db, self.record, "test opt-out")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "suppression entries are immutable"):
                connection.execute("DELETE FROM suppression")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "new records must start"):
                connection.execute(
                    "INSERT INTO prospects VALUES ('ws-a','forged','camp-a','customer','won','{}','now')"
                )
        finally:
            connection.close()

    def test_lifecycle_transition_updates_persistent_record(self):
        item = self.stored_record()
        save_record(self.db, item)
        updated = transition_status(self.db, item, "researched", "reviewer", "research completed")
        self.assertEqual(get_record(self.db, "ws-1", "persist-1")["status"], "researched")
        self.assertEqual(updated["status"], "researched")

    def test_lifecycle_update_fails_when_shared_store_missing(self):
        missing = Path(self.temp.name) / "absent.sqlite3"
        item = dict(self.record, status="discovered")
        with self.assertRaisesRegex(ValueError, "Shared controls database"):
            transition_status(missing, item, "researched", "operator", "research completed")

    def test_missing_store_fails_closed(self):
        missing = Path(self.temp.name) / "missing.sqlite3"
        self.assertEqual(contact_block_reason(self.record, "email", missing),
                         "suppression_store_unavailable")

    def test_explicit_approval_and_empty_store_allow_reviewed_contact(self):
        self.assertEqual(contact_block_reason(self.record, "email", self.db), "trusted_human_approval_verifier_unavailable")

    def test_approved_channel_without_endpoint_blocks(self):
        item = dict(self.record, business_email=None)
        self.assertEqual(contact_block_reason(item, "email", self.db),
                         "trusted_human_approval_verifier_unavailable")

    def test_contact_event_requires_gate_and_only_records_no_sending(self):
        with self.assertRaisesRegex(ValueError, "trusted_human_approval_verifier_unavailable"):
            record_contact_event(self.db, self.record, "contacted", "email",
                                 "operator", "approval text is not trusted", "mail-123")
        self.assertEqual(get_record(self.db, "ws-a", "customer-1")["status"], "discovered")
        self.assertEqual(len(lifecycle_history(self.db, "customer-1")), 1)

    def test_suppressed_contact_event_is_rejected(self):
        add_suppression(self.db, self.record, "unsubscribe")
        with self.assertRaisesRegex(ValueError, "Contact blocked"):
            record_contact_event(self.db, self.record, "contacted", "email",
                                 "operator", "attempt", "mail-124")

    def test_unsupported_contact_channel_fails_schema_gate(self):
        item = dict(self.record, contact_approval=dict(self.record["contact_approval"], channels=["instagram"]))
        self.assertEqual(contact_block_reason(item, "instagram", self.db), "record_validation_failed")

    def test_invalid_record_fails_contact_gate(self):
        item = dict(self.record, sources=[])
        self.assertEqual(contact_block_reason(item, "email", self.db), "record_validation_failed")

    def test_campaign_mismatch_blocks(self):
        item = dict(self.record, contact_approval=dict(self.record["contact_approval"], campaign_id="other"))
        self.assertEqual(contact_block_reason(item, "email", self.db), "trusted_human_approval_verifier_unavailable")

    def test_channel_mismatch_blocks(self):
        self.assertEqual(contact_block_reason(self.record, "phone", self.db), "trusted_human_approval_verifier_unavailable")

    def test_no_human_approval_blocks(self):
        item = dict(self.record, contact_approval=None)
        self.assertEqual(contact_block_reason(item, "email", self.db), "trusted_human_approval_verifier_unavailable")

    def test_record_optout_blocks_even_with_approval(self):
        item = dict(self.record, status="opted_out")
        self.assertEqual(contact_block_reason(item, "email", self.db), "record_is_suppressed_or_opted_out")

    def test_global_suppression_crosses_campaigns_and_channels(self):
        add_suppression(self.db, self.record, "user opted out")
        other = dict(self.record, campaign_id="camp-b",
                     contact_approval=dict(self.record["contact_approval"], campaign_id="camp-b",
                                           channels=["email", "phone"]))
        self.assertEqual(contact_block_reason(other, "phone", self.db),
                         "suppression_match_or_identity_unverifiable")

    def test_missing_identity_fails_closed(self):
        item = dict(self.record, business_email=None, website=None)
        self.assertTrue(suppression_matches(self.db, {"id": None, "business_email": None,
                                                       "public_business_phone": None,
                                                       "public_professional_url": None, "website": None}))

    def test_filter_returns_only_allowed_and_reasons_for_blocked(self):
        add_suppression(self.db, self.record, "do not contact")
        allowed, blocked = filter_contactable([self.record], "email", self.db)
        self.assertEqual(allowed, [])
        self.assertEqual(blocked[0]["reason"], "suppression_match_or_identity_unverifiable")

    def test_customer_transition_is_recorded(self):
        updated = transition_status(self.db, self.record, "researched", "operator", "research completed")
        self.assertEqual(updated["status"], "researched")
        history = lifecycle_history(self.db, "customer-1")
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["from_status"], "__created__")
        self.assertEqual(history[1]["from_status"], "discovered")
        self.assertEqual(history[1]["to_status"], "researched")

    def test_illegal_customer_transition_is_rejected_without_mutation(self):
        item = dict(self.record, status="discovered")
        with self.assertRaises(ValueError):
            transition_status(self.db, item, "won", "operator", "invalid jump")
        self.assertEqual(item["status"], "discovered")
        self.assertEqual(len(lifecycle_history(self.db, "customer-1")), 1)

    def test_terminal_decision_requires_human_evidence(self):
        item = dict(self.record, status="opportunity")
        with self.assertRaisesRegex(ValueError, "Trusted human lifecycle approval verifier is unavailable"):
            transition_status(self.db, item, "won", "agent", "no approval")

    def test_workforce_cannot_be_marked_won(self):
        candidate = dict(self.record, id="candidate-1", target_type="workforce",
                         status="offered", customer_fit=None, workforce_fit={"skills": ["Python"]})
        with self.assertRaises(ValueError):
            transition_status(self.db, candidate, "won", "operator", "invalid workforce terminal")

    def test_blocked_status_cannot_bypass_global_suppression_api(self):
        item = dict(self.record, status="qualified")
        with self.assertRaisesRegex(ValueError, "Use suppress_record"):
            transition_status(self.db, item, "opted_out", "operator", "opt out")
        self.assertEqual(len(lifecycle_history(self.db, "customer-1")), 1)

    def test_suppression_writes_terminal_status_and_history(self):
        updated = suppress_record(self.db, self.record, "unsubscribe requested",
                                  opted_out=True, actor="human")
        self.assertEqual(updated["status"], "opted_out")
        self.assertEqual(updated["contact_status"], "opted_out")
        history = lifecycle_history(self.db, "customer-1")
        self.assertEqual(history[-1]["to_status"], "opted_out")
        with self.assertRaises(ValueError):
            transition_status(self.db, updated, "researched", "operator", "try to revive")

    def test_contact_transition_requires_separate_gate(self):
        item = dict(self.record, status="approved")
        with self.assertRaisesRegex(ValueError, "separate contact approval gate"):
            transition_status(self.db, item, "contacted", "operator", "attempt")
        self.assertEqual(len(lifecycle_history(self.db, "customer-1")), 1)


if __name__ == "__main__":
    unittest.main()

import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "runtime"))

from acquisition_controls import (
    add_suppression, contact_block_reason, filter_contactable,
    lifecycle_history, transition_status, suppress_record, suppression_matches, record_contact_event,
    save_record, get_record, list_records,
)


def owner_ok(**_kwargs):
    return True


class AcquisitionControlTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "controls.sqlite3"
        # Explicitly initialize the shared control store.
        add_suppression(self.db, {"id": "seed", "website": "https://seed.example"}, "seed")
        self.record = {
            "id": "customer-1", "workspace_id": "ws-a", "target_type": "customer",
            "campaign_id": "camp-a", "entity_kind": "organization",
            "display_name": "Example Co", "status": "approved", "contact_status": "approved",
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
            "workforce_fit": None, "status": "verified", "contact_status": "not_reviewed",
            "sources": [{"url": "https://example.com/about",
                         "observed_at": "2026-12-18T10:00:00Z",
                         "claim": "Company profile", "verification_status": "source_observed"}],
            "created_at": "2026-12-18T10:00:00Z", "updated_at": "2026-12-18T10:00:00Z"
        }

    def test_persistent_record_store_and_pipeline_filtering(self):
        item = self.stored_record()
        save_record(self.db, item)
        self.assertEqual(get_record(self.db, "ws-1", "persist-1")["status"], "verified")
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
        self.assertEqual(contact_block_reason(item, "email", self.db, owner_verifier=owner_ok),
                         "record_is_suppressed_or_opted_out")

    def test_imported_approved_state_requires_lifecycle_approval(self):
        item = self.stored_record()
        item["status"] = "approved"
        with self.assertRaisesRegex(ValueError, "lifecycle_approval is required"):
            save_record(self.db, item)

    def test_persistent_store_rejects_direct_status_edits(self):
        item = self.stored_record()
        save_record(self.db, item)
        item["status"] = "qualified"
        with self.assertRaisesRegex(ValueError, "Direct status edits"):
            save_record(self.db, item)

    def test_lifecycle_transition_updates_persistent_record(self):
        item = self.stored_record()
        save_record(self.db, item)
        updated = transition_status(self.db, item, "qualified", "reviewer", "fit confirmed")
        self.assertEqual(get_record(self.db, "ws-1", "persist-1")["status"], "qualified")
        self.assertEqual(updated["status"], "qualified")

    def test_lifecycle_update_fails_when_shared_store_missing(self):
        missing = Path(self.temp.name) / "absent.sqlite3"
        item = dict(self.record, status="discovered")
        with self.assertRaisesRegex(ValueError, "Shared controls database"):
            transition_status(missing, item, "researched", "operator", "research completed")

    def test_missing_store_fails_closed(self):
        missing = Path(self.temp.name) / "missing.sqlite3"
        self.assertEqual(contact_block_reason(self.record, "email", missing, owner_verifier=owner_ok),
                         "suppression_store_unavailable")

    def test_explicit_approval_fields_do_not_replace_trusted_owner_verifier(self):
        self.assertEqual(contact_block_reason(self.record, "email", self.db),
                         "trusted_owner_verifier_unavailable")
        self.assertIsNone(contact_block_reason(
            self.record, "email", self.db, owner_verifier=owner_ok
        ))

    def test_approved_channel_without_endpoint_blocks(self):
        item = dict(self.record, business_email=None)
        self.assertEqual(contact_block_reason(item, "email", self.db, owner_verifier=owner_ok),
                         "approved_channel_endpoint_missing_or_unsupported")

    def test_contact_event_requires_gate_and_only_records_no_sending(self):
        updated = record_contact_event(self.db, self.record, "contacted", "email",
                                       "operator", "approved message sent manually", "mail-123", owner_verifier=owner_ok)
        self.assertEqual(updated["status"], "contacted")
        self.assertEqual(lifecycle_history(self.db, "customer-1")[-1]["to_status"], "contacted")
        sent = record_contact_event(self.db, updated, "sent", "email",
                                    "operator", "follow-up approved", "mail-124", owner_verifier=owner_ok)
        self.assertEqual(sent["status"], "sent")

    def test_suppressed_contact_event_is_rejected(self):
        add_suppression(self.db, self.record, "unsubscribe")
        with self.assertRaisesRegex(ValueError, "Contact blocked"):
            record_contact_event(self.db, self.record, "contacted", "email",
                                 "operator", "attempt", "mail-124", owner_verifier=owner_ok)

    def test_unsupported_contact_channel_fails_schema_gate(self):
        item = dict(self.record, contact_approval=dict(self.record["contact_approval"], channels=["instagram"]))
        self.assertEqual(contact_block_reason(item, "instagram", self.db, owner_verifier=owner_ok), "record_validation_failed")

    def test_invalid_record_fails_contact_gate(self):
        item = dict(self.record, sources=[])
        self.assertEqual(contact_block_reason(item, "email", self.db, owner_verifier=owner_ok), "record_validation_failed")

    def test_campaign_mismatch_blocks(self):
        item = dict(self.record, contact_approval=dict(self.record["contact_approval"], campaign_id="other"))
        self.assertEqual(contact_block_reason(item, "email", self.db, owner_verifier=owner_ok), "approval_campaign_mismatch")

    def test_channel_mismatch_blocks(self):
        self.assertEqual(contact_block_reason(self.record, "phone", self.db, owner_verifier=owner_ok), "channel_not_approved")

    def test_no_human_approval_blocks(self):
        item = dict(self.record, contact_approval=None)
        self.assertEqual(contact_block_reason(item, "email", self.db, owner_verifier=owner_ok), "explicit_contact_approval_missing")

    def test_record_optout_blocks_even_with_approval(self):
        item = dict(self.record, status="opted_out")
        self.assertEqual(contact_block_reason(item, "email", self.db, owner_verifier=owner_ok), "record_is_suppressed_or_opted_out")

    def test_global_suppression_crosses_campaigns_and_channels(self):
        add_suppression(self.db, self.record, "user opted out")
        other = dict(self.record, campaign_id="camp-b",
                     contact_approval=dict(self.record["contact_approval"], campaign_id="camp-b",
                                           channels=["email", "phone"]))
        self.assertEqual(contact_block_reason(other, "phone", self.db, owner_verifier=owner_ok),
                         "suppression_match_or_identity_unverifiable")

    def test_missing_identity_fails_closed(self):
        item = dict(self.record, business_email=None, website=None)
        self.assertTrue(suppression_matches(self.db, {"id": None, "business_email": None,
                                                       "public_business_phone": None,
                                                       "public_professional_url": None, "website": None}))

    def test_filter_returns_only_allowed_and_reasons_for_blocked(self):
        add_suppression(self.db, self.record, "do not contact")
        allowed, blocked = filter_contactable([self.record], "email", self.db, owner_verifier=owner_ok)
        self.assertEqual(allowed, [])
        self.assertEqual(blocked[0]["reason"], "suppression_match_or_identity_unverifiable")

    def test_customer_transition_is_recorded(self):
        first = dict(self.record, lifecycle_approval={
            "approved_by": "director", "approved_at": "2026-12-18T12:00:00Z",
            "decision": "opportunity", "evidence_ref": "opportunity-review"
        })
        first = transition_status(self.db, first, "opportunity", "operator", "qualified opportunity")
        second = dict(first, lifecycle_approval={
            "approved_by": "director", "approved_at": "2026-12-18T13:00:00Z",
            "decision": "won", "evidence_ref": "contract-123"
        })
        updated = transition_status(self.db, second, "won", "operator", "contract signed")
        self.assertEqual(updated["status"], "won")
        history = lifecycle_history(self.db, "customer-1")
        self.assertEqual(len(history), 3)
        self.assertEqual(history[0]["from_status"], "__created__")
        self.assertEqual(history[1]["from_status"], "approved")
        self.assertEqual(history[1]["to_status"], "opportunity")
        self.assertEqual(history[2]["from_status"], "opportunity")
        self.assertEqual(history[2]["to_status"], "won")
        self.assertEqual(history[2]["actor"], "operator")

    def test_illegal_customer_transition_is_rejected_without_mutation(self):
        item = dict(self.record, status="discovered")
        with self.assertRaises(ValueError):
            transition_status(self.db, item, "won", "operator", "invalid jump")
        self.assertEqual(item["status"], "discovered")
        self.assertEqual(len(lifecycle_history(self.db, "customer-1")), 1)

    def test_terminal_decision_requires_human_evidence(self):
        item = dict(self.record, status="opportunity")
        with self.assertRaisesRegex(ValueError, "Human lifecycle approval"):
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

    def test_stale_record_cannot_overwrite_authoritative_suppression_state(self):
        stale = dict(self.record)
        suppress_record(self.db, self.record, "unsubscribe requested",
                        opted_out=True, actor="human")
        with self.assertRaisesRegex(ValueError, "Stale record state"):
            suppress_record(self.db, stale, "second stale attempt",
                            opted_out=False, actor="agent")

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

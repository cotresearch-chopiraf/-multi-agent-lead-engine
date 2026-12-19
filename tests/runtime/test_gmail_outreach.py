import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from runtime.acquisition_controls import initialize_controls_store
from runtime.outreach_policy import (
    configure_account_limit, set_campaign_enabled, inbound_state,
)
from runtime.gmail_outreach import send_first_touch, prepare_inbox_replies


def owner_ok(**_kwargs):
    return True


def provider_ok(**_kwargs):
    return True


def record():
    return {
        "id": "prospect-1", "campaign_id": "campaign-1",
        "target_type": "customer", "status": "approved",
        "contact_status": "approved", "business_email": "person@example.test",
        "website": "https://example.test",
    }


class FakeGmail:
    def __init__(self):
        self.send_calls = 0
        self.draft_calls = 0
        self.sent_scan_complete = True
        self.send_result = {"status": "sent", "id": "sent-1",
                            "evidence_ref": "gmail:sent/sent-1"}

    def list_sent_since(self, _cutoff):
        return {"complete": self.sent_scan_complete,
                "evidence_ref": "gmail:sent-query/complete", "messages": []}

    def send_message(self, **_kwargs):
        self.send_calls += 1
        return self.send_result

    def get_thread(self, thread_id):
        return {"id": thread_id, "messages": [
            {"id": "in-1", "plaintextBody": "Please send more details."}
        ]}

    def create_draft(self, **_kwargs):
        self.draft_calls += 1
        return {"id": "draft-" + str(self.draft_calls)}


class GmailOutreachTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "shared.sqlite3"
        initialize_controls_store(self.db)
        self.account = "mailbox@example.test"
        configure_account_limit(
            self.db, self.account, 3, 86400, owner_verifier=owner_ok
        )
        set_campaign_enabled(
            self.db, self.account, "campaign-1", True, owner_verifier=owner_ok
        )
        self.gmail = FakeGmail()

    def tearDown(self):
        self.temp.cleanup()

    def test_first_touch_reconciles_then_sends_and_confirms(self):
        result = send_first_touch(
            self.db, gmail=self.gmail, account_id=self.account,
            message_key="first-touch-1", campaign_id="campaign-1",
            prospect_id="prospect-1", agent_id="agent-a", record=record(),
            to="person@example.test", subject="Hello", body="A short introduction.",
            owner_verifier=owner_ok, provider_verifier=provider_ok,
        )
        self.assertEqual(result["status"], "sent")
        self.assertEqual(self.gmail.send_calls, 1)

    def test_incomplete_sent_scan_blocks_before_send(self):
        self.gmail.sent_scan_complete = False
        with self.assertRaisesRegex(PermissionError, "could not be completely reconciled"):
            send_first_touch(
                self.db, gmail=self.gmail, account_id=self.account,
                message_key="first-touch-2", campaign_id="campaign-1",
                prospect_id="prospect-1", agent_id="agent-a", record=record(),
                to="person@example.test", subject="Hello", body="Hello",
                owner_verifier=owner_ok, provider_verifier=provider_ok,
            )
        self.assertEqual(self.gmail.send_calls, 0)

    def test_ambiguous_send_keeps_reservation_and_blocks_retry(self):
        self.gmail.send_result = {"status": "unknown"}
        with self.assertRaisesRegex(RuntimeError, "reservation retained"):
            send_first_touch(
                self.db, gmail=self.gmail, account_id=self.account,
                message_key="ambiguous-1", campaign_id="campaign-1",
                prospect_id="prospect-1", agent_id="agent-a", record=record(),
                to="person@example.test", subject="Hello", body="Hello",
                owner_verifier=owner_ok, provider_verifier=provider_ok,
            )
        with self.assertRaisesRegex(ValueError, "Duplicate message key"):
            send_first_touch(
                self.db, gmail=self.gmail, account_id=self.account,
                message_key="ambiguous-1", campaign_id="campaign-1",
                prospect_id="prospect-1", agent_id="agent-b", record=record(),
                to="person@example.test", subject="Hello", body="Hello",
                owner_verifier=owner_ok, provider_verifier=provider_ok,
            )
        self.assertEqual(self.gmail.send_calls, 1)

    def test_inbox_creates_one_draft_per_provider_message(self):
        messages = [{"id": "in-1", "threadId": "thread-1",
                     "evidence_ref": "gmail:message/in-1"}]
        def match(_thread):
            return {"campaign_id": "campaign-1", "prospect_id": "prospect-1"}
        def build(_thread, _match):
            return {"to": "person@example.test", "subject": "Re: Hello",
                    "body": "Thanks for your reply.",
                    "replyToMessageId": "in-1"}
        first = prepare_inbox_replies(
            self.db, gmail=self.gmail, account_id=self.account,
            messages=messages, match_thread=match, build_reply=build,
            provider_verifier=provider_ok,
        )
        second = prepare_inbox_replies(
            self.db, gmail=self.gmail, account_id=self.account,
            messages=messages, match_thread=match, build_reply=build,
            provider_verifier=provider_ok,
        )
        self.assertEqual(first[0]["status"], "drafted")
        self.assertEqual(second[0]["status"], "already_drafted")
        self.assertEqual(self.gmail.draft_calls, 1)
        self.assertEqual(inbound_state(self.db, self.account, "in-1")["status"], "drafted")


if __name__ == "__main__":
    unittest.main()

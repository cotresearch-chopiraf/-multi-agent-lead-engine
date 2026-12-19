import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "runtime"))
import acquisition_runtime as runtime


def record(**overrides):
    value = {
        "id": "org-1", "workspace_id": "ws-a", "campaign_id": "camp-a",
        "target_type": "customer", "entity_kind": "organization", "display_name": "Example Co",
        "website": "https://example.com", "public_professional_url": None,
        "business_email": None, "public_business_phone": None, "location": "Morocco",
        "professional_summary": None, "customer_fit": {"segment": "SMB"}, "workforce_fit": None,
        "status": "verified", "contact_status": "not_reviewed",
        "sources": [{"url": "https://example.com/about", "observed_at": "2026-12-18T10:00:00Z",
                     "claim": "Company profile", "verification_status": "source_observed"}],
        "created_at": "2026-12-18T10:00:00Z", "updated_at": "2026-12-18T10:00:00Z"
    }
    value.update(overrides)
    return value


class RuntimeTests(unittest.TestCase):
    def test_rejects_non_object_and_unknown_properties(self):
        self.assertTrue(any("record must be an object" in e
                            for e in runtime.validate_record(["not", "an", "object"])))
        bad = record(unexpected_agent_field="must not pass")
        self.assertTrue(any("unknown properties are not allowed" in e
                            for e in runtime.validate_record(bad)))

    def test_valid_customer_record(self):
        self.assertEqual(runtime.validate_record(record()), [])

    def test_workforce_requires_person_and_customer_fit_null(self):
        candidate = record(target_type="workforce", entity_kind="organization")
        self.assertTrue(any("entity_kind=person" in e for e in runtime.validate_record(candidate)))
        candidate["entity_kind"] = "person"
        candidate["customer_fit"] = None
        candidate["workforce_fit"] = {"skills": ["Python"]}
        self.assertEqual(runtime.validate_record(candidate), [])

    def test_rejects_malformed_enums_and_timezone_naive_timestamps(self):
        bad = record(target_type=["customer"], status=["verified"], created_at="2026-12-18T10:00:00")
        errors = runtime.validate_record(bad)
        self.assertTrue(any("target_type must be customer or workforce" in e for e in errors))
        self.assertTrue(any("unsupported" in e and "lifecycle status" in e for e in errors))
        self.assertTrue(any("ISO-8601 datetime" in e for e in errors))

    def test_lifecycle_statuses_are_scoped_to_customer_or_workforce(self):
        workforce = record(target_type="workforce", entity_kind="person", customer_fit=None,
                           workforce_fit={"skills": ["Python"]}, status="won")
        self.assertTrue(any("workforce lifecycle status" in e
                            for e in runtime.validate_record(workforce)))
        customer = record(status="hired")
        self.assertTrue(any("customer lifecycle status" in e
                            for e in runtime.validate_record(customer)))

    def test_contact_and_lifecycle_statuses_must_be_consistent(self):
        bad = record(contact_status="approved")
        self.assertTrue(any("inconsistent" in e for e in runtime.validate_record(bad)))

    def test_accepts_legacy_lead_lifecycle_stages(self):
        self.assertEqual(runtime.validate_record(record(status="enriched")), [])

    def test_rejects_malformed_entity_and_optional_field_types(self):
        bad = record(entity_kind=["organization"], business_email=["not-an-email"])
        errors = runtime.validate_record(bad)
        self.assertTrue(any("customer entity_kind" in e for e in errors))
        self.assertTrue(any("business_email" in e for e in errors))

    def test_rejects_missing_provenance(self):
        self.assertTrue(any("sources must be a non-empty array" in e
                            for e in runtime.validate_record(record(sources=[]))))

    def test_dedupes_org_domain_but_not_person_name(self):
        a = record(id="a", website="https://www.example.com")
        b = record(id="b", website="https://example.com/other")
        p1 = record(id="p1", target_type="workforce", entity_kind="person", website=None,
                    customer_fit=None, workforce_fit={}, display_name="Alex Smith")
        p2 = dict(p1, id="p2")
        unique, duplicates = runtime.deduplicate([a, b, p1, p2])
        self.assertEqual([x["id"] for x in unique], ["a", "p1", "p2"])
        self.assertEqual(duplicates[0]["duplicate_id"], "b")

    def test_csv_export_preserves_sources_as_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "records.csv"
            runtime.export_csv([record()], path, purpose="audit")
            with path.open(encoding="utf-8-sig", newline="") as handle:
                row = next(csv.DictReader(handle))
            self.assertEqual(json.loads(row["sources"])[0]["claim"], "Company profile")

    def test_analytics_keeps_customer_and_workforce_separate(self):
        customer = record()
        workforce = record(id="person", target_type="workforce", entity_kind="person",
                           customer_fit=None, workforce_fit={"skills": ["Python"]})
        report = runtime.funnel_report([customer, workforce])
        self.assertEqual(report["by_target_type"]["customer"]["unique_records"], 1)
        self.assertEqual(report["by_target_type"]["workforce"]["unique_records"], 1)


if __name__ == "__main__":
    unittest.main()

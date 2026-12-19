#!/usr/bin/env python3
"""Dependency-free validation and export tools for acquisition records.

This module does not search the web, scrape sites, contact people, or act as a
remote CRM. It validates evidence-backed records produced by the host agent.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

REQUIRED = ("id", "workspace_id", "campaign_id", "target_type", "entity_kind",
            "display_name", "status", "sources", "created_at", "updated_at")
STATUSES = {"discovered", "researched", "enriched", "verified", "qualified", "review_needed",
            "rejected", "reviewed", "drafted", "approved", "contacted", "sent", "replied",
            "suppressed", "opted_out", "opportunity", "won", "lost"}
CUSTOMER_STATUSES = {"discovered", "researched", "enriched", "verified", "qualified",
                     "review_needed", "rejected", "reviewed", "drafted", "approved",
                     "contacted", "sent", "replied", "suppressed", "opted_out",
                     "opportunity", "won", "lost"}
WORKFORCE_STATUSES = {"discovered", "researched", "enriched", "verified", "qualified",
                      "review_needed", "rejected", "reviewed", "drafted", "approved",
                      "contacted", "sent", "replied", "suppressed", "opted_out",
                      "interviewing", "offered", "hired", "declined", "withdrawn"}
ALLOWED_FIELDS = {"id", "workspace_id", "campaign_id", "target_type", "entity_kind", "display_name", "website", "public_professional_url", "business_email", "public_business_phone", "location", "professional_summary", "customer_fit", "workforce_fit", "status", "contact_status", "sources", "created_at", "updated_at", "contact_approval", "lifecycle_approval", "suppression_reason"}
CONTACT_STATUSES = {"unknown", "not_reviewed", "eligible_for_review", "approved",
                    "contacted", "replied", "suppressed", "opted_out"}
SUPPORTED_CONTACT_CHANNELS = {"email", "phone", "linkedin", "website"}
VERIFICATION = {"unverified", "source_observed", "corroborated", "candidate_stated",
                "conflicting", "unknown"}
CSV_FIELDS = ["id", "workspace_id", "campaign_id", "target_type", "entity_kind",
              "display_name", "website", "public_professional_url", "business_email",
              "public_business_phone", "location", "professional_summary", "status",
              "contact_status", "customer_fit", "workforce_fit", "sources",
              "created_at", "updated_at"]


def load_records(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("records")
    if not isinstance(data, list) or any(not isinstance(x, dict) for x in data):
        raise ValueError("Input must be a JSON array or an object with a 'records' array")
    return data


def _is_iso_datetime(value: Any) -> bool:
    if not isinstance(value, str) or not value:
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None
    except ValueError:
        return False


def _valid_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate_record(record: dict[str, Any], index: int = 0) -> list[str]:
    prefix = f"record[{index}]"
    if not isinstance(record, dict):
        return [f"{prefix}: record must be an object"]
    errors: list[str] = []
    unknown = set(record) - ALLOWED_FIELDS
    if unknown:
        errors.append(f"{prefix}: unknown properties are not allowed: {sorted(unknown)}")
    for field in REQUIRED:
        if field not in record or record[field] is None or record[field] == "":
            errors.append(f"{prefix}: missing required field '{field}'")
    for field in ("id", "workspace_id", "campaign_id", "display_name"):
        if field in record and (not isinstance(record[field], str) or not record[field].strip()):
            errors.append(f"{prefix}: '{field}' must be a non-empty string")
    target, kind = record.get("target_type"), record.get("entity_kind")
    if not isinstance(target, str) or target not in {"customer", "workforce"}:
        errors.append(f"{prefix}: target_type must be customer or workforce")
    if target == "workforce" and kind != "person":
        errors.append(f"{prefix}: workforce records must have entity_kind=person")
    if target == "customer" and (not isinstance(kind, str) or kind not in {"organization", "person"}):
        errors.append(f"{prefix}: customer entity_kind must be organization or person")
    if target == "customer" and record.get("workforce_fit") is not None:
        errors.append(f"{prefix}: customer record must not contain workforce_fit data")
    if target == "workforce" and record.get("customer_fit") is not None:
        errors.append(f"{prefix}: workforce record must not contain customer_fit data")
    allowed_statuses = CUSTOMER_STATUSES if target == "customer" else WORKFORCE_STATUSES
    if not isinstance(record.get("status"), str) or record.get("status") not in allowed_statuses:
        errors.append(f"{prefix}: unsupported {target or 'unknown'} lifecycle status '{record.get('status')}'")
    contact_status = record.get("contact_status")
    if contact_status is not None and (not isinstance(contact_status, str) or contact_status not in CONTACT_STATUSES):
        errors.append(f"{prefix}: invalid contact_status '{contact_status}'")
    if isinstance(contact_status, str) and contact_status in {'approved', 'contacted'} and not isinstance(record.get('contact_approval'), dict):
        errors.append(f"{prefix}: contact_approval is required for contact_status={contact_status}")
    if isinstance(record.get('status'), str) and record.get('status') in {'contacted', 'sent', 'replied'}:
        if not isinstance(record.get('contact_approval'), dict):
            errors.append(f"{prefix}: contact_approval is required for status={record.get('status')}")
        if not isinstance(contact_status, str) or contact_status not in {'contacted', 'replied'}:
            errors.append(f"{prefix}: contact_status must reflect the recorded contact event")
    expected_contact_states = {
        "approved": {"approved"}, "contacted": {"contacted", "sent"},
        "replied": {"replied"}, "suppressed": {"suppressed"},
        "opted_out": {"opted_out"}
    }
    if isinstance(contact_status, str) and contact_status in expected_contact_states and isinstance(record.get("status"), str) and record.get("status") not in expected_contact_states[contact_status]:
        errors.append(f"{prefix}: contact_status and lifecycle status are inconsistent")
    lifecycle_approval = record.get("lifecycle_approval")
    decision_states = {"approved", "rejected", "opportunity", "won", "lost",
                       "offered", "hired", "declined", "withdrawn"}
    if isinstance(record.get("status"), str) and record.get("status") in decision_states and not isinstance(lifecycle_approval, dict):
        errors.append(f"{prefix}: lifecycle_approval is required for status={record.get('status')}")
    if lifecycle_approval is not None:
        if not isinstance(lifecycle_approval, dict):
            errors.append(f"{prefix}: lifecycle_approval must be an object or null")
        else:
            for field in ("approved_by", "approved_at", "decision", "evidence_ref"):
                if not isinstance(lifecycle_approval.get(field), str) or not lifecycle_approval[field].strip():
                    errors.append(f"{prefix}: lifecycle_approval.{field} is required")
            if not _is_iso_datetime(lifecycle_approval.get("approved_at")):
                errors.append(f"{prefix}: lifecycle_approval.approved_at must be ISO-8601 with timezone")
            allowed_decisions = ({"approved", "rejected", "opportunity", "won", "lost"}
                                 if target == "customer" else
                                 {"approved", "rejected", "offered", "hired", "declined", "withdrawn"})
            if not isinstance(lifecycle_approval.get("decision"), str) or lifecycle_approval.get("decision") not in allowed_decisions:
                errors.append(f"{prefix}: lifecycle_approval decision is invalid for {target}")
            decision_states = {'approved', 'rejected', 'opportunity', 'won', 'lost', 'offered', 'hired', 'declined', 'withdrawn'}
            if isinstance(record.get('status'), str) and record.get('status') in decision_states and lifecycle_approval.get('decision') != record.get('status'):
                errors.append(f"{prefix}: lifecycle_approval decision must match current status")
    approval = record.get("contact_approval")
    if approval is not None:
        if not isinstance(approval, dict):
            errors.append(f"{prefix}: contact_approval must be an object or null")
        else:
            for field in ("approved_by", "approved_at", "campaign_id"):
                if not isinstance(approval.get(field), str) or not approval[field].strip():
                    errors.append(f"{prefix}: contact_approval.{field} is required")
            if not _is_iso_datetime(approval.get("approved_at")):
                errors.append(f"{prefix}: contact_approval.approved_at must be ISO-8601 with timezone")
            channels = approval.get("channels")
            if not isinstance(channels, list) or not channels or any(
                not isinstance(channel, str) or channel not in SUPPORTED_CONTACT_CHANNELS
                for channel in channels
            ):
                errors.append(f"{prefix}: contact_approval.channels must contain supported channels only")
    for field in ("business_email", "public_business_phone", "location", "professional_summary", "suppression_reason"):
        value = record.get(field)
        if value is not None and not isinstance(value, str):
            errors.append(f"{prefix}: '{field}' must be a string or null")
    for field in ("customer_fit", "workforce_fit"):
        value = record.get(field)
        if value is not None and not isinstance(value, dict):
            errors.append(f"{prefix}: '{field}' must be an object or null")
    for field in ("created_at", "updated_at"):
        if field in record and not _is_iso_datetime(record[field]):
            errors.append(f"{prefix}: '{field}' must be an ISO-8601 datetime with timezone")
    for field in ("website", "public_professional_url"):
        value = record.get(field)
        if value is not None and not _valid_url(value):
            errors.append(f"{prefix}: '{field}' must be an absolute http(s) URL or null")
    sources = record.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append(f"{prefix}: sources must be a non-empty array")
    else:
        for si, source in enumerate(sources):
            if not isinstance(source, dict):
                errors.append(f"{prefix}.sources[{si}]: must be an object")
                continue
            for field in ("url", "observed_at", "claim"):
                if not source.get(field):
                    errors.append(f"{prefix}.sources[{si}]: missing '{field}'")
            if source.get("claim") and not isinstance(source["claim"], str):
                errors.append(f"{prefix}.sources[{si}]: claim must be a non-empty string")
            if source.get("url") and not _valid_url(source["url"]):
                errors.append(f"{prefix}.sources[{si}]: url must be an absolute http(s) URL")
            if source.get("observed_at") and not _is_iso_datetime(source["observed_at"]):
                errors.append(f"{prefix}.sources[{si}]: observed_at must be ISO-8601 with timezone")
            state = source.get("verification_status")
            if state is not None and (not isinstance(state, str) or state not in VERIFICATION):
                errors.append(f"{prefix}.sources[{si}]: invalid verification_status '{state}'")
    return errors


def _identity_key(record: dict[str, Any]) -> str | None:
    """Deduplicate only on strong identifiers; never on a person's name alone."""
    if record.get("entity_kind") == "organization" and record.get("website"):
        host = (urlparse(record["website"]).hostname or "").lower()
        return f"org:{host.removeprefix('www.')}" if host else None
    if record.get("entity_kind") == "person" and record.get("public_professional_url"):
        return f"person:{record['public_professional_url'].rstrip('/').lower()}"
    email = record.get("business_email")
    return f"email:{email.strip().lower()}" if email else None


def deduplicate(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    kept, duplicates, seen = [], [], {}
    for record in records:
        key = _identity_key(record)
        if key and key in seen:
            duplicates.append({"duplicate_id": record.get("id"),
                               "kept_id": seen[key], "identity_key": key})
        else:
            kept.append(record)
            if key:
                seen[key] = str(record.get("id", ""))
    return kept, duplicates


def export_csv(records: list[dict[str, Any]], path: Path, purpose: str = "contact",
               channel: str | None = None, controls_db: Path | None = None) -> int:
    """Export contact-ready rows by default; audit export must be explicitly requested."""
    if purpose == "contact":
        if not channel or controls_db is None:
            raise ValueError("Contact export requires --channel and --controls-db; fail closed")
        try:
            from acquisition_controls import filter_contactable
            records, blocked = filter_contactable(records, channel, controls_db)
        except (OSError, ValueError, RuntimeError) as exc:
            raise ValueError(f"Contact export blocked: suppression controls unavailable: {exc}") from exc
    elif purpose != "audit":
        raise ValueError("purpose must be 'contact' or 'audit'")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            row = {field: record.get(field) for field in CSV_FIELDS}
            for field in ("customer_fit", "workforce_fit", "sources"):
                row[field] = json.dumps(row[field], ensure_ascii=False, sort_keys=True) if row[field] is not None else ""
            writer.writerow(row)
    return len(records)


def funnel_report(records: list[dict[str, Any]]) -> dict[str, Any]:
    report = {"generated_at": datetime.now(timezone.utc).isoformat(),
              "total_records": len(records), "by_target_type": {}}
    for target in ("customer", "workforce"):
        subset = [r for r in records if r.get("target_type") == target]
        counts = Counter(r.get("status", "unknown") for r in subset)
        report["by_target_type"][target] = {
            "unique_records": len(subset),
            "status_counts": dict(sorted(counts.items())),
            "verified_source_records": sum(
                any(s.get("verification_status") in {"source_observed", "corroborated"}
                    for s in r.get("sources", []) if isinstance(s, dict)) for r in subset),
            "records_with_unknown_contact_status": sum(
                r.get("contact_status", "unknown") == "unknown" for r in subset)}
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate, deduplicate, export, and report acquisition records")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "export-csv", "dedupe", "analytics"):
        p = sub.add_parser(name)
        p.add_argument("input", type=Path, help="JSON file containing records")
        if name == "export-csv":
            p.add_argument("output", type=Path, help="CSV output path")
            p.add_argument("--purpose", choices=("contact", "audit"), default="contact",
                           help="contact is fail-closed; audit explicitly retains all validated records")
            p.add_argument("--channel", help="Approved contact channel, e.g. email or phone")
            p.add_argument("--controls-db", type=Path, help="Shared SQLite suppression/lifecycle database")
        elif name == "dedupe":
            p.add_argument("output", type=Path, help="JSON output path")
            p.add_argument("--duplicates", type=Path, help="Optional duplicate-review JSON path")
        elif name == "analytics":
            p.add_argument("--output", type=Path, help="Optional report JSON path")
    args = parser.parse_args(argv)
    try:
        records = load_records(args.input)
        errors = [error for i, record in enumerate(records) for error in validate_record(record, i)]
        if errors:
            print("VALIDATION_FAILED")
            print("\n".join(errors))
            return 2
        if args.command == "validate":
            print(json.dumps({"status": "VALID", "records": len(records)}, indent=2))
        elif args.command == "export-csv":
            exported = export_csv(records, args.output, args.purpose, args.channel, args.controls_db)
            print(json.dumps({"status": "EXPORTED", "purpose": args.purpose,
                              "records": exported, "path": str(args.output)}))
        elif args.command == "dedupe":
            unique, duplicates = deduplicate(records)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps({"records": unique}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            if args.duplicates:
                args.duplicates.parent.mkdir(parents=True, exist_ok=True)
                args.duplicates.write_text(json.dumps(duplicates, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({"status": "DEDUPED", "input": len(records), "unique": len(unique),
                              "duplicates_for_review": len(duplicates)}))
        else:
            rendered = json.dumps(funnel_report(records), ensure_ascii=False, indent=2)
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(rendered + "\n", encoding="utf-8")
            print(rendered)
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

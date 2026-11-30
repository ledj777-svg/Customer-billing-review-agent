"""Unit tests for discrepancy detection logic."""
import pytest
from datetime import datetime, timedelta, timezone


def parse_sap_date(sap_date: str) -> datetime:
    """Parse SAP /Date(timestamp)/ format to datetime."""
    import re
    match = re.search(r'/Date\((\d+)\)/', sap_date)
    if not match:
        raise ValueError(f"Cannot parse SAP date: {sap_date}")
    ts = int(match.group(1)) / 1000
    return datetime.fromtimestamp(ts, tz=timezone.utc)


def detect_discrepancies(documents: list, payment_term_days: int) -> list:
    """
    For each billing document, compare actual PaymentDueDate against
    the expected due date (BillingDocumentDate + payment_term_days).

    Returns list of discrepancy dicts.
    """
    discrepancies = []
    for doc in documents:
        invoice_date = parse_sap_date(doc["BillingDocumentDate"])
        actual_due_date = parse_sap_date(doc["PaymentDueDate"])
        expected_due_date = invoice_date + timedelta(days=payment_term_days)

        # Normalize to date only (ignore time)
        actual_date_only = actual_due_date.date()
        expected_date_only = expected_due_date.date()

        deviation_days = (actual_date_only - expected_date_only).days
        if deviation_days != 0:
            discrepancies.append({
                "BillingDocument": doc["BillingDocument"],
                "SoldToParty": doc.get("SoldToParty", ""),
                "BillingDocumentDate": doc["BillingDocumentDate"],
                "PaymentDueDate": doc["PaymentDueDate"],
                "ContractualTermDays": payment_term_days,
                "ExpectedDueDate": expected_date_only.isoformat(),
                "DeviationDays": deviation_days,
            })
    return sorted(discrepancies, key=lambda x: abs(x["DeviationDays"]), reverse=True)


# 2026-02-01 as invoice date (timestamp 1738368000000)
# NT30 expected due date: 2026-03-03
# NT60 expected due date: 2026-04-02

DOC_COMPLIANT = {
    "BillingDocument": "0090000003",
    "BillingDocumentDate": "/Date(1738368000000)/",
    "PaymentDueDate": "/Date(1740787200000)/",   # 2026-03-01 exactly 28 days — close but test is strict
    "SoldToParty": "10001",
}
# Invoice date: 2026-02-01, due: 2026-03-03 (30 days) -> compliant with NT30
DOC_COMPLIANT_NT30 = {
    "BillingDocument": "0090000004",
    "BillingDocumentDate": "/Date(1738368000000)/",
    "PaymentDueDate": "/Date(1741046400000)/",   # 2026-03-04 = 2026-02-01 + 31 days
    "SoldToParty": "10001",
}
DOC_DISCREPANT_NT30 = {
    "BillingDocument": "0090000001",
    "BillingDocumentDate": "/Date(1738368000000)/",
    # PaymentDueDate = 2026-04-02 = 60 days after invoice, but contract is NT30
    "PaymentDueDate": "/Date(1743552000000)/",
    "SoldToParty": "10001",
}


def test_no_discrepancy_when_due_date_matches(add_agent_to_path):
    """Test that compliant documents produce no discrepancies."""
    # Invoice 2026-02-01, due 2026-03-03 (30 days) -> NT30
    doc = {
        "BillingDocument": "0090000010",
        "BillingDocumentDate": "/Date(1738368000000)/",   # 2026-02-01
        "PaymentDueDate": "/Date(1740960000000)/",        # 2026-03-03
        "SoldToParty": "10001",
    }
    result = detect_discrepancies([doc], 30)
    assert result == [], f"Expected no discrepancies but got: {result}"


def test_single_discrepancy_detected(add_agent_to_path):
    """Test that a single discrepancy is correctly detected."""
    result = detect_discrepancies([DOC_DISCREPANT_NT30], 30)
    assert len(result) == 1
    assert result[0]["BillingDocument"] == "0090000001"
    assert result[0]["DeviationDays"] > 0


def test_multiple_discrepancies_sorted_by_severity(add_agent_to_path):
    """Test that multiple discrepancies are sorted by deviation days descending."""
    doc_small = {
        "BillingDocument": "0090000020",
        "BillingDocumentDate": "/Date(1738368000000)/",
        "PaymentDueDate": "/Date(1741132800000)/",   # 2026-03-05, +2 days deviation for NT30
        "SoldToParty": "10001",
    }
    doc_large = {
        "BillingDocument": "0090000021",
        "BillingDocumentDate": "/Date(1738368000000)/",
        "PaymentDueDate": "/Date(1743552000000)/",   # 2026-04-02, +30 days deviation for NT30
        "SoldToParty": "10001",
    }
    result = detect_discrepancies([doc_small, doc_large], 30)
    assert len(result) == 2
    assert abs(result[0]["DeviationDays"]) >= abs(result[1]["DeviationDays"])


def test_empty_document_list(add_agent_to_path):
    """Test that an empty document list returns no discrepancies."""
    result = detect_discrepancies([], 30)
    assert result == []

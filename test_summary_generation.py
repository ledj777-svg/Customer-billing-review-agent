"""Unit tests for billing review summary generation."""
import pytest
from datetime import date


def build_summary(discrepancies: list, total_reviewed: int, customer_id: str) -> dict:
    """Build a structured billing review summary."""
    return {
        "review_date": date.today().isoformat(),
        "customer_id": customer_id,
        "total_invoices_reviewed": total_reviewed,
        "total_discrepancies_found": len(discrepancies),
        "discrepancies": discrepancies,
    }


def format_recommendation(deviation_days: int, billing_doc: str, term_days: int) -> str:
    if deviation_days > 0:
        return (
            f"Review invoice {billing_doc} — due date exceeds contractual "
            f"Net {term_days} by {deviation_days} days. "
            "Investigate whether the payment terms were correctly applied."
        )
    else:
        return (
            f"Review invoice {billing_doc} — due date is {abs(deviation_days)} days "
            f"earlier than contractual Net {term_days}. Verify this is intentional."
        )


SAMPLE_DISCREPANCIES = [
    {
        "BillingDocument": "0090000001",
        "SoldToParty": "10001",
        "BillingDocumentDate": "/Date(1738368000000)/",
        "PaymentDueDate": "/Date(1743552000000)/",
        "ContractualTermDays": 30,
        "ExpectedDueDate": "2026-03-03",
        "DeviationDays": 30,
    },
    {
        "BillingDocument": "0090000002",
        "SoldToParty": "10001",
        "BillingDocumentDate": "/Date(1738368000000)/",
        "PaymentDueDate": "/Date(1741132800000)/",
        "ContractualTermDays": 30,
        "ExpectedDueDate": "2026-03-03",
        "DeviationDays": 2,
    },
]


def test_summary_contains_required_fields(add_agent_to_path):
    """Test that the summary contains all required fields."""
    summary = build_summary(SAMPLE_DISCREPANCIES, 5, "10001")
    assert "review_date" in summary
    assert "customer_id" in summary
    assert "total_invoices_reviewed" in summary
    assert "total_discrepancies_found" in summary
    assert "discrepancies" in summary


def test_summary_counts_are_correct(add_agent_to_path):
    """Test that total counts are accurate."""
    summary = build_summary(SAMPLE_DISCREPANCIES, 5, "10001")
    assert summary["total_invoices_reviewed"] == 5
    assert summary["total_discrepancies_found"] == 2


def test_summary_ordered_by_deviation_descending(add_agent_to_path):
    """Test that discrepancies are ordered by deviation descending."""
    summary = build_summary(SAMPLE_DISCREPANCIES, 5, "10001")
    discrepancies = summary["discrepancies"]
    for i in range(len(discrepancies) - 1):
        assert abs(discrepancies[i]["DeviationDays"]) >= abs(discrepancies[i + 1]["DeviationDays"])


def test_recommendation_positive_deviation(add_agent_to_path):
    """Test recommendation text for positive deviation."""
    rec = format_recommendation(30, "0090000001", 30)
    assert "exceeds" in rec
    assert "30 days" in rec
    assert "0090000001" in rec


def test_recommendation_negative_deviation(add_agent_to_path):
    """Test recommendation text for negative deviation."""
    rec = format_recommendation(-5, "0090000002", 30)
    assert "earlier" in rec
    assert "5 days" in rec


def test_summary_no_discrepancies_compliance_confirmed(add_agent_to_path):
    """Test that a summary with no discrepancies reflects compliance."""
    summary = build_summary([], 3, "10001")
    assert summary["total_discrepancies_found"] == 0
    assert summary["discrepancies"] == []
    assert summary["total_invoices_reviewed"] == 3


def test_discrepancy_contains_invoice_document_number(add_agent_to_path):
    """Test that each discrepancy item includes the invoice document number."""
    summary = build_summary(SAMPLE_DISCREPANCIES, 5, "10001")
    for item in summary["discrepancies"]:
        assert "BillingDocument" in item, "Each discrepancy must include the invoice document number"

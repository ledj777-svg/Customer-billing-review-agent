"""Unit tests for payment terms retrieval from billing documents."""
import json
import pytest
from unittest.mock import AsyncMock
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field


class ListBillingDocsInput(BaseModel):
    filter: str = Field(default=None)
    top: str = Field(default=None)


MOCK_DOCS_WITH_TERMS = {
    "results": [
        {
            "BillingDocument": "0090000001",
            "BillingDocumentDate": "/Date(1738368000000)/",
            "CustomerPaymentTerms": "NT30",
            "PaymentDueDate": "/Date(1741046400000)/",
            "SoldToParty": "10001",
        }
    ]
}

MOCK_DOCS_WITHOUT_TERMS = {
    "results": [
        {
            "BillingDocument": "0090000002",
            "BillingDocumentDate": "/Date(1738368000000)/",
            "CustomerPaymentTerms": "",
            "PaymentDueDate": "/Date(1743724800000)/",
            "SoldToParty": "10002",
        }
    ]
}


def parse_payment_terms(terms_code: str) -> int | None:
    """Parse SAP payment terms code to days (e.g. NT30 -> 30)."""
    if not terms_code:
        return None
    import re
    match = re.search(r'\d+', terms_code)
    return int(match.group()) if match else None


@pytest.mark.asyncio
async def test_payment_terms_present_in_billing_document(add_agent_to_path):
    """Test that payment terms can be extracted when present on the billing document."""
    mock_tool = StructuredTool(
        name="list_billing_documents",
        description="List billing documents",
        args_schema=ListBillingDocsInput,
        coroutine=AsyncMock(return_value=json.dumps(MOCK_DOCS_WITH_TERMS)),
        handle_tool_error=True,
    )
    result = await mock_tool.ainvoke({"filter": "SoldToParty eq '10001'"})
    data = json.loads(result)
    doc = data["results"][0]
    terms = doc.get("CustomerPaymentTerms", "")
    assert terms == "NT30"
    days = parse_payment_terms(terms)
    assert days == 30


@pytest.mark.asyncio
async def test_payment_terms_absent_requires_fallback(add_agent_to_path):
    """Test that missing payment terms are detected so the agent can ask the user."""
    mock_tool = StructuredTool(
        name="list_billing_documents",
        description="List billing documents",
        args_schema=ListBillingDocsInput,
        coroutine=AsyncMock(return_value=json.dumps(MOCK_DOCS_WITHOUT_TERMS)),
        handle_tool_error=True,
    )
    result = await mock_tool.ainvoke({"filter": "SoldToParty eq '10002'"})
    data = json.loads(result)
    doc = data["results"][0]
    terms = doc.get("CustomerPaymentTerms", "")
    days = parse_payment_terms(terms)
    assert days is None, "No payment terms should require fallback to user input"


def test_parse_net30():
    assert parse_payment_terms("NT30") == 30


def test_parse_net60():
    assert parse_payment_terms("NT60") == 60


def test_parse_empty():
    assert parse_payment_terms("") is None


def test_parse_none():
    assert parse_payment_terms(None) is None

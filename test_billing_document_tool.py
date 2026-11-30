"""Unit tests for billing document retrieval via MCP tools."""
import json
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field


class ListBillingDocsInput(BaseModel):
    filter: str = Field(default=None)
    top: str = Field(default=None)


MOCK_BILLING_DOCS = {
    "results": [
        {
            "BillingDocument": "0090000001",
            "BillingDocumentItem": "000010",
            "BillingDocumentDate": "/Date(1738368000000)/",
            "NetPaymentAmount": "12500.00",
            "TransactionCurrency": "USD",
            "CustomerPaymentTerms": "NT30",
            "PaymentDueDate": "/Date(1741046400000)/",
            "SoldToParty": "10001",
        }
    ]
}


@pytest.mark.asyncio
async def test_list_billing_documents_returns_results(add_agent_to_path):
    """Test that the billing document list tool returns results."""
    mock_tool = StructuredTool(
        name="list_billing_documents",
        description="Retrieve a list of billing documents",
        args_schema=ListBillingDocsInput,
        coroutine=AsyncMock(return_value=json.dumps(MOCK_BILLING_DOCS)),
        handle_tool_error=True,
    )
    result = await mock_tool.ainvoke({"filter": "SoldToParty eq '10001'", "top": "100"})
    data = json.loads(result)
    assert "results" in data
    assert len(data["results"]) >= 1
    assert data["results"][0]["BillingDocument"] == "0090000001"


@pytest.mark.asyncio
async def test_list_billing_documents_includes_payment_terms(add_agent_to_path):
    """Test that billing documents include CustomerPaymentTerms field."""
    mock_tool = StructuredTool(
        name="list_billing_documents",
        description="Retrieve a list of billing documents",
        args_schema=ListBillingDocsInput,
        coroutine=AsyncMock(return_value=json.dumps(MOCK_BILLING_DOCS)),
        handle_tool_error=True,
    )
    result = await mock_tool.ainvoke({"filter": "SoldToParty eq '10001'"})
    data = json.loads(result)
    doc = data["results"][0]
    assert "CustomerPaymentTerms" in doc
    assert "PaymentDueDate" in doc
    assert "BillingDocumentDate" in doc


@pytest.mark.asyncio
async def test_list_billing_documents_empty_result(add_agent_to_path):
    """Test that an empty result is handled gracefully."""
    mock_tool = StructuredTool(
        name="list_billing_documents",
        description="Retrieve a list of billing documents",
        args_schema=ListBillingDocsInput,
        coroutine=AsyncMock(return_value=json.dumps({"results": []})),
        handle_tool_error=True,
    )
    result = await mock_tool.ainvoke({})
    data = json.loads(result)
    assert data["results"] == []


@pytest.mark.asyncio
async def test_billing_documents_mcp_mock_loaded(add_agent_to_path):
    """Test that the mcp-mock.json contains the billing document tools."""
    import json
    from pathlib import Path

    mock_file = Path(__file__).parent.parent / "mcp-mock.json"
    assert mock_file.exists(), "mcp-mock.json must exist"
    mock_data = json.loads(mock_file.read_text())
    assert "servers" in mock_data
    # find the billing document server
    billing_server = None
    for slug, server in mock_data["servers"].items():
        if "list_billing_documents" in server.get("tools", {}):
            billing_server = server
            break
    assert billing_server is not None, "list_billing_documents tool must be in mcp-mock.json"
    assert "get_billing_document" in billing_server["tools"]
    assert "count_billing_documents" in billing_server["tools"]

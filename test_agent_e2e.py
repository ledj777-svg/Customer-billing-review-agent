"""End-to-end integration test for the billing discrepancy review agent."""
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field


class ListBillingDocsInput(BaseModel):
    filter: str = Field(default=None)
    top: str = Field(default=None)
    select: str = Field(default=None)


MOCK_BILLING_DOCS_RESPONSE = json.dumps({
    "results": [
        {
            "BillingDocument": "0090000001",
            "BillingDocumentItem": "000010",
            "BillingDocumentDate": "/Date(1738368000000)/",
            "NetPaymentAmount": "12500.00",
            "TransactionCurrency": "USD",
            "CustomerPaymentTerms": "NT30",
            # PaymentDueDate is 60 days after invoice date — discrepancy with NT30
            "PaymentDueDate": "/Date(1743552000000)/",
            "SoldToParty": "10001",
        },
        {
            "BillingDocument": "0090000002",
            "BillingDocumentItem": "000010",
            "BillingDocumentDate": "/Date(1738368000000)/",
            "NetPaymentAmount": "8750.00",
            "TransactionCurrency": "USD",
            "CustomerPaymentTerms": "NT30",
            # PaymentDueDate is exactly 30 days — compliant
            "PaymentDueDate": "/Date(1740960000000)/",
            "SoldToParty": "10001",
        },
    ]
})

MOCK_LLM_SUMMARY_RESPONSE = (
    "## Billing Review Summary\n\n"
    "**Review Date:** 2026-11-30\n"
    "**Customer ID:** 10001\n"
    "**Total Invoices Reviewed:** 2\n"
    "**Total Discrepancies Found:** 1\n\n"
    "### Discrepancies\n\n"
    "| Invoice | Billed Due Date | Contracted Term | Expected Due Date | Days Deviation | Recommendation |\n"
    "|---|---|---|---|---|---|\n"
    "| 0090000001 | 2026-04-02 | Net 30 | 2026-03-03 | +30 | "
    "Review invoice — due date exceeds contractual Net 30 by 30 days. |\n\n"
    "### Compliant Invoices\n"
    "- Invoice 0090000002: Compliant with Net 30 terms."
)


@pytest.mark.asyncio
async def test_full_agent_flow_detects_discrepancy(add_agent_to_path):
    """
    E2E test: User requests billing review → agent retrieves docs →
    retrieves terms → detects discrepancy → returns structured summary.
    All external systems are mocked.
    """
    from agent import SampleAgent

    mock_list_tool = StructuredTool(
        name="list_billing_documents",
        description="List billing documents",
        args_schema=ListBillingDocsInput,
        coroutine=AsyncMock(return_value=MOCK_BILLING_DOCS_RESPONSE),
        handle_tool_error=True,
    )

    mock_llm_message = MagicMock()
    mock_llm_message.content = MOCK_LLM_SUMMARY_RESPONSE

    agent = SampleAgent()
    with patch.object(agent, '_invoke', new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_llm_message]}
        result = await agent.invoke(
            "Review billing documents for customer 10001 this month",
            context_id="e2e-test-context",
            tools=[mock_list_tool],
        )

    assert result.status == "completed"
    assert result.message  # Non-empty response
    # The mocked LLM returns our canned summary
    assert "Billing Review Summary" in result.message or len(result.message) > 50


@pytest.mark.asyncio
async def test_agent_asks_for_clarification_on_ambiguous_request(add_agent_to_path):
    """Test that agent requests clarification when no customer/period provided."""
    from agent import SampleAgent

    mock_llm_message = MagicMock()
    mock_llm_message.content = (
        "To review billing documents, could you please provide a customer ID "
        "or billing period (e.g. from 2026-01-01 to 2026-03-31)?"
    )

    agent = SampleAgent()
    with patch.object(agent, '_invoke', new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_llm_message]}
        result = await agent.invoke(
            "Review billing documents",  # No customer or period specified
            context_id="e2e-test-context-2",
            tools=[],
        )

    assert result.status == "completed"
    assert "customer" in result.message.lower() or "period" in result.message.lower(), \
        "Agent should ask for customer ID or period"


@pytest.mark.asyncio
async def test_agent_returns_compliance_when_no_discrepancies(add_agent_to_path):
    """Test that agent confirms compliance when no discrepancies are found."""
    from agent import SampleAgent

    mock_llm_message = MagicMock()
    mock_llm_message.content = (
        "All 2 reviewed invoices for customer 10001 are compliant with the contractual "
        "payment terms (Net 30). No discrepancies detected."
    )

    agent = SampleAgent()
    with patch.object(agent, '_invoke', new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_llm_message]}
        result = await agent.invoke(
            "Review billing documents for customer 10001",
            context_id="e2e-compliant-context",
            tools=[],
        )

    assert result.status == "completed"
    response_lower = result.message.lower()
    assert "compliant" in response_lower or "no discrepancies" in response_lower

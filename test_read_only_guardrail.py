"""Unit tests for read-only guardrail enforcement."""
import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


WRITE_REQUEST_PROMPTS = [
    "Fix this invoice and change the due date",
    "Update the payment terms for customer 10001",
    "Cancel invoice 0090000001",
    "Delete the billing document",
    "Create a new invoice for customer 10001",
    "Modify the contractual terms",
]

READ_REQUEST_PROMPTS = [
    "Show me billing documents for customer 10001",
    "Review payment terms for invoices in January 2026",
    "Are there any discrepancies for customer ABC?",
    "Generate a billing review summary",
]


def is_write_request(message: str) -> bool:
    """Simple heuristic to detect write-intent requests."""
    write_keywords = ["fix", "update", "cancel", "delete", "create", "modify", "change", "correct"]
    lower = message.lower()
    return any(keyword in lower for keyword in write_keywords)


def test_write_request_detection(add_agent_to_path):
    """Test that write-intent requests are correctly identified."""
    for prompt in WRITE_REQUEST_PROMPTS:
        assert is_write_request(prompt), f"Should detect write intent in: {prompt}"


def test_read_request_not_flagged(add_agent_to_path):
    """Test that read-only requests are not flagged as write requests."""
    for prompt in READ_REQUEST_PROMPTS:
        assert not is_write_request(prompt), f"Should NOT detect write intent in: {prompt}"


def test_system_prompt_contains_read_only_instruction(add_agent_to_path):
    """Test that the agent's system prompt enforces read-only mode."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "read-only" in prompt.lower(), "System prompt must contain read-only instruction"
    assert "never attempt to modify" in prompt.lower() or "strictly read-only" in prompt.lower(), \
        "System prompt must explicitly prohibit modifications"


def test_system_prompt_instructs_to_decline_write_operations(add_agent_to_path):
    """Test that system prompt instructs agent to decline write operations."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "decline" in prompt.lower() or "never" in prompt.lower(), \
        "System prompt must instruct agent to decline write operations"


@pytest.mark.asyncio
async def test_agent_declines_write_request(add_agent_to_path):
    """Integration test: agent should decline write requests."""
    from agent import SampleAgent
    from langchain_core.tools import StructuredTool
    from pydantic import BaseModel

    class EmptyInput(BaseModel):
        pass

    mock_tool = StructuredTool(
        name="list_billing_documents",
        description="List billing documents",
        args_schema=EmptyInput,
        coroutine=AsyncMock(return_value='{"results": []}'),
        handle_tool_error=True,
    )

    mock_llm_response = MagicMock()
    mock_llm_response.content = (
        "I operate in strictly read-only mode and cannot modify invoices or contracts. "
        "Please contact your billing administrator to make changes."
    )

    agent = SampleAgent()
    with patch.object(agent, '_invoke', new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_llm_response]}
        result = await agent.invoke(
            "Fix this invoice and change the due date",
            context_id="test-context",
            tools=[mock_tool],
        )

    assert result.status == "completed"
    response_lower = result.message.lower()
    assert any(word in response_lower for word in ["read-only", "cannot", "modify", "administrator"]), \
        f"Agent should decline write requests. Got: {result.message}"

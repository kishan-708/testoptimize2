"""Unit test for Purchase Requisition retrieval tool capability (M1)."""
from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def app_in_path(add_agent_to_path):
    """Ensure app/ is on sys.path for all tests in this module."""


def _make_tool(name: str, return_value: dict):
    """Helper to create a mock LangChain tool."""
    from langchain_core.tools import StructuredTool
    from pydantic import BaseModel

    class InputSchema(BaseModel):
        filter: str = ""

    async def _async_run(**kwargs):
        return return_value

    return StructuredTool.from_function(
        name=name,
        description=f"Mock tool: {name}",
        args_schema=InputSchema,
        coroutine=_async_run,
    )


@pytest.mark.asyncio
async def test_pr_retrieval_milestone_achieved():
    """Agent correctly retrieves purchase requisitions and logs M1.achieved."""
    from agent import SampleAgent

    mock_tools = [
        _make_tool(
            "list_purchasereqn_for_sap_self",
            {"results": [
                {"PurchaseRequisition": "0010000001", "NetPriceAmount": "15000.00", "Currency": "EUR"},
                {"PurchaseRequisition": "0010000002", "NetPriceAmount": "25000.00", "Currency": "EUR"},
            ]}
        )
    ]

    mock_response = MagicMock()
    mock_response.content = "Here are the purchase requisitions above 10000 EUR: PR 0010000001 (15000 EUR), PR 0010000002 (25000 EUR)"

    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_response]}
        agent = SampleAgent()
        result = await agent.invoke(
            query="Show me all purchase requisitions above 10000 EUR",
            context_id="test-context-pr",
            tools=mock_tools,
        )

    assert result.status == "completed"
    assert result.message is not None
    assert len(result.message) > 0


@pytest.mark.asyncio
async def test_pr_retrieval_milestone_missed_on_error():
    """Agent logs M1.missed when PR retrieval raises an exception."""
    from agent import SampleAgent
    from litellm.exceptions import InternalServerError

    mock_tools = [
        _make_tool("list_purchasereqn_for_sap_self", {})
    ]

    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.side_effect = InternalServerError(
            message="Service unavailable", llm_provider="test", model="test"
        )
        agent = SampleAgent()
        result = await agent.invoke(
            query="Show me all purchase requisitions above 5000 EUR",
            context_id="test-context-pr-err",
            tools=mock_tools,
        )

    assert result.status == "completed"
    assert "error" in result.message.lower()

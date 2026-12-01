"""Integration test: end-to-end agent flow with mocked LLM and MCP tools."""
from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def app_in_path(add_agent_to_path):
    """Ensure app/ is on sys.path for all tests in this module."""


def _make_tool(name: str, return_value: dict):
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
async def test_end_to_end_pr_query_flow():
    """Full agent flow: PR query → tool call → structured response."""
    from agent import SampleAgent

    mock_tools = [
        _make_tool(
            "list_purchasereqn_for_sap_self",
            {"results": [
                {"PurchaseRequisition": "0010000001", "PurchaseRequisitionItem": "10", "NetPriceAmount": "15000.00", "Currency": "EUR", "Material": "OFFICE-001", "RequisitionerName": "Jane Smith"},
                {"PurchaseRequisition": "0010000002", "PurchaseRequisitionItem": "10", "NetPriceAmount": "22000.00", "Currency": "EUR", "Material": "IT-HARDWARE-05", "RequisitionerName": "Bob Jones"},
            ]}
        ),
        _make_tool(
            "get_metadata_sap_self",
            {"$metadata": "..."}
        ),
    ]

    expected_content = (
        "Here are the purchase requisitions above 10000 EUR:\n\n"
        "1. **PR 0010000001** - OFFICE-001, 15000.00 EUR (Requested by: Jane Smith)\n"
        "2. **PR 0010000002** - IT-HARDWARE-05, 22000.00 EUR (Requested by: Bob Jones)"
    )

    mock_ai_message = MagicMock()
    mock_ai_message.content = expected_content

    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_ai_message]}

        agent = SampleAgent()
        result = await agent.invoke(
            query="Show me all purchase requisitions above 10000 EUR",
            context_id="integration-test-context-001",
            tools=mock_tools,
        )

    assert result.status == "completed"
    assert result.message == expected_content
    mock_invoke.assert_called_once()


@pytest.mark.asyncio
async def test_end_to_end_streaming_flow():
    """Full streaming flow: verify all yield chunks are produced."""
    from agent import SampleAgent

    mock_tools = [
        _make_tool("list_a_purchaseorder_for_api_purchaseorder_process_srv", {"results": []})
    ]

    mock_ai_message = MagicMock()
    mock_ai_message.content = "No purchase orders found matching your criteria."

    chunks = []
    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_ai_message]}

        agent = SampleAgent()
        async for chunk in agent.stream(
            query="Show me all open purchase orders for supplier VENDOR-9999",
            context_id="integration-stream-context-001",
            tools=mock_tools,
        ):
            chunks.append(chunk)

    # First chunk is the "Processing..." status
    assert chunks[0]["is_task_complete"] is False
    assert chunks[0]["content"] == "Processing..."

    # Last chunk contains the final response
    final = chunks[-1]
    assert final["is_task_complete"] is True
    assert final["require_user_input"] is False
    assert final["content"] is not None

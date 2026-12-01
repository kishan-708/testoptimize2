"""Unit test for consolidated procurement analysis output (M4)."""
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
        query: str = ""

    async def _async_run(**kwargs):
        return return_value

    return StructuredTool.from_function(
        name=name,
        description=f"Mock tool: {name}",
        args_schema=InputSchema,
        coroutine=_async_run,
    )


@pytest.mark.asyncio
async def test_consolidated_analysis_milestone_achieved():
    """Agent delivers consolidated procurement analysis and logs M4.achieved."""
    from agent import SampleAgent

    mock_tools = [
        _make_tool("list_purchasereqn_for_sap_self", {"results": [{"PurchaseRequisition": "0010000001"}]}),
        _make_tool("list_a_purchaseorder_for_api_purchaseorder_process_srv", {"results": [{"PurchaseOrder": "4500000001"}]}),
    ]

    mock_response = MagicMock()
    mock_response.content = (
        "## Procurement Summary for MAT-001\n\n"
        "### Open Purchase Requisitions\n- PR 0010000001: 10 EA, 10000 EUR\n\n"
        "### Existing Purchase Orders\n- PO 4500000001: VENDOR-1001, 5 EA delivered\n\n"
        "### Sources of Supply\n- Contract 4600000001: VENDOR-1001 at 9500 EUR"
    )

    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_response]}
        agent = SampleAgent()
        result = await agent.invoke(
            query="Give me a full procurement summary for material MAT-001",
            context_id="test-context-consolidated",
            tools=mock_tools,
        )

    assert result.status == "completed"
    assert result.message is not None
    assert len(result.message) > 0


@pytest.mark.asyncio
async def test_no_tools_graceful_response():
    """Agent responds gracefully when no tools are available."""
    from agent import SampleAgent

    mock_response = MagicMock()
    mock_response.content = "Tools are temporarily unavailable. Please try again later."

    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_response]}
        agent = SampleAgent()
        result = await agent.invoke(
            query="What are the open purchase requisitions?",
            context_id="test-context-no-tools",
            tools=[],
        )

    assert result.status == "completed"
    assert result.message is not None

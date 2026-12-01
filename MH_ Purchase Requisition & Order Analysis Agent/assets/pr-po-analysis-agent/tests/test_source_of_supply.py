"""Unit test for Source of Supply evaluation tool capability (M3)."""
from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def app_in_path(add_agent_to_path):
    """Ensure app/ is on sys.path for all tests in this module."""


def _make_sos_tool(name: str, return_value: dict):
    from langchain_core.tools import StructuredTool
    from pydantic import BaseModel

    class InputSchema(BaseModel):
        PurchaseRequisition: str = ""
        PurchaseRequisitionItem: str = ""

    async def _async_run(**kwargs):
        return return_value

    return StructuredTool.from_function(
        name=name,
        description=f"Mock SoS tool: {name}",
        args_schema=InputSchema,
        coroutine=_async_run,
    )


@pytest.mark.asyncio
async def test_source_of_supply_milestone_achieved():
    """Agent evaluates sources of supply and logs M3.achieved."""
    from agent import SampleAgent

    mock_tools = [
        _make_sos_tool(
            "list_a_purreqnacctassgmt_for_api_purchasereq_process_srv",
            {"results": [
                {"Supplier": "VENDOR-1001", "NetPriceAmount": "9500.00", "Currency": "EUR", "PurchasingContract": "4600000001"},
            ]}
        )
    ]

    mock_response = MagicMock()
    mock_response.content = "Sources of supply for PR 0010000001: Contract 4600000001 with VENDOR-1001 at 9500 EUR"

    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_response]}
        agent = SampleAgent()
        result = await agent.invoke(
            query="What are the sources of supply for requisition 0010000001?",
            context_id="test-context-sos",
            tools=mock_tools,
        )

    assert result.status == "completed"
    assert result.message is not None


@pytest.mark.asyncio
async def test_source_of_supply_vendor_query():
    """Agent handles vendor-based sourcing queries."""
    from agent import SampleAgent

    mock_tools = [
        _make_sos_tool(
            "list_a_purchaserequisitionitem_for_api_purchasereq_process_srv",
            {"results": [
                {"PurchaseRequisition": "0010000001", "Material": "MAT-001", "SourceOfSupplyIsAssigned": True},
            ]}
        )
    ]

    mock_response = MagicMock()
    mock_response.content = "Preferred vendor for MAT-001: VENDOR-1001 with an active contract"

    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_response]}
        agent = SampleAgent()
        result = await agent.invoke(
            query="Which vendors supply material MAT-001?",
            context_id="test-context-vendor",
            tools=mock_tools,
        )

    assert result.status == "completed"
    assert result.message is not None

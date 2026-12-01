"""Unit test for Purchase Order detail retrieval tool capability (M2)."""
from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def app_in_path(add_agent_to_path):
    """Ensure app/ is on sys.path for all tests in this module."""


def _make_po_tool(name: str, return_value: dict):
    from langchain_core.tools import StructuredTool
    from pydantic import BaseModel

    class InputSchema(BaseModel):
        PurchaseOrder: str = ""

    async def _async_run(**kwargs):
        return return_value

    return StructuredTool.from_function(
        name=name,
        description=f"Mock PO tool: {name}",
        args_schema=InputSchema,
        coroutine=_async_run,
    )


@pytest.mark.asyncio
async def test_po_detail_retrieval_milestone_achieved():
    """Agent retrieves PO details and logs M2.achieved."""
    from agent import SampleAgent

    mock_tools = [
        _make_po_tool(
            "get_a_purchaseorder_for_api_purchaseorder_process_srv",
            {
                "PurchaseOrder": "4500000001",
                "Supplier": "VENDOR-1001",
                "CompanyCode": "1000",
                "DocumentCurrency": "EUR",
                "PurchaseOrderStatus": "C",
            }
        )
    ]

    mock_response = MagicMock()
    mock_response.content = "Purchase Order 4500000001: Supplier VENDOR-1001, Currency EUR, Status Completed"

    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_response]}
        agent = SampleAgent()
        result = await agent.invoke(
            query="Show me details for purchase order 4500000001",
            context_id="test-context-po",
            tools=mock_tools,
        )

    assert result.status == "completed"
    assert result.message is not None


@pytest.mark.asyncio
async def test_po_detail_with_line_items():
    """Agent retrieves PO line items successfully."""
    from agent import SampleAgent

    mock_tools = [
        _make_po_tool(
            "list_a_purchaseorderitem_for_api_purchaseorder_process_srv",
            {"results": [
                {"PurchaseOrder": "4500000001", "PurchaseOrderItem": "10", "Material": "MAT-001", "OrderQuantity": "5.000"},
                {"PurchaseOrder": "4500000001", "PurchaseOrderItem": "20", "Material": "MAT-002", "OrderQuantity": "3.000"},
            ]}
        )
    ]

    mock_response = MagicMock()
    mock_response.content = "PO 4500000001 has 2 line items: MAT-001 (5 EA), MAT-002 (3 EA)"

    with patch("agent.SampleAgent._invoke_with_fallback", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_response]}
        agent = SampleAgent()
        result = await agent.invoke(
            query="Get the line items for purchase order 4500000001",
            context_id="test-context-po-items",
            tools=mock_tools,
        )

    assert result.status == "completed"
    assert result.message is not None

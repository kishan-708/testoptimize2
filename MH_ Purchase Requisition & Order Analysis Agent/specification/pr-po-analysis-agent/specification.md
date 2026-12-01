# Specification: pr-po-analysis-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [x] Read the project input (`product-requirements-document.md`, `intent.md`)
- [x] Bootstrap agent code in `assets/pr-po-analysis-agent/` using instructions from the sap-agent-bootstrap section. (invoke from inside `assets/pr-po-analysis-agent/`, use copy commands — do NOT create files manually)
- [x] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

> **Before proceeding**, read [guidelines-agent-skills.md](../guidelines-agent-skills.md) and decide — based on the PRD/intent — whether the agent needs runtime skills.

- [x] Evaluate whether a runtime skill is needed for source-of-supply evaluation logic (multi-step reasoning over contracts, info records, preferred vendors). If yes, create `assets/pr-po-analysis-agent/app/skills/source-of-supply/SKILL.md` with step-by-step instructions.

---

## Project-Specific Tasks

### PR Retrieval & Filtering (R1)

- [x] Implement agent capability to query purchase requisitions from SAP S/4HANA using the `CE_PURCHASEREQUISITION_0001` MCP tool
- [x] Support filtering by:
  - Value threshold (e.g. "show me all PRs above $10,000")
  - Material group
  - Status (open, in-process, closed)
- [x] Return structured output per PR: requisition number, item description, quantity, net value, status, requestor, required delivery date
- [x] Handle paginated results gracefully (inform user if more results exist beyond current page)

### PO Detail Retrieval (R2)

- [x] Implement agent capability to retrieve full purchase order details using the `CE_PURCHASEORDER_0001` MCP tool
- [x] Accept PO number as input (natural language, e.g. "show me PO 4500012345")
- [x] Return: PO header (vendor, total value, date, status), all line items (material, quantity, price, delivery date, goods receipt status)
- [x] Handle invalid or not-found PO numbers with a clear, helpful message

### Source of Supply Evaluation (R3)

- [x] Implement agent capability to retrieve available sources of supply for a purchase requisition item using the `API_PURCHASEREQ_PROCESS_SRV` MCP tool
- [x] Accept requisition item as input (PR number + item number or natural language description)
- [x] Return: relevant contracts (number, supplier, validity, price), info records (supplier, price, lead time), preferred/approved vendors
- [x] Rank or flag the preferred source if determinable from the data

### Natural Language Interaction (R4)

- [x] Configure the agent system prompt in `app/agent.py` to handle these query intents:
  - "List/show/find purchase requisitions [with filters]"
  - "Show/get/open purchase order [PO number]"
  - "What are the sources of supply for [item/PR]?"
  - "Give me a procurement summary for [material/category]"
- [x] Agent must never fabricate data — relay tool errors verbatim and inform user when data is unavailable
- [x] Agent must map free-text threshold expressions (e.g. "over 5000 euros") to the correct API filter parameters

### Consolidated Analysis Output (R5)

- [x] Implement a combined analysis response that aggregates:
  - Open PRs for a given material or category
  - Existing POs for the same material or supplier
  - Available sources of supply
- [x] Present output in a structured, readable format (e.g. sections with headers per document type)

---

## Data Dependencies

No data product ORD IDs — all data accessed via S/4HANA OData MCP tools.

**API Integrations:**

| API Name | ORD ID | Spec File | MCP Tool Scope | Entities in Scope |
|----------|--------|-----------|----------------|-------------------|
| Purchase Requisition | `sap.s4:apiResource:CE_PURCHASEREQUISITION_0001:v1` | `api-specs/CE_PURCHASEREQUISITION_0001.edmx` | read-only | PurchaseRequisition, PurchaseRequisitionItem |
| Purchase Order | `sap.s4:apiResource:CE_PURCHASEORDER_0001:v1` | `api-specs/CE_PURCHASEORDER_0001.edmx` | read-only | PurchaseOrder, PurchaseOrderItem |
| Purchase Requisition Process (Source of Supply) | `sap.s4:apiResource:API_PURCHASEREQ_PROCESS_SRV:v1` | `api-specs/API_PURCHASEREQ_PROCESS_SRV.edmx` | read-only | A_PurReqnItem, A_PurReqnAcctAssgmt |

---

## Business Instrumentation

- [x] Implement business step instrumentation for each milestone from the PRD:
  - `M1`: `[M1.achieved]: purchase requisitions retrieved and filtered successfully` / `[M1.missed]: purchase requisition retrieval did not complete`
  - `M2`: `[M2.achieved]: purchase order details retrieved successfully` / `[M2.missed]: purchase order detail retrieval did not complete`
  - `M3`: `[M3.achieved]: sources of supply evaluated and returned` / `[M3.missed]: source of supply evaluation did not complete`
  - `M4`: `[M4.achieved]: consolidated procurement analysis delivered` / `[M4.missed]: consolidated analysis output was not produced`
  - `M5`: `[M5.achieved]: agent deployed and verified in target environment` / `[M5.missed]: agent deployment or verification did not complete`
- [x] Add OpenTelemetry custom spans for each milestone (see [guidelines-agent-python.md](../guidelines-agent-python.md))
- [x] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

> Read [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) for complete MCP integration patterns.

- [x] Invoke `mcp-translation-file` skill for each of the three API spec files in `specification/pr-po-analysis-agent/api-specs/`
- [x] Invoke `setup-solution` skill to create `solution.yaml` and register all MCP server assets
- [x] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module — see [guidelines-agent-python.md](../guidelines-agent-python.md) for canonical pattern
- [x] Add MCP server dependencies to `asset.yaml` under `requires` — one entry per generated MCP server asset
- [x] Generate `mcp-mock.json` using the `mcp-mock-config` skill after MCP translation files are complete

---

## Testing

> See [guidelines-agent-python.md](../guidelines-agent-python.md) for Python testing setup and patterns.

- [x] `conftest.py` only sets `IBD_TESTING=true`
- [x] Write unit tests in `assets/pr-po-analysis-agent/tests/`:
  - One test for PR retrieval & filtering tool
  - One test for PO detail retrieval tool
  - One test for source of supply tool
  - One test for consolidated analysis output
- [x] Write one integration test executing end-to-end agent flow with mocked LLM responses and mocked MCP tools
- [x] Run `pytest` from `assets/pr-po-analysis-agent/` — if coverage < 70%, add tests until threshold met
- [x] Run `pytest` again to generate final `test_report.json`
- [x] Verify `test_report.json` exists in `assets/pr-po-analysis-agent/`

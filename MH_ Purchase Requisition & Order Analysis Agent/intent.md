# Purchase Requisition & Order Analysis Agent

## Business challenge

Procurement professionals need structured analysis of purchase requisitions (PRs) and purchase orders (POs). They require threshold-based filtering, source of supply evaluation, and document-level detail to make faster, more informed purchasing decisions. Currently, sourcing decisions take up to 2 hours due to manual review across multiple systems.

## Business Goals & Success Criteria

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Sourcing decision time | 2 hours | 15 minutes | — | Source of supply evaluation / Procure to Receipt | user |

## Key Milestones

1. **PR Retrieval & Filtering** — Agent successfully retrieves purchase requisitions filtered by value threshold, material group, or status from SAP S/4HANA.
2. **PO Detail Access** — Agent retrieves purchase order details including line items, quantities, pricing, and delivery status.
3. **Source of Supply Evaluation** — Agent queries and presents available sources of supply (contracts, info records, preferred vendors) for a given requisition.
4. **Structured Analysis Output** — Agent returns consolidated, actionable analysis combining PR/PO data with sourcing options in a structured format.
5. **Procurement Team Deployment** — Agent is deployed and accessible to procurement professionals via A2A protocol.

## Business Architecture (RBA)

### End-to-End Process

Source to Pay (E2E)

### Process Hierarchy

```
Source to Pay (E2E)
└── Procure to Receipt (generic)
    └── Purchase products and services (generic) [BPS-329]
        └── Manage purchase order
```

### Summary

The PR/PO analysis challenge maps to the Source to Pay E2E process, specifically the Procure to Receipt phase covering generic purchase of products and services — with relevance across direct, indirect, services, and central procurement variants.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | MCP Server Version | Webhook API ORD ID | Data Product ORD ID | Gap? | Notes / assumptions |
|------------------------|------------------------|------------|-------------------|-------------------|-------------------|--------------------|----|---------------------|
| Retrieve & filter purchase requisitions | SAP S/4HANA Cloud — Purchase Requirements Processing (SC430 / SC5426) | `sap.s4:apiResource:CE_PURCHASEREQUISITION_0001:v1` | — | — | — | — | No | No MCP server found; API needs MCP translation file |
| Retrieve purchase order details | SAP S/4HANA Cloud — Purchase Order Processing (SC416 / SC5215) | `sap.s4:apiResource:CE_PURCHASEORDER_0001:v1` | — | — | — | — | No | No MCP server found; API needs MCP translation file |
| Source of supply evaluation | SAP S/4HANA Cloud — Purchasing Source Assignment (SC460 / SC5417) | `sap.s4:apiResource:API_PURCHASEREQ_PROCESS_SRV:v1` | — | — | — | — | No | Standard capability available; MCP translation required |
| Threshold-based filtering & structured analysis | Custom agent reasoning layer | — | — | — | — | — | Yes | No standard SAP product provides AI-driven threshold analysis; requires custom Python agent |

### Key findings

- SAP S/4HANA Cloud (Public and Private Edition) covers all core procurement capabilities: PR processing, PO processing, and source assignment.
- No MCP servers are currently registered for PR or PO APIs; MCP translation files must be generated from the OData API specs.
- The AI-driven reasoning layer (threshold filtering, cross-document analysis, sourcing recommendations) is a custom gap not covered by standard SAP products.
- SAP Fieldglass and Ariba capabilities are available but not relevant for this internal procurement analysis scenario.
- The agent will rely on `CE_PURCHASEREQUISITION_0001` and `CE_PURCHASEORDER_0001` as the primary cloud-edition APIs (preferred for S/4HANA Cloud Public/Private).

## Recommendations

### AI Agent for PR & PO Analysis

#### Executive Summary

Python A2A agent connecting to S/4HANA PR/PO APIs via MCP tools

#### Recommended Solution

A pro-code Python agent (A2A protocol) that connects to SAP S/4HANA via OData APIs (wrapped as MCP tools) to retrieve and analyze purchase requisitions and purchase orders. The agent supports natural language queries, applies threshold-based filtering, evaluates sources of supply, and returns structured procurement insights to the user.

#### Recommended solution category

AI Agent

#### Intent fit
88%

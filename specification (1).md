# Specification: billing-discrepancy-review-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Data Dependencies

No Data Product ORD IDs. All data is sourced from SAP S/4HANA APIs via MCP tooling.

---

## API Integrations

### Subsequent Billing Document API (OData)

- **API Name**: Billing Document – Read Subsequent Billing Documents
- **ORD ID**: `sap.s4:apiResource:API_SUBSQNT_BILLG_DOC_SBI_SRV:v1`
- **Spec file**: `specification/billing-discrepancy-review-agent/api-specs/billing-document.edmx`
- **Type**: OData

> Note: `sap.s4:apiResource:CO_EDI_INVOICE_REQUEST_OUT:v1` is a SOAP API (unsupported type for MCP generation) — excluded from MCP tooling. The OData billing document API covers the core billing data retrieval requirement.

**MCP API**: `sap.s4:apiResource:API_SUBSQNT_BILLG_DOC_SBI_SRV:v1`
**MCP tool scope**: read-only
**Resources in scope**: SubsqntBillgDoc, SubsqntBillgDocItem

---

## Basic Setup

- [x] Read `product-requirements-document.md` and `intent.md` thoroughly before starting
- [x] Bootstrap agent code in `assets/billing-discrepancy-review-agent/` using the `sap-agent-bootstrap` skill instructions (run from inside `assets/billing-discrepancy-review-agent/`, using copy commands — do NOT create files manually)
- [x] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

> Read [guidelines-agent-skills.md](../guidelines-agent-skills.md) before deciding.

The billing discrepancy review agent benefits from a runtime skill to encapsulate the discrepancy detection and summary generation logic, keeping the system prompt concise and the domain rules testable.

- [x] Create `assets/billing-discrepancy-review-agent/app/skills/billing-review/SKILL.md` with:
  - YAML frontmatter: `name: billing-review`, `description: Step-by-step instructions for comparing invoice payment due dates against contractual payment terms and generating a billing review summary`
  - Body: step-by-step instructions covering:
    1. How to retrieve billing documents (use the billing document MCP tool)
    2. How to obtain contractual payment terms (from SAP customer master data or user input fallback)
    3. How to compare invoice payment due dates against contractual terms to detect mismatches
    4. How to rank discrepancies by severity (days overdue relative to contractual term)
    5. How to format the billing review summary (customer ID, invoice number, billed due date, contracted term, days deviation, recommendation)
    6. How to respond when no discrepancies are found (confirm compliance)
    7. How to escalate to user input when payment terms cannot be found in SAP

---

## Project-Specific Tasks

### Agent Identity & System Prompt

- [x] Open `assets/billing-discrepancy-review-agent/app/agent.py` and set the agent name to `Billing Discrepancy Review Agent`
- [x] Set the agent description to: `Identifies discrepancies between customer billing documents and contractual payment terms, and delivers a structured billing review summary with recommendations. Operates in strictly read-only mode.`
- [x] In the `@prompt_section` / `get_system_prompt` body, include the following instructions:
  - You are a billing discrepancy review assistant for finance and billing teams.
  - Use the billing document MCP tools to retrieve customer invoices and payment due dates from SAP S/4HANA. Never call SAP APIs directly.
  - Compare invoice payment due dates against contractual payment terms. If payment terms are not available from SAP, ask the user to provide them before proceeding.
  - Identify and flag mismatches where the invoice due date does not align with the contractual term (e.g. Net 30 billed as Net 60).
  - Generate a structured billing review summary listing each discrepancy with: invoice document number, billed due date, contractual term, days deviation, and a recommendation.
  - If no discrepancies are found, confirm that all reviewed invoices are compliant.
  - You operate in strictly read-only mode. Never attempt to modify, cancel, or update any invoice, contract, or SAP record. If asked to perform a write operation, decline and explain your read-only scope.
  - Use the `billing-review` runtime skill for step-by-step instructions on how to perform the review.
  - Always cite the source invoice document number for each discrepancy in your summary.

### Billing Document Retrieval Tool (REQ-01)

- [x] After MCP server generation (see MCP Tool Integration section), wire the billing document MCP tools in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module
- [x] Verify the agent can retrieve billing documents by customer ID or billing period using the generated MCP tools
- [x] Ensure only read/GET operations are used — no POST, PUT, PATCH, or DELETE calls are ever made

### Payment Terms Retrieval Tool (REQ-02)

- [x] After MCP tooling is wired, verify that the agent can retrieve customer master payment terms from the billing document API response (e.g. payment terms field on billing document header)
- [x] If payment terms are not present in the API response, the agent must prompt the user to provide contractual payment terms as free-text input before proceeding
- [x] Add a system prompt instruction: when asking the user for payment terms, request the format `Net <days>` (e.g. `Net 30`, `Net 60`)

### Discrepancy Detection Logic (REQ-03)

- [x] Implement discrepancy detection in the billing-review runtime skill:
  - For each billing document, calculate the expected due date as: invoice date + contractual payment term days
  - Compare the expected due date against the actual due date on the billing document
  - Flag as a discrepancy if the difference exceeds 0 days (strict match required)
  - Calculate the deviation in days (actual due date minus expected due date)
- [x] The agent must handle the case where the comparison yields no discrepancies — it must explicitly confirm compliance to the user

### Billing Review Summary Generation (REQ-04)

- [x] Implement summary generation in the billing-review runtime skill:
  - Output a structured summary with the following fields per discrepancy:
    - Invoice Document Number
    - Customer ID
    - Invoice Date
    - Billed Payment Due Date
    - Contractual Payment Term (e.g. Net 30)
    - Expected Due Date (calculated)
    - Days Deviation
    - Recommendation (e.g. "Review invoice — due date exceeds contractual Net 30 by 15 days")
  - Order discrepancies by Days Deviation descending (largest deviation first)
  - Include a summary header: total invoices reviewed, total discrepancies found, review date
- [x] If no discrepancies are found, return a brief compliance confirmation statement with the number of invoices reviewed

### Read-Only Enforcement (REQ-05)

- [x] Add a guardrail instruction to the system prompt: the agent must never use any MCP tool that performs a write, create, update, or delete operation
- [x] Add a guardrail: if the user requests a modification (e.g. "fix this invoice", "update the payment terms"), the agent must decline with a message explaining it operates in read-only mode
- [x] All generated MCP tools from the billing document API must only expose read operations (this is enforced by the `read-only` MCP tool scope setting above)

### Conversational Interface (REQ-06)

- [x] Verify the agent correctly handles natural language queries such as:
  - "Review billing documents for customer 10001 this month"
  - "Are there any payment term mismatches for customer ABC in Q3?"
  - "Generate a billing review summary for invoices from January 2026"
- [x] Add intent clarification: if the user's request is ambiguous (e.g. no customer ID or period specified), the agent must ask a clarifying question before calling any MCP tool
- [x] Ensure the agent responds in plain business language, not in raw API data or JSON

### Fallback for Missing Contract Terms (REQ-07)

- [x] Add a fallback step in the billing-review skill: if payment terms cannot be retrieved from SAP, the agent pauses and asks the user: "I could not find contractual payment terms for customer {customer_id} in SAP. Please provide the agreed payment terms (e.g. Net 30) so I can proceed with the review."
- [x] The agent must wait for user input before proceeding — it must not assume a default payment term

### Query Filtering (REQ-08)

- [x] Support filtering billing document queries by:
  - Customer ID
  - Billing period (date range: from date / to date)
  - Document type (if supported by the API)
- [x] If a user provides a filter, pass it as a query parameter to the billing document MCP tool
- [x] If no filter is provided, the agent must ask the user to specify at least a customer ID or a date range before querying

---

## Business Instrumentation

- [x] Implement structured logging and OpenTelemetry spans for all five milestones from the PRD. See [guidelines-agent-python.md](../guidelines-agent-python.md) for Python-specific implementation:

  - **M1 — Billing Data Retrieval**
    - Log on achievement: `M1.achieved: billing documents retrieved successfully for customer {customer_id}, document count: {count}`
    - Log on miss: `M1.missed: billing document retrieval failed or returned no results for customer {customer_id}`

  - **M2 — Contract Terms Extraction**
    - Log on achievement: `M2.achieved: contractual payment terms obtained for customer {customer_id}, source: {source}`
    - Log on miss: `M2.missed: contractual payment terms could not be obtained for customer {customer_id}, source attempted: {source}`

  - **M3 — Discrepancy Detection**
    - Log on achievement: `M3.achieved: discrepancy detection completed, discrepancies found: {count}`
    - Log on miss: `M3.missed: discrepancy detection could not complete, reason: {reason}`

  - **M4 — Summary Generation**
    - Log on achievement: `M4.achieved: billing review summary generated, items: {count}`
    - Log on miss: `M4.missed: summary generation failed, reason: {reason}`

  - **M5 — Review Handoff**
    - Log on achievement: `M5.achieved: billing review summary delivered to user`
    - Log on miss: `M5.missed: summary delivery failed or was not completed`

- [x] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

> Read [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) for complete MCP integration patterns.

- [x] Invoke the `mcp-translation-file` skill to generate an MCP translation file from `specification/billing-discrepancy-review-agent/api-specs/billing-document.edmx`
  - API ORD ID: `sap.s4:apiResource:API_SUBSQNT_BILLG_DOC_SBI_SRV:v1`
  - API Type: `edmx`
  - MCP tool scope: read-only
  - Resources in scope: `SubsqntBillgDoc`, `SubsqntBillgDocItem`
- [x] After `mcp-translation-file` completes, invoke the `setup-solution` skill to create `solution.yaml` and register the generated MCP server as an asset
- [x] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module — see [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) for the canonical pattern. NEVER import directly from `sap_cloud_sdk.agentgateway`. NEVER create direct HTTP clients for SAP APIs.
- [x] Add the generated MCP server as a dependency in `asset.yaml` under `requires`, using the exact ORD ID from the generated MCP server asset
- [x] Generate `mcp-mock.json` using the `mcp-mock-config` skill (required before tests can run)

---

## Testing

> See [guidelines-agent-python.md](../guidelines-agent-python.md) for Python testing setup and patterns.

- [x] `conftest.py` sets `IBD_TESTING=true` only — this causes the agent to run with mock MCP results during tests
- [x] Write unit tests in `assets/billing-discrepancy-review-agent/tests/`:
  - `test_billing_document_tool.py` — test billing document retrieval (mocked MCP response with known documents and due dates)
  - `test_payment_terms_tool.py` — test payment terms retrieval (mocked response with Net 30 / Net 60 terms; and fallback to user input when terms are absent)
  - `test_discrepancy_detection.py` — test discrepancy detection logic with cases: no discrepancy, one discrepancy, multiple discrepancies with different deviations
  - `test_summary_generation.py` — test summary output format; verify all required fields are present and ordering is correct (by days deviation descending)
  - `test_read_only_guardrail.py` — test that the agent declines write requests with an appropriate message
- [x] Write one integration test `test_agent_e2e.py` executing the full agent flow: user asks for billing review → agent retrieves docs → retrieves terms → detects discrepancies → returns summary (all external systems mocked)
- [x] Run `pytest` from `assets/billing-discrepancy-review-agent/` (no args, no extra flags) — fix failures before proceeding; if coverage < 70%, add tests until threshold is met
- [x] Run `pytest` again from `assets/billing-discrepancy-review-agent/` to generate final `test_report.json`
- [x] Verify `test_report.json` exists in `assets/billing-discrepancy-review-agent/` — if missing, run `pytest` again until it is generated

# Product Requirements Document (PRD)

**Title:** Billing Discrepancy Review Agent
**Date:** 2026-11-30
**Owner:** Finance / Billing Team
**Solution Category:** AI Agent

---

## Product Purpose & Value Proposition

**Elevator Pitch:**
Billing and finance teams lose significant time manually cross-checking invoices against contracts to find payment-term mismatches. This AI agent automates that comparison, surfaces discrepancies instantly, and delivers a justified billing review summary through a conversational interface — all without touching a single record.

**Business Need:**
There is no automated tooling in the standard SAP landscape that cross-references invoice payment due dates with contractual payment terms and surfaces mismatches with recommendations. Teams currently rely on manual, spreadsheet-based reviews that are slow, inconsistent, and difficult to scale.

**Expected Value:**
- Reduce manual billing review time by 50%
- Improve the detection rate of payment-term discrepancies (Net 30 vs. Net 60 mismatches, etc.)
- Generate accurate, justified billing review summaries that support faster decision-making
- Maintain 100% read-only compliance — no risk of unintended data modification

**Product Objectives (Prioritized):**
1. Automate the detection of payment-term discrepancies between invoices and contracts
2. Deliver a clear, structured billing review summary with actionable recommendations via conversational interface
3. Enforce strict read-only access to all SAP data sources at all times

---

## Business Metrics

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Manual billing review time | To be established | Reduce by 50% | Prototype / preview only | Invoice to Cash – Manage Customer Invoices | user |
| Payment-term discrepancy detection rate | To be established | Improve (measurable once baseline is set) | Prototype / preview only | Invoice to Cash – Manage Customer Invoices | user |
| Accuracy of billing review summaries | To be established | High accuracy with justified recommendations | Prototype / preview only | Invoice to Cash – Manage Customer Invoices | user |
| Read-only compliance | 100% | 100% (no write operations ever) | Ongoing | Invoice to Cash – Manage Customer Invoices | user |

**Notes:** Baselines are to be established during the prototype phase through manual billing review measurements. All metrics are for preview/prototype evaluation; no production go-live is planned at this stage.

---

## User Profiles & Personas

### Primary Persona: Alex — Billing Analyst

Alex is a 32-year-old billing analyst responsible for reviewing outgoing customer invoices before they are submitted for collection. Each week, Alex manually compares dozens of invoices against contract records to verify that payment terms are correctly applied. The process involves switching between SAP screens and exported spreadsheets, making it repetitive and error-prone. Alex has solid SAP knowledge but no coding background. Alex's main frustration is the time spent on routine checks that could be automated, leaving little time for exception handling. Success for Alex means spotting mismatches in seconds rather than hours, and having a clear summary ready for the finance controller.

### Secondary Persona: Maria — Finance Controller / Accounts Receivable Specialist

Maria is a 44-year-old finance controller who oversees the accounts receivable process and signs off on billing exceptions. She receives review summaries from billing analysts and needs them to be accurate, traceable, and actionable. Maria is not hands-on with SAP transactions but needs clear visibility into the status of payment terms compliance. Her frustration is receiving inconsistent or incomplete manual reports that require her to follow up with analysts before making a decision. Success for Maria means receiving a reliable, well-structured summary that lets her act immediately.

### Other User Types

- Finance Manager — periodic oversight and reporting on discrepancy trends
- IT / System Administrator — responsible for agent deployment and API credential management

---

## User Goals & Tasks

### For Alex (Billing Analyst):

**Goals:**
- Quickly identify all invoices where the payment due date does not match the contractual payment terms
- Obtain a clear summary of discrepancies with enough context to investigate or escalate

**Key Tasks:**
- Ask the agent to review billing documents for a customer or period
- Review the discrepancy list returned by the agent
- Request a formal billing review summary to share with the finance controller

### For Maria (Finance Controller):

**Goals:**
- Receive accurate, structured billing review summaries without chasing analysts for updates
- Make informed decisions on billing exceptions based on reliable data

**Key Tasks:**
- Ask the agent for a billing review summary for a given customer or time period
- Validate the recommendations provided by the agent
- Use the summary to approve or escalate the identified discrepancies

---

## Product Principles

1. **Read-only by design**: The agent never writes, updates, or deletes any data. Every interaction is a query, never a command.
2. **Transparency over automation**: The agent explains its findings and reasoning — users can always trace a discrepancy back to the source data.
3. **Finance-first language**: Outputs use billing and finance terminology familiar to the user, not technical API or system language.
4. **Conservative recommendations**: When uncertain, the agent surfaces the finding for human review rather than drawing a definitive conclusion.
5. **Prototype discipline**: Scope is strictly bounded to the prototype use case; no production-critical paths are built in this phase.

---

## Business Context

**Current State:**
Billing analysts manually export invoice data from SAP and compare payment due dates against contract terms stored in separate records. This is done periodically, often weekly, using spreadsheets. The process is time-consuming, inconsistent across analysts, and prone to human error. Discrepancies may go undetected until collection issues arise.

**Strategic Alignment:**
This solution supports the finance organisation's drive to reduce manual effort in accounts receivable, improve billing compliance, and lay the groundwork for AI-assisted finance operations. It is aligned to the SAP Finance – Invoice to Cash end-to-end process (BPS-363).

**Success Criteria:**
See the Business Metrics section above.

---

## Goals and Non-Goals

### Goals (In Scope)

- Retrieve customer billing documents from SAP S/4HANA via read-only API
- Accept or retrieve contractual payment terms from SAP S/4HANA master data or as user-provided input
- Detect mismatches between invoice payment due dates and contractual terms (e.g. Net 30 billed vs. Net 60 contracted)
- Generate a structured billing review summary with identified discrepancies and actionable recommendations
- Deliver all functionality through a conversational chat interface

### Non-Goals (Out of Scope)

- Modifying, correcting, or cancelling invoices or contracts in SAP
- Integration with SAP Ariba contract APIs (unavailable in the current landscape)
- Production deployment or go-live readiness in this phase
- Detection of discrepancy types other than payment due date vs. contractual terms (e.g. price or currency mismatches)
- Multi-system data aggregation beyond SAP S/4HANA

---

## Requirements

### Must-Have Requirements

**REQ-01**: Retrieve Billing Documents from SAP S/4HANA

- **Problem to Solve**: Analysts have no automated way to pull billing document data for review without manual SAP navigation.
- **User Story**: As a Billing Analyst, I need the agent to retrieve customer billing documents from SAP S/4HANA so that I can review payment due dates without manual data extraction.
- **Acceptance Criteria**:
  - Given a customer ID or billing period, when I ask the agent to retrieve billing data, then it returns a list of relevant billing documents with payment due dates.
  - Given an API error or no data found, when the agent queries SAP, then it informs me clearly and suggests next steps.
- **Maps to Objective**: Objective 1 — Automate discrepancy detection
- **Priority Rank**: 1

**REQ-02**: Retrieve or Accept Contractual Payment Terms

- **Problem to Solve**: Without the contractual payment terms as a reference, discrepancy detection is not possible.
- **User Story**: As a Billing Analyst, I need the agent to retrieve or accept the contractual payment terms for a customer so that it can compare them against invoice due dates.
- **Acceptance Criteria**:
  - Given a customer ID, when the agent looks up payment terms from SAP S/4HANA customer master data, then it returns the agreed terms (e.g. Net 30, Net 60).
  - Given that SAP master data does not contain the terms, when the agent prompts me, then I can provide the contractual terms as input and the agent uses them for comparison.
- **Maps to Objective**: Objective 1 — Automate discrepancy detection
- **Priority Rank**: 2

**REQ-03**: Detect Payment-Term Discrepancies

- **Problem to Solve**: Identifying mismatches between invoice payment due dates and contractual terms is the core of the manual review process.
- **User Story**: As a Billing Analyst, I need the agent to compare invoice payment due dates against contractual terms so that discrepancies are automatically identified.
- **Acceptance Criteria**:
  - Given retrieved billing documents and payment terms, when the agent runs the comparison, then it correctly flags invoices where the due date does not align with the contractual terms.
  - Given no discrepancies are found, when the agent completes the comparison, then it confirms that all reviewed invoices are compliant.
- **Maps to Objective**: Objective 1 — Automate discrepancy detection
- **Priority Rank**: 3

**REQ-04**: Generate Billing Review Summary with Recommendations

- **Problem to Solve**: Analysts and controllers need a structured, shareable summary of findings — not raw data.
- **User Story**: As a Finance Controller, I need the agent to produce a billing review summary with identified discrepancies and justified recommendations so that I can make informed decisions without further investigation.
- **Acceptance Criteria**:
  - Given a completed discrepancy analysis, when I request a summary, then the agent produces a structured document listing each discrepancy, its details, and a recommendation (e.g. "Review invoice X — due date exceeds contractual Net 30 by 15 days").
  - Given multiple discrepancies, when the summary is generated, then items are ordered by severity or impact.
- **Maps to Objective**: Objective 2 — Deliver clear summary via conversational interface
- **Priority Rank**: 4

**REQ-05**: Enforce Read-Only Access

- **Problem to Solve**: Finance data must not be modified through the agent under any circumstances.
- **User Story**: As a Finance Controller, I need the agent to operate in strictly read-only mode so that there is no risk of unintended data changes in SAP.
- **Acceptance Criteria**:
  - Given any agent interaction, when the agent calls any SAP API, then only GET/read operations are used — no POST, PUT, PATCH, or DELETE.
  - Given a request that would require a write operation, when the agent receives it, then it declines and informs the user that modifications are out of scope.
- **Maps to Objective**: Objective 3 — Enforce read-only access
- **Priority Rank**: 5

**REQ-06**: Conversational Chat Interface

- **Problem to Solve**: Users need to interact with the agent naturally, without learning new tools or interfaces.
- **User Story**: As a Billing Analyst, I need to interact with the agent through a conversational chat interface so that I can query billing data and receive summaries in natural language.
- **Acceptance Criteria**:
  - Given a natural language question about billing discrepancies, when I send it to the agent, then it understands my intent and responds with relevant data or a summary.
  - Given an ambiguous request, when the agent cannot determine the intent, then it asks a clarifying question before proceeding.
- **Maps to Objective**: Objective 2 — Deliver summary via conversational interface
- **Priority Rank**: 6

### High-Want Requirements

**REQ-07**: Fallback for Missing Contract Terms

- **Problem to Solve**: If contractual payment terms cannot be retrieved from SAP, the review process is blocked.
- **User Story**: As a Billing Analyst, I need the agent to prompt me for payment terms when they cannot be found in SAP so that the review can still proceed.
- **Priority Rank**: 1

**REQ-08**: Filter and Scope Queries

- **Problem to Solve**: Reviewing all billing documents at once is impractical; users need to scope by customer, date range, or document type.
- **User Story**: As a Billing Analyst, I need to filter billing document queries by customer, billing period, or document type so that I can focus the review on the relevant subset.
- **Priority Rank**: 2

### Nice-to-Have Requirements

**REQ-09**: Discrepancy Trend Awareness

- **Problem to Solve**: Recurring discrepancies for the same customer may indicate a systematic issue.
- **Priority Rank**: 1

**REQ-10**: Exportable Summary

- **Problem to Solve**: Finance controllers may need to share summaries outside the chat interface.
- **Priority Rank**: 2

---

## Non-Functional Requirements

### Performance

- **Latency**: Agent should return a discrepancy summary within 30 seconds for a standard query (up to 50 billing documents).
- **Throughput**: Prototype scope; no concurrent user load targets defined at this stage.

### Reliability

- **Availability**: Prototype environment; best-effort availability.
- **Fallback**: If the SAP API is unreachable, the agent informs the user clearly and does not silently fail.

### Explainability

- **Traceability**: Each discrepancy in the summary must reference the specific invoice document number and the contractual term used for comparison.
- **Decision Logging**: All agent tool calls and their outcomes are logged for debugging and auditability.
- **Uncertainty Communication**: When payment terms cannot be confirmed from SAP, the agent explicitly states the assumption used.

---

## Solution Architecture

**Architecture Overview:**
A single pro-code Python AI agent built on the A2A protocol. The agent uses custom-built tool wrappers to call SAP S/4HANA billing APIs in read-only mode. All interaction happens through a conversational chat interface. No MCP servers are pre-built for the identified APIs; tool wrappers are implemented directly in the agent.

**Key Components:**

- **Billing Discrepancy Agent (Python, A2A)**: Core agent that orchestrates tool calls, applies discrepancy detection logic, and generates the review summary.
- **Billing Document Tool**: Custom read-only wrapper over `sap.s4:apiResource:API_SUBSQNT_BILLG_DOC_SBI_SRV:v1` to retrieve billing documents and payment due dates.
- **Payment Terms Tool**: Custom read-only tool to retrieve contractual payment terms from SAP S/4HANA customer master data; falls back to user-provided input.
- **Conversational Interface**: Chat-based front end through which billing analysts and finance controllers interact with the agent.

**Integration Points:**

- SAP S/4HANA Billing API (`API_SUBSQNT_BILLG_DOC_SBI_SRV:v1`): read-only retrieval of billing documents; inbound to agent.
- SAP S/4HANA Customer Invoice B2B (`CO_EDI_INVOICE_REQUEST_OUT:v1`): supplementary invoice data; read-only; inbound to agent.
- SAP S/4HANA Customer Master / Contract Data: payment terms reference; read-only; inbound to agent.

**Deployment Environments:**

- Prototype / Preview: single environment for development and functional testing; no production data.

### Agent Extensibility & Instrumentation

**Agent Extensibility:**
The agent is designed with clear tool boundaries so that additional read-only tools (e.g. for other discrepancy types such as price or currency mismatches) can be added without restructuring the core agent logic. Each tool is independently testable and replaceable.

Extension points:
- **Additional discrepancy tools**: new comparison logic (price, currency, line items) can be added as new tools.
- **Additional data sources**: if contract APIs become available (e.g. SAP Ariba), a new tool wrapper can be introduced without modifying existing tools.
- **Summary formatting**: the summary generation step is decoupled from detection, allowing output format changes independently.

**Business Step Instrumentation:**
All five business milestones must emit structured log statements so that agent behaviour is observable and debuggable in the prototype environment. See the Milestones section for the full log statement definitions.

Log pattern: `[MILESTONE_ID].[achieved|missed]: [description]`

### Automation & Agent Behaviour

**Automation Level:** Autonomous agent (with read-only guardrails)

**Actions the system performs without human approval:**
- Retrieving billing documents from SAP S/4HANA
- Retrieving payment terms from SAP S/4HANA customer master data
- Comparing invoice due dates against contractual terms
- Generating a discrepancy summary with recommendations

**Actions that require human review or approval:**
- All findings are presented to the user for review — the agent does not escalate or file reports autonomously.
- If payment terms cannot be found in SAP, the agent pauses and asks the user to provide them before proceeding.

**Model or engine used:** SAP Generative AI Hub (LLM for natural language understanding and summary generation)

**Knowledge & data sources accessed:**

- SAP S/4HANA Billing Documents: invoice payment due dates; read-only; owned by billing team.
- SAP S/4HANA Customer Master / Contract Data: contractual payment terms; read-only; owned by finance team.

**Tools or connectors invoked:**

- Billing Document Tool (read-only): retrieves billing documents and due dates from SAP S/4HANA — no side effects.
- Payment Terms Tool (read-only): retrieves contractual payment terms from SAP S/4HANA customer master — no side effects; falls back to user input if data is unavailable.

**Guardrails & fail-safes:**

- The agent must never call any non-GET SAP API operation. All tool wrappers enforce HTTP GET only.
- If a write-like request is detected in the user's message, the agent declines and explains its read-only scope.
- If SAP API calls fail, the agent informs the user and does not proceed with partial or fabricated data.
- If confidence in a comparison result is low (e.g. ambiguous payment term format), the agent surfaces the raw data for human interpretation rather than drawing a conclusion.

---

## Governance, Risk & Compliance

**Data Handling:**
- The agent reads SAP billing and contract data but does not store, cache, or transmit it outside the session context.
- No personally identifiable information (PII) is processed beyond what is present in standard SAP billing documents (e.g. customer names on invoices).

**Compliance Frameworks:**
- Read-only access ensures no data integrity risk.
- Prototype scope limits exposure; full compliance review would be required before any production deployment.

**Approval Flows:**
- All discrepancy findings are presented to the user; no autonomous escalation or reporting actions are taken.

---

## Release Criteria

- **Functionality**: All six must-have requirements (REQ-01 through REQ-06) pass acceptance criteria in the prototype environment.
- **Read-only compliance**: Verified through code review and testing that no write API calls are made under any condition.
- **Accuracy**: The agent correctly identifies payment-term discrepancies in a set of test billing documents with known mismatches.
- **Transparency**: Each discrepancy in the summary references the source invoice document number and the payment term used for comparison.
- **Fallback handling**: The agent behaves correctly when SAP APIs are unavailable or return no data.

---

## Schedule & Timeline Context

**Target Timeline:** Prototype / preview phase only. No production go-live planned.

**Business Drivers:**
- Manual billing review is a recurring bottleneck for the finance team and a source of undetected compliance issues.
- The prototype validates the AI-assisted approach before any commitment to a broader rollout.

**Key Milestones:** See the Milestones section below.

---

## Milestones

### M1: Billing Data Retrieval

- **Description**: The agent successfully retrieves billing documents from SAP S/4HANA for a given customer or period.
- **Achieved when**: At least one billing document with a payment due date is returned from the SAP API without error.
- **Log on achievement**: `M1.achieved: billing documents retrieved successfully for customer {customer_id}, document count: {count}`
- **Log on miss**: `M1.missed: billing document retrieval failed or returned no results for customer {customer_id}`

### M2: Contract Terms Extraction

- **Description**: The agent has obtained the contractual payment terms to use as the reference for comparison.
- **Achieved when**: Payment terms are successfully retrieved from SAP master data or accepted as valid user input.
- **Log on achievement**: `M2.achieved: contractual payment terms obtained for customer {customer_id}, source: {source}`
- **Log on miss**: `M2.missed: contractual payment terms could not be obtained for customer {customer_id}, source attempted: {source}`

### M3: Discrepancy Detection

- **Description**: The agent has compared invoice payment due dates against contractual terms and produced a list of mismatches.
- **Achieved when**: The comparison completes without error and produces a result (which may be an empty list if no discrepancies are found).
- **Log on achievement**: `M3.achieved: discrepancy detection completed, discrepancies found: {count}`
- **Log on miss**: `M3.missed: discrepancy detection could not complete, reason: {reason}`

### M4: Summary Generation

- **Description**: The agent produces a structured billing review summary with discrepancies and recommendations.
- **Achieved when**: A formatted summary is generated and ready to be delivered to the user.
- **Log on achievement**: `M4.achieved: billing review summary generated, items: {count}`
- **Log on miss**: `M4.missed: summary generation failed, reason: {reason}`

### M5: Review Handoff

- **Description**: The finance team user receives and acknowledges the billing review summary through the conversational interface.
- **Achieved when**: The summary is delivered to the user in the chat interface without error.
- **Log on achievement**: `M5.achieved: billing review summary delivered to user`
- **Log on miss**: `M5.missed: summary delivery failed or was not completed`

---

## Risks, Assumptions, and Dependencies

### Risks

- **Contract data availability**: Ariba contract APIs are not available. If SAP S/4HANA customer master data does not reliably contain contractual payment terms, the agent will require user input as a fallback, which reduces automation benefit.
- **API coverage uncertainty**: The SAP S/4HANA edition (Public vs. Private) is unconfirmed. API endpoint availability and authentication patterns must be validated early in the prototype.
- **Data quality**: If payment terms in SAP master data are inconsistently formatted or outdated, discrepancy detection accuracy will be affected.

### Assumptions (Validate These)

- SAP S/4HANA billing APIs (`API_SUBSQNT_BILLG_DOC_SBI_SRV:v1`) are accessible from the prototype environment with read-only credentials.
- Contractual payment terms are stored in SAP S/4HANA customer master data in a queryable form.
- The prototype environment does not use production data.

### Dependencies

- SAP S/4HANA system access with read-only API credentials for the prototype environment.
- SAP Generative AI Hub access for the LLM used by the agent.
- Availability of test billing data with known payment-term discrepancies for validation.

---

## Open Questions

- Which SAP S/4HANA edition (Public or Private) is in use? This determines which API endpoints and authentication methods apply.
- Are contractual payment terms consistently stored in the SAP S/4HANA customer master, or are they only in contract documents?
- Is there a preferred format or template for the billing review summary output?

---

## Appendix

### Glossary

- **Payment Terms**: The agreed conditions under which a customer must pay an invoice (e.g. Net 30 = payment due 30 days from invoice date).
- **Discrepancy**: A mismatch between the payment due date stated on an invoice and the due date calculated from the contractual payment terms.
- **Billing Document**: A record in SAP S/4HANA that represents a customer invoice, credit memo, or debit memo.
- **A2A Protocol**: Agent-to-Agent protocol — the communication standard used by the pro-code Python agent in this solution.
- **Read-only**: A constraint that restricts all system interactions to data retrieval operations only (HTTP GET); no data creation, modification, or deletion is permitted.

### References

- SAP S/4HANA Billing Document API: `sap.s4:apiResource:API_SUBSQNT_BILLG_DOC_SBI_SRV:v1`
- SAP S/4HANA Customer Invoice B2B: `sap.s4:apiResource:CO_EDI_INVOICE_REQUEST_OUT:v1`
- SAP Finance – Invoice to Cash process: BPS-363

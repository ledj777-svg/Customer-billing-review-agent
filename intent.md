# Billing Discrepancy Review Agent

Customer Billing Review Agent

## Business challenge

Billing and finance teams need to identify discrepancies between customer billing documents and contractual payment terms — specifically, mismatches between payment due dates on invoices and the terms agreed in contracts (e.g. Net 30 vs. Net 60). The process is currently manual and time-consuming. The goal is to surface these discrepancies automatically and produce a billing review summary with justified recommendations, while maintaining strictly read-only access to all source data.

## Business Goals & Success Criteria

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Manual billing review time | To be established | Reduce by 50% | Prototype / preview only | Invoice to Cash – Manage Customer Invoices | user |
| Payment-term discrepancy detection rate | To be established | Improve (measurable once baseline is set) | Prototype / preview only | Invoice to Cash – Manage Customer Invoices | user |
| Accuracy of billing review summaries | To be established | High accuracy with justified recommendations | Prototype / preview only | Invoice to Cash – Manage Customer Invoices | user |
| Read-only compliance | 100% | 100% (no write operations ever) | Ongoing | Invoice to Cash – Manage Customer Invoices | user |

## Key Milestones

1. **Billing data retrieval** — Agent successfully reads billing documents from SAP S/4HANA via available APIs
2. **Contract terms extraction** — Agent retrieves or accepts contractual payment terms as reference data
3. **Discrepancy detection** — Agent compares invoice payment due dates against contractual terms and flags mismatches
4. **Summary generation** — Agent produces a structured billing review summary with identified discrepancies and recommendations
5. **Review handoff** — Finance team user receives and validates the summary through the conversational interface

## Business Architecture (RBA)

### End-to-End Process

Finance – Invoice to Cash (generic)

### Process Hierarchy

```
Finance (E2E)
└── Invoice to Cash (generic) (Phase)
    └── Manage customer invoices (generic) (BPS-363)
        └── Invoice customer
        └── Manage 3rd party invoice
```

### Summary

The challenge maps to the Finance end-to-end process, specifically the "Manage customer invoices" sub-process (BPS-363), which covers billing data management, customer invoice processing, and contract-based accounts receivable management. The agent will operate within this process by reading invoice and contract data to surface payment-term discrepancies.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | MCP Server Version | Webhook API ORD ID | Data Product ORD ID | Gap? | Notes / assumptions |
|------------------------|------------------------|------------|-------------------|--------------------|--------------------|--------------------|------|---------------------|
| Read billing documents from SAP | SAP S/4HANA Cloud – Billing Data Management, Customer Invoice Processing | `sap.s4:apiResource:API_SUBSQNT_BILLG_DOC_SBI_SRV:v1` | — | — | — | — | No | No MCP server found; custom agent tool wrapping the API required |
| Read customer invoice data (B2B) | SAP S/4HANA – Customer Invoice Send (B2B) | `sap.s4:apiResource:CO_EDI_INVOICE_REQUEST_OUT:v1` | — | — | — | — | No | SOAP API; usable via direct call in agent |
| Retrieve contractual payment terms | SAP Ariba contract APIs (unavailable in landscape) | — | — | — | — | — | Yes | Ariba contract APIs not available; payment terms must be provided as reference data or retrieved from S/4HANA customer master |
| Detect payment due date vs. contract term discrepancies | No standard SAP analytical tool found | — | — | — | — | — | Yes | Custom discrepancy logic required in agent |
| Generate billing review summary with recommendations | No standard SAP reporting asset found | — | — | — | — | — | Yes | AI-generated summary and recommendations are a custom capability |
| Read-only access enforcement | Supported by API design (read operations only) | — | — | — | — | — | No | Agent must be constrained to GET/read operations only |

### Key findings

- SAP S/4HANA Cloud (Public and Private Edition) covers billing data management and customer invoice processing natively, satisfying data retrieval needs.
- No MCP servers are available for the identified billing APIs; direct API integration via custom agent tooling is required.
- Contract payment-term APIs from SAP Ariba are unavailable in this landscape; payment terms will need to be sourced from SAP S/4HANA customer/contract master data or provided as input.
- Core discrepancy detection and summary generation logic represent genuine gaps that must be built as custom agent capabilities.
- Read-only constraint is achievable by design — the agent will exclusively use read/GET API operations.
- The solution is scoped to a prototype/preview phase; no production go-live is planned at this stage.

## Recommendations

### Conversational Billing Discrepancy Review Agent

#### Executive Summary

AI agent that reads S/4HANA billing data and flags payment-term discrepancies

#### Recommended Solution

Build a pro-code Python AI agent (A2A protocol) that connects to SAP S/4HANA billing APIs in read-only mode to retrieve customer invoices, compares payment due dates against contractual payment terms, identifies discrepancies (e.g. Net 30 billed vs. Net 60 contracted), and returns a structured billing review summary with actionable recommendations through a conversational chat interface.

#### Problem Statement

Billing and finance teams manually review invoices against contracts to detect payment-term mismatches, which is slow and error-prone. There is no automated tooling in the standard SAP landscape that performs this cross-reference analysis and surfaces discrepancies with recommendations.

#### Affected User Roles

- Billing Analyst
- Finance Controller / Accounts Receivable Specialist

#### Important factors

##### Reduces manual effort through automation

The agent automates the invoice-to-contract comparison step, enabling finance staff to focus on exception handling and decision-making rather than data gathering.

##### Read-only by design

The agent enforces a strict read-only policy — no invoice or contract modifications are possible, ensuring auditability and compliance.

##### Prototype-first scope

The solution targets a preview/prototype phase, reducing risk and allowing the team to validate the approach before any production commitment.

#### Potential risks

##### Contract data availability

Ariba contract APIs are unavailable in the landscape. If contractual payment terms cannot be reliably sourced from SAP S/4HANA master data, a fallback input mechanism (e.g. user-provided terms) will be needed.

##### API coverage uncertainty

The SAP system edition is unconfirmed. API availability and authentication patterns may vary between Public and Private Edition; this will need to be validated during development.

#### Recommended solution category

AI Agent

#### Intent fit

85%

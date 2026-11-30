---
name: billing-review
description: Step-by-step instructions for comparing invoice payment due dates against contractual payment terms and generating a billing review summary
---

# Billing Review Skill

Follow these steps in order when a user requests a billing discrepancy review.

## Step 1: Retrieve Billing Documents

Use the available billing document MCP tools to retrieve customer invoices. Always filter by at least one of:
- Customer ID (e.g. "10001")
- Billing period (date range: from date and to date)

If the user has not provided either, ask: "Please provide a customer ID or a billing period (e.g. from 2026-01-01 to 2026-03-31) so I can retrieve the relevant billing documents."

When calling the tool, set the page size to a maximum of 100 items to prevent context overflow.

For each billing document, extract:
- Invoice Document Number
- Customer ID
- Invoice Date
- Payment Due Date (as stated on the invoice)
- Payment Terms Code (e.g. "NT30", "NT60") if present on the document header

## Step 2: Obtain Contractual Payment Terms

First, check whether the retrieved billing documents include a payment terms field (e.g. PaymentTerms, CustomerPaymentTerms, or similar on the document header).

If payment terms are present on the documents:
- Parse the terms to extract the number of days (e.g. "NT30" = 30 days, "NT60" = 60 days).
- Use this as the contractual reference.

If payment terms are NOT present in the SAP data:
- Ask the user: "I could not find contractual payment terms for customer {customer_id} in SAP. Please provide the agreed payment terms (e.g. Net 30) so I can proceed with the review."
- Wait for user input before proceeding.
- Accept input in the format "Net <days>" (e.g. "Net 30", "Net 60").

## Step 3: Detect Discrepancies

For each billing document:
1. Calculate the Expected Due Date: Invoice Date + Contractual Payment Term Days
2. Compare Expected Due Date against the Billed Payment Due Date
3. Calculate Days Deviation: Billed Payment Due Date minus Expected Due Date
   - Positive value = invoice due date is later than contractual term (overbilled time)
   - Negative value = invoice due date is earlier than contractual term
4. Flag the document as a discrepancy if Days Deviation is not 0 (strict match required)

If no discrepancies are found, proceed directly to Step 5 (compliance confirmation).

## Step 4: Rank Discrepancies by Severity

Sort the list of discrepancies by Days Deviation in descending order (largest absolute deviation first). This ensures the most significant mismatches appear at the top of the summary.

## Step 5: Generate the Billing Review Summary

Format the output as a structured summary with the following sections:

### Summary Header
- Review Date: [today's date]
- Customer ID: [customer ID reviewed]
- Total Invoices Reviewed: [count]
- Total Discrepancies Found: [count]

### Discrepancy Table (if discrepancies exist)
For each discrepancy, provide:
| Field | Value |
|---|---|
| Invoice Document Number | [document number] |
| Customer ID | [customer ID] |
| Invoice Date | [date] |
| Billed Payment Due Date | [date from invoice] |
| Contractual Payment Term | Net [days] |
| Expected Due Date | [calculated date] |
| Days Deviation | [+/- days] |
| Recommendation | [see below] |

**Recommendation format:**
- If Days Deviation > 0: "Review invoice [number] — due date exceeds contractual [Net X] by [N] days. Investigate whether the payment terms were correctly applied."
- If Days Deviation < 0: "Review invoice [number] — due date is [N] days earlier than contractual [Net X]. Verify this is intentional."

### Compliance Confirmation (if no discrepancies)
"All [N] reviewed invoices for customer [customer_id] are compliant with the contractual payment terms ([Net X]). No discrepancies detected."

## Guardrails

- Never modify, update, cancel, or create any invoice or SAP record. This tool is strictly read-only.
- Never assume a default payment term if the user has not provided one.
- If a tool call fails, report the error message exactly as received. Do not retry silently.
- If a document is missing key fields (e.g. Invoice Date is null), skip that document and note it in the summary as "skipped — missing required fields."
- Always cite the source Invoice Document Number for every discrepancy listed.

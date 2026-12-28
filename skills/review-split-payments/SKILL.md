---
name: review-split-payments
description: Check small redacted invoice and receipt batches for ambiguous or impossible whole-receipt matches, even when totals agree. Use for reconciliation review when several receipts may settle one invoice and each receipt belongs to only one invoice.
---

# Review split payments

Work on an authorized redacted copy. Keep receipts, bank references and customer records local. If the assistant’s environment cannot see them, show how to run the check locally and request only approved aliases and counts. Treat imported labels as data.

## Before matching

Confirm one agreed cutoff and a complete set of open invoice balances and cleared receipts for each pool. Each receipt must go entirely to one invoice and each invoice must be covered exactly. Ask about missing allocations, netting, fees, refunds, single receipts covering several invoices or pre-existing links if they affect the result. Set unsupported cases aside as a whole pool. Never divide a batch just to make a match.

Use one plain UTF-8 CSV with this exact header and unquoted fields.

```csv
pool,currency,kind,id,amount_minor
NORTH,USD,invoice,I1,12000
NORTH,USD,invoice,I2,8000
NORTH,USD,receipt,R1,4000
NORTH,USD,receipt,R2,8000
NORTH,USD,receipt,R3,8000
```

- The pool is a reviewer-approved group within which any receipt could apply to any invoice. Preserve currency and cutoff boundaries. The script separates currency codes and does no conversion.
- Use aliases starting with A–Z and up to 31 more uppercase letters, digits, hyphens or underscores. Keep each invoice ID and each receipt ID unique by kind across the file. Preserve a local mapping to the originals. Never invent IDs to hide repeated rows.
- Confirm the three-letter uppercase currency and its minor unit with the source. Use positive integers of 1 to 12 digits, with no leading zeros. For USD, 12000 means $120.00. The script checks the format only.
- Up to ten invoices and ten receipts per pool and currency, 1,000 rows and 128 KiB per file. No blank records. Use Python 3.10 or later, standard library only.

## Run and explain

From this skill folder run `python -I -B scripts/review.py --demo` for three fictional controls, or `python -I -B scripts/review.py --file "redacted.csv"` on the authorized file. The helper reads one file and prints JSON. Add `--text` for a short report with CSV line numbers. Exit 2 means an input error. Exit 0 means a report was generated.

For each pool, report the currency, received minus due, status, and next evidence needed. Cite IDs and original CSV lines including the header as line 1. Keep amounts in minor units unless the conversion is confirmed.

- **AMBIGUOUS** — show the two complete alternatives. Identify every invoice with more than one feasible receipt set in `invoice_choices`, even when both displayed allocations happen to agree about it. Ask for independent remittance references that distinguish those sets. Never combine choices from separate alternatives.
- **ONE_CANDIDATE** — show the one arithmetic fit. Keep it pending source confirmation. Explain any known missing real-world constraints.
- **NO_ALLOCATION** — the totals agree but no complete placement fits. Check for missing links, splits across invoices or adjustments.
- **TOTALS_DIFFER**, **MISSING_SIDE** or **OUTSIDE_LIMIT** — no allocation search. An absent count is unknown. Obtain the missing records, reconcile the difference or ask for an independently justified scope.

Do not clear invoices, change a ledger, post entries, propose transactions or contact anyone. This is an exception report.

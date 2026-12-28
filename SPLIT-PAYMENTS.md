# Split Payment Review

**Two invoices. Three receipts. The balance is zero. Which $80 belongs to I2?**

[Try the three fictional batches in your browser](https://robbzzilla.github.io/order-reliability-sprint/split-payment-review.html). Switch between the two answers, then add a remittance reference to see which one holds. No installation or upload required.

A fictional office has invoices I1 for $120 and I2 for $80. It sees R1 for $40, R2 for $80 and R3 for $80. If each receipt goes to exactly one invoice, both of these answers balance.

| Complete allocation | I1 · $120 | I2 · $80 |
| --- | --- | --- |
| A | R1 + R2 | R3 |
| B | R1 + R3 | R2 |

Sorting the rows can make one answer repeatable. It still cannot tell you which payment the customer meant for I2. Ask for a remittance reference that distinguishes R2 from R3 before clearing either invoice.

[Read the agent skill](skills/review-split-payments/SKILL.md) · [Inspect the Python helper](skills/review-split-payments/scripts/review.py) · [See the independent tests](tests/check_payments.py)

## Try it locally

Save [review.py](https://raw.githubusercontent.com/robbzzilla/order-reliability-sprint/main/skills/review-split-payments/scripts/review.py) as a plain Python file. Inspect it, open a terminal in that folder and use Python 3.10 or later. The helper uses the standard library and runs without a network connection or account.

```shell
python -I -B review.py --demo --text
```

All three fictional batches total $200 on each side. The amounts in the output are cents. The number after `@` is the original CSV line, counting the header as line 1.

| Pool | Expected result | What to check |
| --- | --- | --- |
| EAST | No allocation | $50, $50 and $100 cannot cover $120 and $80 exactly without dividing a receipt. Check how the receipts were applied. |
| NORTH | Two allocations | The two $80 receipts in the example above are distinct. Ask which invoice each one references. |
| WEST | One candidate | $20 + $40 covers $60. The $90 and $50 receipts cover the other two invoices. Check the source references before clearing. |

## Use a redacted batch

See the [five-column format and limits](skills/review-split-payments/SKILL.md#before-matching). Work from a copy. Use aliases that distinguish the actual records. Keep customer details, account numbers and confidential exports outside the chat and repository. If your files are sensitive, run the helper yourself. An agent can have separate data handling rules.

```shell
python -I -B review.py --file "redacted.csv" --text
```

Use the full [review-split-payments folder](skills/review-split-payments/) with a compatible agent, or run the helper alone. Without `--text`, it prints JSON with the number of complete allocations, two examples when available, and the number of feasible receipt sets per invoice. A pair that agrees in both examples can still have alternatives in other complete allocations.

Each group needs a common cutoff, one currency and up to ten invoices and ten receipts. Use only groups in which **every receipt could apply to any invoice**. The check assumes each invoice must be fully paid and each receipt must be assigned once in full. Exclude entire groups with splits across invoices, adjustments, fees or incomplete evidence. The tool cannot establish customer intent, verify the underlying export, clear balances or make payments.

## Check the checker

From the repository root run `python -I -B tests/check_payments.py`. A separate calculation assigns receipts individually and compares all complete outcomes for 18,457 small balanced cases. The tests also reorder all five NORTH rows in 120 ways and check a ten-invoice tie with 3,628,800 valid allocations. All examples are fictional.

## Use and support

Order Reliability Sprint publishes this free skill with OpenAI Codex assistance. You can download and run the unmodified skill and its checks for personal or internal business use. Other software and redistribution rights are outside this permission. The tool has no broker or bank connection, provides no investment advice and makes no financial performance claims.

For an engineering question, [email Robert](mailto:orderreliabilitysprint@gmail.com?subject=Split%20Payment%20Review) with a fictional example. For trading systems, the [broker recovery example](BROKER-REVIEW-EXAMPLE.md) shows how the same total can conceal different executions. That is a separate check.

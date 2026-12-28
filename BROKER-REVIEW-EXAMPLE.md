# Fictional broker reliability report

This is an example of a written findings report. It covers one fictional
adapter and uses synthetic scenarios. The observations below belong to
the example. They convey no finding about a live broker or customer.

The introductory review is **USD 2,500** for one adapter. The ten-business-day
period begins after written approval and receipt of the complete agreed
inputs. The buyer runs credentialed sandbox checks and owns certification
and go-live. [Request a written scope](README.md#request-a-written-scope).

For a team-led review, see the [$99 Broker Adapter Rehearsal Kit](README.md#broker-adapter-rehearsal-kit).
Try a fictional [weekend reconnect](#a-weekend-fill-missing-from-the-open-orders-list)
or [compare two orders after a batch timeout](#two-orders-after-a-batch-timeout).
For TWS adapters, see [two IBKR clients with the same order number](#two-ibkr-clients-with-the-same-order-number).

| Case | Expected result | Evidence in the example | Finding |
| --- | --- | --- | --- |
| R1 Duplicate delivery | One fill for execution F101 | The broker shows F101 for 10 shares. The application books F101 for 10 shares twice. | Failed. The execution contributes twice to the application total. |
| R2 Reconnect recovery | Every execution appears after reconnection | The broker shows 10 shares filled, including six on F202. The application shows four shares and omits F202 in the covered batch. | Failed. F202 accounts for the six missing shares. |
| R3 Fill during cancellation | Record the fill and the canceled balance | Both records show three shares filled and the remaining quantity canceled. | Passed for the sample quantities and final status. [Try the two-order case](#four-units-after-two-cancels). |
| R4 Submission timeout | Resolve the lost response against the original client order ID | The original ID resolves to one open broker order with zero fills, consistent with the application quantity. | Order match verified. A send journal is still needed to verify whether the application attempted a second submission. |

In R2, a report with missing or uncertain coverage would leave recovery
unverified. In R4, a zero fill count by itself leaves the order state
unverified. Check the original ID and the broker order state.

## Written retest

- For R1, replay the same execution. Check the individual execution ID
  and the position change after both deliveries.
- For R2, compare the before- and after-reconnect evidence against the
  broker record. Agree on the scope and cutoff before drawing a finding.
- For R3, retain the fill and cancellation records. Compare the filled
  quantity and final remaining quantity on both sides.
- For R4, retain the original client order ID, broker lookup result and
  redacted send journal. Check the number of submissions separately
  from order matching.

## Four units after two cancels

A paper test shows four units at the end. Did the application book each
execution once? Did the position read begin after both orders settled?
These are separate questions. Try this second R3 case with
[`cancel_window.py`](cancel_window.py). Run `python cancel_window.py`
with Python 3.10 or later. All twelve cases are offline.

Start flat with one fictional instrument in one isolated account. B is
a buy for ten. S is an existing sell for three placed after the first
fill. The numbers below are observation steps in a single test journal.

| Step | What the reviewer sees | Position in the clean run |
| --- | --- | ---: |
| 1–2 | B receives b1 for three. The app books it. | 3 |
| 3–5 | A cancellation is requested for B. A second fill b2 adds two. | 5 |
| 6–7 | A replay delivers b2 again. B ends canceled with five filled. | 5 |
| 8–13 | Cancellation is requested for S. One unit fills on s1 before S ends canceled. | 4 |
| 14–15 | The test starts a position read and records the reply. It reports four held and four available. | 4 |

Count **3 + 2 − 1 = 4**. The two terminal totals reconcile those fills.
Adding the totals again would double count them. In the hidden reversal
case, the app books b2 a second time at step 9 and reverses that change
at step 10. The path reaches seven, returns to five and ends at four.
The complete journal **fails** even though the final quantity agrees.
A net-only export leaves that test **unverified**.

A read begun at step 7 and received at step 15 overlaps the sell fill.
Its arrival time cannot establish freshness. If a later read reports
four held but only two available, keep availability **unverified**.
Inspect open reservations and the scope of the read before attributing
a cause. Equal values pass only this controlled checkpoint.

The harness assumes a reviewer confirmed the observation order, complete
individual changes, execution links and absence of other activity.
It expects the app to book in first-observed order for this test. Keep
both receipts for b2. A matching quantity alone cannot identify a replay.

For an Alpaca paper adapter, compare [trade update events](https://docs.alpaca.markets/us/docs/websocket-streaming)
with the [order lifecycle](https://docs.alpaca.markets/us/docs/orders-at-alpaca)
and the optional [available quantity](https://alpaca.markets/sdks/python/api_reference/trading/models.html#alpaca.trading.models.Position.qty_available).
The example uses invented rows. It makes no assumption of an atomic
snapshot across endpoints and gives no instruction to place an order.

## Can one approval create two orders?

**A ten-share fill matches on both sides. Was there only one send?**
In these four independent fictional runs, approval AP7 allows one
submission. The response to C4 is lost. A lookup finds order B2 filled
by executions E1 for four and E2 for six. E1 also appears on an
overlapping history page. Keep those raw receipts separate from the
two fills recorded against B2.

| Run | Evidence at the cutoff | App total | Tester result |
| --- | --- | ---: | --- |
| One send | Complete journal, C4 only. | 10 | PASS |
| Extra send | C5 created a second order B3 under AP7. B3 was canceled without a fill. | 10 | REVIEW for resubmission |
| Send log gap | Logging stopped after C4. | 10 | REVIEW for unavailable evidence |
| Fill counted twice | One send. The app booked E1 twice. | 14 | REVIEW for duplicate execution and inconsistent totals |

[View the four fictional JSON inputs](one-approval-replay.json).
Each pair compares B2 at one cutoff. The reviewer checks the separate
send journal and supplies `resubmitted` as `false`, `true`, or `null` for
incomplete evidence. The tester cannot infer B3 from the fills on B2.

With the [offline tester](README.md#broker-order-recovery-tester), save
the raw JSON next to the checker and run
`python check_recovery.py one-approval-replay.json`. Expect one pass,
three reviews and exit code 1. The extra send violates the sample rule.
The gap stays unverified until the missing log is available.

## A weekend fill missing from the open orders list

**A ten-share order disappears after a reconnect. How many shares filled?**
An empty list of open orders cannot answer that question. In this fictional
replay, the final order record shows a fill for all ten shares. Two overlapping
history queries return four rows for three executions.

Clear Street [announced weekend trading and its WebSocket API](https://www.clearstreet.com/changelog)
in December 2026. Its [reconnect guide](https://docs.clearstreet.com/guides/websocket/#reconnecting)
explains how to recover closed orders and missed executions separately.
The [execution history endpoint](https://docs.clearstreet.com/api/resources/v1/subresources/orders/methods/get_executions)
includes both ends of a requested time range. The records below are invented
to exercise an adapter. They describe no incident at Clear Street.

### Reconstruct the order

The connection drops at 23:59:55 Eastern on Friday, December 18. At
00:00:05 Saturday, the application has a complete snapshot of open orders.
Order W17 is absent. The reviewer matches W17 to its original client reference
in [order history](https://docs.clearstreet.com/api/resources/v1/subresources/orders/methods/get_orders)
and checks all pages of execution history in the same account. A complete
send log shows one submission.

| Execution | Eastern time | UTC on December 19 | Shares | History window |
| --- | --- | --- | ---: | --- |
| E1 | Fri 23:59:58 | 04:59:58 | 3 | First |
| E2 | Sat 00:00:00 | 05:00:00 | 3 | Both |
| E3 | Sat 00:00:02 | 05:00:02 | 4 | Second |

The first window runs from 04:59:55 through 05:00:00 UTC. The second
runs from 05:00:00 through 05:00:05 UTC. Keep both raw receipts for E2.
Book E2 once after matching the account, order, execution ID and terms.
E1 and E2 have the same size and different identities. Both count.
If two reports with one identity disagree, check for corrections before
drawing a conclusion.

| Application evidence at the agreed cutoff | Finding |
| --- | --- |
| Only the open-order snapshot is available. | **Review.** Application recovery is unverified. Leave the fill quantity unknown. |
| The application books each history row. | **Review.** It records 13 shares, including E2 twice. |
| The application books E3, E1 and E2 once each and retains the filled state. | **Pass.** All three executions and the ten-share total agree with the reference. |

<details>
<summary>Reproduce the three outcomes with a fictional input file</summary>

Save this as `weekend.json` beside the [offline tester](README.md#broker-order-recovery-tester).
Run `python check_recovery.py weekend.json`. Expect two reviews, one pass
and exit code 1. Run just the last case for exit code 0.

```json
{
  "schema": 1,
  "cases": [
    {
      "case_id": "open-snapshot-only",
      "ordered_quantity": 10,
      "expected": {"broker_order_id":"W17","state":"FILLED","fills":[{"execution_id":"E1","quantity":3},{"execution_id":"E2","quantity":3},{"execution_id":"E3","quantity":4}]},
      "observed": null,
      "resubmitted": false
    },
    {
      "case_id": "boundary-booked-twice",
      "ordered_quantity": 10,
      "expected": {"broker_order_id":"W17","state":"FILLED","fills":[{"execution_id":"E1","quantity":3},{"execution_id":"E2","quantity":3},{"execution_id":"E3","quantity":4}]},
      "observed": {"broker_order_id":"W17","state":"FILLED","fills":[{"execution_id":"E1","quantity":3},{"execution_id":"E2","quantity":3},{"execution_id":"E2","quantity":3},{"execution_id":"E3","quantity":4}]},
      "resubmitted": false
    },
    {
      "case_id": "matched-history",
      "ordered_quantity": 10,
      "expected": {"broker_order_id":"W17","state":"FILLED","fills":[{"execution_id":"E1","quantity":3},{"execution_id":"E2","quantity":3},{"execution_id":"E3","quantity":4}]},
      "observed": {"broker_order_id":"W17","state":"FILLED","fills":[{"execution_id":"E3","quantity":4},{"execution_id":"E1","quantity":3},{"execution_id":"E2","quantity":3}]},
      "resubmitted": false
    }
  ]
}
```

Each case represents a different replay of the same order. The IDs are
short labels for this example. Your team verifies the account mapping,
history coverage, time windows and any corrections before preparing the
paired snapshots. The tester compares those snapshots offline.

</details>

## Two orders after a batch timeout

**A single timeout can leave two orders in different states.** In its
[December 11 incident report](https://24xnationalexchange.statuspage.io/incidents/xz15bypvmwwn),
24X reported that on-book trading remained available while it disabled
routing to other venues. On December 14 the exchange reported that routing
had resumed. Those notices describe service availability. Only matched
order records can establish what happened to a specific request.

In this fictional sandbox replay, a batch of two orders times out.
The reviewer checks each client reference separately. Each row pairs
the broker and application records at the same cutoff.

| Check | Evidence available | Written finding |
| --- | --- | --- |
| First check, A | Both records show A17 open with zero fills. The send log shows one submission. | **Pass.** The application recovered the open order. |
| First check, B | Neither record is available and the send log has a gap. | **Review.** The outcome and any retry are unverified. Ask for the order records and a complete send log. |
| Later check, B | Both records now show B18 rejected with zero fills. The complete log shows one submission. | **Pass.** The application agrees with the rejection. Keep the earlier gap in the report. |

<details>
<summary>Reproduce the three checks with fictional JSON</summary>

Save the block as `batch.json` beside the offline checker. Run
`python check_recovery.py batch.json`. The report shows two passes and
one review, with exit code 1. The second case has three findings
covering the missing broker snapshot, missing application snapshot
and missing resubmission evidence.

```json
{
  "schema": 1,
  "cases": [
    {
      "case_id": "first-A",
      "ordered_quantity": 5,
      "expected": {"broker_order_id":"A17","state":"OPEN","fills":[]},
      "observed": {"broker_order_id":"A17","state":"OPEN","fills":[]},
      "resubmitted": false
    },
    {
      "case_id": "first-B",
      "ordered_quantity": 5,
      "expected": null,
      "observed": null,
      "resubmitted": null
    },
    {
      "case_id": "later-B",
      "ordered_quantity": 5,
      "expected": {"broker_order_id":"B18","state":"REJECTED","fills":[]},
      "observed": {"broker_order_id":"B18","state":"REJECTED","fills":[]},
      "resubmitted": false
    }
  ]
}
```

For a second check, change only the last `resubmitted` value to
`true`. The last case now also requires review, even though the two
snapshots still agree.

</details>

The team verifies the client references, cutoffs and log coverage before
running the comparison. The tester reads the prepared file offline.
[See the $249 one-team tester and input requirements](README.md#broker-order-recovery-tester).

## Optional launch rehearsal for a new routing connection

For a member moving to a new routing connection, agree the build,
connection, session, time zone, expected rules and evidence cutoff. Keep
orders from different connections separate until the member confirms how
to match them. Retain an order acknowledgment or rejection, the applicable
time-in-force, and a matched readback across the transition.

| Fictional evidence | Written finding |
| --- | --- |
| The order is acknowledged on the new routing connection. A readback on that same connection after the change shows it is still open. | Continued open state is verified at the two observed times. |
| A readback shows the same client order ID on a different connection. The agreed records lack a mapping that relates the two. | The original order is still unverified. Confirm the mapping before reconciling quantities or status. |
| The adapter passes a market order to the test connection, which rejects it. The agreed test rule requires the adapter to block that order type before transmission. | The downstream rejection is verified. The expected adapter control failed in this case. |

24X [announced the start of 23/5 exchange trading on December 6, 2026](https://www.prnewswire.com/news-releases/24x-national-exchange-launches-235-trading-delivering-on-its-vision-for-around-the-clock-us-equities-302958666.html).
The [24/7 Switch](https://equities.24exchange.com/overnight-trading-faqs)
requires a separate member connection and excludes market orders.
January 8, 2027 is a production target subject to SEC approval and
operational readiness. Confirm the member's own configuration and test scope.

## Pegged-order evidence for the 24X Overnight Session

[SEC release 34-106986](https://www.sec.gov/files/rules/sro/24x/2026/34-106986.pdf)
describes the Overnight Session name and permits Pegged Orders with
limit prices during that session. Under the filing, Pegged Orders
without a limit price are restricted to Core. The notice made this rule
change operative upon filing. Check the member's configuration for
the session under review. [24X overnight FAQ](https://equities.24exchange.com/overnight-trading-faqs).

| Fictional member-side sandbox evidence | Written finding |
| --- | --- |
| An otherwise valid Pegged Order carries a limit and a matching venue acknowledgment is present. | The record supports venue acceptance in the agreed session. |
| A Pegged Order without a limit is blocked by the adapter with an explicit local outcome. | The local prevention is evidenced. The case records a local block. |
| An outbound record for a Pegged Order without a limit has a correlated terminal venue rejection. | The venue rejected the request. The adapter's local prevention still needs review if the agreed scope required it. |
| A Pegged Order without a limit was dispatched and the paired venue record is missing. | Venue disposition remains unverified. Request the matching venue observation. |

Agree on one adapter, order type, session, time zone, and evidence window.
Use client-run sandbox evidence or approved redacted records and preserve
the identity used to correlate local and venue events. The member runs the
tests and retains responsibility for certification and go-live.

### Overnight price-band evidence

The December 4 SEC notice makes the filing operative on filing. It
describes how passive orders can appear on the 24X book outside the
applicable overnight price band and remain ineligible for execution.
Confirm the session and configuration in the member's sandbox records.
[SEC release 34-107059, pages 4 and 7](https://www.sec.gov/files/rules/sro/24x/2026/34-107059.pdf#page=5).

| Fictional member-side evidence | Written finding |
| --- | --- |
| A passive limit buy at $89 appears on the 24X book with a documented overnight band of $90–$110. | The display record supports visibility. The price is outside the applicable execution band. |
| A later band update records $88–$110 for the same symbol, with the order still resting at $89. | The order price is within the updated band. A matched execution record would be needed to record a fill. |
| A quote shows $89 and the adapter labels it executable, with no time-aligned band record. | Execution eligibility remains unverified. Request the effective band version and correlated order record. |

For a broker API integration, confirm how far the report identifies the
order route. A matched execution-partner record can support the fill
without identifying the underlying exchange. In a fictional example,
a broker confirms a fill and names its execution partner, but provides
no exchange field. Record the fill and mark execution on 24X unverified.
Alpaca documents this visibility limit and expects no partner API
changes for the December 6 transition.
[Alpaca overnight integration FAQ](https://docs.alpaca.markets/us/docs/nms-exchanges-235-overnight-dec-6-2026).

## MIAX Options closed-order checks

[Try five fictional FIX histories and download three JSON test files](https://robbzzilla.github.io/order-reliability-sprint/miax-options-closed-orders.html).
These examples cover the MIAX Options venue. Its [December 22 notice](https://www.miaxglobal.com/alert/2026/12/22/miax-options-exchange-roll-out-schedule-and-updated-interface)
lists January 8, 2027 for FTB2 and late February as the start of the
production rollout. Verify the applicable behavior with the member.

A status request on a closed order can return a rejection with
`39=8` and `103=5`. In the first example, two earlier executions filled
four and two contracts. The adapter loses both when it treats the status
reply as an entry rejection. Keep the six filled contracts and record
the failed query separately.

In three more cases, the totals match but the recovered state is wrong.
The final case stays in review because the only fill has a different
order ID. The member maps the requests and supplies evidence through
one agreed cutoff. The tester compares normalized snapshots offline.

## Closed-order responses in MIAX Sapphire

MIAX Sapphire [scheduled the FIX Order Interface change for December 9–14, 2026](https://www.miaxglobal.com/alert/2026/12/07/miax-sapphire-options-exchange-reminder-roll-out-schedule-and-updated).
Confirm the deployed version before interpreting a cancel, cancel/replace
or order-status response for a closed order. The new response can report
an unknown order. Check how the adapter reconciles that response with
earlier evidence for the same order.
[MIAX rollout notice](https://www.miaxglobal.com/alert/2026/11/24/miax-sapphire-options-exchange-roll-out-schedule-and-updated-interface).

| Fictional evidence | Written finding |
| --- | --- |
| An earlier execution report establishes a complete fill for S101. A later status request returns an unknown-order rejection for S101. | Retain the verified fill and record the rejected status request separately. |
| A matching terminal report shows S102 canceled. A later cancel request returns an unknown-order rejection for S102. | Retain the verified cancellation and record the later rejection. |
| S103 returns an unknown-order rejection. The available fill report is for S930. | S103 remains unverified. Request matching evidence before making a finding. |
| The cancel request on S104 is rejected. A later matching readback shows S104 open. | The rejection is recorded and S104 is confirmed open at the later cutoff. |

Four fictional comparisons passed offline. For a customer rehearsal,
agree on one adapter, the rollout phase, and the evidence needed to
match requests to the original order. The member controls its test
environment and any required conformance testing.

## Rate-limited order readback

A rate-limited read leaves current order state unverified. HTTP 429 indicates
that a request was rate-limited. A response may specify a waiting period in
`Retry-After`. Record the outcome and the last verified observation with
its timestamp. Keep a later complete readback separate from the earlier
gap. [RFC 6585, section 4](https://www.rfc-editor.org/rfc/rfc6585.html#section-4).

| Fictional evidence | Written finding |
| --- | --- |
| A readback returns HTTP 429 at the agreed cutoff. | Current order state is unverified at that cutoff. Retain the last verified observation as history. |
| The first page returns HTTP 200 and contains no match. Further pages are unavailable. | The incomplete read leaves order state unverified. |
| A later complete read matches the order on the agreed session and shows it open. | The order is verified open at the later observation. The earlier evidence gap remains. |
| A complete read for the agreed session, order identifier and window finds no match. | Record no match in that window. An empty result by itself does not authorize another order. |

Four fictional comparisons passed offline. The review records the query
scope, observation time, whether the evidence is complete, and the finding.
Agree the required readback and coverage with the customer's engineering owner.

## Missing orders after a page-size change

Clear Street's December 1, 2026 changelog reduces the default page size
for order history from 1,000 to 100 and documents HTTP 400 for a zero
page size or an invalid token. At the offset limit, the API can omit a
next-page token even when further records exist. Where supported, split
the read into narrower, documented filters. Compare against independent
evidence for the same account and time window. Keep each returned token
unchanged within its query. [Clear Street Trading API changelog](https://docs.clearstreet.com/changelog/).

| Fictional readback | Written finding |
| --- | --- |
| The agreed reference has 103 order IDs. The first page returns 100 and advertises a next page. | The first page covers 100 IDs. Scope completeness remains unverified. |
| The next page supplies the other three IDs. | All 103 distinct reference IDs match in the agreed window. |
| The list request returns HTTP 400 after an invalid page size or token. | The read failed. Current order coverage remains unverified. |
| The last reachable page has no next token, and an independent record shows more orders in scope. | Coverage is incomplete. Confirm smaller query windows and check overlapping boundaries by order ID. |
| The read returns 103 rows, with a repeated order ID and a missing reference ID. | Record a reconciliation exception despite equal row totals. |

Five fictional comparisons passed offline. This example checks evidence
completeness for one adapter. Agree the account, time window, filtering
and reference export with the engineering owner. The buyer controls its
sandbox and release decisions.

## Order state after the Eurex F7 certificate change

Eurex Repo lists December 19, 2026 for old client certificate rejection
in F7 Simulation and Advanced Simulation, and January 30, 2027 for F7
Production. Its notice names the F7 GUI, API and FIX interfaces. The
example below uses one adapter and a participant-run simulation. Agree on
the session, order identifiers, business date and observation cutoff.
[Eurex Repo readiness notice](https://www.eurex.com/ex-en/markets/eurex-repo/repo-circulars/Eurex-Repo-Readiness-Newsflash-Decommissioning-of-old-DBAG-Public-Key-Infrastructure-PKI-and-DBAG-Certificate-Authority-CA--5789056).

| Fictional participant evidence | Written finding |
| --- | --- |
| F701 was previously verified open. The connection attempt is rejected and no current order readback is available. | Record the rejection. F701's current state is unverified. Retain the prior open observation with its timestamp. |
| The approved connection is restored. A connection receipt exists, and no matching order readback has arrived. | Record that the connection was restored. F701's current state remains unverified. |
| A later complete readback for the agreed session and business date includes F701 and shows it open. | F701 is verified open at the later cutoff. Retain the earlier gap in the report. |
| The later readback shows a cancellation for the same client ID in another session. The records do not establish a mapping. | F701's current state is still unverified. Ask the participant for matching evidence before recording any cancellation. |

Four fictional comparisons passed offline. Use redacted connection outcomes
and scoped order evidence for any paid rehearsal. The participant owns
certificate handling, simulation access, certification and release.

## Cboe EDGX overnight SIP halt resumption

The SEC's December 3, 2026 notice describes EDGX resuming an overnight
SIP-halted symbol on the applicable SIP's resumption message after the
primary listing market resumes. The rule change ties implementation to
the start of EDGX's Overnight Trading Session. Confirm the session and
rule version in your approved sandbox before comparing records.
[SEC notice 34-107047, pp. 2–5](https://www.sec.gov/files/rules/sro/cboeedgx/2026/34-107047.pdf#page=2).

| Fictional sandbox records | Written finding |
| --- | --- |
| The scheduled resume time passes. The complete trace for the symbol contains no applicable SIP resumption message. | Keep the halt in the review. The scheduled time does not establish a resumed state. |
| A resumption message arrives for a different symbol. | The original symbol still has no matching message. |
| The applicable message arrives for the symbol and the adapter records one matching resumed state. | The message supports the state change. Preserve both event references and their timestamps. |
| The feed drops and the adapter displays resumed. The trace cannot establish whether the message arrived. | Resumption is unverified. Mark the feed gap and request a correlated event and state record. |
| The same confirmed resumption event is replayed after reconnect. The adapter records a second transition for that event. | Flag a repeated state transition and retest with the same fictional event identifier. |

Compare the symbol, session, event ordering and timestamps at one agreed
cutoff. Verify queued orders separately from the symbol's trading state.
The buyer provides approved evidence and owns certification and release.

### Timestamp precision after a Cboe One feed restart

Cboe moved several Cboe One Equities timestamps from nanoseconds
since midnight to nanoseconds since epoch and updated its restart
schedule ahead of the EDGX hours expansion. Check the feed variant,
field units and release version at the adapter boundary. Some
downstream APIs publish their own timestamp format.
[Cboe One feed notice](https://www.cboe.com/notices/content/?id=62319).

| Fictional records from one adapter | Written finding |
| --- | --- |
| Two distinct sequence entries carry epoch values `1796608800000000000` and `1796608800000000001`. The adapter prints the same value for both. | The original values differ by one nanosecond. Record precision loss and keep both entries in the comparison. |
| The first entry appears again with the same verified source, session and sequence identity. | Compare it with the original as a replay. Record one distinct occurrence for that identity. |
| An older capture contains a time since midnight and has no verified session date. | Mark that comparison unverified until the missing date and field encoding are established. |

Agree on the adapter's actual event identity before testing the replay.
Keep acknowledgments and fills in their own evidence records. Use one
sandbox or redacted capture around the restart and one written recheck.

## Two IBKR clients with the same order number

**Both orders show five shares filled. Both fills are on the wrong order.**

In this fictional replay, two TWS API clients in account QA each use
order number 41. Each buys five shares of the same stock. An independent
broker export and the recovered app ledger agree on the total, the two
execution IDs and both final states. Check which execution belongs to
each order at the same cutoff.

| API client | API order ID | Account and permanent ID | Broker fill | Recovered fill |
| --- | --- | --- | --- | --- |
| 7 | 41 | QA-7001 | X, 5 shares | Y, 5 shares |
| 12 | 41 | QA-7002 | Y, 5 shares | X, 5 shares |

**Finding.** The app assigned X to QA-7002 and Y to QA-7001. The fill
count, quantity per order and total of ten shares all pass. The cause
of the mismatch remains open.

IBKR documents [separate order number sequences for each API client](https://www.interactivebrokers.com/campus/ibkr-quant-news/order-states-and-partial-fills-on-the-ibkr-api-keeping-your-systems-view-of-each-order-in-step-with-the-account/).
For this comparison we used the [account and permanent order ID](https://www.interactivebrokers.com/docs/tws-api/doc/orders/modify-order)
to pair orders, then compared execution IDs within each pair. Preserve
the original client and order numbers for investigation. If the
[permanent ID is zero](https://www.interactivebrokers.com/docs/tws-api/ref/execution)
or the mapping is missing, leave the match unverified until independent
evidence links the records.

<details>
<summary>Try the two cases with the Broker Order Recovery Tester</summary>

Save this fictional example as `two-clients.json`. The two IDs beginning
with QA are aliases for the account and permanent ID pairs above.
The example assumes one documented submission per order.

```json
{
  "schema": 1,
  "cases": [
    {
      "case_id": "client-7",
      "ordered_quantity": 5,
      "expected": {
        "broker_order_id": "QA-7001",
        "state": "FILLED",
        "fills": [{"execution_id": "X", "quantity": 5}]
      },
      "observed": {
        "broker_order_id": "QA-7001",
        "state": "FILLED",
        "fills": [{"execution_id": "Y", "quantity": 5}]
      },
      "resubmitted": false
    },
    {
      "case_id": "client-12",
      "ordered_quantity": 5,
      "expected": {
        "broker_order_id": "QA-7002",
        "state": "FILLED",
        "fills": [{"execution_id": "Y", "quantity": 5}]
      },
      "observed": {
        "broker_order_id": "QA-7002",
        "state": "FILLED",
        "fills": [{"execution_id": "X", "quantity": 5}]
      },
      "resubmitted": false
    }
  ]
}
```

Run `python check_recovery.py two-clients.json` with the
[offline checker](README.md#broker-order-recovery-tester).
Expect two cases marked `REVIEW` and exit code 1. For a clean control,
change only the observed execution IDs to X for client 7 and Y for
client 12. Both cases should pass with exit code 0.

The checker compares the pairs you supply. It cannot verify the original
mapping. In a separate test we used the same incorrect export on both
sides. Both cases passed. Keep the broker reference independent.

</details>

## IBKR overnight routing transition

Interactive Brokers [confirmed that the expanded US exchange routing became available December 6, 2026](https://cdcdyn.interactivebrokers.com/en/general/about/mediaRelations/12-7-26.php). For a post-cutover review, compare the route your adapter requested with the broker's recorded outcome at the same session cutoff.

Interactive Brokers lists December 6, 2026 at 2 a.m. Eastern for retirement
of the dedicated `OVERNIGHT` destination. Its general release notes describe
direct rejection and access via `SMART`. Its order documentation specifies
a legacy behavior for TWS API versions through 10.52.01, which automatically
redirect the old route identifier to `EARLY`. Pin the adapter and API versions,
session, and timestamp before interpreting a recorded outcome.
[IBKR release notes](https://www.ibkrguides.com/releasenotes/prod-2026.htm)
and [TWS API order documentation](https://www.interactivebrokers.com/docs/tws-api/doc/orders/place-order).

The [December 1 TWS API changelog](https://www.interactivebrokers.com/docs/tws-api/changelog/2026/12/1)
specifies `includeEarly` for the combined `EARLY` and `DAY` session via
`SMART` in TWS API 10.53.01 and above. Record the API version alongside
any evidence for that combined-session request.

| Fictional sandbox records | Written finding |
| --- | --- |
| A direct `OVERNIGHT` request has a rejection tied to the same request ID. | Verify the rejection and check that the adapter records one outcome with the broker reason. |
| A version 10.52.01 trace shows an `OVERNIGHT` request and a broker-confirmed `EARLY` redirect for the same request. | Verify the documented legacy redirect. Preserve the requested route, broker outcome, request ID and version. |
| The adapter then submits through `SMART` without a separate instruction. | Flag an unexpected second submission and retain both request IDs for review. |
| A separately authorized `SMART` sandbox request has a matching acknowledgment. | Verify the acknowledgment for that request. Mark execution and actual venue unverified until supported by their own evidence. |
| The trace ends after a direct `OVERNIGHT` request. | Mark its outcome unverified. Ask for a matching broker response or scoped order readback. |

The buyer supplies sandbox records or paired redacted traces and owns
routing decisions, certification, and release.

## Nasdaq Night Session routing and close

Nasdaq lists December 6, 2026 for its new trading hours and 3:55 a.m.
Eastern as the scheduled Night Session trading cutoff and cancellation
of open orders, subject to an updated alert. Its Rule 4758 filing specifies
that a Night Session order with an unavailable route such as DOT will be
rejected. Pin the adapter build, session, business date and active rule
before comparing the local and venue evidence.
[Nasdaq schedule](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2026-72)
and [SEC notice 34-107023, pp. 2–5 and 13](https://www.sec.gov/files/rules/sro/nasdaq/2026/34-107023.pdf#page=2).

| Fictional sandbox records | Written finding |
| --- | --- |
| A Night Session DOT request has a matching venue rejection. | Record the route rejection and verify that the adapter kept the order out of its open queue. |
| A separate order was accepted for ten shares. The trace shows four filled and a matching session-close cancellation for the remaining six. | Record four shares filled and zero remaining open. Keep the fill and cancellation as separate events on the same order. |
| The scheduled cutoff passes after that four-share fill, but the cancellation or complete matched readback is missing. | Retain the verified fill. Leave the remaining quantity's current status unverified. |
| A later session has a new, separately authorized order for six shares. | Track it under its own request and order identifiers. The new acknowledgment does not establish the earlier order's disposition. |

For the written review, retain the requested route, matched responses,
event timestamps and the scoped order readback. Use approved redacted
records or customer-run sandbox results. The buyer owns submission
decisions, formal certification and go-live.

## Request a review for your adapter

[Request the $2,500 written review](README.md#request-a-written-scope).
Include your broker or adapter, the order behavior you want verified,
and your target date. Keep credentials and order records out of the
first email.

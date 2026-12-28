# Open estimate review for roofing and HVAC offices

[View the pilot overview and request a written scope](https://ors-open-estimate-review.deed.page/). [See the $29 self-serve playbook](#open-estimate-review-playbook). [See the Open Estimate Queue Checker](#open-estimate-queue-checker).

Robert Hampton offers an AI-assisted, written review of one office's
existing estimate queue. The introductory pilot is **USD 1,500 fixed**.
It helps the office review estimates that lack a recorded next step and
check the handoff from approved estimates to jobs and scheduling.

## What we review

We agree on one location, one CRM, one estimate queue and a period of up
to 60 days. We confirm which event puts an estimate in that range, such as
when it was sent or approved, and agree on the cutoff and batch coverage.
Using authorized, redacted exports and your office's rules, we:

- Group estimate revisions so the same opportunity is not counted twice.
- Flag open estimates due for office review, while excluding opted-out,
  declined or otherwise ineligible records.
- Compare approved estimates with existing jobs and dated scheduling
  evidence, holding unclear scope or missing coverage for office verification.

## What you receive

You receive a prioritized worklist, two written templates for office
review, and a configuration checklist for your existing CRM. Each
unresolved handoff names the office role that should act, the decision
it needs to make, and the redacted evidence behind that decision. Missing
evidence gets a verification action before the office decides what to do.

Your office controls every customer message, scheduling decision and CRM
change. The review uses exports; it does not require a new software purchase
or promise recovered revenue.

### Fictional worklist excerpt

[See the full fictional worklist in your browser](https://robbzzilla.github.io/order-reliability-sprint/field-service-worklist.html).

In the full sample, two of ten reviewed estimates went to the office for
a follow-up decision. Those two quotes add up to USD 10,400 at the cutoff.
The office uses its own records to confirm any replies or bookings after
it acts.

[Open the fictional worklist as a CSV](field-service-fictional-worklist.csv)
to see the worklist decisions and audit closure in spreadsheet form.

| Estimate | Evidence at the agreed cutoff | Worklist action |
| --- | --- | --- |
| Q104 | The quote is past the agreed review window, and the office confirms it has not followed up. | Office reviews whether to follow up. |
| Q109 | The estimate is approved, and the office confirms there is no matching job. | Route to the person who opens jobs. |
| Q122 | The office confirms job J122 exists and has no dated visit. | Scheduler uses the existing job J122. |
| Q118 | The export is missing the contact history. | Office verifies the history before acting. |
| Q112 | The customer opted out. | Exclude from follow-up. |

The audit records Q121 separately. The office verified the matching job
and dated visit, so there is no worklist action. These excerpt rows use
fictional IDs. The office reviews decisions and makes any changes in its
own system.

### When two work options cost the same

A separate example has a $2,600 approved estimate that includes a $400
motor option. The linked job has the same $2,600 total and a booked visit,
and lists a $400 duct option in place of the approved work. The worklist
sends the job to the office reviewer to confirm the selected option. For
this check, supply the approved revision, selected work and corresponding
job lines using the same anonymous references.

## Check what your office can export

For an estimate follow-up review, check that the export can show the
estimate ID, current revision and status, date sent, quote value, and
the last follow-up date and whether follow-up is permitted. Use the
same anonymous estimate ID across files. If your CRM tracks the next
scheduled reminder or a responsible office role, include those fields
without personal details. A future reminder stays on the existing
schedule. When follow-up history is missing, the office verifies it
before deciding whether to contact the customer.

If your office uses Jobber, open the Quotes report under Insights and
Reports. For a sent-quote batch, select **Sent within** and export only
the agreed columns. A re-sent quote may appear in the selected period while
its Sent date still shows the first send. Include the latest redacted
contact record and any scheduled customer follow-up when available. Keep
internal calendar reminders separate from outbound customer messages.
[Jobber Quotes report](https://help.getjobber.com/en/articles/quotes-report/) · [Jobber reminders](https://help.getjobber.com/en/articles/reminders-on-the-schedule/)

For an approval-window review, select **Approved within** and record the
approval date and the report range. For example, a quote sent August 30,
never resent, and approved November 8 belongs in a September 12–November 10
approval batch. The same dates in **Sent within** exclude it. An estimate's
inclusion in an approval batch still leaves the job and visit to verify
against the office's matching, dated records.

If your office uses ServiceTitan, check whether the Opportunity and
Estimate Follow Up report can show both estimate status and opportunity
status with the same anonymous keys. One opportunity can contain several
estimate options. If one option was sold, ask the office whether any
remaining open options are alternatives to that sale. When the statuses
disagree, ask the office to verify the accepted work, the configured sold
threshold and the job link before deciding which row needs action.
[ServiceTitan report guide](https://help.servicetitan.com/docs/opportunity-and-estimate-follow-up-report) · [Roofing estimate follow-up guide](https://help.servicetitan.com/residential-s-r/docs/follow-up-on-unsold-estimates-for-roofing)

Choose the review that fits the evidence your office can provide.

- **Estimate queue.** Use the redacted estimate export and follow-up history
  to decide which open estimates are ready for office review. If you can
  supply only these records, job and visit status stay unverified.
- **Approved estimate handoff.** Add matching job records and a dated
  schedule to check which approved estimates already have a job or visit.
  A blank job link goes to the office for verification before anyone opens
  a job.

Both checks can cover the same location and estimate queue when the office
has the matching export and agrees on the cutoff.

If your office uses Housecall Pro and one approved estimate depends on
price book items, check whether you can provide the approved estimate and
the service or material reference used at approval. Use redacted item
references, units and prices. If you have only the current price book,
we can flag a difference for the office to verify. The office decides
whether any estimate needs a correction.
[Housecall Pro export guide](https://help.housecallpro.com/en/articles/7173129-price-book-import-or-export-services-and-materials)

If your office uses Simpro, check whether you can provide the approved quote
revision, selected cost centres and the matching job under the same anonymous
references. A quote can be converted to a job before a visit is scheduled, so
include separate evidence of the dated visit. If your export cannot link
the quote to a job, the office verifies the link before opening or scheduling work.
[Simpro quote conversion guide](https://developer.simprogroup.com/apidoc/?page=07adc9c3c19b7c17e7309e86c22161a2)

### When estimates were imported from another CRM

For an imported queue, tell us if the current export includes the old
estimate ID or if your office has a verified ID map. Equal quote amounts
can belong to different opportunities. Ask the office to resolve uncertain
matches before scheduling a follow-up or creating a job.

| Fictional evidence | Worklist decision |
| --- | --- |
| The office confirms legacy estimate Q041 maps only to S901. | Keep one worklist record for S901 and check its latest recorded action. |
| Q042 and a current estimate have the same amount and no verified mapping. | Ask the office to verify the match. |
| The ID map points Q043 to both S903 and S904. | Ask the office which record owns the follow-up. |

[Try a fictional work order migration](https://robbzzilla.github.io/order-reliability-sprint/work-order-rehearsal.html).
The source and import each have 48 rows. Every customer’s total matches,
even by status. Compare job IDs to check who owns each job and whether
a repeated row hides a missing one. The exercise includes practice CSVs
and an answer key. A full CRM migration audit would need a separate scope.

### When a website quote arrives in JobNimbus

RoofQuote PRO can send instant quote details into the JobNimbus activity
feed and assign a sales rep when it creates the contact. When a batch
includes these records, ask your office which of them became estimates
sent for a decision. Keep the quote reference, the current estimate
revision and the office's last confirmed contact under consistent
anonymous IDs. [ROOFLE's JobNimbus integration](https://offers.roofle.com/jobnimbus)

| Fictional evidence | Worklist decision |
| --- | --- |
| A contact and website quote appear in the activity feed. The office has no dated evidence of a sent estimate. | Ask the office to classify the record before including it in the sent-estimate queue. |
| The office links that website quote to its sent estimate, E214. | Review E214 once, using its latest revision, opt-out status and follow-up history. |
| E214 has a follow-up set to go out in the future. | Keep the scheduled follow-up with the office. |

The $1,500 pilot can review this handoff using one agreed redacted
reporting batch. Your office retains control of any follow-up.


## Review draft-based follow-up

If your office prepares follow-up drafts, include each draft's estimate
revision and approval status alongside the redacted send history. Use the
actual outbound timestamp and message reference to establish when a
follow-up went out. If a draft is still in the review queue, the worklist
can point the office to that item before anyone prepares a second message.

| Fictional evidence | Worklist decision |
| --- | --- |
| The office approved a draft for the current estimate. The export shows no matching send record. | Ask the office to verify whether it went out. Keep the existing draft in view. |
| The send record matches the current revision and its timestamp is within the agreed waiting period. | Wait for the existing review window. |
| The send record matches an earlier revision only. | Ask the office to verify which message applies to the current estimate. |
| The contact preference changed to opt-out while the draft was pending. | Exclude customer follow-up and flag the pending draft for office review. |

The office uses its own records to confirm sending and any later delivery
or reply. The review needs only redacted references and status fields.

## Scope and delivery

The five-business-day delivery period begins after **written scope approval
and receipt of the complete agreed inputs**. Before kickoff, we agree on the
input list, eligibility rules, coverage cutoff, reviewer, acceptance and
payment terms. A partner may commission the review for one named client
office, with the payer and responsibilities agreed in writing.

The reviewer checks that each recommended action has a reason and a
responsible office role, that missing evidence is marked for verification,
and that the written templates and setup checklist are included. A buyer
can approve the delivered review before the office acts on the worklist.

Qualification, delivery and questions stay in writing. Before transferring
redacted exports, we agree on authorized access, permitted tools and data
retention. Keep customer names, contact details, free-text notes and
credentials out of the initial inquiry.

## Open Estimate Queue Checker

**Check linked quotes before buying.** The checker can miss a job or an
opt-out recorded only on an earlier revision. [See a two-quote example](https://robbzzilla.github.io/order-reliability-sprint/field-service-worklist.html#linked-estimates).
If one version shows a scheduled job and another says it still needs a
visit, have the office resolve the conflict before acting. Honor an opt-out
recorded on either version.

**[$99 one-time on Fourthwall](https://order-reliability-sprint-shop.fourthwall.com/products/open-estimate-queue-checker?utm_source=github&utm_medium=guide&utm_campaign=open-estimate-queue-checker)** for one roofing or HVAC
location's internal use. Open a prepared, redacted USD CSV in your
browser. The checker groups estimates by next action, totals the quoted
value eligible for office review and exports a worklist.

The offline app includes a fictional batch and a downloadable CSV
template. Map your exports to that template and verify the estimate
versions, contact status and job or visit records before review. Your
office makes each decision and handles any customer contact.

### Preparing a Jobber Quotes export

Before buying for this workflow, confirm that an admin or a user with
**View all quotes**, **View all reports** and **Show pricing** can export
[the Quotes report from Jobber on the web](https://help.getjobber.com/en/articles/quotes-report/#open-the-quotes-report).
Jobber sends the CSV to the email address used to sign in. You can also
prepare the standard estimate CSV from another source.

The checker can turn the four [documented selected columns](https://help.getjobber.com/en/articles/quotes-report/)
**Quote #**, **Status**, **Total ($)** and **Job #s** into a draft of
the estimate template. Use one office, USD totals and anonymized IDs.
The converter runs in your browser and was tested on fictional rows.

For example, a fictional approved quote Q122 for USD 2,450 with
linked job J122 becomes a draft row with that job as a candidate.
Confirm the current quote, job match and visit status before using
the worklist. A quote marked awaiting response also needs separate
confirmation of follow-up history and contact permission.

If you want to check fit before ordering, describe the report or
paste just the column names in your inquiry. Keep the rows at your office.


[Request the checker by email](mailto:orderreliabilitysprint@gmail.com?subject=Open%20Estimate%20Queue%20Checker%20order%20inquiry&body=Hi%20Robert%2C%0D%0A%0D%0AI%27m%20interested%20in%20the%20Open%20Estimate%20Queue%20Checker%20for%20one%20location%20at%20the%20proposed%20USD%2099%20introductory%20price.%0D%0A%0D%0AOrganization%20and%20location%20label%3A%0D%0ACurrent%20estimate%20system%20%28optional%29%3A%0D%0AAvailable%20export%20types%20%28optional%29%3A%0D%0AInvoice%20contact%20and%20email%20for%20private%20ZIP%20delivery%3A).

[Open the checker request in Gmail](https://mail.google.com/mail/?view=cm&fs=1&to=orderreliabilitysprint%40gmail.com&su=Open%20Estimate%20Queue%20Checker%20order%20inquiry&body=Hi%20Robert%2C%0D%0A%0D%0AI%27m%20interested%20in%20the%20Open%20Estimate%20Queue%20Checker%20for%20one%20location%20at%20the%20proposed%20USD%2099%20introductory%20price.%0D%0A%0D%0AOrganization%20and%20location%20label%3A%0D%0ACurrent%20estimate%20system%20%28optional%29%3A%0D%0AAvailable%20export%20types%20%28optional%29%3A%0D%0AInvoice%20contact%20and%20email%20for%20private%20ZIP%20delivery%3A).

If you use webmail, send **Open Estimate Queue Checker order inquiry**
to **orderreliabilitysprint@gmail.com** with your organization,
location label, invoice contact and ZIP delivery email. Keep customer
data and exports out of the request. We confirm fit, price, payment
instructions and private delivery in writing.

## Open Estimate Review Playbook

**$29 USD one time** for internal use at one roofing or HVAC location.
Use your own estimate export to sort open quotes for office review and
check which approved quotes need a job created or an existing job scheduled.

The ZIP includes a step-by-step guide, a fictional ten-estimate example,
and a blank CSV worklist you can open in a spreadsheet. Your office
reviews the evidence, makes decisions and handles any customer contact.

[Buy the $29 playbook on Fourthwall](https://order-reliability-sprint-shop.fourthwall.com/products/open-estimate-review-playbook?utm_source=github&utm_medium=field-guide&utm_campaign=open-estimate-playbook).

[Request the $29 playbook by email](mailto:orderreliabilitysprint@gmail.com?subject=Open%20estimate%20playbook%20order&body=Hi%20Robert%2C%0D%0A%0D%0AI%27d%20like%20to%20order%20the%20%2429%20Open%20Estimate%20Review%20Playbook.%0D%0A%0D%0APurchasing%20organization%3A%0D%0AInvoice%20contact%3A%0D%0AEmail%20for%20private%20ZIP%20delivery%3A).

[Open the playbook order in Gmail](https://mail.google.com/mail/?view=cm&fs=1&to=orderreliabilitysprint%40gmail.com&su=Open%20estimate%20playbook%20order&body=Hi%20Robert%2C%0D%0A%0D%0AI%27d%20like%20to%20order%20the%20%2429%20Open%20Estimate%20Review%20Playbook.%0D%0A%0D%0APurchasing%20organization%3A%0D%0AInvoice%20contact%3A%0D%0AEmail%20for%20private%20ZIP%20delivery%3A).

If you use webmail, send **Open estimate playbook order** to
**orderreliabilitysprint@gmail.com** with your organization, invoice
contact and ZIP delivery address. Please keep customer information out
of the order. We confirm payment instructions and delivery by email.

## Request a written scope

[Request an estimate review scope](mailto:orderreliabilitysprint@gmail.com?subject=Open%20estimate%20review%20pilot&body=Hi%20Robert%2C%0D%0A%0D%0AI'd%20like%20to%20discuss%20this%20pilot.%0D%0A%0D%0AOffice%20location%20and%20CRM%3A%20%0D%0AEstimate%20date%20range%20and%20event%20%28sent%20or%20approved%2C%20if%20known%29%3A%20%0D%0APriority%20%28estimate%20queue%2C%20approved%20estimate%20handoff%2C%20or%20both%29%3A%20%0D%0AAvailable%20redacted%20exports%20%28estimate%20history%2C%20jobs%20and%20schedule%2C%20high-level%20only%29%3A%20%0D%0AWhen%20your%20office%20needs%20the%20worklist%20%28if%20known%29%3A%20%0D%0AWho%20would%20approve%20the%20scope%2C%20pay%20and%20review%20the%20worklist%20%28if%20known%29%3A%20%0D%0AWhere%20did%20you%20find%20this%20offer%3F%20%28optional%29%20). If you write from your email app, use **orderreliabilitysprint@gmail.com** and the subject **Open estimate review pilot**.
Start with a high-level summary. We will confirm fit and send a written
scope with the fixed fee, deliverables and payment terms. Your approver can
approve that scope in the same thread. If you found us through a directory
or referral, you can mention it in your reply.

Robert Hampton | Order Reliability Sprint


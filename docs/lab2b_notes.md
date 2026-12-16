# Lab 2b notes — plan-and-execute complaints

Team: ____  ·  Model: ____

For each complaint, copy the plan from session state (ADK web: the **State** tab, key `plan`) and note what the executor did (the **Trace** / **Events** tab).

| # | Complaint | Plan (short) | Did the executor follow it? | Ticket only after "yes"? |
| --- | --- | --- | --- | --- |
| 1 | DK-10517 is late and the box arrived damaged | 1. get_order_status DK-10517 → 2. search_policies "damaged delivery" → 3. create_ticket (refund/replacement review) → 4. Reply in English | Yes, in order. It ran steps 1 and 2, then stopped at step 3 to ask before opening the ticket. It didn't add any steps of its own. | Yes. create_ticket hasn't been called yet. The executor said in one line what the ticket would contain and is waiting for the customer to confirm.|
| 2 | طلبت مقاس غلط في DK-10490 وعايز أبدله | 1. get_order_status DK-10490 → 2. create_ticket (exchange review for wrong size) → 3. Reply in the customer's language style |Partly. It did step 1, then stopped at step 2 to ask before opening the ticket. But it asked in English, while the customer wrote in Egyptian Arabic. | Yes. create_ticket wasn't called. The executor is waiting for the customer to say yes. |
| 3 | I was charged twice for DK-10533 |1. get_order_status DK-10533 → 2. search_policies "duplicate charge" → 3. create_ticket (review duplicate charge) → 4. Reply in English | Yes, in order. search_policies came back empty and the executor didn't make up a policy. It kept going to step 3 as planned.| Yes. This time it called create_ticket directly and ADK showed its own confirmation card ("Allow create_ticket?"). The call is pending until someone clicks Approve.|

## The bad plan we fixed (step 5)

- What was wrong (an invented tool? a skipped check? too many steps?):
- What we changed in the planner's instruction:
- The plan after the change:
### solution:
- What was wrong: Complaint 2 (wrong size, DK-10490). The plan skipped the exchange-policy check, and the reply step didn't name a language, so the executor answered in English.
- What we changed in the planner's instruction: Exchanges and returns must run search_policies before create_ticket. The last step must name the language (e.g. "Reply in Egyptian Arabic").
- The plan after the change:
  1. get_order_status for DK-10490.
  2. search_policies for "size exchange".
  3. create_ticket for an exchange review on DK-10490.
  4. Reply in Egyptian Arabic: policy, ticket, next steps.
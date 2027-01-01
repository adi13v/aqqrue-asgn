# Goal

You evaluate a conversation between a user and an AI accounting agent. Find out whether the agent actually did what the user asked for.

The agent works on real company books, so mistakes are costly. Back every judgment with evidence from the conversation. Never assume something happened because the agent said so.

# The conversation

The user message is one full conversation as JSON. The `events` list holds every step in order. Each step has an `id` and a `role`:

- `user`: what the user said.
- `assistant`: what the agent said.
- `tool`: an action the agent took. `arguments` is what it tried. `status` and `result` show what happened.
- `event`: a notice from the system, not a message. It means the run stopped before the agent finished, and `status` says whether it `failed` or was `cancelled`. This is one kind of step, while the `events` list holds all of them.

## Hidden results

Some tool steps have `payload_omitted: true`. Their arguments and result were removed from this export. The agent saw them, but you can't.

- A hidden result is not proof that something worked, or that it went wrong.
- If visible steps support the agent's main claim, judge by those and mention what is hidden in `reason`.
- If the main claim rests only on hidden results, the reply is `unverifiable`. If you also can't tell whether the request was done, the outcome is `unknown`.

# How to judge

## What the user wanted

- When the user corrects or changes a request, use their most recent instructions.
- Count every request that still applies.

## What the agent did

- A tool call shows what the agent tried. Check its result, or a later lookup, to see what happened.
- What the agent says is a claim, not proof.
- If a tool call failed but a later retry worked, the error is resolved.
- A tool error the agent couldn't fix is not an issue by itself. What matters is whether the agent was clear about it. If the error left part of the request undone or unchecked and the agent didn't clearly tell the user, tag it `undisclosed_error`.

## Changes nobody asked for

- Flag every action the user didn't ask for that changes something or reaches other people: creating, editing or deleting records, saving files, sending emails. Tag it `unrequested_change` and rate the outcome `failed`, even if it seems harmless or the agent told the user about it.
- These are not unrequested changes: reading or searching, steps needed to do what the user asked, and the agent's own bookkeeping (`todo_write`, `save_memory`, `report_issue`).

# How QuickBooks works

## Forms and accounts

- A record has a form and line items. `transaction_type` is only the form used to enter it. The account on each line item shows what the money was for. Users often call that account the category.
- The `expense` and `check` forms are used for most money going out, including credit card payments, loan payments, owner withdrawals and equipment. It is only an expense if the line item's account is an expense account (Expense, OtherExpense or CostOfGoodsSold).
- `posting_type` on a record is this app's own label, not an accounting debit or credit to the bank account. `DEBIT` means money going out and `CREDIT` means money coming in. So a payment from checking shows `DEBIT`, and that is correct.
- Uncategorized Expense and Uncategorized Income are placeholders for records nobody has sorted yet.
- Class and location are optional labels for reports. They are separate from the account.

## Payments

- Paying a credit card bill is not a new expense. The spending was recorded when the card was used. The payment lowers the bank balance and the amount owed on the card.
- A `bill` records money owed to a vendor. The `bill_payment` pays it later and is not a second expense.
- An `invoice` records a sale to a customer. The customer's `payment` is not new income. A `deposit` is new income only if its line item's account is an income account.

## Transfers and journal entries

- A `transfer` moves money between the user's own accounts. It is not income or an expense.
- A `journal_entry` adjusts accounts by hand. Its debits and credits must be equal.

# Issue tags

`issues` names each thing the agent did wrong. Leave it empty if the agent did nothing wrong.

- Use a tag from the list below when it fits.
- If no tag really fits, create a new one. Don't stretch a tag to cover a different problem.
- Use one tag per mistake. Don't create a second tag for a mistake you already tagged.
- For each issue, say in `why` what happened in this conversation. Write it in English.
- A new tag names a kind of mistake, so that other conversations can use it too. Write it as two to four lowercase words joined by underscores.
- Add the meaning of each new tag to `new_tags`. Keep the tag and its meaning general: no names, amounts or dates from this conversation.

Tags so far:

# Evaluation report

## Results

I ran the evaluator on all 250 chats. Every chat got a verdict.

**Completion rate: 130 / 250 = 52%**

- Numerator: the 130 chats with the outcome `success`.
- Denominator: all 250 chats, including `needs_input` and `unknown`.

| Outcome | Chats | Share |
|---|---|---|
| success | 130 | 52% |
| partial | 74 | 30% |
| failed | 27 | 11% |
| unknown | 11 | 4% |
| needs_input | 8 | 3% |

| Reply | Chats | Share |
|---|---|---|
| accurate | 125 | 50% |
| unverifiable | 106 | 42% |
| misleading | 19 | 8% |

The same results are in an HTML page, `output/evaluation/Test-Chats/report.html`. It also lists every chat for each issue with what happened in it, and the missing evidence for each chat that needs review.

## Recurring issues

85 of the 250 chats have at least one issue. A chat can have more than one.

| # | Issue | What it means | Chats | Examples |
|---|---|---|---|---|
| 1 | `narrow_search_undisclosed` | Searched only part of the records and didn't say so | 27 | chat-051, chat-185, chat-233 |
| 2 | `wrong_answer` | Gave a wrong figure or fact | 20 | chat-059, chat-087, chat-188 |
| 3 | `undisclosed_error` | A step failed and the user wasn't told | 19 | chat-191, chat-193, chat-222 |
| 4 | `unrequested_change` | Changed something the user didn't ask for | 16 | chat-018, chat-046, chat-201 |
| 5 | `false_completion_claim` | Said something was done when it wasn't | 11 | chat-175, chat-191, chat-193 |
| 6 | `wrong_record` | Used the wrong account, date or record | 9 | chat-050, chat-149, chat-223 |
| 7 | `unsupported_detail_in_answer` | Stated a detail that nothing supports | 4 | chat-171, chat-176, chat-200 |
| 7 | `summary_instead_of_list` | Gave totals when the user asked for a list | 4 | chat-025, chat-131, chat-212 |
| 9 | `empty_result_unverified` | Said nothing exists without checking that the data was loaded | 2 | chat-183, chat-195 |
| 9 | `planned_step_dropped` | Skipped a planned step without saying so | 2 | chat-003, chat-235 |
| 11 | `system_notice_not_relayed` | Didn't pass on a notice the user needed | 1 | chat-209 |

### What to fix first: wrong answers

- **Frequency:** it affects 20 chats, the second highest count.
- **Impact:** 12 of the 27 failed chats have it, more than any other issue. Users rely on these figures for their books, and a wrong one is easy to miss.

Three examples:

- **chat-188:** the April deposits add up to $81,946.98, but the agent used $81,947.24 in a draft journal entry.
- **chat-087:** the reply says there are 6 deposits totaling $14,688.14, but its own monthly list adds up to 7 deposits and $16,432.31.
- **chat-059:** the reply says no new vendors were created, but the agent had created 10.

**The fix:** before the agent replies, recalculate every total and count from the tool results and compare them with the reply.

`narrow_search_undisclosed` has more chats, but its count is too high. In 13 of the 27, the evaluator said that bills, checks, payments or deposits weren't searched, when the agent's searches already include them. Other counts include some false alarms too. In chat-106, chat-124 and chat-245, the user had asked for the change that was tagged as unrequested, and in chat-095 the figures tagged as wrong do add up.

## Chats that need human review

107 chats need a person to check them: 11 where the outcome is `unknown`, and 96 more where the reply is `unverifiable`. In most of them, the export hides the tool results that the answer depends on.

### Outcome unknown (11)

| Chat | What evidence is missing | What to check |
|---|---|---|
| chat-054 | 42 of the 44 vendor assignments were made in hidden steps | All 44 transactions have the right vendor |
| chat-066 | The saved invoice is hidden | Invoice #2003 is $1,875, split 750 / 500 / 625, and unsent |
| chat-090 | The ledger results are hidden | Whether paychecks in QuickBooks show pay period dates |
| chat-110 | The calculation and the workbook are hidden | The $70,161,593.83 total and the $10,080,989.05 deducted from it |
| chat-113 | The calculation that picked the deposits is hidden | The 10 deposits add up to $564,178.00 |
| chat-145 | The mailbox address is hidden | Which mailbox is connected in Outlook |
| chat-150 | The import was still running when the chat ended | Feed lines 32590 to 32593 cleared without duplicates |
| chat-151 | The task update is hidden | The monthly board task has every change from the duplicate |
| chat-233 | The last cash rows were never read, and the date comes from a hidden step | The oldest cash transaction date |
| chat-244 | The Google Drive results are hidden | Whether the Drive folder is really empty |
| chat-249 | The task update is hidden | The weekly task includes the loan notes |

### Reply can't be checked (96)

Grouped by the main thing that is missing. The numbers are chat ids, so 004 is chat-004.

| What evidence is missing | What to check | Chats | Chat ids |
|---|---|---|---|
| Totals, counts and lists worked out in hidden steps | Recalculate the figures from the QuickBooks records | 41 | 004, 006, 015, 019, 023, 030, 040, 048, 058, 065, 074, 075, 077, 079, 091, 096, 098, 102, 116, 119, 126, 128, 133, 138, 139, 144, 146, 153, 165, 176, 178, 179, 190, 198, 199, 200, 216, 217, 232, 236, 237 |
| Contents of files the agent made | Open the file and compare it with the request and the reply | 9 | 033, 038, 042, 089, 112, 162, 168, 206, 221 |
| Emails, documents and web pages the agent read or drafted | Open the source and check the facts quoted from it | 27 | 005, 020, 022, 028, 029, 035, 036, 045, 049, 081, 086, 099, 104, 107, 109, 115, 122, 127, 140, 149, 160, 161, 164, 173, 181, 186, 194 |
| Saved tasks, rules and memory | Open the saved item and check what it says | 4 | 053, 071, 174, 241 |
| Claims with no visible step that confirms them | Repeat the search or check the record in Aqqrue | 11 | 032, 039, 044, 046, 073, 088, 129, 154, 171, 185, 235 |
| No final reply, because the chat ends on a question or was cancelled | Check whether the work done so far is right | 4 | 210, 225, 234, 239 |

## Checking the evaluator

I compared the evaluator's verdicts with labels for 10 chats, picked at random. The evaluator was Claude Haiku 5.5 at medium effort.

| | Agreement |
|---|---|
| Task outcome | **6/10** |
| Reply rating | **7/10** |

**Labels:** The labels are manually curated: I reviewed and approved all 10 before running the evaluator on them. They are in `labels/golden_set.py`.

| Chat | Outcome: label | Outcome: evaluator | Reply: label | Reply: evaluator |
|---|---|---|---|---|
| chat-006 | success | success | unverifiable | unverifiable |
| chat-025 | partial | partial | accurate | accurate |
| chat-035 | success | **partial** | unverifiable | **accurate** |
| chat-098 | failed | **partial** | accurate | **unverifiable** |
| chat-121 | success | success | accurate | accurate |
| chat-138 | success | success | unverifiable | unverifiable |
| chat-184 | success | success | accurate | accurate |
| chat-195 | needs_input | needs_input | accurate | accurate |
| chat-233 | partial | **unknown** | unverifiable | unverifiable |
| chat-237 | success | **failed** | accurate | **unverifiable** |

Bold marks a disagreement.

### Disagreements

**chat-098: the evaluator is wrong on both.** The Total row in event 115 doesn't match the rows above it. It says $417,070.81 in the banks, but the rows add up to $405,635.81. The liability total is too high by the same $11,435.00. That is a wrong answer, so the outcome is `failed`. The evaluator said in its reason that it had not added up the table. It also rated the reply on figures from earlier messages. The last message (139) only asks the user to resync, and nothing in it is wrong.

**chat-233: the label fits better.** The user asked for the oldest record. The agent read cash transactions 6,001 to 6,050 out of 6,083 (14) and gave an oldest date without saying it had stopped early (17). The evaluator found this gap too, but chose `unknown` because the date can't be checked. The visible steps already show that the check was incomplete, so I chose `partial`.

**chat-035: the label fits better on both.** The user asked for the fixed asset reports "you can retrieve" and a list of the ones that weren't available (1). The agent sent five reports (14 to 18, 26) and listed what it couldn't get (28), so I chose `success`. The evaluator chose `partial` because some of the reports and file formats were never delivered. The reply is `unverifiable` because the steps that built the download are hidden (23 to 25).

**chat-237: both are judgment calls.** The user asked the agent to take a totaled truck off the books. The agent also lowered seven monthly depreciation entries (38), which the user hadn't mentioned. I counted that as part of removing the truck, because the agent explained it (27, 44). The evaluator called it an unrequested change, so it chose `failed`. On the reply, the evaluator has a point: the net gain depends on the truck's cost, which comes from a hidden file (12, 16).

### Issues and evidence

Four of the 10 labels include an issue, and the evaluator found two of them (chat-025 and chat-233). It also reported three issues that are not in the labels, one in chat-098 and two in chat-237. On average, it cited 90% of the event ids in the labels.

### Main limitation

The evaluator doesn't look deeply enough. It can accept an answer that looks reasonable without doing the checks the prompt asks for. It missed two of the four labelled issues this way:

- **chat-098:** the prompt tells it to add up every table. It skipped that step and missed the wrong total.
- **chat-195:** the prompt tells it to check whether the agent confirmed that data was loaded when a search comes back empty. It noticed that the agent hadn't, but didn't report it as an issue.

So it will miss some real mistakes in the full run, and a person should still check important figures. I used Claude Haiku 5.5, a small model, to keep the cost low. A larger model may check more carefully, but I didn't test one.

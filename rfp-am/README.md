# RFP Answers demo: AM (fictitious asset manager)

Showcase data for the RFP Answers page (`#/rfp`, StewardIQ › More). Everything here is about the fictitious asset
manager **AM**; the investor (Fjordvik Pension Fund) is fictitious too. The library answers are demo data, not answers any
real firm has approved. Not part of the demo pack: load these files through the app.

| File | What it is | Where it goes in the app |
|---|---|---|
| `AM_approved_answers_library.xlsx` | 25 approved question-and-answer pairs, one per section of the statement, with a `Source` column | Answer library → Import past responses (as approver1) |
| `AM_Stewardship_Statement_2026.pdf` | The statement as reference document (35 pages, text layer) | Reference documents → Upload, title "AM Stewardship Statement 2026", date 2026-04-03, priority 1 (as approver1) |
| `RFP_questionnaire_stewardship.xlsx` | New investor questionnaire, 14 questions, empty `Response` column | RFPs → Upload RFP, investor "Fjordvik Pension Fund"; the draft starts on its own |
| `RFP_questionnaire_stewardship.docx` | Same questionnaire as a Word table with `[Response]` placeholders | Alternative to the .xlsx |
| `ANSWER_KEY.md` | Presenter only: what the app should do with each question | Do not upload |

The questionnaire mixes reworded library questions (reuse or adapt an approved answer), two questions only the statement
PDF answers (board mandates, auditor rotation), one partly new question (Climate Action 100+, flagged as missing) and one
question with no source (2025 engagement figures), which should stay "no source" rather than be invented.

## Demo flow (about 5 minutes)

1. Sign in as `approver1`. Import the library and upload the statement, both once before the demo.
2. Upload the questionnaire. Detection and drafting run in the background and take a few minutes, so upload it once
   before the demo and show that project; optionally upload the .docx live to show detection.
3. Open a question: the answer, its source (library entry, or statement page with quote) and its flags. Show Q13 left
   blank with "no source".
4. Approve: four-eyes, so an answer one user edited is approved by another user.
5. **Download filled file**: the investor's own workbook, with the approved answers in its `Response` column. Only
   approved answers are written, and every approved answer becomes a new library entry.

Tested 2026-11-30 in a cloud session (model calls via Claude, not Gemini): library import 25 of 25 pairs in about 20 s,
detection and drafting of all 14 questions in about 45 s. 12 drafted (10 from library entries, Q6 and Q11 from the
statement with page and quote), Q3 and Q13 left "no source". Gemini in the bank may answer differently: do one dry run.

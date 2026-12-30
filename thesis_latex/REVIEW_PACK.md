# Review pack for the thesis text (2026-12-29, results restricted to the seven participants who completed both sessions)

Written for the author, who will now read and rewrite the whole thesis. The `.tex` files in `sections/` are AI drafts. The title page certifies that AI was used only for language refinement (OQ-19a), so they must be rewritten in your own words, not pasted in. That declaration is untouched.

## State

- Every chapter is written. The user-study results use the **final export** (`AI Post-Match Coach tester feedback.csv_final.zip`, 58 submissions); on 2026-12-29 every table and number was restricted to the **seven participants who completed both sessions** (1, 5, 6, 7, 8, 9, 10); participants 2, 3 and 4 are mentioned once (they began the form without a complete pair) and are not used in any number. Nothing is marked "to be added" any more.
- Compiled with Tectonic on 2026-12-29: 98 pages, no undefined references or citations, no LaTeX errors. Not compiled with Overleaf's pdfLaTeX, so compile there once and read the log.
- All study numbers come from `study/analyse_responses.py`. Re-run it to check any figure:
  `python -I study/analyse_responses.py "AI Post-Match Coach tester feedback.csv_final.zip"`

| Chapter | File |
|---|---|
| Abstract | `abstract.tex` |
| 1 Introduction | `sections/introduction.tex` |
| 2 Background (2.1 terminology, 2.5 literature review) | `sections/terminology.tex`, `background.tex`, `literature_review.tex` |
| 3 Design (3.9 the user-study design) | `sections/design.tex` |
| 4 Implementation | `sections/implementation.tex` |
| 5 Results (5.x technical, then User Study Results) | `sections/results.tex` |
| 6 Conclusion | `sections/conclusion.tex` |
| Appendices (acronyms, questionnaires, output format) | `appendix.tex` |

## What the final export changed

The first 51 rows are identical to the 2026-12-26 export. The 7 new rows (53 to 59) all belong to **participant 8**, who now has a complete set: both sessions, Parts A to E. Result: the paired sample grew from 6 to **7** (participants 1, 5, 6, 7, 8, 9, 10).

| Measure (1 to 7) | No coach | Coach | Mean difference | 95 % interval | Higher / lower / equal |
|---|---|---|---|---|---|
| Enjoyment (main) | 4.76 | 5.17 | +0.42 | -0.14 to +0.97 | 6 / 1 / 0 |
| Tension | 3.71 | 3.14 | -0.58 | -1.66 to +0.50 | 1 / 4 / 2 |
| Cognitive challenge | 4.37 | 4.71 | +0.35 | -0.40 to +1.09 | 4 / 3 / 0 |
| Performative challenge | 5.43 | 5.43 | 0.00 | -0.31 to +0.31 | 2 / 1 / 4 |
| Decision-making challenge | 5.00 | 4.86 | -0.14 | -1.05 to +0.76 | 2 / 4 / 1 |
| Wanting to play again | 4.57 | 4.71 | +0.14 | -0.85 to +1.13 | 2 / 2 / 3 |

All intervals include zero. No significance test is reported, no effect and no "no effect" is claimed. Other parts (seven participants only): SUS 7 participants, mean 68.9, median 65.0, 3 of 7 above 68; review items 6 coach entries and 4 participants with both conditions; usefulness grid 6 participants (participant 1 gave written answers only; participant 8's complete later submission counted); would use: 3 Yes, 4 Maybe.

## Things I decided that you must confirm (they change numbers)

1. **Participant 8's age: confirmed by the author as 21** (2026-12-29). The 12/23 entry said 40 (a typing error); the age line reads "21 for seven, 22 for two". The sentence in `results.tex` (Participants) about the 40 can stay as a description of the two entries or be cut.
2. **Participant 8 submitted Part E twice** (12/23 incomplete, 12/27 complete). I kept both in the usefulness table (9 submissions, participants 3 and 8 twice) and counted the person once for "would use" and for the theme counts. The alternative is to keep only each participant's last submission.
3. **Participant 8's two paired entries are the 12/27 ones** (rows 55 and 57). The 12/27 answers for both sessions were submitted within about six minutes, so they were given together, not after each match. This is stated in the text.
4. **Two inconsistent reversed items for participant 8** (coach entry, "did not hold my attention" = 7 next to "enjoyed very much" = 7; no-coach entry, "did not feel nervous at all" = 1 next to "felt very tense" = 1). Kept as given and described, with what the scores would be if misread (same as for participant 6). Participant 8's tension drop (-2.2) is one of the two largest.
5. **"The study was closed with seven participants."** I wrote this because you called the file final and said only seven completed it. Change it if more answers may still come. The text says in one sentence that three other people (codes 2, 3, 4) began the form without a complete pair and are not used; keep or remove it, but do not hide the fact from your supervisors.

## Still open (not solvable by me)

- Title page: `xxx Faculty`, submission date `XX July 20XX`, supervisor titles and Youmna's surname (`bachelor.tex`, `title_page.tex`). Acknowledgments are a draft.
- AI declaration, item (iii) on the title page: conflicts with how the thesis was drafted. Your decision with your supervisors.
- Ethics approval and Riot's written confirmation: Chapter 3 says they are conditions for such a study; nothing in the record says either was obtained. Say what is true.
- Chapter 3.9 describes the **planned** study (20 participants, sessions 1 to 7 days apart, about 90 minutes run by the researcher, odd codes start with the coach, 5 observed tasks, interview). What happened differed: seven participants, the order was not assigned by code, answers were given online, no interview or task observation is recorded. Results 5.x says so for order, timing and numbers; check that the other planned items (sessions run by you, tasks, interview) are either true or removed from Chapter 3.
- Bibliography: R37's author first name comes from the PDF file name only; R75's DOI was not checked; R114 to R119, R122 and R123 were described from the project registry (stubs), so read them or cut those sentences. R33 is cited as not read.
- The formal database search (O2) was never run. "We found no published evidence" is about your searches, not a proof.
- Chapter 2 still describes the vision-language model as a possible component; your own results show it added little. One sentence linking to Chapter 5 would make that consistent.

## Per chapter: what to check while rewriting

- **Introduction.** The gap statement, RQ1 to RQ3 (RQ3 primary, answered only descriptively; RQ2 narrowed to benchmarks and rule agreement because no outcome model was built), scope (post-match only, in-game encouragement out, D-021).
- **Design.** Thresholds (1,000 gold, 3 levels, 2,500 units, 10 s and so on) are proposals read off a few matches; defend or soften. The tuned model (Qwen3-4B Q8_0) against stock (Qwen3-8B Q4_K_M) confounds size and quantisation; keep that sentence.
- **Implementation.** File names, test counts and versions come from `CLAUDE.md`; re-run the tests on the PC before quoting counts.
- **Results.** The v4 fight-note verdict was DROP under the rule committed before training (blind read 9 tuned, 10 stock, 1 tie) and the model was kept by your decision; the text says so. All blind reads are 20 pairs from one reader who is also the developer. The user-study section is descriptive only.
- **Conclusion.** RQ3 reads "Not answered"; it quotes the same numbers as the abstract and Results (seven pairs).

## Your remaining steps

1. Read Chapters 3 to 5 against the system; mark every sentence you cannot defend.
2. Rewrite each section in your own words.
3. Export the draw.io pages and replace the previews in `figures/`.
4. Upload to Overleaf (package: `Desktop/thesis_overleaf_2026-12-29.zip`), compile, read the log.
5. Decide the AI declaration before submitting.

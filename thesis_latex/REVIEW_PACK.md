# Review pack for the thesis text (2026-11-19)

**How to use it.** For each chapter: (1) what it must say, (2) what was stale in the Overleaf export (commit `4d21e43`), and whether the local copy now fixes it, (3) what you must check yourself. The `.tex` files in `sections/` are AI drafts. Read them, then write each section in your own words. The title page certifies that AI was used only for language refinement (OQ-19a), so do not paste the drafts in as they are. Each `% SRC:` comment in a draft names where a claim comes from.

Compiling was not possible here (no LaTeX on this Mac). Compile in Overleaf and read the log.

## Supervisor's structure and where each chapter stands

| Chapter | File | State |
|---|---|---|
| 1 Introduction | `introduction.tex` | export text, updated roadmap and scope |
| 2 Background and Literature Review | `background.tex` + `literature_review.tex` (Section 2.5) | export text, two stale spots fixed |
| 3 Design | `design.tex` | AI draft (about 3,800 words) |
| 4 Implementation | `implementation.tex` | AI draft (about 3,100 words) |
| 5 Results: 5.1 Hardware, 5.2 Use cases, then technical evaluation, what did not work, limits | `results.tex` | AI draft (about 3,600 words); **Use Cases moved to 5.2 today** (it was 5.3) |
| 6 Conclusion | `conclusion.tex` | updated |
| Workflows (draw.io) | `report2/workflows.drawio` | 6 pages; export PNGs from draw.io yourself for the final version |

## What was stale or wrong in the export, and what I changed locally

1. **Abstract** said the system was "planned" and that no data existed. Now it says Dataset v1, the coach, the tuned-vs-stock comparisons and fight notes exist, and the user study has not started.
2. **Introduction, scope paragraph** called in-game and pre-match coaching "stretch goals". In-game is now out of scope (D-021) and pre-match is not built. Reworded.
3. **Introduction roadmap** and the **Conclusion** referred to chapters that no longer exist. Updated.
4. **Background, "Local interfaces"** said the in-game parts of the planned work needed these interfaces. Only the Replay API is used (clips). Reworded.
5. **Two broken references.** Background and the literature-review summary pointed to the old planning chapter, which is no longer included. They now point to Section 3.9 (planned evaluation). **This was a real compile error that my earlier mechanical check missed.**
6. **Bibliography stubs.** `references.bib` entries R114–R119, R122 and R123 are stubs, and the VLM subsection describes them from the project registry, not from the papers. You need to read them or cut those sentences. R33 is cited as "not read".
7. **Placeholders.** `\submissionDay/Year` (XX July 20XX), `xxx Faculty`, and the supervisor titles and Youmna's surname are still open.
8. **Title-page AI declaration.** Item (iii) is unchanged and conflicts with how the thesis was drafted. It is yours and your supervisors' decision.

## Section by section: what to say and what to check

### Chapter 1, Introduction
- Say: the problem (players get coaching text, nobody measured its effect on experience), the gap, RQ1–RQ3 with RQ3 primary, scope (post-match only), the contribution.
- Check yourself: the sentence "we found no published evidence" is about your searches, not a proof. The formal database search (O2) was never run. Either run it or keep the wording.
- Check: RQ2 (leakage-safe outcome modelling) was never worked on. Decide whether to keep it or drop it.

### Chapter 2, Background and Literature Review
- Say: Riot data and policies, how PX is measured, why numbers come from code and the model only words them, VLM as sensor, then the review (analytics, coaching, LeagueBot and Koliçi, commercial products, enhancement, VLMs).
- Check: every number from papers was taken from abstracts or fuller reads recorded in CLAUDE.md. The LeagueBot table (R03) was read in full. Koliçi (R37) is an unreviewed MSc thesis, and the text says so.
- Stale risk: the commercial-product pages were read on 2026-09-27 and may have changed. The VLM subsection predates your own VLM results (Chapter 5 shows the VLM added little). Add one sentence linking to them.

### Chapter 3, Design
- Say: goals and constraints, architecture, data and baseline tables, report generation with the gate, fight notes (facts v4, verdicts, gate), training and the keep-or-drop rule, clip check, report page, planned evaluation (with compliance and threats), table of design decisions.
- Check: the design describes what was built, but several thresholds (1,000 gold, 3 levels, 2,500 units, 10 s, and so on) are my proposals read off one match or a few. The draft marks them PROPOSED. Decide whether to defend them or soften them.
- Check: the model-selection story (tuned Qwen3-4B Q8_0 vs stock Qwen3-8B Q4_K_M) confounds size and quantisation. The draft states it. Keep that.

### Chapter 4, Implementation
- Say: environment and repo layout, collector, rule engine and tables, generation loop and gate, fight-note modules, training pipeline (the failures with 8B, the PEFT merge, the Q8_0 import), clip tools, app, handling of private data.
- Check: file names, test counts and versions come from CLAUDE.md. Re-run the tests on the PC before you quote counts.

### Chapter 5, Results
- Say: 5.1 hardware (Ryzen 5 3600, 16 GB, RTX 3070 8 GB, Ollama 0.40.5); 5.2 use cases (the recorded match, gate rejection, no model, failures); then Dataset v1, rule validity, reports, fight notes (v2 DROP, v3, v4 DROP and kept anyway), training curves, clip measurements, what did not work, limits.
- Check hard: **the v4 verdict was DROP under the rule committed before training, yet you kept the model.** The chapter says so. Keep that honesty.
- Check: the blind reads are 20 pairs each, so none of them is statistically meaningful. The draft says so.
- The chapter has no player-experience result. The introduction and abstract must not suggest one.

### Chapter 6, Conclusion
- Say: what exists, what was measured, and that the user study has not started, with the next steps.

## Still to do on your side (in order)
1. Read Chapters 3–5 against the system. Mark every sentence you cannot defend in the viewing session.
2. Rewrite each section in your own words, using the `% SRC:` lines as pointers.
3. Export the six draw.io pages as PNG or SVG and replace the previews in `figures/`.
4. Upload to Overleaf, compile, fix the log.
5. Decide OQ-19a with your supervisors before submitting.

# Thesis LaTeX (copy of the Overleaf project)

This folder holds a copy of the thesis source from Overleaf, so it can be read, edited and versioned with the rest of the project.

- Overleaf project: `[Template] Bachelor Thesis (3)`, https://www.overleaf.com/project/6aae8a940840f40b3eb09e09
- File map, quirks and editing rules: `CLAUDE.md` section 27.
- **Last synced from Overleaf: 2026-11-17 22:52 (the owner's Source zip, unpacked here on 2026-11-18).** 12 files; compared with the 2026-10-13 push (CLAUDE.md S-030) it has a new `sections/literature_review.tex` and a changed `background.tex`, `introduction.tex`, `references.bib` and `bachelor.tex` (the chapters were not read or edited by Claude in this step). Update this line every time you sync.

**Local changes not yet in Overleaf (2026-12-28):** whole thesis revised since the 2026-11-17 sync (terminology section 2.1, study design and instruments, internal notes removed, RQ2 narrowed to benchmarks, acknowledgments drafted, `sections/methodology.tex` deleted) and, since 2026-12-24, the user-study results written from the response exports; on 2026-12-28 they were updated to the final export and on 2026-12-29 restricted to the seven participants who completed both sessions. Compiled locally with Tectonic on 2026-12-29 (98 pages, no undefined references); compile in Overleaf once and read the log. Upload package `Desktop/thesis_overleaf_2026-12-29.zip`; PDF `thesis_draft_2026-12-29.pdf` in the project root. **2026-12-30, layout only:** duplicate cover and its blank page removed, one-sided layout (`oneside`), Chapter 3 diagrams wrapped in `\afterpage`, "Appendix" divider page removed; 90 pages. Current package `Desktop/thesis_overleaf_2026-12-30.zip`, PDF `thesis_draft_2026-12-30.pdf`. Read `REVIEW_PACK.md` first (what changed, what to confirm, what is still open).

## Which copy is current

Overleaf is the main copy, because that is where the thesis compiles and where the supervisors can see it. Keep the two in step:

1. Before editing here, download a fresh copy from Overleaf (below) and commit it.
2. After editing here, upload the changed files to Overleaf the same day.
3. Do not edit the same file in both places between two syncs.

## Get the current version from Overleaf (free plan)

1. Open the project in Overleaf, then Menu (top left) → Download → Source. Overleaf saves a `.zip`.
2. Unzip it into this folder, replacing the old files. Keep `README.md` and `.gitignore`.
3. Set "Last synced from Overleaf" above to today's date and commit.

Or tell Claude where the zip is; it can unpack it here, compare it with the previous copy and list what changed.

## Send local edits back to Overleaf

In the Overleaf file tree, upload the changed files over the old ones, or paste the text into the editor. Recompile and check the PDF. Add any new file (for example a new chapter in `sections/`) in the same folder as here, and keep the `\include{...}` line in `bachelor.tex`.

## With Git instead (paid Overleaf feature)

Overleaf's Git integration is a premium feature (Overleaf docs, checked 2026-11-16, [S60] in `CLAUDE.md`). If the account has it, for example through a university licence, the project can be cloned with `git clone https://git.overleaf.com/6aae8a940840f40b3eb09e09` using an Overleaf Git token, and edits pushed back with git. Not set up; whether the account has this is unknown.

## Compiling

Overleaf compiles the thesis. The Mac has no LaTeX installed; a local build would need MacTeX or BasicTeX. Build files are ignored by `.gitignore`.

## Rules that apply to the text

- Every factual or numeric claim needs a source from the registry in `CLAUDE.md` section 14, at the verification level that section requires.
- Do not change the title page, the certification statement or the submission date without the owner.
- The certification on the title page says AI tools were used only for language refinement. Whether chapters drafted with AI help can go in is still open (`CLAUDE.md` OQ-19a).

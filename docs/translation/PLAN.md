# Translation and study plan

This plan takes the Open Copyleft Bible from its current state to a complete multi-register translation of every book, with study layers and commentary. It combines the standards of the Bible project and of *Jude, Unfolded* ([`commentary/jude-unfolded`](../../commentary/jude-unfolded/README.md)), which merged into this repository on 1 December 2026. Nothing here changes the long-term [vision](../VISION.md) or the [82-category study taxonomy](../STUDY_TAXONOMY.md). This is the order in which the corpus underneath them is built.

## Where things stand (1 December 2026)

| Layer | Done | Remaining |
|---|---|---|
| Three-register translation (draft) | 156 drafts plus 6 earlier multi-register chapters (Genesis 1–6): Genesis 1–11, Exodus, Job, Matthew, Mark, Luke, Jude | 1,230 records still on the provisional WEB base |
| Original-language study layer | 1,375 records: every OT and NT chapter and all Deuterocanon except 2 Esdras and Psalm 151 | Pin free editions for 2 Esdras and Psalm 151 |
| Cross-reference layer | All 66 books (341,422 references) | Deuterocanon (no open dataset pinned yet) |
| Book-length commentary | Jude (*Jude, Unfolded*) | Every other book |
| Review | None of the drafts has had independent linguistic, scholarly-note, or human editorial review | All drafts |

`python3 tools/check_corpus.py` prints the current draft count and verse-line total.

## Order of work

1. **Translation drafts in canonical order.** Continue Genesis from chapter 12 to 50. Then fill the gaps in canonical order: Leviticus through Malachi (Job is done), John through Revelation (Jude is done), then the Deuterocanon. Exodus, Job, and the Synoptic Gospels are already drafted and are not redone. A chapter counts as drafted only when it meets the standard below.
2. **Study-layer extensions,** alongside the drafting:
   - Septuagint Greek for the Hebrew Bible. Brenton's text is already pinned, but it needs a chapter-and-verse map where the Greek numbering differs (Psalms, Jeremiah, parts of Exodus, Kings, and Proverbs).
   - Morphology and lemmas from OSHB (CC BY 4.0) and MorphGNT (CC BY-SA 3.0), then an interlinear view.
   - Free original-language editions for 2 Esdras and Psalm 151.
   - An open cross-reference dataset for the Deuterocanon.
3. **Book-length commentaries** on the *Jude, Unfolded* model: original text first, ten-witness manuscript evidence where available, every free translation in parity, every cited text printed. Short books with a clear free-source base come first (Philemon, 2–3 John, Obadiah, Ruth). Each lives under `commentary/<book>/` and links from the reader as Jude does.
4. **Review.** Drafts stay labeled AI-assisted until the review stages in the [translation workflow](README.md#review-stages) are recorded with evidence. The registry refuses a review-state change without that evidence.

## The standard for every drafted chapter

Each chapter must satisfy both projects' rules:

1. **Source:** translated from the pinned original-language text (WLC/OSHB, SBLGNT, or, for the Deuterocanon, Brenton's Greek), never from an English version. The [study layer](../study/README.md) shows the exact source text for each chapter.
2. **Five sections:** Word-for-Word, Clear & Faithful, and Everyday English, all with the source's verse labels, plus Crossings & Lexical Notes and Supplemental Texts & Allusions.
3. **Notes from evidence:** lexical and text-critical notes state only what the cited sources show. Interpretations are labeled as interpretations, competing views are given fairly, and nothing is invented (the integrity rules of the [commentary brief](../../commentary/jude-unfolded/project-brief.md), §8).
4. **Every alluded text printed in full,** original language first: list the allusions in Supplemental Texts & Allusions and run `tools/fill_allusions.py`.
5. **Free sources only:** public domain, CC0, CC BY, or CC BY-SA. Nothing that needs permission is quoted (brief §2).
6. **WEB reference kept** byte-for-byte as "Reference Text (WEB Updated, Public Domain)."
7. **Registered:** `tools/register_draft.py` checks the verse labels against the pinned source and records the chapter with every review stage pending.

## Workflow for one chapter

```bash
# 0. once per machine: the commentary's free-source cache, used to print allusions
bash commentary/jude-unfolded/tools/fetch_sources.sh

# 1. read the source text
less study/ot/genesis/12.md

# 2. write the draft (header + five sections, no reference section) to a scratch file,
#    then put it in place, keeping the WEB base text as the reference section
python3 tools/new_draft.py ot/genesis/12.md /path/to/draft.md

# 3. print every alluded text in full
python3 -I tools/fill_allusions.py ot/genesis/12.md

# 4. check against the pinned source and register
python3 tools/register_draft.py --batch 2026-12-01-genesis-continuation ot/genesis/12.md

# 5. full checks and reader build
python3 tools/check_corpus.py && python3 -m unittest discover -s tests && python3 build_reader.py
```

Update the counts in [the translation workflow](README.md), the [README](../../README.md), and [corpus provenance](../CORPUS_PROVENANCE.md) when a batch is published.

# Open Copyleft Bible

A fresh, original-language translation of the Bible into English, released under a **copyleft** license (**CC BY-SA 4.0**) in the spirit of [opensourcebible.org](https://www.opensourcebible.org/).

**[Read the Bible online](https://danielwjohnston.github.io/bible/)**

GitHub Pages publishes the self-contained reader from `main`. Every push runs the corpus checks, draft-status tests, and reader build before deployment; the same workflow can be rerun manually from [Actions](https://github.com/danielwjohnston/bible/actions/workflows/pages.yml). The published site contains the built reader as `index.html` and the *Jude, Unfolded* commentary (HTML, EPUB, PDF, DOCX) under `commentary/jude-unfolded/`. No publishing branch is used. To read offline, save the page or use `dist/open-copyleft-bible.html` from this repository.

## Current Corpus Status

The reader contains the complete published base: **84 book entries and 1,392 content records** (1,391 chapters plus the Sirach prologue). It now distinguishes six existing multi-register chapters, **156 AI-assisted translation drafts**, and 1,230 provisional public-domain records. Every record also has a generated [study layer](docs/study/README.md): the Hebrew, Aramaic, or Greek original (1,375 records) and 341,422 linked cross-references (all 66 books). In the reader, **Original Language** shows the source text of any chapter. Draft publication is not certification of linguistic review or protectable human authorship.

The drafts cover Genesis 7–11, Exodus, Job, Matthew, Mark, Luke, and Jude. Jude is also printed as Appendix H of the book-length commentary *[Jude, Unfolded](commentary/jude-unfolded/README.md)*, which lives in this repository. The commentary's tools generate the chapter's allusion panels from free sources, original language first. See [the Jude chapter and the commentary](docs/translation/README.md#jude-and-jude-unfolded). Their previous WEB Updated text remains available through **WEB Reference (PD)**, alongside the three draft registers. See the [translation/review workflow](docs/translation/README.md), [pinned batch registry](docs/translation/backfill.json), and [corpus provenance](docs/CORPUS_PROVENANCE.md). The full study taxonomy remains the long-term vision while original-language drafting and editorial review continue.

## Core Design

1. **Canonical Order:** Translated sequentially from Genesis through Revelation.
2. **Self-Contained & Multi-Register:** Every passage is presented without needing external cross-references, serving every reading and study modality:
   - **Word-for-Word:** Preserves original Hebrew, Aramaic, and Greek syntax, particles, and idioms for deep lexical and grammatical study.
   - **Clear & Faithful:** Bridges word-for-word accuracy with natural contemporary English for careful reading, teaching, and memorization.
   - **Everyday English:** Natural, conversational English for accessible, devotional, and narrative-flow reading.
   - **Crossings & Lexical Notes:** Full semantic range, root meanings, wordplays, and alternative renderings for key terms.
   - **Supplemental Texts & Allusions:** Quoted or alluded-to passages ("it is written", echoes, and parallel texts) included inline.
3. **Offline-First Reader:** Compiled into a single-file, zero-dependency HTML reader (`dist/open-copyleft-bible.html`).
4. **Copyleft (CC BY-SA 4.0):** Free to read, print, quote, remix, and build upon—even commercially—provided all derivative works remain under **CC BY-SA 4.0**.

## Source Texts

- **Old Testament (Hebrew & Aramaic):** Westminster Leningrad Codex (WLC), via the Open Scriptures Hebrew Bible (OSHB), pinned by commit.
- **New Testament (Koine Greek):** SBL Greek New Testament (SBLGNT), pinned by commit. Nestle 1904 comparisons appear in some draft notes.
- **Deuterocanon / Apocrypha (Greek):** Brenton's Septuagint (public domain), pinned by checksum, in the study layers.
- **Cross-references:** OpenBible.info (CC BY), pinned by checksum.
- **Commentary sources:** eighteen free English translations, ten early manuscripts (INTF NTVMR transcriptions, CC BY 4.0), public-domain commentaries, and Charles's 1 Enoch. See the [*Jude, Unfolded* source ledger](commentary/jude-unfolded/research/source-ledger.md).

The [translation plan](docs/translation/PLAN.md) gives the order of work and the standard every drafted chapter must meet.

## Repository Structure

```text
bible/
├── LICENSE, README.md, CONTRIBUTING.md
├── build_reader.py              # single-file offline reader builder (translation + study layers + commentary links)
├── dist/open-copyleft-bible.html
├── ot/ nt/ apocrypha/           # one Markdown file per chapter (drafts, multi-register, or WEB base)
├── study/                       # generated: original-language text and cross-references for every record
├── commentary/
│   └── jude-unfolded/           # Jude, Unfolded: chapters, appendices, research, tools, manuscript, exports
├── tools/
│   ├── check_corpus.py          # corpus, registry, and reference-text integrity
│   ├── register_draft.py        # verify a draft against its pinned source and record it
│   ├── new_draft.py             # promote a base chapter to a draft, keeping the WEB reference
│   ├── fill_allusions.py        # print every alluded text in full, original language first
│   └── build_study.py           # regenerate the study layers from pinned sources
├── tests/
├── docs/                        # vision, taxonomy, requirements, roadmap, translation plan, study layers, provenance
└── .github/workflows/
    ├── pages.yml                # checks, build, publish reader + commentary to GitHub Pages
    └── sources.yml              # weekly re-verification of every pinned source and generated layer
```

`danielwjohnston/the-word`, which held *Jude, Unfolded*, was merged here with its full history on 1 December 2026.

## Long-Term Scripture Study Vision

The translation and offline reader are the foundation of a comprehensive, extensible Scripture study platform. The long-term requirement includes the full preceding **82-category study taxonomy**, every listed method, and meaningful combinations of modalities, methods, frameworks, lenses, representations, objectives, participation, evaluation, and practical application.

Start with the [product documentation](docs/README.md), including the [vision](docs/VISION.md), [complete supplied taxonomy and source status](docs/STUDY_TAXONOMY.md), [coverage register](docs/TAXONOMY_COVERAGE.md), [detailed requirements](docs/REQUIREMENTS.md), [prototype capability traceability](docs/PROTOTYPES.md), and [roadmap](docs/ROADMAP.md). These describe intended capabilities; they are not claims that the complete platform is implemented. The supplied reconstruction contains all 82 categories and 4,588 category-list entries, plus composition tools and supporting material. All 743 available original-excerpt entries match; the remainder has not been independently checked against a direct original transcript.

The existing **CC BY-SA 4.0** corpus commitment remains in place. Public-domain inputs do not themselves create reciprocal obligations; the license applies to covered rights and adaptations under its actual terms. Source editions, annotations, original translation, study materials, software, and third-party assets need distinct provenance and rights records. See [corpus and licensing](docs/CORPUS_AND_LICENSING.md) and [unresolved decisions](docs/DECISIONS.md). The three personal HTML prototypes are documented by capability and have not been uploaded.

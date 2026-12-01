# Study layers

Every content record in the reader has a generated study file in [`study/`](../../study), named like its chapter (`study/ot/genesis/01.md`). Each record has up to two layers:

| Layer | Coverage | Source (pinned in [`sources.json`](sources.json)) | Rights |
|---|---|---|---|
| **Original Text** | All 929 Old Testament chapters, all 260 New Testament chapters, and every Deuterocanon / Apocrypha record except 2 Esdras and Psalm 151 | Hebrew and Aramaic: Westminster Leningrad Codex via the Open Scriptures Hebrew Bible. Greek NT: SBL Greek New Testament. Greek Deuterocanon: Brenton's Septuagint | WLC Public Domain (OSHB data CC BY 4.0); SBLGNT CC BY 4.0; Brenton Public Domain |
| **Cross-References** | All 66 books of the Protestant canon: 341,422 references, every one with at least one net vote | OpenBible.info cross-reference data | CC BY |

In the reader, **Original Language** shows the original text of any chapter, whether its English is a draft, an earlier multi-register chapter, or the provisional public-domain base. Hebrew is shown right to left. The **Cross-References** panel under each chapter lists each verse's references, most-voted first, and each one links to its chapter.

## How the layers are made

`python3 tools/build_study.py` regenerates every study file. It never needs hand editing, and the files say so.

- **Pinning:** sources with commits (OSHB, SBLGNT) are fetched at fixed commits and checked against SHA-256 checksums. Downloads without versions (Brenton from eBible.org, OpenBible.info) are pinned by checksum in `sources.json`. If either changes upstream, the build stops. A person then reviews the change and reruns with `--update-pins`. The weekly [source workflow](../../.github/workflows/sources.yml) re-downloads everything, regenerates the layers, and fails if anything differs from what is committed.
- **Hebrew text:** consonants, vowels, maqaf, and sof pasuq are kept. Cantillation marks, meteg, and paseq are removed for readability, as in *Jude, Unfolded*. Verse numbers are mapped to English numbering with OSHB's `VerseMap.xml`, so each Hebrew verse appears in the chapter where English Bibles have it. Where the Hebrew Bible numbers a verse differently, its Hebrew chapter and verse follow in brackets. If two Hebrew verses fall within one English verse, as when a psalm's superscription is the Hebrew verse 1, they are printed together. VerseMap's seven half-verse entries are placed in the verse they mostly belong to; the half-verse boundary itself is not marked.
- **Greek New Testament:** the SBLGNT text with its apparatus signs removed.
- **Greek Deuterocanon:** Brenton's text keeps Brenton's chapter and verse labels, including lettered labels such as `72a`, which can differ from the English reference text. Brenton prints Sirach's prologue as 1:1–1g, so it is shown with the prologue record and chapter 1 begins at his 1:1h. The Prayer of Azariah and the Song of the Three are Brenton's Daniel 3:24–90.
- **Cross-references:** OpenBible.info's data is crowd-sourced and voted. It shows connections that readers have found useful, not scholarly consensus. It covers only the 66-book canon, so Deuterocanon records have no cross-reference layer.

## Not yet covered

- **Original language of 2 Esdras and Psalm 151:** no free edition is pinned. 2 Esdras survives complete in Latin and other versions rather than Greek, and the Brenton edition used here does not include Psalm 151. Their study files record this.
- **Septuagint for the Hebrew Bible:** Brenton's Greek covers the Old Testament too. But its chapter and verse numbering differs from the Hebrew in several books (notably Psalms and Jeremiah), so it needs a mapping before it can be shown verse by verse. It is on the [translation plan](../translation/PLAN.md).
- **Morphology, lemmas, and interlinear alignment:** OSHB and MorphGNT provide these under CC BY and CC BY-SA. They are not yet part of the layers.

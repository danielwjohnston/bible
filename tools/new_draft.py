#!/usr/bin/env python3
"""Turn a provisional public-domain chapter into a translation draft.

Takes a chapter that is still on the provisional base layer and a file holding the new draft:
the header lines and the five required sections (Word-for-Word, Clear & Faithful, Everyday
English, Crossings & Lexical Notes, Supplemental Texts & Allusions), without a reference section.
It writes the chapter with the existing WEB Updated base text kept unchanged, byte for byte, as
"Reference Text (WEB Updated, Public Domain)", as CONTRIBUTING.md requires.

Then print the allusions (tools/fill_allusions.py) and register the draft (tools/register_draft.py).

Usage: python3 tools/new_draft.py CHAPTER_PATH DRAFT_BODY_FILE
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'Base Text (Interim — WEB Updated, Public Domain)'
REFERENCE = 'Reference Text (WEB Updated, Public Domain)'
REQUIRED = ('Word-for-Word', 'Clear & Faithful', 'Everyday English', 'Crossings & Lexical Notes',
            'Supplemental Texts & Allusions')


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    chapter, draft = ROOT / sys.argv[1], Path(sys.argv[2])
    old = chapter.read_text(encoding='utf-8')
    if f'## {BASE}' not in old:
        raise SystemExit(f'{sys.argv[1]} is not a provisional base chapter (no "{BASE}" section).')
    reference = old.split(f'## {BASE}', 1)[1].strip()
    body = draft.read_text(encoding='utf-8').rstrip()
    if 'Translation status: draft' not in body.split('\n## ', 1)[0]:
        raise SystemExit('The draft header must say "Translation status: draft".')
    names = re.findall(r'^## (.+)$', body, re.M)
    if tuple(names) != REQUIRED:
        raise SystemExit(f'The draft must have exactly these sections, in order: {REQUIRED}; found {names}')
    title = re.match(r'^# (.+)$', old, re.M).group(1)
    if not body.startswith(f'# {title}\n'):
        raise SystemExit(f'The draft must start with "# {title}".')
    chapter.write_text(f'{body}\n\n---\n\n## {REFERENCE}\n\n{reference}\n', encoding='utf-8')
    print(f'{sys.argv[1]}: draft written; reference text kept from the base layer')


if __name__ == '__main__':
    main()

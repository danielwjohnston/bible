#!/usr/bin/env python3
"""Print in full every text a chapter quotes or alludes to, original language first.

The translator writes the "Supplemental Texts & Allusions" section of a draft as a list of
allusions, one line each:

    - **Gen 1:26–28** (v. 1): humankind made in God's image and blessed to be fruitful.

This tool keeps those lines and, under each one, prints the passage from the same free sources
as Jude, Unfolded (commentary/jude-unfolded): Hebrew or Aramaic from the Westminster Leningrad
Codex, Greek from the SBLGNT or Brenton's Septuagint, then the BSB and WEB (all public domain or
CC BY), and Charles's 1 Enoch. That meets the commentary's rule that every cited text is shown
in full. Anything already printed under an allusion line is replaced, so the tool can be rerun.
It needs the commentary's source cache (bash commentary/jude-unfolded/tools/fetch_sources.sh).

Book names use the commentary's abbreviations (Gen, Exod, Ps, Isa, Matt, Rom, 1 Pet, Sir, Wis,
1 Enoch ...). After filling, run tools/register_draft.py on the chapter.

Usage: python3 -I tools/fill_allusions.py PATH [PATH ...]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'commentary/jude-unfolded/tools'))
import make_texts as mt  # noqa: E402
import sources  # noqa: E402
from make_ocb import flat  # noqa: E402  (reader-format rendering of a passage)
sys.path.insert(0, str(ROOT / 'tools'))
import register_draft as rd  # noqa: E402

# The commentary's Hebrew lookup covers only the books it cites and a short list of numbering
# differences. For any chapter, use all 39 books from the pinned WLC and OSHB VerseMap.xml.
USFM_TO_OSIS = dict(zip(
    'GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN '
    'HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL'.split(), rd.OT_FILES.values()))


def _use_pinned_wlc():
    sources.WLC.update(USFM_TO_OSIS)
    for osis in USFM_TO_OSIS.values():   # put the pinned WLC books where the commentary's reader looks
        target = Path(sources.C) / 'wlc' / f'{osis}.xml'
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(rd.fetch(rd.OSHB['upstream'], rd.OSHB['commit'], f'wlc/{osis}.xml'))
    vmap = rd.fetch(rd.OSHB['upstream'], rd.OSHB['commit'], 'wlc/VerseMap.xml')
    eng_to_heb = {}
    for wlc, kjv in re.findall(rb'<verse wlc="([^"]+)" kjv="([^"]+)"', vmap):
        eng_to_heb.setdefault(kjv.decode().split('!')[0], wlc.decode().split('!')[0])

    def heb_ref(code, ch, v):
        mapped = eng_to_heb.get(f'{USFM_TO_OSIS.get(code, code)}.{ch}.{v}')
        if not mapped:
            return ch, v
        _, c, vv = mapped.split('.')
        return int(c), int(vv)
    sources.heb_ref = heb_ref


_use_pinned_wlc()

SECTION = 'Supplemental Texts & Allusions'
MARKER = ('Every text listed is printed in full, original language first: Hebrew or Aramaic from the Westminster '
          'Leningrad Codex (Public Domain), Greek from the SBL Greek New Testament (CC BY 4.0) or the Septuagint as '
          'printed by Brenton (Public Domain), then the Berean Standard Bible and the World English Bible (both '
          'Public Domain); 1 Enoch in R. H. Charles\'s translation (1917, Public Domain). Texts printed by '
          'tools/fill_allusions.py.')
SPEC = re.compile(r'^- \*\*(.+?)\*\* \((.+?)\): (.+)$')


def passage_lines(ref):
    m = mt.REF.fullmatch(ref.strip())
    if not m:
        raise SystemExit(f'Cannot read reference "{ref}". Use the commentary abbreviations, e.g. "Gen 1:26–28".')
    items = mt.parse_match(m.group(1), m.group(2))
    if not items or any(i[0] == 'RANGE' for i in items):
        raise SystemExit(f'Reference too long or unreadable: "{ref}". Cite at most a few chapters per line.')
    merged = {}
    for code, ch, vs in items:
        merged.setdefault((code, ch), set()).update(vs or ())
    out = []
    for (code, ch), vs in merged.items():
        vs = tuple(sorted(vs)) or None
        body = mt.entry_body(code, ch, vs)
        if any('(text not available)' in line for line in body):
            raise SystemExit(f'No text available for "{ref}"; check the source cache.')
        if len(merged) > 1:
            out.append(f'*{mt.label_runs(code, ch, vs)}*')
        out += flat(body)
    return out


def fill(text):
    parts = re.split(r'^(## .+)$', text, flags=re.M)
    for i in range(1, len(parts), 2):
        if parts[i].strip() != f'## {SECTION}':
            continue
        body = parts[i + 1]
        tail = ''
        m = re.search(r'\n---\s*$', body)
        if m:
            body, tail = body[:m.start()], '\n\n---\n\n'
        specs = [ln for ln in body.splitlines() if SPEC.match(ln.strip())]
        if not specs:
            raise SystemExit(f'No allusion lines found in "{SECTION}".')
        lines = [MARKER, '']
        for spec in specs:
            lines.append(spec.strip())
            lines += passage_lines(SPEC.match(spec.strip()).group(1))
            lines.append('')
        parts[i + 1] = '\n\n' + '\n'.join(lines).rstrip() + '\n' + (tail or '\n')
        return ''.join(parts), len(specs)
    raise SystemExit(f'No "{SECTION}" section.')


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for rel in sys.argv[1:]:
        path = ROOT / rel
        text, n = fill(path.read_text(encoding='utf-8'))
        path.write_text(text, encoding='utf-8')
        print(f'{rel}: {n} allusions printed in full')


if __name__ == '__main__':
    main()

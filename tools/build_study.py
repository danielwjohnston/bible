#!/usr/bin/env python3
"""Generate the study layers: one file per chapter under study/, from pinned free sources.

Each study file (study/<testament>/<book>/<chapter>.md) can hold:
  * Original Text: the Hebrew/Aramaic of the Westminster Leningrad Codex (OSHB, Public Domain),
    with English/KJV verse numbering mapped through OSHB VerseMap.xml; the Greek of the SBL Greek
    New Testament (CC BY 4.0), with its apparatus signs removed; or, for the Deuterocanon /
    Apocrypha, the Greek of Brenton's Septuagint (Public Domain), with its own numbering.
  * Cross-References: every OpenBible.info cross-reference (CC BY) with at least one net vote,
    for each verse, most-voted first.
Every source is pinned in docs/study/sources.json by commit and/or SHA-256 checksum; the build
fails if a downloaded file differs. Files are generated: do not edit them by hand.

Usage: python3 tools/build_study.py [--update-pins]
  --update-pins  accept new checksums for the unversioned downloads (Brenton, OpenBible.info)
                 and record them, after a person has decided to move to the new data.
"""
import hashlib, io, json, re, sys, urllib.request, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import register_draft as rd  # noqa: E402  (pinned-source fetching and book tables)

PINS = ROOT / 'docs/study/sources.json'
OUT = ROOT / 'study'
reader = rd.reader

OSIS_OT = rd.OT_FILES            # slug -> OSHB/OSIS book code
OSIS_NT = rd.NT_FILES            # slug -> SBLGNT file name (== OSIS code except where noted)
# Deuterocanon / Apocrypha: slug -> (Brenton USFM code, note on numbering or coverage)
APOC = {
    'tobit': ('TOB', None), 'judith': ('JDT', None),
    'esther-greek': ('ESG', 'Brenton prints Greek Esther with the additions in place; his chapter and verse numbers are used.'),
    'wisdom-of-solomon': ('WIS', None), 'sirach': ('SIR', None), 'baruch': ('BAR', None),
    'letter-of-jeremiah': ('LJE', None), 'susanna': ('SUS', None), 'bel-and-the-dragon': ('BEL', None),
    '1-maccabees': ('1MA', None), '2-maccabees': ('2MA', None), '1-esdras': ('1ES', None),
    'prayer-of-manasseh': ('MAN', None), '3-maccabees': ('3MA', None), '4-maccabees': ('4MA', None),
    'prayer-of-azariah': ('DAG', 'In the Greek Daniel the Prayer of Azariah and the Song of the Three stand within chapter 3; Brenton\'s Daniel 3:24–90 is printed with his verse numbers.'),
}
NO_ORIGINAL = {'2-esdras': '2 Esdras survives complete in Latin and other versions, not in Greek; no free original-language edition is pinned yet.',
               'psalm-151': 'Brenton\'s Greek edition used here does not include Psalm 151; no free original-language edition is pinned yet.'}

BOOK_BY_OSIS = {**{v: ('ot', k) for k, v in OSIS_OT.items()}, **{v: ('nt', k) for k, v in OSIS_NT.items()}}
ABBR = {code: code for code in BOOK_BY_OSIS}   # display abbreviation = OSIS code (e.g. "Isa 37:16")


def get(url, pin_key, pins, update):
    """Download an unversioned file once into .cache/sources/, checking or recording its checksum."""
    local = ROOT / '.cache/sources/unversioned' / url.rsplit('/', 1)[1]
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={'User-Agent': 'open-copyleft-bible-tools'})
        with urllib.request.urlopen(req, timeout=120) as r:
            local.write_bytes(r.read())
    data = local.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if pins[pin_key].get('sha256') != digest:
        if not update:
            raise SystemExit(f'{url} has changed (sha256 {digest}). Review it, then rerun with --update-pins.')
        pins[pin_key]['sha256'] = digest
    return data


CANT = re.compile('[\u0591-\u05af\u05bd\u05c0]')   # cantillation marks, meteg, and paseq; vowels and sof pasuq stay
def wlc_book(code, vmap):
    rec = {'upstream': rd.OSHB['upstream'], 'commit': rd.OSHB['commit']}
    t = rd.fetch(rec['upstream'], rec['commit'], f'wlc/{code}.xml').decode('utf-8')
    out = {}
    for m in re.finditer(r'<verse osisID="([^"]+)">(.*?)</verse>', t, re.S):
        body = re.sub(r'<note.*?</note>', '', m.group(2), flags=re.S)
        body = body.replace('<seg type="x-maqqef">־</seg>', '־')
        body = re.sub(r'<seg type="x-sof-pasuq">׃</seg>', '׃', body)
        body = re.sub(r'<seg[^>]*>.*?</seg>', '', body)
        words = re.sub(r'<[^>]+>', ' ', body).replace('/', '')
        words = re.sub(r'\s*־\s*', '־', words)
        words = re.sub(r'\s+׃', '׃', words)
        words = CANT.sub('', re.sub(r'\s+', ' ', words).strip())
        kjv = vmap.get(m.group(1), m.group(1))
        _, c, v = kjv.split('!')[0].split('.')   # "!a"/"!b" marks half of a verse in VerseMap's partial entries
        heb = m.group(1).split('.', 1)[1].replace('.', ':')
        out.setdefault(int(c), []).append((int(v), words, None if kjv == m.group(1) else heb))
    merged = {}
    for c, verses in out.items():   # two Hebrew verses that fall in one English verse are printed together
        by_v = {}
        for v, words, heb in verses:
            if v in by_v:
                w0, h0 = by_v[v]
                by_v[v] = (w0 + ' ' + words, ', '.join(x for x in (h0 or f'{c}:{v}', heb or f'{c}:{v}') if x))
            else:
                by_v[v] = (words, heb)
        merged[c] = [(v, w, h) for v, (w, h) in sorted(by_v.items())]
    return merged


def sblgnt_book(name):
    t = rd.fetch(rd.SBLGNT['upstream'], rd.SBLGNT['commit'], f'data/sblgnt/text/{name}.txt').decode('utf-8')
    out = {}
    for c, v, text in re.findall(r'^\S+ (\d+):(\d+)\t(.*)$', t, re.M):
        out.setdefault(int(c), []).append((int(v), re.sub('[⸀⸁⸂⸃⸄⸅]', '', text).strip(), None))
    return out


def usfm_book(zdata, code):
    z = zipfile.ZipFile(io.BytesIO(zdata))
    names = [n for n in z.namelist() if n.endswith('.usfm') and re.search(rf'\d\d-{code}', n)]
    if not names:
        return {}
    t = z.read(names[0]).decode('utf-8-sig')
    out, ch, cur = {}, 0, None
    def clean(s):
        s = re.sub(r'\\f .*?\\f\*', '', s); s = re.sub(r'\\x .*?\\x\*', '', s)
        s = re.sub(r'\\\+?w ([^|\\]*?)(\|[^\\]*?)?\\\+?w\*', r'\1', s)
        s = re.sub(r'\\\+?[a-z]+\d?\*?\s?', ' ', s)
        return re.sub(r'\s+', ' ', s).strip()
    for line in t.split('\n'):
        m = re.match(r'\\c (\d+)', line)
        if m:
            ch = int(m.group(1)); cur = None; continue
        if re.match(r'\\(s|ms|mr|d|r|h|toc|mt|id|ide|rem|cl|is|ip|imt)\d?\b', line):
            continue
        parts = re.split(r'\\v (\d+[a-z]?)\s', line)
        if len(parts) == 1:
            if cur and line.strip():
                cur[1] = (cur[1] + ' ' + clean(line)).strip()
            continue
        if cur and clean(parts[0]):
            cur[1] = (cur[1] + ' ' + clean(parts[0])).strip()
        for i in range(1, len(parts), 2):
            cur = [parts[i], clean(parts[i + 1])]   # keep Brenton's lettered labels (1a, 72b)
            out.setdefault(ch, []).append(cur)
    return {c: [(v, t, None) for v, t in vs if t] for c, vs in out.items()}


def osis_label(osis):
    book, c, v = osis.split('.')
    return book, int(c), int(v)


def fmt_ref(target):
    a, _, b = target.partition('-')
    bk, c, v = osis_label(a)
    s = f'{ABBR.get(bk, bk)} {c}:{v}'
    if b:
        bk2, c2, v2 = osis_label(b)
        s += f'–{v2}' if (bk2, c2) == (bk, c) else (f'–{c2}:{v2}' if bk2 == bk else f'–{ABBR.get(bk2, bk2)} {c2}:{v2}')
    return s


def cross_refs(data):
    text = zipfile.ZipFile(io.BytesIO(data)).read('cross_references.txt').decode('utf-8')
    lines = text.splitlines()
    header = lines[0]
    refs = {}
    for line in lines[1:]:
        src, dst, votes = line.split('\t')
        if int(votes) < 1:
            continue
        bk, c, v = osis_label(src.split('-')[0])
        refs.setdefault((bk, c), {}).setdefault(v, []).append((int(votes), dst))
    return header, refs


def write_layer(path, title, provenance, original, orig_heading, xrefs, notes):
    lines = [f'# {title} — Study Layers', '', f'*{provenance}*', '']
    for n in notes:
        lines += [f'*{n}*', '']
    if original:
        lines += ['---', '', f'## {orig_heading}', '']
        for v, t, heb in original:
            lines.append(f'**{v}** {t}' + (f' *[Hebrew {heb}]*' if heb else ''))
        lines.append('')
    if xrefs:
        lines += ['---', '', '## Cross-References (OpenBible.info, CC BY)', '']
        for v in sorted(xrefs):
            ordered = [fmt_ref(d) for _, d in sorted(xrefs[v], key=lambda x: (-x[0], x[1]))]
            lines.append(f'**{v}** ' + '; '.join(ordered))
        lines.append('')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(lines), encoding='utf-8')


def main():
    update = '--update-pins' in sys.argv
    pins = json.loads(PINS.read_text(encoding='utf-8'))
    vmap_bytes = rd.fetch(rd.OSHB['upstream'], rd.OSHB['commit'], 'wlc/VerseMap.xml')
    assert hashlib.sha256(vmap_bytes).hexdigest() == rd.OSHB['verse_map_sha256']
    vmap = {v.get('wlc'): v.get('kjv') for v in ET.fromstring(vmap_bytes).iter() if v.tag.endswith('verse')}
    brenton = get(pins['brenton-greek']['url'], 'brenton-greek', pins, update)
    xheader, xrefs = cross_refs(get(pins['openbible-cross-references']['url'], 'openbible-cross-references', pins, update))
    pins['openbible-cross-references']['file_header'] = xheader
    written = 0
    stats = {'original_verses': 0, 'cross_references': 0}
    for ch in reader.collect_chapters():
        testament, slug, stem = ch['testament'], ch['book_slug'], ch['stem']
        notes, original, heading, xr = [], None, None, {}
        if testament == 'ot':
            code = OSIS_OT[slug]
            if code not in wlc_book_cache:
                wlc_book_cache[code] = wlc_book(code, vmap)
            book = wlc_book_cache[code]
            original = book.get(int(stem), [])
            aramaic = slug in ('daniel', 'ezra') and int(stem) in ({'daniel': range(2, 8), 'ezra': range(4, 7)}[slug])
            heading = ('Original Text (Hebrew and Aramaic' if aramaic else 'Original Text (Hebrew') + ', Westminster Leningrad Codex, Public Domain)'
            if any(h for _, _, h in original):
                notes.append('Verse numbers follow the English Bible. Where the Hebrew Bible numbers a verse differently, its Hebrew chapter and verse follow in brackets.')
            xr = xrefs.get((code, int(stem)), {})
        elif testament == 'nt':
            name = OSIS_NT[slug]
            if name not in sbl_cache:
                sbl_cache[name] = sblgnt_book(name)
            book = sbl_cache[name]
            original = book.get(int(stem), [])
            heading = 'Original Text (Greek, SBL Greek New Testament, CC BY 4.0)'
            notes.append('SBLGNT text copyright 2010 Society of Biblical Literature and Logos Bible Software, CC BY 4.0; apparatus signs are omitted here.')
            xr = xrefs.get((name, int(stem)), {})
        else:
            if slug in APOC:
                code, note = APOC[slug]
                if code not in lxx_cache:
                    lxx_cache[code] = usfm_book(brenton, code)
                book = lxx_cache[code]
                if slug == 'prayer-of-azariah':
                    original = [x for x in book.get(3, []) if 24 <= int(re.match(r'\d+', x[0]).group()) <= 90]
                elif slug == 'sirach' and stem in ('00', '01'):
                    # Brenton numbers the prologue as Sirach 1:1-1g; chapter 1 proper begins at his 1:1h.
                    first = book.get(1, [])
                    cut = next(i for i, x in enumerate(first) if x[0] == '1h')
                    original = first[:cut] if stem == '00' else first[cut:]
                    notes.append('Brenton prints the prologue as 1:1–1g and begins chapter 1 at 1:1h; his labels are kept.')
                else:
                    original = book.get(int(stem), [])
                heading = 'Original Text (Greek, Brenton\'s Septuagint, Public Domain)'
                if note:
                    notes.append(note)
                if original:
                    notes.append('Verse numbers are Brenton\'s and can differ from the English reference text.')
            elif slug in NO_ORIGINAL:
                notes.append(NO_ORIGINAL[slug])
        if not original and not xr:
            if slug not in NO_ORIGINAL:
                continue
        stats['original_verses'] += len(original or [])
        stats['cross_references'] += sum(len(x) for x in xr.values())
        title = ch['title']
        prov = 'Generated by tools/build_study.py from the pinned sources in docs/study/sources.json. Do not edit by hand.'
        write_layer(OUT / testament / slug / f'{stem}.md', title, prov, original, heading, xr, notes)
        written += 1
    PINS.write_text(json.dumps(pins, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({'study_files': written, **stats}))


wlc_book_cache, sbl_cache, lxx_cache = {}, {}, {}

if __name__ == '__main__':
    main()

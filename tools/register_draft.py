#!/usr/bin/env python3
"""Check a translation draft against its pinned source and record it in the batch registry.

For each chapter path given (for example ot/genesis/09.md), this tool:
  1. parses the chapter with the reader and requires `Translation status: draft`, all five
     required sections, and a retained `Reference Text (WEB Updated, Public Domain)` section;
  2. requires the three registers to carry the same numbered verse labels;
  3. downloads the pinned source file (OSHB/WLC Hebrew or SBLGNT Greek) into .cache/sources/,
     verifies its SHA-256 checksum, and requires the labels to equal the source's verse labels
     for that chapter (WLC labels are mapped to English numbering with OSHB VerseMap.xml);
  4. adds or updates the chapter's entry in docs/translation/backfill.json, with every review
     stage left `pending`.

It never marks a draft as reviewed: review-state changes need evidence and a separate decision.
Network access is needed only the first time a source file is fetched.

Usage: python3 tools/register_draft.py [--batch ID --origin TEXT] PATH [PATH ...]
"""
import argparse, hashlib, importlib.util, json, re, sys, urllib.request
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / 'docs/translation/backfill.json'
CACHE = ROOT / '.cache/sources'
REFERENCE = 'Reference Text (WEB Updated, Public Domain)'

spec = importlib.util.spec_from_file_location('bible_reader', ROOT / 'build_reader.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)

OSHB = {'upstream': 'https://github.com/openscriptures/morphhb', 'commit': 'db6c5c9b46b8f39346f10915ddb1a70dcd429901',
        'license': 'WLC base text: Public Domain; OSHB morphology/lemmas/VerseMap: CC BY 4.0',
        'attribution': 'Original work of the Open Scriptures Hebrew Bible available at https://github.com/openscriptures/morphhb (based on the Westminster Leningrad Codex, Public Domain).',
        'versification': 'English/KJV chapter and verse labels mapped from WLC with OSHB VerseMap.xml.',
        'verse_map_sha256': '6cd269ca3dccef2cb944b9d9dd8afc950f929dab53a534f1268d23affa983163'}
SBLGNT = {'upstream': 'https://github.com/Faithlife/SBLGNT', 'commit': 'd7f35adca9ec410e1d1499c63b4dd989d76c8d4d',
          'license': 'CC BY 4.0 (SPDX: CC-BY-4.0)',
          'attribution': 'SBL Greek New Testament (https://sblgnt.com), Copyright 2010 by the Society of Biblical Literature and Logos Bible Software, licensed under CC BY 4.0.',
          'versification': 'SBLGNT verse labels; omitted numbered verses are edition differences, not silently supplied translation.'}
ROLE = ('Pinned reference used for verse-identifier validation of drafts prepared from it; this record does not '
        'certify semantic accuracy. Independent semantic and human editorial reviews remain pending.')

OT_FILES = dict(zip([s for s, _ in reader.CANON_BOOKS['ot']], (
    'Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song '
    'Isa Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal').split()))
NT_FILES = dict(zip([s for s, _ in reader.CANON_BOOKS['nt']], (
    'Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas '
    '1Pet 2Pet 1John 2John 3John Jude Rev').split()))


def fetch(upstream, commit, path):
    """Return the bytes of a pinned upstream file, cached under .cache/sources/."""
    local = CACHE / commit[:12] / path
    if not local.exists():
        owner_repo = upstream.removeprefix('https://github.com/')
        url = f'https://raw.githubusercontent.com/{owner_repo}/{commit}/{path}'
        local.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'open-copyleft-bible-tools'}), timeout=60) as r:
            local.write_bytes(r.read())
    return local.read_bytes()


def source_for(testament, slug):
    """Return (source_id, source record) for a canonical book."""
    if testament == 'ot' and slug in OT_FILES:
        rec = dict(OSHB, path=f'wlc/{OT_FILES[slug]}.xml')
    elif testament == 'nt' and slug in NT_FILES:
        rec = dict(SBLGNT, path=f'data/sblgnt/text/{NT_FILES[slug]}.txt')
    else:
        raise SystemExit(f'No pinned original-language source is configured for {testament}/{slug}.')
    rec['sha256'] = hashlib.sha256(fetch(rec['upstream'], rec['commit'], rec['path'])).hexdigest()
    rec['role'] = ROLE
    return f'{testament}-{slug}', rec


def source_labels(rec, chapter):
    data = fetch(rec['upstream'], rec['commit'], rec['path'])
    if rec['sha256'] != hashlib.sha256(data).hexdigest():
        raise SystemExit(f"Checksum mismatch for {rec['path']}")
    if rec['path'].endswith('.txt'):   # SBLGNT: "Book C:V<TAB>text"
        return sorted({int(v) for c, v in re.findall(r'^\S+ (\d+):(\d+)\t', data.decode('utf-8'), re.M) if int(c) == chapter})
    vmap_bytes = fetch(rec['upstream'], rec['commit'], 'wlc/VerseMap.xml')
    if hashlib.sha256(vmap_bytes).hexdigest() != rec['verse_map_sha256']:
        raise SystemExit('Checksum mismatch for wlc/VerseMap.xml')
    vmap = {v.get('wlc'): v.get('kjv') for v in ET.fromstring(vmap_bytes).iter() if v.tag.endswith('verse')}
    labels = set()
    for osis in re.findall(rb'<verse osisID="([^"]+)"', data):
        kjv = vmap.get(osis.decode(), osis.decode())
        _, c, v = kjv.split('!')[0].split('.')   # "!a"/"!b" marks half of a verse in VerseMap's partial entries
        if int(c) == chapter:
            labels.add(int(v))
    return sorted(labels)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--batch', help='batch id for newly registered chapters')
    ap.add_argument('--origin', help='one-sentence description of the batch, required with a new --batch')
    args = ap.parse_args()
    reg = json.loads(REGISTRY.read_text(encoding='utf-8'))
    by_path = {c['path']: c for c in reg['chapters']}
    for rel in args.paths:
        path = ROOT / rel
        testament = path.parts[-3]
        ch = reader.parse_chapter(path, testament)
        if ch['status'] != 'translation-draft':
            raise SystemExit(f'{rel}: header must say "Translation status: draft".')
        missing = [s for s in (*reader.PHASE2_SECTIONS, REFERENCE) if not ch['sections'].get(s, '').strip()]
        if missing:
            raise SystemExit(f'{rel}: missing sections {missing}')
        regs = [[int(x) for x in re.findall(r'^\*\*(\d+)\*\*', ch['sections'][r], re.M)] for r in reader.PHASE2_SECTIONS[:3]]
        if not (regs[0] == regs[1] == regs[2]):
            raise SystemExit(f'{rel}: the three registers carry different verse labels')
        source_id, rec = source_for(testament, path.parent.name)
        if source_id in reg['sources']:
            rec = reg['sources'][source_id]
        else:
            reg['sources'][source_id] = rec
        expected = source_labels(rec, int(path.stem))
        if regs[0] != expected:
            raise SystemExit(f'{rel}: labels {regs[0]} do not match the pinned source {expected}')
        ref_labels = [int(x) for x in re.findall(r'^\*\*(\d+)\*\*', ch['sections'][REFERENCE], re.M)]
        item = by_path.get(rel) or {'path': rel}
        batch = item.get('batch_id') or args.batch
        if not batch:
            raise SystemExit(f'{rel}: new drafts need --batch')
        item.update({
            'status': 'translation-draft', 'source_id': source_id, 'numbered_verse_labels': expected,
            'edition_omissions_against_web_reference': sorted(set(ref_labels) - set(expected)),
            'reference_section': REFERENCE,
            'reference_body_sha256': hashlib.sha256(ch['sections'][REFERENCE].encode()).hexdigest(),
            'checks': {'five_required_sections': 'passed', 'three_register_identifiers': 'matched pinned reference',
                       'independent_semantic_review': 'pending', 'scholarly_note_review': 'pending',
                       'human_editorial_review': 'pending'},
            'batch_id': batch})
        if 'Texts printed by tools/fill_allusions.py.' in ch['sections']['Supplemental Texts & Allusions']:
            item.setdefault('generated_by', {'tool': 'tools/fill_allusions.py', 'sections': ['Supplemental Texts & Allusions']})
        if 'generated_by' in item:
            item['generated_by']['file_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        if rel not in by_path:
            reg['chapters'].append(item)
            by_path[rel] = item
        print(f'{rel}: {len(expected)} verses match {source_id}; registered in batch {batch}')
    for b in {c['batch_id'] for c in reg['chapters']}:
        count = sum(c['batch_id'] == b for c in reg['chapters'])
        rec = next((x for x in reg['batches'] if x['id'] == b), None)
        if rec is None:
            if not args.origin:
                raise SystemExit(f'New batch {b} needs --origin')
            reg['batches'].append({'id': b, 'chapters': count, 'origin': args.origin})
        else:
            rec['chapters'] = count
    REGISTRY.write_text(json.dumps(reg, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    sys.exit(main())

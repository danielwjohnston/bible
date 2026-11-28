#!/usr/bin/env python3
"""Build the shared Open Copyleft Bible chapter for Jude, and Appendix H from it.

The hand-written parts of open-copyleft-bible/jude-01.md (the three registers and the
Crossings & Lexical Notes) are left alone. This tool regenerates its "Supplemental Texts
& Allusions" section from the same free sources as section L of the chapters (WLC Hebrew,
SBLGNT Greek, Brenton's Septuagint, BSB and WEB English, Charles's 1 Enoch), so that every
text Jude quotes or alludes to is printed in full, original language first. It then writes
appendices/H-open-copyleft-bible.md, which carries the same chapter into the book.

The chapter file is kept byte-identical with nt/jude/01.md in the Open Copyleft Bible
repository (https://github.com/danielwjohnston/bible). Use --bible PATH to copy it there,
or --check PATH to fail if the two differ.

Usage: python3 -I tools/make_ocb.py [--bible PATH | --check PATH]
"""
import os, re, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import make_texts as mt  # noqa: E402

CHAPTER = os.path.join(ROOT, 'open-copyleft-bible', 'jude-01.md')
APPX = os.path.join(ROOT, 'appendices', 'H-open-copyleft-bible.md')
SUPP = 'Supplemental Texts & Allusions'

# Every text Jude quotes, cites, or alludes to, in the order of the verses of Jude.
# (book, references, verses of Jude, why it is printed)
ALLUSIONS = [
    ('Mark', '6:3', 'v. 1', 'James and Judas named among the brothers of Jesus'),
    ('Jas', '1:1', 'v. 1', 'James, too, calls himself a slave of God and of the Lord Jesus Christ'),
    ('Dan', '4:1', 'v. 2', 'the greeting "may peace be multiplied to you"'),
    ('1 Pet', '1:2', 'v. 2', 'the same greeting formula'),
    ('2 Pet', '1:2', 'v. 2', 'the same greeting formula'),
    ('1 Cor', '11:2, 23', 'v. 3', 'traditions "handed down"'),
    ('Gal', '2:4', 'v. 4', 'false brothers "secretly brought in"'),
    ('Gal', '3:1', 'v. 4', 'the other sense of "written beforehand": publicly portrayed'),
    ('2 Pet', '2:1–3', 'vv. 3–4', 'false teachers who deny the Master who bought them'),
    ('Exod', '14:30', 'v. 5', 'the LORD saved Israel out of Egypt'),
    ('Num', '14:11, 29', 'v. 5', 'the unbelieving generation dies in the wilderness'),
    ('1 Cor', '10:1–5, 9', 'v. 5', 'Paul places Christ in the wilderness story'),
    ('Gen', '6:1–4', 'v. 6', 'the sons of God and the daughters of men'),
    ('1 Enoch', '10:4–6, 11–12', 'v. 6', 'the Watchers bound in darkness until the great day of judgment'),
    ('2 Cor', '5:2', 'v. 6', 'the only other New Testament use of "dwelling" (οἰκητήριον)'),
    ('2 Pet', '2:4', 'v. 6', 'the angels kept in gloom for judgment'),
    ('Gen', '19:4–5, 24–25', 'v. 7', 'Sodom and Gomorrah'),
    ('Deut', '29:23', 'v. 7', 'Sodom and Gomorrah as a lasting warning'),
    ('2 Pet', '2:6', 'v. 7', 'the cities made an example'),
    ('Deut', '13:1–3', 'v. 8', 'the dreamer of dreams who leads people astray'),
    ('Acts', '2:17', 'v. 8', 'the same verb for dreaming, used of true dreams'),
    ('Eph', '1:21', 'v. 8', '"lordship" (κυριότης) as a heavenly rank'),
    ('Col', '1:16', 'v. 8', '"lordships" among the powers created through Christ'),
    ('Dan', '10:13, 21', 'v. 9', 'Michael, one of the chief princes'),
    ('Dan', '12:1', 'v. 9', 'Michael, the great prince'),
    ('Deut', '34:5–6', 'v. 9', 'the death and unknown burial place of Moses'),
    ('Zech', '3:1–4', 'vv. 9, 23', '"The LORD rebuke you"; a brand plucked from the fire; filthy garments'),
    ('Rev', '12:7', 'v. 9', 'Michael fights the dragon'),
    ('2 Pet', '2:10–12', 'vv. 8–10', 'the parallel to Jude 8–10'),
    ('Gen', '4:3–8', 'v. 11', 'the way of Cain'),
    ('1 John', '3:12', 'v. 11', 'Cain, who was of the evil one'),
    ('Num', '22:7', 'v. 11', 'Balaam and the fee for divination'),
    ('Num', '31:16', 'v. 11', 'Balaam\'s counsel at Peor'),
    ('Num', '16:1–3, 31–33', 'v. 11', 'the rebellion of Korah'),
    ('Num', '20:13', 'v. 11', 'the waters of Meribah, "water of contradiction" in the Greek'),
    ('2 Pet', '2:15', 'v. 11', 'the way of Balaam'),
    ('Ezek', '34:2', 'v. 12', 'shepherds who feed themselves'),
    ('Prov', '25:14', 'v. 12', 'clouds and wind without rain'),
    ('1 Cor', '11:20–21', 'v. 12', 'abuse at the Lord\'s supper'),
    ('2 Pet', '2:13, 17', 'vv. 12–13', 'spots and blemishes; waterless springs; the gloom of darkness'),
    ('Isa', '57:20', 'v. 13', 'the wicked like the tossing sea'),
    ('1 Enoch', '18:13–16', 'v. 13', 'the stars that did not keep their appointed times'),
    ('1 Enoch', '21:1–6', 'v. 13', 'the place of punishment of the stars'),
    ('Gen', '5:18–24', 'v. 14', 'Enoch, seventh from Adam, who walked with God'),
    ('1 Enoch', '60:8', 'v. 14', '"the seventh from Adam"'),
    ('1 Enoch', '1:9', 'vv. 14–15', 'the prophecy Jude quotes'),
    ('Deut', '33:2', 'v. 14', 'the LORD came with myriads of holy ones'),
    ('Zech', '14:5', 'v. 14', 'the LORD comes, and all the holy ones with him'),
    ('Exod', '16:7–8', 'v. 16', 'Israel\'s grumbling'),
    ('Num', '14:27', 'v. 16', 'the grumbling congregation'),
    ('Lev', '19:15', 'v. 16', 'no partiality in judgment'),
    ('Deut', '10:17', 'v. 16', 'God shows no partiality'),
    ('Dan', '11:36', 'v. 16', 'the king who speaks monstrous things'),
    ('2 Pet', '2:18', 'v. 16', 'swollen words of vanity'),
    ('2 Pet', '3:2–3', 'vv. 17–18', 'remember the apostles; scoffers in the last days'),
    ('Acts', '20:29–30', 'vv. 17–18', 'Paul\'s warning of wolves'),
    ('1 Tim', '4:1', 'v. 18', 'in later times some will depart from the faith'),
    ('2 Tim', '3:1–5', 'v. 18', 'the last days'),
    ('1 Cor', '2:14', 'v. 19', 'the natural (ψυχικός) person and the Spirit'),
    ('Eph', '6:18', 'v. 20', 'praying in the Spirit'),
    ('Col', '2:7', 'v. 20', 'built up in him, established in the faith'),
    ('Titus', '2:13', 'v. 21', 'waiting for the blessed hope'),
    ('Amos', '4:11', 'v. 23', 'a brand plucked from the burning'),
    ('Jas', '5:19–20', 'vv. 22–23', 'turning a sinner back'),
    ('Rom', '16:25–27', 'vv. 24–25', 'a parallel doxology: "to him who is able" and "only wise God"'),
    ('Eph', '5:27', 'v. 24', 'presented holy and blameless'),
    ('1 Tim', '1:17', 'v. 25', 'to the only God be honor and glory'),
]


def entries():
    """Yield (label, jude, why, markdown lines in the book's native format)."""
    for bk, nums, jude, why in ALLUSIONS:
        items = mt.parse_match(bk, nums)
        if not items or any(i[0] == 'RANGE' for i in items):
            raise SystemExit(f'Cannot parse reference: {bk} {nums}')
        merged = {}
        for code, ch, vs in items:   # one panel per chapter, e.g. 1 Enoch 10:4–6, 11–12
            merged.setdefault((code, ch), set()).update(vs or ())
        for (code, ch), vs in merged.items():
            vs = tuple(sorted(vs)) or None
            body = mt.entry_body(code, ch, vs)
            if any('(text not available)' in line for line in body) or not ''.join(body).strip():
                raise SystemExit(f'No text for {bk} {nums}')
            yield mt.label_runs(code, ch, vs), jude, why, body


def flat(body):
    """Reader format: one paragraph per label and text, no fenced divs."""
    out, label = [], None
    for line in body:
        s = line.strip()
        if not s or s.startswith(':::'):
            continue
        if s.startswith('*') and s.endswith('*') and not s.startswith('**'):
            label = s
            continue
        out.append(f'{label} {s}' if label else s)
        label = None
    return out


def supplemental_reader(ents):
    lines = ['Every text Jude quotes or alludes to is printed in full, original language first: Hebrew or Aramaic from the Westminster Leningrad Codex (Public Domain), Greek from the SBL Greek New Testament (CC BY 4.0) or the Septuagint as printed by Brenton (Public Domain), then the Berean Standard Bible and the World English Bible (both Public Domain). 1 Enoch survives complete only in Ge\'ez and is given in R. H. Charles\'s translation (1917, Public Domain). Generated by tools/make_ocb.py in Jude, Unfolded.', '']
    for label, jude, why, body in ents:
        lines.append(f'- **{label}** ({jude}): {why}.')
        lines += flat(body)
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def sections(text):
    parts = re.split(r'^## (.+)$', text, flags=re.M)
    return parts[0], [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]


def build_chapter():
    text = open(CHAPTER, encoding='utf-8').read()
    head, secs = sections(text)
    ents = list(entries())
    names = [n for n, _ in secs]
    if SUPP not in names or names[-1] != 'Reference Text (WEB Updated, Public Domain)':
        raise SystemExit('Unexpected section layout in ' + CHAPTER)
    out = head
    for name, body in secs:
        if name == SUPP:
            body = '\n\n' + supplemental_reader(ents) + '\n---\n\n'
        out += f'## {name}' + body
    out = out.rstrip('\n') + '\n'
    open(CHAPTER, 'w', encoding='utf-8').write(out)
    return out, ents


APPX_INTRO = """# Appendix H. Jude in the Open Copyleft Bible {.unnumbered}

This appendix prints the whole of Jude as it appears in the Open Copyleft Bible (https://github.com/danielwjohnston/bible), a copyleft translation of the Bible made from the original languages in three registers. The two projects share this one chapter. The same file is `nt/jude/01.md` in the Open Copyleft Bible and `open-copyleft-bible/jude-01.md` here, and `tools/make_ocb.py` checks that the two are identical.

The translation follows the project brief. It is made from the SBLGNT, and its notes on the text rest on the same ten manuscripts as section A of each chapter. Its notes and allusion panels use only free sources, and every text it alludes to is printed in full, original language first. It is **one free translation among many**. It is not a nineteenth translation added to section A, and it takes no precedence over the eighteen printed there. Like those translations, it is a witness to the meaning of the Greek, never a substitute for it. It is an AI-assisted draft: independent linguistic, scholarly-note, and human editorial reviews are pending.

"""


def build_appendix(chapter, ents):
    head, secs = sections(chapter)
    meta = [l.strip().strip('*').strip() for l in head.splitlines()
            if l.strip().startswith('*') and l.strip().endswith('*')]
    out = [APPX_INTRO.rstrip('\n'), '', '## H.0 Status and sources', '']
    for m in meta:
        out += [f'- {m}']
    out.append('')
    n = 0
    for name, body in secs:
        body = re.sub(r'\n+---\s*$', '', body.strip()).strip()
        if name == SUPP:
            n += 1
            out += [f'## H.{n} {name}', '', '<!-- BEGIN GENERATED ocb_allusions -->', '',
                    'Every text Jude quotes or alludes to, printed in full. The sources are the same as in section L of each chapter.', '']
            for label, jude, why, lines in ents:
                anchor = 'hl-apph-' + re.sub(r'[^a-z0-9]+', '-', label.lower()).strip('-')
                out += [f'### {label} {{#{anchor}}}', '', f'*{jude.capitalize()}: {why}.*', ''] + lines
            out += ['<!-- END GENERATED ocb_allusions -->', '']
            continue
        n += 1
        out += [f'## H.{n} {name}', '']
        if name.startswith('Reference Text'):
            out += ['<!-- BEGIN GENERATED ocb_reference -->', '',
                    'The Open Copyleft Bible keeps its earlier public-domain base text beside every draft, so that readers can compare. Here it is the World English Bible Updated (eBible.org `engwebu`), which follows the Byzantine Majority Text.', '',
                    ' '.join(l.strip() for l in body.splitlines() if l.strip()), '', '<!-- END GENERATED ocb_reference -->', '']
        elif re.match(r'\*\*1\*\*', body):
            out += [' '.join(l.strip() for l in body.splitlines() if l.strip()), '']
        else:
            out += [body, '']
    open(APPX, 'w', encoding='utf-8').write('\n'.join(out).rstrip('\n') + '\n')


def main():
    chapter, ents = build_chapter()
    build_appendix(chapter, ents)
    digest = hashlib.sha256(chapter.encode('utf-8')).hexdigest()
    print(f'open-copyleft-bible/jude-01.md: {len(ents)} allusion panels; sha256 {digest}')
    if '--bible' in sys.argv or '--check' in sys.argv:
        flag = '--bible' if '--bible' in sys.argv else '--check'
        target = sys.argv[sys.argv.index(flag) + 1]
        if flag == '--bible':
            open(target, 'w', encoding='utf-8').write(chapter)
            print('copied to', target)
        else:
            other = open(target, encoding='utf-8').read()
            if other != chapter:
                raise SystemExit(f'{target} differs from the shared chapter')
            print(target, 'is identical')


if __name__ == '__main__':
    main()

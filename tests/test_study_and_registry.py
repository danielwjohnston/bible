"""Offline tests for the study-layer generator, the draft registrar, and the reader's study data."""
import hashlib
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_study as bs  # noqa: E402
import register_draft as rd  # noqa: E402


def usfm_zip(code, text):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr(f'45-{code}grcbrent.usfm', text)
    return buf.getvalue()


class BrentonParsing(unittest.TestCase):
    def test_lettered_labels_and_continuation_lines_are_kept(self):
        data = usfm_zip('SIR', '\\id SIR\n\\c 1\n\\p\n\\v 1 πρῶτος\n\\v 1a δεύτερος\n\\q συνέχεια\n\\s1 ΤΙΤΛΟΣ\n\\v 2 τρίτος\n')
        book = bs.usfm_book(data, 'SIR')
        self.assertEqual([v for v, _, _ in book[1]], ['1', '1a', '2'])
        self.assertEqual(book[1][1][1], 'δεύτερος συνέχεια')

    def test_missing_book_gives_nothing(self):
        self.assertEqual(bs.usfm_book(usfm_zip('SIR', '\\c 1\n\\v 1 x\n'), 'TOB'), {})


WLC = ('<osis><verse osisID="Ps.3.1"><w>מִזְמוֹר</w></verse><verse osisID="Ps.3.2"><w>יְהוָה</w>'
       '<seg type="x-sof-pasuq">׃</seg></verse><verse osisID="Ps.3.3"><w>רַבִּים</w></verse></osis>')


class HebrewVersification(unittest.TestCase):
    def test_two_hebrew_verses_in_one_english_verse_are_printed_together(self):
        vmap = {'Ps.3.2': 'Ps.3.1', 'Ps.3.3': 'Ps.3.2'}
        with mock.patch.object(rd, 'fetch', return_value=WLC.encode()):
            book = bs.wlc_book('Ps', vmap)
        v1, v2 = book[3]
        self.assertEqual(v1[0], 1)
        self.assertEqual(v1[1], 'מִזְמוֹר יְהוָה׃')
        self.assertEqual(v1[2], '3:1, 3:2')
        self.assertEqual(v2, (2, 'רַבִּים', '3:3'))

    def test_half_verse_marks_are_stripped(self):
        vmap = {'Ps.3.3': 'Ps.3.2!b'}
        with mock.patch.object(rd, 'fetch', return_value=WLC.encode()):
            book = bs.wlc_book('Ps', vmap)
        self.assertEqual([v for v, _, _ in book[3]], [1, 2])


class RegistrarLabels(unittest.TestCase):
    def test_sblgnt_labels_for_one_chapter(self):
        text = 'Jude 1:1\tἸούδας\nJude 1:2\tἔλεος\nJude 2:1\tx\n'.encode()
        rec = dict(rd.SBLGNT, path='data/sblgnt/text/Jude.txt', sha256=hashlib.sha256(text).hexdigest())
        with mock.patch.object(rd, 'fetch', return_value=text):
            self.assertEqual(rd.source_labels(rec, 1), [1, 2])

    def test_checksum_mismatch_stops(self):
        rec = dict(rd.SBLGNT, path='data/sblgnt/text/Jude.txt', sha256='0' * 64)
        with mock.patch.object(rd, 'fetch', return_value=b'Jude 1:1\tx\n'):
            with self.assertRaises(SystemExit):
                rd.source_labels(rec, 1)


class ReaderStudyData(unittest.TestCase):
    def test_attach_study_reads_original_and_cross_references(self):
        reader = rd.reader
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'study' / 'nt' / 'jude' / '01.md'
            path.parent.mkdir(parents=True)
            path.write_text('# Jude 1 — Study Layers\n\n*Generated. Do not edit by hand.*\n\n*A note.*\n\n---\n\n'
                            '## Original Text (Greek, SBL Greek New Testament, CC BY 4.0)\n\n**1** Ἰούδας\n\n---\n\n'
                            '## Cross-References (OpenBible.info, CC BY)\n\n**1** Matt 13:55; Jas 1:1\n', encoding='utf-8')
            chapter = {'testament': 'nt', 'book_slug': 'jude', 'stem': '01'}
            with mock.patch.object(reader, 'ROOT', Path(temp)):
                reader.attach_study(chapter)
        study = chapter['study']
        self.assertEqual(study['notes'], ['A note.'])
        self.assertEqual(study['original'], '**1** Ἰούδας')
        self.assertEqual(study['xrefs'], '**1** Matt 13:55; Jas 1:1')
        self.assertEqual(reader.OSIS_TO_SLUG['Jas'], 'james')
        self.assertEqual(len(reader.OSIS_TO_SLUG), 66)


if __name__ == '__main__':
    unittest.main()

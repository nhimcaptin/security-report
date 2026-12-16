"""Run with Python, ReportLab and PyMuPDF from a checkout."""
import json
import tempfile
import unittest
from pathlib import Path
import sys
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from render import main, xss_summary


class XssTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / 'references/layout.md').read_text(
            encoding='utf8').split('~~~json')[1].split('~~~')[0])

    def render(self):
        with tempfile.TemporaryDirectory() as folder:
            src, dst = Path(folder)/'input.json', Path(folder)/'report.pdf'
            src.write_text(json.dumps(self.data), encoding='utf8')
            main(src, dst)
            with pymupdf.open(dst) as doc:
                return [p.get_text() for p in doc]

    def test_multiple_pages(self):
        self.data['xss'] = [[f'XSS-{n:03}', f'src/View{n%3}.tsx', n, 'MEDIUM',
                             'Manual, potential', 'Trust boundary unresolved',
                             'Use plain text. Verify literal rendering.'] for n in range(1, 61)]
        pages = [p for p in self.render() if 'XSS ID' in p]
        self.assertGreater(len(pages), 1)
        self.assertIn('Locations: 60 | Files: 3', pages[0])
        for row in self.data['xss']:
            self.assertEqual(''.join(pages).count(row[0]), 1)
        for page in pages:
            self.assertIn('MEDIUM', page)
            self.assertIn('Use plain text', page)

    def test_missing_evidence(self):
        del self.data['xss']
        self.assertNotIn('Cross-site scripting', ''.join(self.render()))
        self.data.update(xss=[], xss_note='Review completed with no reported matches.')
        self.data['summary'].append(['XSS', 'Reviewed', 'Manual', self.data['xss_note']])
        pages = self.render()
        self.assertIn(self.data['xss_note'], pages[0])
        self.assertNotIn('Cross-site scripting', ''.join(pages))

    def test_reject_invalid_rows(self):
        row = self.data['xss'][0]
        for rows in ([row, ['XSS-002', *row[1:]]], [row[:-1]], [[*row[:2], 0, *row[3:]]]):
            with self.assertRaises(ValueError):
                xss_summary({'xss': rows})


if __name__ == '__main__':
    unittest.main()

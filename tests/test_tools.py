import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import tool_setup as setup


class ToolTests(unittest.TestCase):
    def test_platforms(self):
        for system, cpu in [('Windows', 'AMD64'), ('Linux', 'x86_64'), ('Linux', 'aarch64'),
                            ('Darwin', 'x86_64'), ('Darwin', 'arm64')]:
            with patch.object(setup.platform, 'system', return_value=system), \
                    patch.object(setup.platform, 'machine', return_value=cpu):
                self.assertEqual(set(setup.releases(ROOT)), set(setup.REPOS))

    def test_corrupt_download_and_cache(self):
        item = dict(url='https://github.com/example', sha256=hashlib.sha256(b'good').hexdigest())
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp)
            target = cache / item['sha256']
            target.write_bytes(b'bad')
            response = io.BytesIO(b'bad')
            response.geturl = lambda: item['url']
            with patch.object(setup.urllib.request, 'urlopen', return_value=response):
                with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
                    setup.fetch(item, cache)
            target.write_bytes(b'good')
            with patch.object(setup.urllib.request, 'urlopen') as request:
                self.assertEqual(setup.fetch(item, cache), target)
                request.assert_not_called()

    def test_extract_only_tool_and_adjacent_dll(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            archive = folder / 'archive'
            exe = folder / 'opengrep.exe'
            with zipfile.ZipFile(archive, 'w') as z:
                for name in ['opengrep.exe', 'lib.dll', 'unexpected.exe', 'sub/bad.dll']:
                    z.writestr(name, b'test')
            setup.unpack(archive, 'opengrep.zip', exe)
            self.assertEqual({p.name for p in folder.iterdir()}, {'archive', 'lib.dll', 'opengrep.exe'})


if __name__ == '__main__':
    unittest.main()

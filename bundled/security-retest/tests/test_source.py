import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from source_check import compare,inventory,fingerprint


class SourceTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        self.file=self.root/'example.txt'
        self.file.write_bytes(b'original\n')
        self.git('init','-q')
        self.git('add','example.txt')
        self.commit()
        self.rev=self.git('rev-parse','HEAD')
        self.entry=dict(id='R1',path='example.txt',line=1,kind='XSS')

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.root,text=True).strip()

    def commit(self):
        self.git('-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','fixture')

    def check(self):
        return compare(self.root,self.rev,[self.entry],inventory(self.root))['R1']

    def test_dirty_same_head(self):
        self.assertTrue(self.check().startswith('UNCHANGED'))
        self.file.write_bytes(b'another\n')
        first=fingerprint(inventory(self.root))
        self.assertTrue(self.check().startswith('CHANGED'))
        self.file.write_bytes(b'prefix\noriginal\n')
        self.assertNotEqual(first,fingerprint(inventory(self.root)))
        self.assertIn('candidate line 2',self.check())
        self.assertEqual(self.rev,self.git('rev-parse','HEAD'))

    def test_rename_and_missing(self):
        self.git('mv','example.txt','new.txt')
        self.commit()
        self.assertIn('renamed to new.txt',self.check())
        (self.root/'new.txt').unlink()
        self.assertTrue(self.check().startswith('UNRESOLVED'))

    def test_exclusions(self):
        (self.root/'package.json').touch()
        (self.root/'package-lock.json').touch()
        (self.root/'extra.txt').touch()
        self.assertEqual(set(inventory(self.root)),{'example.txt','extra.txt'})
        self.entry['kind']='HIST'
        self.assertTrue(self.check().startswith('HISTORY ONLY'))


if __name__=='__main__':
    unittest.main()

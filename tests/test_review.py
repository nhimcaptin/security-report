"""Offline regression checks for the bundled review skill."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]/'bundled/security-review/scripts'
sys.path.insert(0, str(SCRIPTS))
import evidence
import review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name).resolve()
        self.root = self.work/'sample'
        self.root.mkdir()
        def git(*args):
            evidence.git(self.root, *args)
        git('init','-q')
        self.file = self.root/'test.ts'
        self.file.write_text('const a = 1;\nconst b = 2;\n')
        git('add','test.ts')
        git('-c','user.email=demo@example.invalid','-c','user.name=Demo','commit','-qm','initial')
        self.data = evidence.initialize(self.root)

    def test_grouped_and_individual(self):
        head = self.data['snapshot']['head']
        def group(label, loc):
            return ['1','sample','SEC','HIGH','Secrets',label+' - generic-api-key',loc,'Gitleaks 8','note','Check']
        self.data['findings'] = [group('Working tree','test.ts:2 | test.ts:1'),
                                 group('Git history','test.ts:1 '+head[:8])]
        rows = [['sample','Gitleaks','generic-api-key','test.ts',line,rev,'omitted','Check']
                for line,rev in [(1,'Working tree'),(2,'Working tree'),(1,head)]]
        a = evidence.normalize(self.data,self.root)
        b = evidence.normalize(dict(self.data,findings=[],secrets=rows[::-1]+rows),self.root)
        self.assertEqual(a,b)
        self.assertEqual(len(a['secrets']),3)
        self.assertNotIn('omitted',json.dumps(a))
        self.assertEqual(review.combine(a,[],False,False),review.combine(b,[],False,False))

    def test_snapshot(self):
        self.file.write_text('change')
        with self.assertRaises(ValueError):
            evidence.verify(self.data,self.root)
        dirty = evidence.initialize(self.root)
        self.file.write_text('other change')
        with self.assertRaises(ValueError):
            evidence.verify(dirty,self.root)

    def test_branch_change_same_commit(self):
        evidence.git(self.root,'switch','-q','-c','different')
        with self.assertRaises(ValueError):
            evidence.verify(self.data,self.root)

    def test_order_and_severity(self):
        low = dict(path='test.ts',start_line=1,content='Check the label',severity='low')
        high = dict(low,severity='high')
        other = dict(low,start_line=2,severity='unspecified')
        a = review.combine(self.data,[low,other,high],False,True)
        b = review.combine(self.data,[high,low,other],False,True)
        self.assertEqual(a,b)
        self.assertEqual([x['severity'] for x in a['cards']],['HIGH','UNRATED'])

    def test_locations(self):
        def row(path,level):
            return ['old',path,1,level,'Manual','note','test']
        rows = [row('src/test.ts','unknown'),row(r'src\test.ts',' medium '),
                row('package.json','HIGH'),row('src/package-lock.json','LOW')]
        a = evidence.normalize(dict(self.data,xss=rows))
        self.assertEqual(a,evidence.normalize(dict(self.data,xss=rows[::-1])))
        self.assertEqual(len(a['xss']),1)
        self.assertEqual(a['xss'][0][3],'MEDIUM')
        with self.assertRaises(ValueError):
            evidence.normalize(dict(self.data,xss=[row('../bad','LOW')]))

    def test_offline_cli(self):
        p = self.work/'input.json'
        subprocess.check_call([sys.executable,'-B',str(SCRIPTS/'evidence.py'),str(self.root),str(p)])
        out = self.work/'result'
        run = [sys.executable,'-B',str(SCRIPTS/'review.py'),str(p),str(out),'--offline','--repo',str(self.root)]
        log = subprocess.check_output(run)
        self.assertIn(b'opengrep missing',log)
        report = (out/'sample.html').read_text(encoding='utf8')
        self.assertIn(self.data['snapshot']['head'],report)
        self.assertNotIn('Review scope and limitations',report)
        self.file.write_text('changed')
        run[4] = str(self.work/'stale')
        self.assertNotEqual(subprocess.run(run,capture_output=True).returncode,0)
        self.assertFalse(Path(run[4]).exists())


if __name__ == '__main__':
    unittest.main()

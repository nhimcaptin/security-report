"""Check the three installed skills together using a disposable Git project."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import pymupdf


def smoke(report, qa, html_skill):
    sys.path.insert(0, str(qa / "scripts"))
    import retest
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        samples = html_skill / "references"
        stage = work / "html"
        subprocess.run([sys.executable, "-B", str(html_skill / "scripts/review.py"),
                        str(samples / "demo.json"), str(stage), "--comments",
                        str(samples / "demo-comments.json"), "--approved-diffs"], check=True)
        html = (stage / "example-dashboard.html").read_text(encoding="utf-8")
        if "OCR-001" not in html or "count ?? 1" not in html or "__MODEL__" in html:
            raise RuntimeError("Missing HTML issue or suggested code")
        project = work / "example"
        project.mkdir()

        def git(*args):
            return subprocess.check_output(["git", *args], cwd=project, text=True).strip()

        git("init", "-q")
        (project / "Example.tsx").write_text("Example fixture\n")
        git("add", "Example.tsx")
        git("-c", "user.name=Installer", "-c", "user.email=test@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "-qm", "Synthetic PDF test")
        revision = git("rev-parse", "HEAD")
        data = json.loads((report / "references/layout.md").read_text(encoding="utf-8-sig")
                          .split("~~~json")[1].split("~~~")[0])
        data["subtitle"] = f"Branch {git('branch','--show-current')} | Commit {revision}"
        data["xss"][0][1:3] = ["Example.tsx", 1]
        retest.BASE = work / "PDF"
        retest.OUT = work / "PDF-TEST"
        retest.BASE.mkdir()
        original = retest.BASE / "example.pdf"
        src = work / "report.json"
        src.write_text(json.dumps(data))
        subprocess.run([sys.executable, str(report / "scripts/render.py"),
                        str(src), str(original)], check=True)
        target = work / "qa.json"
        retest.run("prepare", project, target)
        review = json.loads(target.read_text())
        if not review["checks"].get("XSS-001", "").startswith("UNCHANGED"):
            raise RuntimeError("Retest did not recognize the sample assessment")
        review["gaps"] = ["Synthetic test only"]
        review["items"][0]["evidence"] = "Synthetic test of baseline import."
        target.write_text(json.dumps(review))
        retest.run("preview", project, target)
        retest.run("publish", project, target)
        with pymupdf.open(retest.OUT / "example.pdf") as pdf:
            if "XSS-001" not in "".join(page.get_text() for page in pdf):
                raise RuntimeError("Missing QA PDF test row")


if __name__ == "__main__":
    smoke(*(Path(p) for p in sys.argv[1:]))

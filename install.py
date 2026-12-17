"""Install security-report, security-retest and security-review for the current Codex user."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import venv

from tool_setup import install_tools, releases

if sys.version_info < (3, 10) or not shutil.which("git"):
    raise SystemExit("Python 3.10+ and Git are required.")

source = Path(__file__).resolve().parent
home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser().resolve()
dest = home / "skills" / "security-report"
qa = dest.parent / "security-retest"
review = dest.parent / "security-review"
review_bundle = Path("bundled/security-review")
review_files = ("SKILL.md.in", "agents/openai.yaml", "assets/viewer.html",
                "references/demo-comments.json", "references/demo.json", "references/layout.md",
                "references/ocr.md", "scripts/evidence.py", "scripts/auto_ocr.py", "scripts/install_ocr.py",
                "scripts/ocr_html.py", "scripts/review.py", "readme.txt", "requirements.txt")
bundle = Path("bundled/security-retest")
qa_files = ("SKILL.md.in", "agents/openai.yaml", "references/criteria.md",
            "scripts/retest.py", "scripts/source_check.py", "tests/test_source.py", "requirements.txt")
files = ("tool_setup.py", "tools.lock.json", "SKILL.md", "agents/openai.yaml",
         "references/layout.md", "scripts/render.py", "requirements.txt",
         "install.py", "readme.txt", "README.md", "smoke_install.py")
plan = [(source / name, dest / name) for name in files]
for name in qa_files:
    src = source / bundle / name
    plan.extend([(src, dest / bundle / name), (src, qa / name.removesuffix(".in"))])
for name in review_files:
    src = source / review_bundle / name
    plan.extend([(src, dest / review_bundle / name), (src, review / name.removesuffix(".in"))])
items = releases(source)
for folder in (dest, qa, review):
    if folder.is_symlink() or ((folder / ".git").exists() and folder.resolve() != source):
        raise SystemExit(f"Existing separate checkout or link at {folder}. Move it first.")
    if folder.exists() and folder.resolve() != source and any(p.name not in (".venv", ".tools") for p in folder.iterdir()):
        skill = folder / "SKILL.md"
        if not skill.exists() or f"name: {folder.name}" not in skill.read_text(encoding="utf-8-sig").splitlines():
            raise SystemExit(f"Unrecognized existing directory: {folder}")
for src, target in plan:
    if not src.is_file() or not target.resolve().is_relative_to(dest.parent.resolve()) or target.is_symlink():
        raise SystemExit(f"Missing source or unsafe target: {target}")

print(f"Installing {dest}, {qa} and {review}", flush=True)
dest.mkdir(parents=True, exist_ok=True)
env = dest / ".venv"
python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not python.is_file():
    venv.create(env, with_pip=True)
subprocess.run([str(python), "-m", "pip", "install", "--disable-pip-version-check",
                "-r", str(source / "requirements.txt")], check=True)
subprocess.run([str(python), "-B", str(source / "smoke_install.py"), str(source),
                str(source / bundle), str(source / review_bundle)], check=True)
install_tools(dest, items)
backup = None
for src, target in plan:
    if target.exists():
        if src.read_bytes() == target.read_bytes():
            continue
        if backup is None:
            parent = home / "security-skill-backups"
            parent.mkdir(parents=True, exist_ok=True)
            backup = Path(tempfile.mkdtemp(dir=parent))
            print(f"Backup: {backup}")
        previous = backup / target.relative_to(dest.parent)
        previous.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, previous)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, target)
subprocess.run([str(python), "-B", str(dest / "smoke_install.py"), str(dest), str(qa), str(review)], check=True)
print(f"OK: security-report, security-retest and security-review installed. Four tools verified. PDF, QA PDF and HTML tests passed. Python: {python}")

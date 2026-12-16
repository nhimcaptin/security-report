"""Install the skill for the current Codex user, then test PDF generation."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import venv

from tool_setup import install_tools, releases

if sys.version_info < (3, 10):
    raise SystemExit("Python 3.10+ is required.")

source = Path(__file__).resolve().parent
home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser().resolve()
dest = home / "skills" / "security-report"
files = ("tool_setup.py", "tools.lock.json", "SKILL.md", "agents/openai.yaml", "references/layout.md",
         "scripts/render.py", "requirements.txt", "install.py", "readme.txt", "README.md")
for name in files:
    if not (source / name).is_file():
        raise SystemExit(f"Missing source file: {name}")
items = releases(source)
if dest.is_symlink():
    raise SystemExit(f"Refusing to replace a symbolic link: {dest}")
if dest.exists() and dest.resolve() != source:
    if (dest / ".git").exists():
        raise SystemExit(f"Existing Git checkout: {dest}. Run its install.py in place.")
    changes = [n for n in files if (dest / n).exists()
               and (dest / n).read_bytes() != (source / n).read_bytes()]
    if changes:
        raise SystemExit(f"Existing files differ in {dest}: {changes}. Back up before replacing.")
print(f"Installing in {dest}", flush=True)
dest.mkdir(parents=True, exist_ok=True)
if dest.resolve() != source:
    for name in files:
        target = dest / name
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / name, target)
env = dest / ".venv"
python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not python.is_file():
    venv.create(env, with_pip=True)
subprocess.run([str(python), "-m", "pip", "install", "--disable-pip-version-check",
                "-r", str(dest / "requirements.txt")], check=True)
with tempfile.TemporaryDirectory() as tmp:
    data = json.loads((dest / "references/layout.md").read_text(encoding="utf-8-sig")
                      .split("~~~json")[1].split("~~~")[0])
    inp, out = Path(tmp) / "test.json", Path(tmp) / "test.pdf"
    inp.write_text(json.dumps(data), encoding="utf-8")
    subprocess.run([str(python), str(dest / "scripts/render.py"), str(inp), str(out)], check=True)
    if not out.read_bytes().startswith(b"%PDF-"):
        raise SystemExit("PDF test failed.")
install_tools(dest, items)
print(f"OK: security-report installed, four tools verified and PDF test passed. Python: {python}")

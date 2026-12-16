"""Install pinned scanner releases without changing the system PATH."""
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tarfile
import tempfile
import time
import urllib.request
import zipfile

REPOS = {"gitleaks": "gitleaks/gitleaks", "opengrep": "opengrep/opengrep",
         "trivy": "aquasecurity/trivy", "osv-scanner": "google/osv-scanner"}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def releases(root):
    machine = platform.machine().lower()
    arch = {"amd64": "x64", "x86_64": "x64", "aarch64": "arm64"}.get(machine, machine)
    key = f"{platform.system().lower()}-{arch}"
    lock = json.loads((root / "tools.lock.json").read_text(encoding="utf-8-sig"))
    if key not in lock:
        raise SystemExit(f"Unsupported platform {key}. Supported: {', '.join(lock)}")
    items = lock[key]
    if set(items) != set(REPOS):
        raise ValueError("Expected exactly four tool releases")
    for name, item in items.items():
        prefix = f"https://github.com/{REPOS[name]}/releases/download/v{item['version']}/"
        if not item["url"].startswith(prefix) or not re.fullmatch("[0-9a-f]{64}", item["sha256"]):
            raise ValueError(f"Invalid release metadata for {name}")
    return items


def fetch(item, cache):
    url = item["url"]
    target = cache / item["sha256"]
    if target.is_file() and digest(target) == target.name:
        return target
    print(f"Downloading {url}", flush=True)
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        path = Path(tmp) / "download"
        for attempt in range(3):
            try:
                with urllib.request.urlopen(url, timeout=120) as response, path.open("wb") as out:
                    if not response.geturl().startswith("https://"):
                        raise ValueError("Insecure redirect")
                    shutil.copyfileobj(response, out, length=1024 * 1024)
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
        if digest(path) != item["sha256"]:
            raise ValueError(f"SHA-256 mismatch for {url}. Refusing to install.")
        path.replace(target)
    return target


def unpack(archive, url, exe):
    if url.endswith(".zip"):
        with zipfile.ZipFile(archive) as z:
            allowed = [exe.name]
            if exe.name == "opengrep.exe":
                allowed += [n for n in z.namelist() if re.fullmatch(r"[A-Za-z0-9_+.-]+\.dll", n)]
            for name in allowed:
                with z.open(name) as src, (exe.parent / name).open("xb") as out:
                    shutil.copyfileobj(src, out)
    elif url.endswith(".tar.gz"):
        with tarfile.open(archive, "r:gz") as tar:
            member = next(m for m in tar if m.isfile() and m.name.removeprefix("./") == exe.name)
            with tar.extractfile(member) as src, exe.open("xb") as out:
                shutil.copyfileobj(src, out)
    else:
        shutil.copyfile(archive, exe)
    exe.chmod(0o755)


def rename_folder(src, dst):
    # Windows may briefly hold an executable after its version probe exits.
    for attempt in range(8):
        try:
            src.rename(dst)
            return
        except PermissionError:
            if attempt == 7:
                raise
            time.sleep(0.5)


def install_tools(dest, items):
    base = dest / ".tools"
    cache = base / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        stage = Path(tmp) / "bin"
        for name, item in items.items():
            binary = name + (".exe" if os.name == "nt" else "")
            exe = stage / name / binary
            exe.parent.mkdir(parents=True)
            unpack(fetch(item, cache), item["url"], exe)
            flag = "version" if name == "gitleaks" else "--version"
            result = subprocess.run([str(exe), flag], cwd=exe.parent, capture_output=True,
                                    timeout=90, text=True, errors="replace")
            if result.returncode or item["version"] not in result.stdout + result.stderr:
                raise RuntimeError(f"{name} version check failed: {result.stdout} {result.stderr}")
            print(f"Verified {name} {item['version']} (SHA-256 and version)", flush=True)
        active = base / "bin"
        previous = Path(tmp) / "previous"
        if active.exists():
            rename_folder(active, previous)
        try:
            rename_folder(stage, active)
        except OSError:
            if previous.exists():
                rename_folder(previous, active)
            raise
    print(f"Installed tools: {active}")

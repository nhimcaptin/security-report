Security Review - server setup

Extract the security-review directory under ~/.codex/skills on the machine running Codex.
Python 3.10+ and Git are required. Restart Codex to discover the skill.

OpenCodeReview is optional. Install the native ocr executable on PATH for the service
account. On Windows x64 you can instead run python scripts/install_ocr.py once.
The bundled installer downloads the pinned CLI only when explicitly invoked.
A private .tools/ocr.exe takes precedence over PATH on Windows.

Configure OpenCodeReview separately under the same account, using your approved
9Router endpoint, credentials and tool-capable model. Run ocr llm test there.
Use the full executable path if installed privately. The skill does not manage login.
A proxy may forward source to external providers. Enable only for approved projects.
Set SECURITY_REVIEW_OCR=1 in the environment of the process running the skill,
then restart that process. Remove the variable to disable live scans.
For a single PowerShell session before starting Codex use
$env:SECURITY_REVIEW_OCR = "1"
For a Linux shell use
export SECURITY_REVIEW_OCR=1

Ask Codex to run $security-review on the current project.
The skill runs a preview, tests the connection and tool calls, then runs ocr scan.
It merges accepted comments with existing evidence in one English HTML report.
Default destination is D:\Report-html\<project>.html or ~/Documents/Report-html/<project>.html.
No PDF is generated. No suggested changes are applied.
For manual imports or offline operation see references/ocr.md.

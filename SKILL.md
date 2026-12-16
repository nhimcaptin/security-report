---
name: security-report
description: Prepare or update a branch-specific repository security assessment PDF from defensive review evidence, Gitleaks, Opengrep, Trivy or OSV results. Use for Vietnamese requests such as "báo cáo bảo mật", "quét lại nhánh", "xuất PDF theo template", or English security report requests.
---

# Security report

Respond in the user's language. Default to one English PDF following the Security Report layout. Respect explicit scope and language changes. Keep source and Git history only by default. Exclude both package.json and package-lock.json from evidence and counts. Do not edit the repository.

## Establish provenance

1. Record local date, repository name, branch, full HEAD and worktree state with git status -sb and git rev-parse HEAD. Label detached HEAD and local changes. Never switch branches automatically.
2. Save the final PDF directly in D:\PDF unless the user specifies another location. Create it if missing. On non-Windows systems or if D: is unavailable or unwritable, use ~/Documents/PDF. Name the file exactly <project-folder-name>.pdf using the repository root folder name, preserving case. Keep branch, SHA, language and date inside the report only. If a previous PDF exists, verify the new PDF in a separate staging directory first, archive the prior report under archive/<timestamp>/<project-folder-name>.pdf without overwriting it, then publish the new PDF at the original path. Keep temporary files and evidence outside the repo and separate from final PDFs.
3. Match each input to this snapshot. A branch change requires fresh evidence. For a translation or formatting request, reuse verified results and the original assessment date. Recheck HEAD and worktree before delivery.
4. For authorized defensive checks, look for local tools first under SECURITY_TOOLS_DIR if explicitly configured, then relative to this skill at .tools/bin/<name>/<name> (add .exe on Windows), then on PATH. Use local, trusted rule sets and offline data where available. Never upload source, credentials or private package names. Do not install project dependencies, run project scripts, test live keys or exploit findings. If evidence is unavailable, report the gap. Never invent results.

## Review and reconcile

- Keep Gitleaks working-tree and HEAD history results separate. Require redacted output. Retain only rule, repository-relative path, line, short commit or working-tree status. Exclude out-of-scope files before aggregation. Never include raw matches, snippets or key fragments. A repeated location is not a unique credential.
- Record actual Opengrep scope, rules, errors and limitations. Separate matches from manually reviewed locations. For React, distinguish HTML rendering from confirmed XSS. Note data provenance, sanitization and inactive files only where verified.
- Group by root cause. Give each finding an ID, severity, evidence, likely impact, remediation and verification step. Use the same ID for supporting locations. Do not sum overlapping results. Distinguish proposed deadlines from verified status. Mark untested deployment controls as unassessed.
- If the user requests package.json only, consider direct dependencies and devDependencies separately. Use available advisory metadata and npm SemVer semantics. Distinguish exact, whole-range and partial matches. Preserve ^, ~ and prereleases. Never infer installed versions. Do not reuse lockfile results. When lockfile analysis is explicitly requested, separate direct, transitive and development scope as supported. Reconcile aliases by package and version. Count unique CVEs separately from GHSA-only records. Report missing CVSS and fixes explicitly.

## Dedicated XSS section

Include a separate Cross-site scripting (XSS) review only when there are location rows. Use only verified locations from supplied or authorized defensive review evidence for the recorded snapshot. Never infer exploitability from HTML rendering alone.

- Populate xss according to references/layout.md. Use one row per distinct repository-relative file and positive line number. Preserve every location, including multiple lines per file. Merge overlapping tool and manual evidence at the same location. Do not collapse detail into a generic finding.
- Give each row its own ID, severity and rationale, status, specific fix and verification step. Distinguish confirmed, potential and unverified evidence. Use UNRATED when impact cannot be assessed. Never inherit the overall project rating automatically.
- Reconcile unique locations and files with the evidence. Reference the section from findings and actions without counting rows again. With no rows, omit the page and include a brief summary row distinguishing a completed review with no reported matches from missing coverage. Never reuse counts or paths from an earlier branch.

## Deliver

Read references/layout.md. Prepare sanitized UTF-8 JSON from reviewed evidence. Use scripts/render.py with the Python interpreter inside this skill directory (.venv/Scripts/python.exe on Windows or .venv/bin/python on Unix) when present, otherwise use Python with ReportLab. The renderer is independent of previous reports and scanner files. Keep all applicable columns, omit the package section in source-only mode, and never pad pages to a fixed count. For a non-English request translate labels as well as content using the headers override.

Verify extracted text, IDs, counts, scope, page breaks and legibility against the inputs. Inspect rendered previews including continuation pages. Check for secrets and stale names before sharing. Link the new PDF and summarize scope and any gaps. Do not send externally.

---
name: security-report
description: Prepare or update a branch-specific repository security assessment PDF from defensive review evidence, Gitleaks, Opengrep, Trivy or OSV results. Use for Vietnamese requests such as "báo cáo bảo mật", "quét lại nhánh", "xuất PDF theo template", or English security report requests.
---

# Security report

Respond in the user's language. Default to one English PDF following the Security Report layout. Respect explicit scope and language changes. Keep source and Git history only by default. Exclude both package.json and package-lock.json from evidence and counts. Do not edit the repository.

## Establish provenance

1. Record local date, repository name, branch, full HEAD and worktree state with git status -sb and git rev-parse HEAD. Label detached HEAD and local changes. Never switch branches automatically.
2. Use a new output directory outside the repo under Documents, identified by project, sanitized branch, short SHA, scope and timestamp. Keep earlier reports intact.
3. Match each input to this snapshot. A branch change requires fresh evidence. For a translation or formatting request, reuse verified results and the original assessment date. Recheck HEAD and worktree before delivery.
4. For authorized defensive checks, look for local tools under the directory specified by SECURITY_TOOLS_DIR or on PATH. Use local, trusted rule sets and offline data where available. Never upload source, credentials or private package names. Do not install project dependencies, run project scripts, test live keys or exploit findings. If evidence is unavailable, report the gap. Never invent results.

## Review and reconcile

- Keep Gitleaks working-tree and HEAD history results separate. Require redacted output. Retain only rule, repository-relative path, line, short commit or working-tree status. Exclude out-of-scope files before aggregation. Never include raw matches, snippets or key fragments. A repeated location is not a unique credential.
- Record actual Opengrep scope, rules, errors and limitations. Separate matches from manually reviewed locations. For React, distinguish HTML rendering from confirmed XSS. Note data provenance, sanitization and inactive files only where verified.
- Group by root cause. Give each finding an ID, severity, evidence, likely impact, remediation and verification step. Use the same ID for supporting locations. Do not sum overlapping results. Distinguish proposed deadlines from verified status. Mark untested deployment controls as unassessed.
- If the user requests package.json only, consider direct dependencies and devDependencies separately. Use available advisory metadata and npm SemVer semantics. Distinguish exact, whole-range and partial matches. Preserve ^, ~ and prereleases. Never infer installed versions. Do not reuse lockfile results. When lockfile analysis is explicitly requested, separate direct, transitive and development scope as supported. Reconcile aliases by package and version. Count unique CVEs separately from GHSA-only records. Report missing CVSS and fixes explicitly.

## Deliver

Read references/layout.md. Prepare sanitized UTF-8 JSON from reviewed evidence. Use scripts/render.py with the Python interpreter inside this skill directory (.venv/Scripts/python.exe on Windows or .venv/bin/python on Unix) when present, otherwise use Python with ReportLab. The renderer is independent of previous reports and scanner files. Keep all applicable columns, omit the package section in source-only mode, and never pad pages to a fixed count. For a non-English request translate labels as well as content using the headers override.

Verify extracted text, IDs, counts, scope, page breaks and legibility against the inputs. Inspect rendered previews including continuation pages. Check for secrets and stale names before sharing. Link the new PDF and summarize scope and any gaps. Do not send externally.

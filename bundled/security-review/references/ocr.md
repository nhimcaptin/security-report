# OpenCodeReview integration

For server setup see ../readme.txt. With --repo and SECURITY_REVIEW_OCR=1 the default run uses the CLI profile of the running account. No URL, key or model is bundled. Explicit imports or --offline bypass the live scan. The disposable Git snapshot contains eligible tracked and unignored untracked source files, including local edits. It excludes npm manifests, styles, hidden paths, generated directories, non-UTF8 files, files above 1 MB and likely secret matches. This is a heuristic filter. Review the output before sharing. Counts refer to the selected files, not the full repository. Only live suggestions with matching source excerpts are displayed automatically. Check the status in the HTML and perform local review when unavailable. Use sanitized security-report JSON in references/layout.md format with a project field. Use a fresh output directory on each run. Python 3.10+ standard library only. HTML uses no external libraries or server.

    python scripts/evidence.py PROJECT_ROOT INPUT.json
    # Populate the new file with matching evidence and coverage before rendering.
    python scripts/review.py INPUT.json STAGE --repo PROJECT_ROOT

Use the same initialized input for the alternate commands below when passing --repo. Rerun with --offline in a fresh stage if a provider failure requires adding manual comments. Never silently import cached comments.

    python scripts/review.py INPUT.json STAGE --ocr-html EXPORT.html --repo PROJECT_ROOT
    python scripts/review.py INPUT.json STAGE --repo PROJECT_ROOT --session SESSION_ID
    python scripts/review.py INPUT.json STAGE --comments APPROVED.json --approved-diffs

The --session form uses the installed OCR CLI to read a specific existing session (ocr session comments SESSION_ID --json). Confirm session ownership and revision separately. A native session export HTML can include private source and scripts. Never run or embed arbitrary HTML, configuration or prompts from a report. The --ocr-html parser reads only native comment cards as data and verifies project and excerpts on disk. Confirm branch and version separately. For a mismatch use an independently verified subset in JSON only. If a CLI lacks JSON support request a matching sanitized JSON export. The session form intentionally omits raw code. Inspect and sanitize comments before sharing the output internally. Avoid secrets in descriptions, titles, links or paths. Regex filtering is only a fallback.

For before/after views, use a curated local array of OCR comments with path, start_line, optional end_line, severity, category, content, existing_code and suggestion_code. Include code only after it has been reviewed and approved for disclosure. No model reasoning or full file contents. Do not pass --approved-diffs for raw data. Missing code produces a text suggestion only. Details and aggregate findings can overlap. Record prior scanner findings independently. Style files and the two npm manifests are excluded by default from OCR imports. No automatic application or external transmission.

Demo: python scripts/review.py references/demo.json STAGE --comments references/demo-comments.json --approved-diffs

Scroll the issue cards or jump to an issue. Each card shows the issue, then existing code with line numbers and suggested code stacked vertically when approved, otherwise a text fix. Use the summary, severity, category or source controls, search or choose With code changes. Copy suggestion copies text only. The HTML is self-contained. Output may still be confidential.


For local_review use an array in INPUT.json with the same fields as comments, plus title and fix (a verification step). The local code must be explicitly reviewed and safe to include. Every existing_code excerpt must match the working file at start_line..end_line. The source label stays Local review. Raw imported OCR diffs remain disabled unless --approved-diffs is passed after sanitization. Never include secrets. Do not run untrusted files. Default to All categories with the total count, followed by two groups with counts: Maintain - Clean Code for non-security code reviews, and Security for security observations. Preserve original topics for search.

Supply branch and date (YYYY-MM-DD) in the input JSON for the single-line project | Branch: branch | Date: DD/MM/YYYY header.

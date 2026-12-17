# HTML input contract

Use UTF-8 JSON. See ocr.md for invocation. For a repository run, extend the fresh document created by evidence.py rather than replacing it with the example below. Keep snapshot fields unchanged. Set coverage for working_tree, history, opengrep, xss and local_review independently. Missing and failed sources must be reported in chat.

Counting rules
- Secrets use Working tree or the original commit hash. History commits must be reachable from HEAD. Each rule, revision, relative path and line produces one UNRATED evidence row. Avoid free text. Legacy Gitleaks groups accept a single hyphenated rule in the title and pipe-separated file:line entries with a hash for each history entry.
- XSS uses one location per path and line. Reconcile overlapping evidence before submission. Duplicate rows retain the highest supplied recognized severity and a deterministic tie break. No separate aggregate XSS or Gitleaks card.
- Other findings use unique IDs. Comments use source, location range and whitespace-normalized observation. Sort by location and use the highest supplied level for duplicate observations. CRITICAL, HIGH, MEDIUM and LOW are case-insensitive. Missing and unknown values become UNRATED.
- Counts include evidence rows. They are not a vulnerability count. No severity is inferred from an absent scanner result.

Use this synthetic example as a schema. Replace all content with verified data. All table rows are arrays in the header order below. Use short plain text with no markup. For a clean assessment give explicit coverage and limitations. Leave unsupported sections empty.

~~~json
{
  "project":"example-dashboard",
  "title":"SECURITY ASSESSMENT REPORT / EXAMPLE",
  "subtitle":"Assessment date: 2026-01-01 | Branch demo | Commit abc1234 | Static review",
  "scope":"source",
  "summary":[["Scope","Source and Git history","Static review","Deployment not assessed"]],
  "priorities":[["Immediate priorities","Review open alerts","Confirm ownership","Record verification results"]],
  "findings":[["1","Example","R-01","LOW","Review","Pending review","example.ts:1","Manual","Impact unverified","Review with the maintainer"]],
  "xss":[["XSS-001","src/Example.tsx",21,"UNRATED","Manual review, unverified","HTML rendering reported. Input trust is unknown.","Render plain text if markup is unnecessary. Verify that the text displays literally."]],
  "secrets":[],
  "packages":[],
  "actions":[["1","Next review","Example","Review R-01","Document the outcome","Unverified"]]
}
~~~

- Summary: Assessment metric | Source code / branch | Scope / Details | Notes and recommendations. Include project path, stack, overall risk, counts by severity, tool coverage, overlap and limits.
- Priorities: four cells continuing the summary, starting with Immediate priorities.
- Findings: No. | Project | ID | Severity | Category | Finding | Location (file / line) | Detection method | Description and impact | Remediation.
- XSS (dedicated page after Findings): XSS ID | Repository-relative file | Line | Severity | Evidence / Status | Risk and rationale | Remediation and verification. Each row must include exactly seven nonempty fields. Give each location a unique ID and a single positive line number. Use CRITICAL, HIGH, MEDIUM, LOW or UNRATED. Merge evidence for duplicate locations. Include the review method, confidence and why the assigned severity applies. State how to verify the proposed fix.
- Use xss_title, xss_note and headers.xss for localized headings, coverage and columns. A custom note replaces the automatic file and location totals, so include both counts when applicable. An empty or missing xss list omits the page. Record coverage in summary without referring to a separate page.
- Secrets: Project | Detection source | Secret type / Rule | File | Line | Commit / Git status | Value (redacted) | Required action. The renderer overwrites the value column.
- Packages: Project | Tool | Lockfile | Package | Current version | Severity | CVSS / Sample CVEs | Fixed version | CVE count | Short description. Only for scope manifest or lockfile. For manifest put package.json (manifest) under Lockfile, explain declared ranges in summary. Group by package and version, label maximum CVSS and preserve fixed versions by release line. Include GHSA-only rows with zero CVEs. Never attribute inferred data to a tool that did not produce it.
- Actions: No. | Time frame | Project | Priority action | Implementation steps | Status.

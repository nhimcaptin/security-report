# PDF contract

Run python scripts/render.py INPUT.json OUTPUT.pdf using absolute paths. Use a new filename. The renderer requires ReportLab and Calibri or DejaVu Sans (see README.md). It does not collect findings.

Use this synthetic example as a schema. Replace all content with verified data. All table rows are arrays in the header order below. Use short plain text with no markup. For a clean assessment give explicit coverage and limitations. Leave unsupported sections empty.

~~~json
{
  "title":"SECURITY ASSESSMENT REPORT / EXAMPLE",
  "subtitle":"Assessment date: 2026-01-01 | Branch demo | Commit abc1234 | Static review",
  "scope":"source",
  "summary":[["Scope","Source and Git history","Static review","Deployment not assessed"]],
  "priorities":[["Immediate priorities","Review open alerts","Confirm ownership","Record verification results"]],
  "findings":[["1","Example","R-01","LOW","Review","Pending review","example.ts:1","Manual","Impact unverified","Review with the maintainer"]],
  "secrets":[],
  "packages":[],
  "actions":[["1","Next review","Example","Review R-01","Document the outcome","Unverified"]]
}
~~~

- Summary: Assessment metric | Source code / branch | Scope / Details | Notes and recommendations. Include project path, stack, overall risk, counts by severity, tool coverage, overlap and limits.
- Priorities: four cells continuing the summary, starting with Immediate priorities.
- Findings: No. | Project | ID | Severity | Category | Finding | Location (file / line) | Detection method | Description and impact | Remediation.
- Secrets: Project | Detection source | Secret type / Rule | File | Line | Commit / Git status | Value (redacted) | Required action. The renderer overwrites the value column.
- Packages: Project | Tool | Lockfile | Package | Current version | Severity | CVSS / Sample CVEs | Fixed version | CVE count | Short description. Only for scope manifest or lockfile. For manifest put package.json (manifest) under Lockfile, explain declared ranges in summary. Group by package and version, label maximum CVSS and preserve fixed versions by release line. Include GHSA-only rows with zero CVEs. Never attribute inferred data to a tool that did not produce it.
- Actions: No. | Time frame | Project | Priority action | Implementation steps | Status.

Optional headers is an object mapping section names to translated arrays of equal width. Optional redacted is a localized replacement label. English defaults match the template. Use uppercase severity tokens for automatic coloring. Never put actual secrets in the JSON.

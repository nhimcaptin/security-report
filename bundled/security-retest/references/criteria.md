# Evidence and decisions

Edit the generated UTF-8 JSON. Preserve snapshot metadata. Set baseline_ref to the verified original branch and revision. Fill expected_ids with the original item IDs. Set gaps to a list of remaining coverage limitations. Use an empty list only after confirming coverage. Each row in items needs these fields:

- id: unique original ID or stable location ID.
- title: short finding, parent ID if applicable, and safe file or component reference.
- severity: CRITICAL, HIGH, MEDIUM, LOW or UNRATED from the original.
- result: one of the decisions below.
- evidence: sanitized test name or record ID, expected behavior and observed result. State what is unavailable when blocked.
- next: specific follow-up or regression coverage to retain.
- tested_commit: full target commit from the test record. Required for verified outcomes.
- regression: supporting regression result, required for FIXED.

Decisions:
- FIXED: the original condition is resolved at every applicable location with current evidence, successful relevant regression coverage and no remaining issue for this item.
- PARTIAL: evidence shows only some acceptance criteria met. Identify the remainder.
- OPEN: current evidence confirms the original issue persists.
- REGRESSED: previously verified closed, now observed again. Cite both records.
- UNVERIFIED: missing or incomparable evidence, unavailable environment, or uncertain attribution. Use this for disputed false positives until reviewed.

Examples of evidence to require:
- XSS: documented rendering behavior, sanitization or plain text policy, and passing UI regression checks for affected views. File renames and disappearance of a warning alone are insufficient.
- Secrets: redacted evidence of removal and owner confirmation of revocation or rotation where applicable. Historical matches can remain after remediation. Never retrieve or use a key.
- Dependencies: check only if in original scope. Require resolved version evidence and passing compatibility tests. A manifest range alone is inconclusive.
- Unassessed baseline controls: list in gaps. A zero-match baseline alone cannot produce PASS.

The report returns FAIL for OPEN, PARTIAL or REGRESSED. Otherwise it returns INCOMPLETE when any item is unverified, scope is incomplete, the tree is dirty or no items were assessed. Only a complete, all-FIXED review returns PASS.

## Source comparison

prepare automatically records source_digest, files_read, original_commit, locations and checks. Never edit these fields. The ID-specific comparison is inserted into the PDF by the renderer. Review all generated placeholder rows before publication. Provide resolution for every mapped FIXED item describing the verified change or compensating control. Missing, excluded or ambiguous files must be investigated before closure. A source match is evidence about the original code only. For legacy files, verify whether they are shipped. Document separate remediation evidence for historical rows.

The preview and publication steps read the current files again. If any covered bytes changed, start a fresh run even when the branch, HEAD and dirty indicator all look identical.

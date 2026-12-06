# User guide and manual acceptance

## Start and language

Double-click START_SAFESITE.bat and wait for http://127.0.0.1:8000. Keep its console open; Ctrl+C stops safely. Codex, Node, npm, internet, and separate development servers are not needed. A second launch opens the existing application. A conflict with another local server is reported rather than terminating it.

Choose English or العربية in the top bar or Settings. The interface switches immediately; the browser remembers your choice across refreshes and server restarts. Arabic moves navigation to the right and uses local Arabic-compatible fonts. Stored names, notes, sites, and locations retain their original language. Browser-native dialogs use the operating-system/browser language. Dates remain Gregorian.

Settings retain organization/site/location, hardhat/vest requirements, confidence, image size, optional default supervisor, and page size. New settings do not rewrite older inspection configurations.

## Inspect

Select New inspection, upload a JPG/PNG, choose a location, and optionally add notes. Limits: 10 MB, 16 million pixels, 8192 pixels per side. Analyze and wait for CPU processing. Review the original and annotated evidence, then Save inspection. Unsaved drafts persist but are excluded from reports; retain the URL to return to one.

Person counts are detections, not unique workers. Positive PPE and absence of detected violations do not prove compliance. Technical details are collapsed. A VIO reference marks its own missing-PPE detection only; selecting its Show button highlights it and enables focus. Human findings have no invented bounding box. No person identity or tracking is inferred.

## Review and correct

Enter the supervisor name once per browser-tab session. Confirm a finding without mandatory notes, or reject using a predefined reason. Other requires an explanation. Confirming any finding automatically establishes non-compliance; other pending findings stay visible. Rejecting all findings means No Confirmed Violations, not verified compliance.

Use Record a missed violation for a genuine missed required-PPE issue, with evidence notes. It is a confirmed Human finding. Use Record action to choose enforcement and correction separately. Warnings never automatically resolve an unsafe condition. Responsible person and target date are optional. Corrected now selects a simple correction; explicitly verify completion before saving as Resolved. The confirmed violation and non-compliant inspection remain in history.

Verify inspection is an optional, collapsed full-photograph review. Ordinary notes are optional. Unable to Verify needs a reason (Other needs notes). Check that you reviewed the full photograph. Pending or confirmed findings block Verified Compliant. A confirmed violation blocks Unable to Verify. Earlier decisions remain in the audit history.

## Follow up and report

Overview has five clickable KPI cards, date filters, category counts, attention items, and recent inspections. Pending Finding Reviews counts findings, not inspections. History and Violation Management support search in either language, status/date filters, and pagination.

Reports includes volume and confirmed-violation trends, PPE categories, resolution performance, and reviewed AI alert confirmation. Dates filter the UTC inspection creation cohort; action status is current. N/A is appropriate for a zero denominator. The confirmation rate excludes pending and manual findings and is not overall AI accuracy. Choose daily, weekly, or monthly grouping. CSV and printed reports use the selected language. UTF-8 BOM preserves Arabic in Excel; numeric export values and identifiers remain stable.

## Backup

Stop the application before copying the entire data directory together with matching source/model files. Database-only copies omit photographs. Before restoring, preserve the current complete folder; never overwrite newer records with an older backup without reviewing the difference. The v1→v2 migration creates its own database backup, and the pre-update archive remains outside this project.

## Manual acceptance checklist

- [ ] Close Codex, double-click START_SAFESITE.bat, and confirm the latest interface and AI-ready indicator.
- [ ] Switch English ↔ العربية from both the top bar and Settings; refresh and restart to check preference persistence in your browser.
- [ ] Review all seven pages on your normal screen and a narrow/mobile viewport; confirm Arabic wording is suitable for your site.
- [ ] Open existing saved inspections and compare their photographs, reviews, and settings with your expectations.
- [ ] Upload an authorized real site photo, save it, and confirm the actual model results visually.
- [ ] Select two different VIO references and verify their highlighted locations; inspect the full image and focus control.
- [ ] Confirm without notes, reject with a reason, and check that Other requires explanation.
- [ ] Confirm one finding while another is pending: non-compliance and pending work must both remain visible.
- [ ] Record a warning and verify the violation stays open; record a genuine correction and explicitly verify resolution.
- [ ] Check the optional full-photo verification and invalid-compliance prevention.
- [ ] Enter and search Arabic notes; confirm stored text remains unchanged after switching languages.
- [ ] Compare dashboard counts with saved records; test date/status filters and both CSV exports in Microsoft Excel.
- [ ] Inspect Arabic and English browser print preview and a physical print if required.
- [ ] Stop/restart and verify photographs, decisions, actions, settings, and language preference.
- [ ] Conduct a labeled, representative site-photo validation before relying on detection performance operationally. Smoke tests do not establish accuracy.

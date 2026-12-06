# Business rules and management metrics

## Management by Exception

Only Person, Hardhat, NO-Hardhat, Safety Vest, and NO-Safety Vest are returned. Class IDs resolve by name. Required missing-PPE detections create potential findings. Positive PPE never proves compliance. Detections are not unique workers and are never assigned to a person.

| Evidence or decision | Current inspection outcome |
|---|---|
| At least one confirmed AI or manual finding | Verified Non-Compliant, even if other findings remain pending |
| Required missing-PPE findings pending, no confirmed finding | Pending Review |
| All findings rejected, no explicit full-photo verification | No Confirmed Violations |
| Person detected, no required missing-PPE finding | No Violations Detected |
| No person and no required missing-PPE evidence | Unable to Verify |
| Explicit valid full-photo verification | Selected verified outcome; confirmed findings always take precedence |

Review progress is separate from outcome and resolution. No mandatory finalization remains. Optional full-photo verification may record Unable to Verify while findings remain pending; those findings stay visible. Verified Compliant is blocked by any pending or confirmed finding, including resolved findings. Verified Non-Compliant requires a confirmed finding. Unable to Verify cannot conceal a confirmed violation. Repeat optional verification appends history rather than deleting earlier decisions.

Confirmation notes are optional. Rejection requires one supported reason; Other requires notes. Supervisor attribution is remembered in sessionStorage (this browser tab), editable, and not authentication. Manual findings require evidence notes and an enabled historical PPE category; they are confirmed Human findings with no AI confidence, detection link, or fabricated bounding box.

Warnings/enforcement and corrective actions are separate. Only confirmed findings accept actions. Other action choices require a description. Responsible person, date, and notes are optional. Resolved requires a corrective option and explicit completion verification; a warning alone cannot resolve. Resolved records remain historically confirmed and non-compliant, and cannot be silently reopened. Every action is appended.

Original detections, stored photos, configuration, model hash, previous reviews, and legacy outcome fields remain unchanged. The displayed outcome uses a separate derived column.

## KPI definitions

All counts include saved inspections only. Date filters select the inclusive UTC inspection creation-date cohort; they do not select resolution-event dates. Current review/action status is used, not immutable historic snapshots.

| Displayed metric | Calculation |
|---|---|
| Total Inspections | Saved inspection count |
| Confirmed Violations | Confirmed AI and Human findings |
| Pending Finding Reviews | AI findings still Pending Review |
| Open Violations | Confirmed findings Open or In Progress |
| Resolved Violations | Confirmed findings marked Resolved |
| Violation resolution rate | Resolved / all confirmed findings × 100 |
| Reviewed AI findings | Confirmed + rejected AI findings |
| AI finding confirmation rate | Confirmed AI / (confirmed AI + rejected AI) × 100 |

Zero denominators yield null / localized N/A. Pending and manual findings are excluded from AI confirmation rate. This is reviewed-alert confirmation, not overall accuracy or missed-violation detection. No worker-level or overall-site compliance rate is displayed. Legacy subset metrics remain available through the API for compatibility and must not be represented as site compliance.

Trends group inspections by UTC day, ISO week, or month; empty time buckets are omitted. PPE categories count confirmed findings, not people. Language changes affect presentation only, with Gregorian dates and locale-aware number formatting. CSV retains exact numeric values and UTC timestamps and adds a UTF-8 BOM for Excel.

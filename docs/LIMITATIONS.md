# Limitations and security boundary

## AI and safety

- This is an academic MIS MVP, not certified safety equipment or regulatory approval.
- No accuracy, recall, precision, or business-benefit claim has been validated here.
- Synthetic-image CPU tests verify execution, filtering, and storage; they do not validate PPE recognition in construction conditions.
- Occlusion, lighting, distance, image quality, and domain shift may cause errors.
- PPE-to-person association and unique worker identification are not supported. The model never authorizes physical entry.
- Only hardhat/vest requirements and five supported evidence classes are active. Masks and other classes are deliberately excluded.
- Real CPU latency varies, and cold initialization may be slow on this computer.

## Workflow and scale

- One configured site with multiple locations; historical site labels are preserved. Advanced multi-site administration is excluded.
- Local reviewer names are editable attribution, not authenticated identity.
- Reviewed finding decisions cannot be silently revised. Optional full-photo verification appends new history. A manual missed finding automatically establishes non-compliance while preserving earlier verification. A formal correction/appeal workflow is future work.
- Resolved findings retain the original non-compliance. Resolution entries cannot be reopened through the current UI.
- No email notifications, automated escalation, CCTV/video, training, or external integrations.
- Reporting loads the selected cohort in memory and is intended for a small local archive.
- Analysis drafts persist but have no separate draft-search screen or automatic retention. Keep the draft URL if leaving before saving.
- Uploaded images are visually normalized and re-encoded; exact original file bytes/metadata are not retained as forensic evidence.
- Abrupt power loss between filesystem and SQLite writes can leave orphan files. Normal failures roll back and clean up; automatic orphan deletion is deliberately absent.

## Security and operations

- Bind localhost only. No secure authentication, roles, encrypted storage, or tamper-proof audit chain.
- Image retrieval is constrained to stored references but is not separated by user permissions.
- Host/origin/fetch-site checks mitigate web-origin access, not malicious local processes or compromised operating-system accounts.
- Model checkpoints are trusted executable-format assets; only an administrator should replace a model with a trusted local file.
- No TLS, remote deployment, external penetration test, regulatory assessment, backup scheduler, or storage quota is provided.
- Keep source, model, and `data` private. The `.gitignore` excludes model weights, private images/databases, environments, secrets, and test artifacts.
- Frontend rebuilding uses the existing Codex-bundled Node and project-local npm. Running the finished application does not.

## Localization

English and Saudi Arabic are supported with offline system fonts. Browser-native file pickers, date-picker chrome, and print dialogs follow the browser/operating-system language; application labels are translated. User names, notes, configured site/location names, and identifiers intentionally retain their stored text. CSV uses UTF-8 BOM; actual Excel import and physical printing remain manual acceptance checks.

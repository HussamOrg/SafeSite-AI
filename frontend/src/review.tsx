import { present, t, tv, formatDate, formatNumber, useLanguage, setLanguage, getLanguage, errorText, systemLabel, systemNotes } from './i18n';
import React, { useState, useRef } from 'react';
import { Check, Plus, Eye, ZoomIn, ZoomOut, ChevronDown } from 'lucide-react';
import { api, send } from './api';
import type { Inspection, Violation, Settings } from './types';
const rejectionReasons = ['Incorrect AI detection', 'Required PPE is present', 'Object incorrectly classified', 'Duplicate detection', 'Insufficient visual evidence', 'Other'];
const unableReasons = ['No person visible', 'Poor image quality', 'PPE obscured or not visible', 'Insufficient visual evidence', 'Other'];
const enforcementOptions = ['No disciplinary action', 'Verbal warning', 'Written warning', 'Issue violation ticket', 'Manually restrict site entry until corrected', 'Other'];
const correctiveOptions = ['No corrective action recorded', 'Provide required PPE', 'Worker instructed to wear required PPE', 'Safety awareness instruction', 'Replace damaged or unsuitable PPE', 'Refer to responsible supervisor', 'Other'];
const readable = (name: string) => tv(name === 'NO-Hardhat' ? 'Missing Hardhat' : name === 'NO-Safety Vest' ? 'Missing Safety Vest' : name);
const dateLabel = formatDate;
function Badge({ text }: {
    text: string;
}) { return <span className={`badge ${text === 'Verified Non-Compliant' || text === 'Confirmed' ? 'danger' : text === 'Verified Compliant' || text === 'Resolved' ? 'success' : text === 'Pending Review' || text === 'Unable to Verify' ? 'warning' : 'neutral'}`}>{present(text)}</span>; }
function Field({ label, children }: {
    label: string;
    children: React.ReactElement;
}) {
    return <label className="field"><span>{present(label)}</span>{React.cloneElement(children as React.ReactElement<{
            'aria-label'?: string;
        }>, { 'aria-label': tv(label) })}</label>;
}
function Options({ value, options, onChange, label }: {
    value: string;
    options: string[];
    onChange: (v: string) => void;
    label: string;
}) { return <Field label={present(label)}><select value={value} onChange={e => onChange(e.target.value)}>{options.map(x => <option key={x} value={x}>{present(x)}</option>)}</select></Field>; }
function ErrorBox({ message }: {
    message: string;
}) { return <div className="notice error" role="alert">{errorText(message)}</div>; }
function Evidence({ item, selected, focus, onSelect }: {
    item: Inspection;
    selected: number | null;
    focus: boolean;
    onSelect: (id: number) => void;
}) {
    const chosen = item.violations.find(v => v.id === selected);
    const box = chosen?.box;
    const margin = box ? Math.max(box[2] - box[0], box[3] - box[1]) * .3 : 0;
    const x = box ? Math.max(0, box[0] - margin) : 0, y = box ? Math.max(0, box[1] - margin) : 0;
    const view = focus && box ? [x, y, Math.min(item.width, box[2] + margin) - x, Math.min(item.height, box[3] + margin) - y] : [0, 0, item.width, item.height];
    const font = Math.max(12, item.width / 60), used: number[][] = [];
    return <svg className="annotated-svg" viewBox={view.join(' ')} role="img" aria-label={t("ui_annotated_photograph_with_linked_violation_re_8c9b14")}>
 <image href={item.original_url} width={item.width} height={item.height}/>
 {item.detections.map(d => {
            const v = item.violations.find(v => v.source === 'AI' && v.detection_id === d.id);
            const active = v?.id === selected;
            const color = active ? '#f59e0b' : d.class_name === 'Person' ? '#2563eb' : d.class_name.startsWith('NO-') ? '#dc2626' : '#15803d';
            const label = (v ? v.reference + ' · ' : '') + readable(d.class_name);
            const w = Math.min(item.width, label.length * font * .56 + 10), h = font * 1.6;
            const lx = Math.max(0, Math.min(d.box[0], item.width - w));
            let ly = Math.max(0, d.box[1] - h);
            if (!focus) {
                for (let attempt = 0; attempt < item.detections.length + 2; attempt++) {
                    if (!used.some(r => lx < r[0] + r[2] && lx + w > r[0] && ly < r[1] + r[3] && ly + h > r[1]))
                        break;
                    ly = (ly + h + 3 + h > item.height) ? 0 : ly + h + 3;
                }
                used.push([lx, ly, w, h]);
            }
            return <g key={d.id} data-detection-id={d.id} data-finding-id={v?.id} data-selected={active ? 'true' : 'false'} opacity={selected && !active?.valueOf() ? .55 : 1} onClick={() => v && onSelect(v.id)} style={{ cursor: v ? 'pointer' : 'default' }}>
   <title>{present(label)}</title><rect x={d.box[0]} y={d.box[1]} width={Math.max(1, d.box[2] - d.box[0])} height={Math.max(1, d.box[3] - d.box[1])} fill="none" stroke={color} strokeWidth={active ? Math.max(5, item.width / 180) : Math.max(2, item.width / 400)}/>
   <rect x={lx} y={ly} width={w} height={h} rx={2} fill={color}/><text direction={getLanguage()==='ar'?'rtl':'ltr'} x={getLanguage()==='ar'?lx+w-5:lx+5} y={ly + font * 1.15} fill="white" fontSize={font} fontFamily="Segoe UI,Arial">{present(label)}</text>
  </g>;
        })}</svg>;
}
function Finding({ v, reviewer, selected, select, refresh, notify }: {
    v: Violation;
    reviewer: string;
    selected: boolean;
    select: () => void;
    refresh: () => Promise<void>;
    notify: (s: string) => void;
}) {
    const [notes, setNotes] = useState(''), [reason, setReason] = useState(rejectionReasons[0]), [rejecting, setRejecting] = useState(false);
    const [error, setError] = useState(''), [busy, setBusy] = useState(false), [actionOpen, setActionOpen] = useState(false);
    const [enforcement, setEnforcement] = useState(enforcementOptions[0]), [corrective, setCorrective] = useState(correctiveOptions[0]);
    const [description, setDescription] = useState(''), [responsible, setResponsible] = useState(''), [target, setTarget] = useState(''), [status, setStatus] = useState('Open'), [resolution, setResolution] = useState(''), [verified, setVerified] = useState(false);
    async function run(work: () => Promise<unknown>, message: string) {
        if (busy)
            return;
        setError('');
        if (!reviewer.trim()) {
            setError('Enter your supervisor name above.');
            return;
        }
        setBusy(true);
        try {
            await work();
            await refresh();
            notify(message);
        }
        catch (e) {
            setError((e as Error).message);
        }
        finally {
            setBusy(false);
        }
    }
    return <article className={`finding ${selected ? 'selected-finding' : ''}`} id={`finding-${v.id}`}>
 <div className="finding-heading"><div><strong>{v.reference}{t("ui__missing_ee8853")}{tv(v.category)}</strong><small>{v.source === 'AI' ? t("message_6493f062a4b3", { v0: formatNumber((v.confidence || 0) * 100) }) : tv('Human finding · no AI bounding box')}</small></div><div className="badge-group"><Badge text={v.review_status}/>{v.resolution_status && <Badge text={v.resolution_status}/>}</div></div>
 {v.box && <button type="button" className="button evidence-link" aria-pressed={selected} onClick={select}><Eye size={16}/>{t("ui_show_ad405a")}{v.reference}{t("ui_in_photograph_066bf0")}</button>}
 {v.review_status === 'Pending Review' ? <div className="quick-review">
 <details><summary>{t("ui_additional_notes_optional__0ee1f7")}</summary><Field label={t("message_19dce10c21b1", { v0: v.reference })}><textarea maxLength={3000} value={notes} onChange={e => setNotes(e.target.value)}/></Field></details>
 <div className="button-row"><button className="button primary" disabled={busy} onClick={() => run(() => send(`/violations/${v.id}/review`, { reviewer, notes, status: 'Confirmed' }), 'Violation confirmed. Inspection outcome updated automatically.')}><Check size={16}/>{t("ui_confirm_violation_f507ab")}</button><button className="button secondary" disabled={busy} onClick={() => setRejecting(!rejecting)}>{t("ui_reject_finding_695439")}</button></div>
 {rejecting && <form className="form-stack action-form" onSubmit={e => { e.preventDefault(); run(() => send(`/violations/${v.id}/review`, { reviewer, notes, reason, status: 'Rejected' }), 'Finding rejected; original AI evidence retained.'); }}><Options label={t("ui_rejection_reason_ee5904")} value={reason} options={rejectionReasons} onChange={setReason}/><Field label={reason === 'Other' ? tv('Explanation (required)') : tv('Additional rejection notes (optional)')}><textarea required={reason === 'Other'} maxLength={3000} value={notes} onChange={e => setNotes(e.target.value)}/></Field><button className="button secondary" disabled={busy}>{t("ui_save_rejection_91d3fd")}</button></form>}
 </div> : <p className="review-note">{v.rejection_reason && <strong>{tv(v.rejection_reason)}{t("ui___94c67d")}</strong>}{v.notes}<small>{v.reviewer && t('reviewed_by',{name:v.reviewer})}</small></p>}
 {v.actions.length > 0 && <details className="action-history"><summary>{t("ui_action_history__daa9a6")}{formatNumber(v.actions.length)}{t("ui___e7064f")}</summary>{v.actions.map(a => <div key={a.id}><Badge text={a.status}/><p><strong>{t("ui_enforcement__b52697")}</strong> {tv(a.enforcement || 'Legacy record — not specified')}</p><p><strong>{t("ui_correction__f3323f")}</strong> {a.corrective_option ? tv(a.corrective_option) : a.description}</p>{a.description && a.description !== a.corrective_option && <p>{a.description}</p>}<small>{a.responsible ? t("message_746c5a39d6d9", { v0: a.responsible }) : ''}{a.target_date ? t("message_5dbb376d33a3", { v0: a.target_date }) : ''}{a.reviewer}{t("ui___d3dacf")}{dateLabel(a.created_at)}</small>{a.resolution_notes && <p>{a.resolution_notes === 'Correction verified complete by supervisor.' ? tv(a.resolution_notes) : a.resolution_notes}</p>}</div>)}</details>}
 {v.review_status === 'Confirmed' && v.resolution_status !== 'Resolved' && <div className="button-row"><button className="button secondary" onClick={() => setActionOpen(!actionOpen)}>{actionOpen ? tv('Close action form') : tv('Record action')}</button><button className="button secondary" onClick={() => { setActionOpen(true); setStatus('Resolved'); setCorrective('Provide required PPE'); setVerified(false); }}>{t("ui_corrected_now_4835ea")}</button></div>}
 {actionOpen && <form className="form-stack action-form" onSubmit={e => { e.preventDefault(); run(async () => { await send(`/violations/${v.id}/actions`, { reviewer, notes: description, enforcement, corrective_option: corrective, description, responsible, target_date: target || null, status, resolution_notes: resolution, correction_verified: verified }); setActionOpen(false); }, 'Action recorded.'); }}>
 <Options label={t("ui_warning_enforcement_action_614687")} value={enforcement} options={enforcementOptions} onChange={setEnforcement}/>
 <p className="caption">{t("ui_records_a_decision_by_safety_personnel_no_pen_619856")}</p>
 <Options label={t("ui_corrective_action_4f35b9")} value={corrective} options={correctiveOptions} onChange={setCorrective}/>
 <Field label={enforcement === 'Other' || corrective === 'Other' ? tv('Action description (required)') : tv('Action notes (optional)')}><textarea required={enforcement === 'Other' || corrective === 'Other'} maxLength={3000} value={description} onChange={e => setDescription(e.target.value)}/></Field>
 <Options label={t("ui_resolution_status_3d6adc")} value={status} options={['Open', 'In Progress', 'Resolved']} onChange={setStatus}/>
 {status === 'Resolved' && <><label className="checkbox"><input type="checkbox" checked={verified} onChange={e => setVerified(e.target.checked)} required/><span>{t("ui_i_verified_that_the_unsafe_condition_was_corr_c58c16")}</span></label><Field label={t("ui_completion_notes_optional__6fe5b2")}><textarea maxLength={3000} value={resolution} onChange={e => setResolution(e.target.value)}/></Field></>}
 <details><summary>{t("ui_responsibility_target_date_optional__1a6c32")}</summary><div className="grid-two"><Field label={t("ui_responsible_person_department_6f58d3")}><input maxLength={120} value={responsible} onChange={e => setResponsible(e.target.value)}/></Field><Field label={t("ui_target_completion_date_78aa66")}><input type="date" value={target} onChange={e => setTarget(e.target.value)}/></Field></div></details>
 <button className="button primary" disabled={busy}>{t("ui_save_action_2ccd1d")}</button></form>}{error && <ErrorBox message={error}/>}</article>;
}
export function InspectionDetail({ initial, settings, notify }: {
    initial: Inspection;
    settings: Settings;
    notify: (s: string) => void;
}) {
    const [item, setItem] = useState(initial), [mode, setMode] = useState('compare'), [selected, setSelected] = useState<number | null>(null), [focus, setFocus] = useState(false);
    const [reviewer, setReviewer] = useState(() => sessionStorage.getItem('safesite-supervisor') ?? settings.reviewer_name);
    const [notes, setNotes] = useState(''), [outcome, setOutcome] = useState('Verified Compliant'), [reason, setReason] = useState(unableReasons[0]), [checked, setChecked] = useState(false);
    const [manualOpen, setManualOpen] = useState(false), [category, setCategory] = useState('Hardhat'), [manualNotes, setManualNotes] = useState(''), [busy, setBusy] = useState(false), [error, setError] = useState('');
    const evidence = useRef<HTMLDivElement>(null);
    const refresh = async () => setItem(await api<Inspection>(`/inspections/${item.id}`));
    async function run(work: () => Promise<unknown>, message: string) {
        if (busy)
            return;
        setBusy(true);
        setError('');
        try {
            await work();
            await refresh();
            notify(message);
        }
        catch (e) {
            setError((e as Error).message);
        }
        finally {
            setBusy(false);
        }
    }
    function select(id: number) { setSelected(id); setMode('annotated'); setFocus(false); evidence.current?.scrollIntoView({ block: 'start', behavior: 'auto' }); }
    const selectedFinding = item.violations.find(v => v.id === selected);
    return <><div className="page-heading"><div><p className="eyebrow">{t("ui_inspection_record_bcc234")}</p><h1>{item.reference}</h1><p>{item.site_name}{t("ui___d3dacf")}{item.location}{t("ui___d3dacf")}{dateLabel(item.created_at)}</p></div>{!item.saved ? <button className="button primary" disabled={busy} onClick={() => run(() => send(`/inspections/${item.id}/save`), 'Inspection saved.')}><Check size={18}/>{t("ui_save_inspection_becb5e")}</button> : <a className="button secondary" href="#inspect"><Plus size={18}/>{t("ui_new_inspection_4ad045")}</a>}</div>
 {error && <ErrorBox message={error}/>}{!item.saved && <div className="notice amber">{t("ui_analysis_draft_save_to_include_this_inspectio_423c38")}</div>}
 <div className="outcome-banner"><Badge text={item.outcome}/><span>{item.potential_findings ? t("message_a16942ec36b0", { v0: item.potential_findings }) : tv(item.review_progress)}</span>{item.verification_outcome && <small>{t("ui_last_full_photo_verification__de804c")}{tv(item.verification_outcome)}{item.verification_outcome !== item.outcome ? tv(' (superseded by later evidence)') : ''}</small>}</div>
 <div className="inspection-counts"><span><strong>{formatNumber(item.person_detections)}</strong>{t("ui_person_detections_a81614")}<small>{t("ui_not_unique_workers_cf41c6")}</small></span><span><strong>{formatNumber(item.potential_findings)}</strong>{t("ui_potential_violations_7b3392")}<small>{t("ui_awaiting_review_7ba370")}</small></span><span><strong>{formatNumber(item.missing_hardhat)}</strong>{t("ui_missing_hardhat_170fa2")}<small>{t("ui_ai_detections_3e20e3")}</small></span><span><strong>{formatNumber(item.missing_vest)}</strong>{t("ui_missing_safety_vest_21a1e8")}<small>{t("ui_ai_detections_3e20e3")}</small></span></div>
 <section className="panel" ref={evidence}><div className="panel-heading"><div><h2>{t("ui_photographic_evidence_322b6f")}</h2><p>{selectedFinding ? t("message_36fe9e64cf0e", { v0: selectedFinding.reference }) : tv('Select a finding to highlight its detection.')}</p></div><div className="segmented">{['original', 'annotated', 'compare'].map(m => <button key={m} className={mode === m ? 'selected' : ''} onClick={() => setMode(m)}>{tv(m[0].toUpperCase() + m.slice(1))}</button>)}</div></div>
 <div className={`evidence ${mode === 'compare' ? 'comparison' : ''}`}>{mode !== 'annotated' && <figure><img src={item.original_url} alt={t("ui_original_inspection_photograph_ebe599")}/><figcaption>{t("ui_original_photograph_b08cf9")}</figcaption></figure>}{mode !== 'original' && <figure><Evidence {...{ item, selected, focus }} onSelect={setSelected}/><figcaption>{t("ui_annotated_photograph_references_link_directly_d14e3b")}</figcaption></figure>}</div>
 {selectedFinding?.box && <div className="evidence-controls"><button className="button secondary" onClick={() => { setMode('annotated'); setFocus(!focus); }}>{focus ? <ZoomOut size={16}/> : <ZoomIn size={16}/>} {focus ? tv('Show full photograph') : tv('Focus selected detection')}</button><button className="button subtle" onClick={() => { setSelected(null); setFocus(false); }}>{t("ui_clear_selection_247fd6")}</button></div>}
 {item.notes && <p className="context-note"><strong>{t("ui_inspection_notes__e08633")}</strong> {item.notes}</p>}</section>
 <section className="panel detection-summary"><div className="panel-heading"><div><h2>{t("ui_ai_detection_results_9dd6c6")}</h2><p>{t("ui_original_ai_findings_are_retained_for_auditin_c84bb2")}</p></div></div><div className="ppe-summary">{['Person', 'Hardhat', 'Safety Vest', 'NO-Hardhat', 'NO-Safety Vest'].map(name => <span key={name}>{readable(name)} <strong>{formatNumber(item.detections.filter(d => d.class_name === name).length)}</strong></span>)}</div><p className="panel-footnote">{t("ui_positive_ppe_detections_and_no_detected_viola_fbf383")}</p>
 <details className="advanced-details"><summary>{t("ui_advanced_technical_details_1ac38e")}</summary><div className="technical-meta"><span>{t("ui_model__c30caf")}{item.model_version}</span><span>{t("ui_confidence_threshold__2b8393")}{item.confidence}</span><span>{t("ui_inference__fcb530")}{(item.inference_ms / 1000).toFixed(2)}{t("ui_s_06d1d8")}</span><span>{t("ui_image__dba03e")}{item.width}{t("ui___487162")}{item.height}</span><span>{t("ui_inference_size__4006f9")}{item.config.image_size}</span><span>{t("ui_model_sha_256__b4a139")}{item.model_sha256}</span><span>{t("ui_original_outcome_record__68da62")}{tv(item.original_outcome)}</span></div><div className="table-wrap"><table><thead><tr><th>{t("ui_detection_id_4b8dc4")}</th><th>{t("ui_class_41ff35")}</th><th>{t("ui_confidence_82fa7d")}</th><th>{t("ui_bounding_box_732530")}</th></tr></thead><tbody>{item.detections.map(d => <tr key={d.id}><td>{d.id}</td><td>{readable(d.class_name)}</td><td>{(d.confidence * 100).toFixed(1)}{t("ui___4345cb")}</td><td>{d.box.join(', ')}</td></tr>)}</tbody></table></div></details></section>
 {item.saved && <section className="panel"><div className="panel-heading"><div><h2>{t("ui_review_findings_0d06e0")}</h2><p>{item.potential_findings ? tv('Confirm or reject the highlighted exceptions.') : tv('No findings awaiting review. Full-photograph verification is optional.')}</p></div></div><div className="form-stack"><Field label={t("ui_supervisor_name_7e8bfd")}><input value={reviewer} maxLength={120} onChange={e => { setReviewer(e.target.value); sessionStorage.setItem('safesite-supervisor', e.target.value); }} placeholder={t("ui_remembered_for_this_browser_session_83867f")}/></Field><small className="caption">{t("ui_name_attribution_only_not_secure_authenticati_72985f")}</small></div>
 <div className="findings-list">{item.violations.map(v => <Finding key={v.id} v={v} reviewer={reviewer} selected={selected === v.id} select={() => select(v.id)} refresh={refresh} notify={notify}/>)}</div>
 <div className="manual-area"><button className="button secondary" onClick={() => setManualOpen(!manualOpen)}><Plus size={16}/>{manualOpen ? tv('Cancel manual finding') : tv('Record a missed violation')}</button>{manualOpen && <form className="form-stack action-form" onSubmit={e => { e.preventDefault(); run(async () => { await send(`/inspections/${item.id}/manual-findings`, { reviewer, category, notes: manualNotes }); setManualOpen(false); setManualNotes(''); }, 'Manual violation recorded. Inspection is non-compliant.'); }}><Options label={t("ui_missing_ppe_category_cb206e")} value={category} options={['Hardhat', 'Safety Vest']} onChange={setCategory}/><Field label={t("ui_manual_finding_evidence_0cd5a7")}><textarea required maxLength={3000} value={manualNotes} onChange={e => setManualNotes(e.target.value)}/></Field><small>{t("ui_human_findings_are_not_assigned_an_ai_boundin_af543f")}</small><button className="button primary" disabled={busy || !reviewer.trim()}>{t("ui_save_manual_finding_fb69b5")}</button></form>}</div>
 <details className="optional-verification"><summary>{t("ui_verify_inspection_79e824")}<span>{t("ui_optional_full_photograph_review_7e995e")}</span></summary><form className="form-stack" onSubmit={e => { e.preventDefault(); run(() => send(`/inspections/${item.id}/reviews`, { reviewer, notes, outcome, reason: outcome === 'Unable to Verify' ? reason : null, photograph_reviewed: checked }), 'Full-photograph verification recorded.'); }}><Options label={t("ui_verification_outcome_ca4964")} value={outcome} options={['Verified Compliant', 'Verified Non-Compliant', 'Unable to Verify']} onChange={setOutcome}/>{outcome === 'Unable to Verify' && <Options label={t("ui_unable_to_verify_reason_eed360")} value={reason} options={unableReasons} onChange={setReason}/>}<Field label={outcome === 'Unable to Verify' && reason === 'Other' ? tv('Supervisor Notes (required for Other)') : tv('Supervisor Notes (optional)')}><textarea maxLength={3000} required={outcome === 'Unable to Verify' && reason === 'Other'} value={notes} onChange={e => setNotes(e.target.value)}/></Field><label className="checkbox"><input type="checkbox" checked={checked} onChange={e => setChecked(e.target.checked)} required/><span>{t("ui_i_reviewed_the_complete_photograph__d535f4")}</span></label><button className="button primary" disabled={busy || !reviewer.trim() || !checked}>{t("ui_save_verification_6c2019")}</button></form></details></section>}
 <details className="panel history-details"><summary>{t("ui_review_action_history__a1d631")}{formatNumber(item.reviews.length)}{t("ui___e7064f")}</summary><div className="timeline">{item.reviews.map(r => <article key={r.id}><span className="timeline-dot"/><div><strong>{systemLabel(r.decision)}</strong>{r.notes && <p>{systemNotes(r.decision,r.notes)}</p>}<small>{r.reviewer}{t("ui___d3dacf")}{dateLabel(r.created_at)}</small></div></article>)}{!item.reviews.length && <p>{t("ui_no_human_decisions_recorded__ede411")}</p>}</div></details></>;
}

import { present, t, tv, formatDate, formatNumber, useLanguage, setLanguage, getLanguage, errorText, systemLabel } from './i18n';
import { Dashboard, Reports } from "./management";
import { InspectionDetail } from "./review";
import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { ShieldCheck, LayoutDashboard, ScanLine, TriangleAlert, History, ChartNoAxesCombined, Settings as SettingsIcon, Info, Menu, X, Plus, UploadCloud, Check, Clock, Download, Printer, ChevronLeft, ChevronRight, Search, Eye, ClipboardCheck, LoaderCircle, Building2, } from "lucide-react";
import { api, send } from "./api";
import type { Settings, Inspection, Violation, Metrics, Page } from "./types";
import "./styles.css";
const nav = [
    ["dashboard", "Overview", LayoutDashboard],
    ["inspect", "New inspection", ScanLine],
    ["violations", "Violation management", TriangleAlert],
    ["history", "Inspection history", History],
    ["reports", "Reports", ChartNoAxesCombined],
    ["settings", "Settings", SettingsIcon],
    ["about", "About SafeSite AI", Info],
] as const;
const labelDate = formatDate;
const pct = (n: number | null | undefined) => n == null ? tv("N/A") : `${formatNumber(n)}%`;
const go = (path: string) => {
    location.hash = path;
};
function Badge({ text }: {
    text: string;
}) {
    return (<span className={`badge ${text.includes("Non-Compliant") || text === "Confirmed" ? "danger" : text === "Verified Compliant" || text === "Resolved" ? "success" : text === "Rejected" ? "neutral" : "warning"}`}>
      {present(text)}
    </span>);
}
function Empty({ title = "No records yet", children, }: {
    title?: string;
    children?: React.ReactNode;
}) {
    return (<div className="empty">
      <ClipboardCheck size={30}/>
      <h3>{present(title)}</h3>
      <p>{children || tv("Your saved inspection activity will appear here.")}</p>
    </div>);
}
function Loading() {
    return (<div className="loading" role="status">
      <LoaderCircle className="spin"/>{t("ui_loading__8d20a6")}</div>);
}
function useData<T>(path: string, revision = 0) {
    const [data, setData] = useState<T | null>(null);
    const [error, setError] = useState("");
    useEffect(() => {
        let active = true;
        setError("");
        setData(null);
        api<T>(path)
            .then((x) => {
            if (active)
                setData(x);
        })
            .catch((e) => {
            if (active)
                setError(e.message);
        });
        return () => {
            active = false;
        };
    }, [path, revision]);
    return { data, error };
}
function ErrorBox({ message }: {
    message: string;
}) {
    return (<div className="notice error" role="alert">
      <TriangleAlert size={20}/>
      <span>{errorText(message)}</span>
    </div>);
}
function Field({ label, children, }: {
    label: string;
    children: React.ReactNode;
}) {
    return (<label className="field">
      <span>{present(label)}</span>
      {React.isValidElement(children) &&
            typeof children.type === "string" &&
            ["input", "select", "textarea"].includes(children.type)
            ? React.cloneElement(children as React.ReactElement<{
                "aria-label"?: string;
            }>, { "aria-label": tv(label) })
            : children}
    </label>);
}
function Dates({ start, end, setStart, setEnd, }: {
    start: string;
    end: string;
    setStart: (v: string) => void;
    setEnd: (v: string) => void;
}) {
    return (<>
      <Field label={t("ui_from_3f6605")}>
        <input type="date" value={start} onChange={(e) => setStart(e.target.value)}/>
      </Field>
      <Field label={t("ui_to_ae79ea")}>
        <input type="date" value={end} min={start} onChange={(e) => setEnd(e.target.value)}/>
      </Field>
    </>);
}
function Pager({ total, page, size, setPage, }: {
    total: number;
    page: number;
    size: number;
    setPage: (n: number) => void;
}) {
    return (<div className="pager">
      <span>
        {total
            ? t("message_cc6efa417620", { v0: (page - 1) * size + 1, v1: Math.min(page * size, total), v2: total }) : tv("0 records")}
      </span>
      <div>
        <button className="icon-button" aria-label={t("ui_previous_page_81f547")} disabled={page <= 1} onClick={() => setPage(page - 1)}>
          <ChevronLeft size={18}/>
        </button>
        <span>{t("ui_page_108d9e")}{formatNumber(page)}</span>
        <button className="icon-button" aria-label={t("ui_next_page_4bfc19")} disabled={page * size >= total} onClick={() => setPage(page + 1)}>
          <ChevronRight size={18}/>
        </button>
      </div>
    </div>);
}
function InspectionTable({ items }: {
    items: Inspection[];
}) {
    if (!items.length)
        return <Empty />;
    return (<div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>{t("ui_inspection_d3ce46")}</th>
            <th>{t("ui_site_location_88444c")}</th>
            <th>{t("ui_ai_evidence_b925c3")}</th>
            <th>{t("ui_outcome_d3f061")}</th>
            <th>{t("ui_review_e29a79")}</th>
            <th>
              <span className="sr-only">{t("ui_open_cf9b77")}</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {items.map((i) => (<tr key={i.id}>
              <td>
                <a href={`#inspection/${i.id}`} className="reference">
                  {i.reference}
                </a>
                <small>{labelDate(i.created_at)}</small>
              </td>
              <td>
                {i.site_name}
                <small>{i.location}</small>
              </td>
              <td>
                {formatNumber(i.person_detections)}{t("ui_person_detections_7fa3d3")}<small>
                  {formatNumber(i.detection_count)}{t("ui_total_detections__0b6493")}{i.model_version}
                </small>
              </td>
              <td>
                <Badge text={i.outcome}/>
              </td>
              <td>
                {i.potential_findings === 0 ? (<span className="text-success">{t("ui_no_pending_findings_b76744")}</span>) : (<span className="text-warning">{t("ui_pending_findings_d52e5e")}</span>)}
              </td>
              <td>
                <a className="icon-button" href={`#inspection/${i.id}`} aria-label={t("message_760db3e24be4", { v0: i.reference })}>
                  <Eye size={18}/>
                </a>
              </td>
            </tr>))}
        </tbody>
      </table>
    </div>);
}
function InspectionPage({ settings, notify, }: {
    settings: Settings;
    notify: (s: string) => void;
}) {
    const [file, setFile] = useState<File | null>(null);
    const [preview, setPreview] = useState("");
    const [locationValue, setLocation] = useState(settings.locations[0]);
    const [notes, setNotes] = useState("");
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState("");
    const [drag, setDrag] = useState(false);
    const input = useRef<HTMLInputElement>(null);
    const key = useRef(crypto.randomUUID());
    useEffect(() => {
        if (!file) {
            setPreview("");
            return;
        }
        const url = URL.createObjectURL(file);
        setPreview(url);
        return () => URL.revokeObjectURL(url);
    }, [file]);
    function choose(f: File | undefined) {
        if (!f)
            return;
        if (!/\.(jpe?g|png)$/i.test(f.name) ||
            !["image/jpeg", "image/png"].includes(f.type)) {
            setError("Choose a JPG, JPEG, or PNG image.");
            return;
        }
        if (f.size > 10 * 1024 * 1024) {
            setError("Maximum file size is 10 MB.");
            return;
        }
        setFile(f);
        setError("");
        key.current = crypto.randomUUID();
    }
    async function analyze(e: React.FormEvent) {
        e.preventDefault();
        if (!file || busy)
            return;
        setBusy(true);
        setError("");
        const body = new FormData();
        body.append("file", file);
        body.append("site_id", String(settings.site_id));
        body.append("location", locationValue);
        body.append("notes", notes);
        body.append("request_key", key.current);
        try {
            const item = await api<Inspection>("/inspections/analyze", {
                method: "POST",
                body,
            });
            go("inspection/" + item.id);
            notify("Analysis complete. Review the evidence, then save the inspection.");
        }
        catch (e) {
            setError((e as Error).message);
        }
        finally {
            setBusy(false);
        }
    }
    return (<>
      <div className="page-heading">
        <div>
          <p className="eyebrow">{t("ui_photo_based_inspection_dacb8b")}</p>
          <h1>{t("ui_new_ai_inspection_a8dca0")}</h1>
          <p>{t("ui_upload_a_photograph_review_the_evidence_make__18b71b")}</p>
        </div>
        <span className="badge neutral">{t("ui_cpu__1e1382")}{settings.model_version}</span>
      </div>
      <div className="steps">
        <span className="active">
          <b>{t("ui_1_356a19")}</b>{t("ui_upload_photograph_947917")}</span>
        <span>
          <b>{t("ui_2_da4b92")}</b>{t("ui_analyze_save_e14c17")}</span>
        <span>
          <b>{t("ui_3_77de68")}</b>{t("ui_supervisor_review_4dc1d4")}</span>
      </div>
      <form onSubmit={analyze}>
        <div className="inspection-grid">
          <section className="panel">
            <div className="panel-heading">
              <div>
                <h2>{t("ui_inspection_photograph_fb9ab0")}</h2>
                <p>{t("ui_use_a_clear_view_of_the_entrance_or_inspectio_07f6c8")}</p>
              </div>
            </div>
            <div className={`dropzone ${drag ? "drag" : ""} ${preview ? "has-image" : ""}`} onDragOver={(e) => {
            e.preventDefault();
            setDrag(true);
        }} onDragLeave={() => setDrag(false)} onDrop={(e) => {
            e.preventDefault();
            setDrag(false);
            if (!busy)
                choose(e.dataTransfer.files[0]);
        }}>
              {preview ? (<>
                  <img src={preview} alt={t("ui_selected_inspection_photograph_02a12a")}/>
                  <div className="preview-caption">
                    <span>{file?.name}</span>
                    <button type="button" className="button secondary" disabled={busy} onClick={() => input.current?.click()}>{t("ui_change_image_3d8fc3")}</button>
                  </div>
                </>) : (<>
                  <span className="upload-icon">
                    <UploadCloud size={34}/>
                  </span>
                  <h3>{t("ui_drag_your_photograph_here_6e3434")}</h3>
                  <p>{t("ui_or_select_an_image_from_your_computer_828ef7")}</p>
                  <button type="button" className="button secondary" onClick={() => input.current?.click()}>{t("ui_choose_photograph_c7b0b6")}</button>
                  <small>{t("ui_jpg_or_png_up_to_10_mb_up_to_16_megapixels_9e2444")}</small>
                </>)}
              <input ref={input} type="file" accept="image/jpeg,image/png" aria-label={t("ui_inspection_photograph_fb9ab0")} className="sr-only" disabled={busy} onChange={(e) => choose(e.target.files?.[0])}/>
            </div>
          </section>
          <section className="panel">
            <div className="panel-heading">
              <div>
                <h2>{t("ui_inspection_context_ca0bf8")}</h2>
                <p>{t("ui_give_this_record_a_useful_place_in_your_histo_73b21a")}</p>
              </div>
            </div>
            <div className="form-stack">
              <Field label={t("ui_site_5b6825")}>
                <select value={settings.site_id} disabled>
                  <option value={settings.site_id}>{settings.site_name}</option>
                </select>
              </Field>
              <Field label={t("ui_inspection_location_0a2828")}>
                <select value={locationValue} disabled={busy} onChange={(e) => {
            setLocation(e.target.value);
            key.current = crypto.randomUUID();
        }}>
                  {settings.locations.map((l) => (<option key={l} value={l}>{l}</option>))}
                </select>
              </Field>
              <Field label={t("ui_inspection_notes_optional__c99a15")}>
                <textarea rows={4} maxLength={3000} value={notes} disabled={busy} onChange={(e) => {
            setNotes(e.target.value);
            key.current = crypto.randomUUID();
        }} placeholder={t("ui_shift_conditions_or_context_for_the_reviewer_6852b7")}/>
              </Field>
              <div className="config-summary">
                <span>{t("ui_required_ppe_9e43b7")}</span>
                <strong>
                  {[
            settings.require_hardhat && tv("Hardhat"),
            settings.require_vest && tv("Safety Vest"),
        ]
            .filter(Boolean)
            .join(" + ") || tv("None configured")}
                </strong>
                <small>{t("ui_confidence_ef13db")}{pct(settings.confidence * 100)}{t("ui__image_size_229975")}{" "}
                  {formatNumber(settings.image_size)}
                </small>
              </div>
              <button className="button primary full" disabled={!file || busy || !settings.model_ready}>
                {busy ? (<LoaderCircle className="spin" size={18}/>) : (<ScanLine size={18}/>)}{" "}
                {busy ? tv("Analyzing on CPU…") : tv("Analyze image")}
              </button>
              {busy && (<p role="status" className="caption">{t("ui_keep_this_page_open_only_one_image_is_analyze_28aee1")}</p>)}
              {!settings.model_ready && (<ErrorBox message="AI model is unavailable. Check server logs and model configuration."/>)}
            </div>
          </section>
        </div>
      </form>
      {error && <ErrorBox message={error}/>}
      <div className="notice">
        <Info size={20}/>
        <span>{t("upload_local_note")}</span>
      </div>
    </>);
}
function DetailLoader({ id, settings, notify, }: {
    id: string;
    settings: Settings;
    notify: (s: string) => void;
}) {
    const { data, error } = useData<Inspection>(`/inspections/${encodeURIComponent(id)}`);
    return error ? (<ErrorBox message={error}/>) : data ? (<InspectionDetail key={id} initial={data} settings={settings} notify={notify}/>) : (<Loading />);
}
function HistoryPage({ settings }: {
    settings: Settings;
}) {
    const [q, setQ] = useState("");
    const [status, setStatus] = useState(new URLSearchParams(location.hash.split("?")[1] || "").get("status") || "");
    const [start, setStart] = useState(new URLSearchParams(location.hash.split("?")[1] || "").get("start") || "");
    const [end, setEnd] = useState(new URLSearchParams(location.hash.split("?")[1] || "").get("end") || "");
    const [page, setPage] = useState(1);
    useEffect(() => setPage(1), [q, status, start, end]);
    const params = new URLSearchParams({
        q,
        status,
        page: String(page),
        page_size: String(settings.page_size),
    });
    if (start)
        params.set("start", start);
    if (end)
        params.set("end", end);
    const { data, error } = useData<Page<Inspection>>("/inspections?" + params);
    return (<>
      <div className="page-heading">
        <div>
          <p className="eyebrow">{t("ui_persistent_records_de014e")}</p>
          <h1>{t("ui_inspection_history_5220ce")}</h1>
          <p>{t("ui_trace_each_inspection_from_ai_evidence_to_a_v_eacdae")}</p>
        </div>
        <a href="#inspect" className="button primary">
          <Plus size={18}/>{t("ui_new_inspection_37ac49")}</a>
      </div>
      <div className="toolbar filters">
        <Field label={t("ui_search_records_2495e6")}>
          <div className="search-input">
            <Search size={17}/>
            <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder={t("ui_reference_site_location_notes_b32465")}/>
          </div>
        </Field>
        <Field label={t("ui_outcome_review_aafb87")}>
          <select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">{t("ui_all_records_475181")}</option>
            {[
            "Awaiting review",
            "Pending Review",
            "Unable to Verify", "No Violations Detected", "No Confirmed Violations",
            "Verified Compliant",
            "Verified Non-Compliant",
        ].map((s) => (<option key={s} value={s}>{present(s)}</option>))}
          </select>
        </Field>
        <Dates {...{ start, end, setStart, setEnd }}/>
      </div>
      {error ? (<ErrorBox message={error}/>) : !data ? (<Loading />) : (<section className="panel">
          <div className="panel-heading">
            <h2>{t("ui_saved_inspections_bbc214")}</h2>
            <span className="badge neutral">{formatNumber(data.total)}{t("ui_records_c7b997")}</span>
          </div>
          <InspectionTable items={data.items}/>
          <Pager total={data.total} page={page} size={settings.page_size} setPage={setPage}/>
        </section>)}
    </>);
}
function ViolationsPage({ settings }: {
    settings: Settings;
}) {
    const [q, setQ] = useState("");
    const [status, setStatus] = useState(new URLSearchParams(location.hash.split("?")[1] || "").get("status") || "");
    const [category, setCategory] = useState("");
    const [start, setStart] = useState(new URLSearchParams(location.hash.split("?")[1] || "").get("start") || "");
    const [end, setEnd] = useState(new URLSearchParams(location.hash.split("?")[1] || "").get("end") || "");
    const [page, setPage] = useState(1);
    useEffect(() => setPage(1), [q, status, category, start, end]);
    const params = new URLSearchParams({
        q,
        status,
        category,
        page: String(page),
        page_size: String(settings.page_size),
    });
    if (start)
        params.set("start", start);
    if (end)
        params.set("end", end);
    const { data, error } = useData<Page<Violation>>("/violations?" + params);
    return (<>
      <div className="page-heading">
        <div>
          <p className="eyebrow">{t("ui_review_follow_through_f69243")}</p>
          <h1>{t("ui_violation_management_5b1b32")}</h1>
          <p>{t("ui_validate_ai_evidence_and_track_confirmed_find_1aba87")}</p>
        </div>
        <a href="#history" className="button secondary">
          <History size={18}/>{t("ui_inspection_history_4e6f45")}</a>
      </div>
      <div className="toolbar filters">
        <Field label={t("ui_search_findings_146969")}>
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder={t("ui_reference_site_location_notes_b32465")}/>
        </Field>
        <Field label={t("ui_review_resolution_f9fde1")}>
          <select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">{t("ui_all_statuses_640517")}</option>
            {[
            "Pending Review",
            "Confirmed",
            "Rejected",
            "Unresolved", "Open",
            "In Progress",
            "Resolved",
        ].map((s) => (<option key={s} value={s}>{present(s)}</option>))}
          </select>
        </Field>
        <Field label={t("ui_ppe_category_ea5a47")}>
          <select value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">{t("ui_all_ppe_a11499")}</option>
            <option value={"Hardhat"}>{t("ui_hardhat_25f45e")}</option>
            <option value={"Safety Vest"}>{t("ui_safety_vest_6e8c59")}</option>
          </select>
        </Field>
        <Dates {...{ start, end, setStart, setEnd }}/>
      </div>
      {error ? (<ErrorBox message={error}/>) : !data ? (<Loading />) : (<section className="panel">
          <div className="panel-heading">
            <h2>{t("ui_findings_register_978e63")}</h2>
            <span className="badge neutral">{formatNumber(data.total)}{t("ui_findings_3e58c3")}</span>
          </div>
          {!data.items.length ? (<Empty title={t("ui_no_findings_match_this_view_cc9128")}>{t("ui_potential_ai_violations_and_supervisor_record_0206dd")}</Empty>) : (<div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>{t("ui_finding_evidence_2bc15e")}</th>
                    <th>{t("ui_location_d219c6")}</th>
                    <th>{t("ui_source_6da13a")}</th>
                    <th>{t("ui_review_e29a79")}</th>
                    <th>{t("ui_resolution_516aae")}</th>
                    <th>{t("ui_action_97c89a")}</th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((v) => (<tr key={v.id}>
                      <td>
                        <a className="reference" href={`#inspection/${v.inspection_id}`}>
                          {v.reference}{t("ui___d3dacf")}{tv(v.category)}
                        </a>
                        <small>
                          {v.inspection_reference}{t("ui___d3dacf")}{labelDate(v.created_at)}
                        </small>
                      </td>
                      <td>
                        {v.site_name}
                        <small>{v.location}</small>
                      </td>
                      <td>
                        {v.source === "AI"
                        ? t("message_5c3db71aa335", { v0: pct((v.confidence || 0) * 100) }) : tv("Human recorded")}
                      </td>
                      <td>
                        <Badge text={v.review_status}/>
                      </td>
                      <td>
                        {v.resolution_status ? (<Badge text={v.resolution_status}/>) : (<span className="muted">{t("ui_not_applicable_67c4d0")}</span>)}
                      </td>
                      <td>
                        <a href={`#inspection/${v.inspection_id}`} className="text-link">{t("ui_review_manage_2cfc48")}</a>
                      </td>
                    </tr>))}
                </tbody>
              </table>
            </div>)}
          <Pager total={data.total} page={page} size={settings.page_size} setPage={setPage}/>
        </section>)}
      <div className="notice">
        <Info size={20}/>
        <span>{t("ui_review_status_and_resolution_status_are_separ_2da7c8")}</span>
      </div>
    </>);
}
function SettingsPage({ settings, onSaved, notify, }: {
    settings: Settings;
    onSaved: () => void;
    notify: (s: string) => void;
}) {
    const [form, setForm] = useState(settings);
    const [locations, setLocations] = useState(settings.locations.join("\n"));
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState("");
    function update<K extends keyof Settings>(key: K, value: Settings[K]) {
        setForm({ ...form, [key]: value });
    }
    async function save(e: React.FormEvent) {
        e.preventDefault();
        setBusy(true);
        setError("");
        const { site_id, model_version, model_ready, model_sha256, ...body } = form;
        try {
            await send("/settings", { ...body, locations: locations.split("\n") }, "PUT");
            onSaved();
            notify("Settings saved. Historical inspection configurations are unchanged.");
        }
        catch (e) {
            setError((e as Error).message);
        }
        finally {
            setBusy(false);
        }
    }
    return (<>
      <div className="page-heading">
        <div>
          <p className="eyebrow">{t("ui_application_configuration_aebd72")}</p>
          <h1>{t("ui_settings_c7f73b")}</h1>
          <p>{t("ui_configure_new_inspections_while_preserving_hi_4e9c66")}</p>
        </div>
      </div>
      {error && <ErrorBox message={error}/>}
      <section className="panel language-settings"><LanguageSelector/></section><form onSubmit={save}>
        <div className="grid-two">
          <section className="panel">
            <div className="panel-heading">
              <h2>{t("ui_organization_inspection_site_b55d79")}</h2>
              <Building2 size={20}/>
            </div>
            <div className="form-stack">
              <Field label={t("ui_organization_name_9eab9e")}>
                <input required maxLength={120} value={form.organization} onChange={(e) => update("organization", e.target.value)}/>
              </Field>
              <Field label={t("ui_site_name_f0e0cf")}>
                <input required maxLength={120} value={form.site_name} onChange={(e) => update("site_name", e.target.value)}/>
              </Field>
              <Field label={t("ui_inspection_locations_one_per_line__6a0906")}>
                <textarea required rows={4} value={locations} onChange={(e) => setLocations(e.target.value)}/>
              </Field>
              <Field label={t("ui_default_reviewer_name_optional__4d7fe8")}>
                <input maxLength={120} value={form.reviewer_name} onChange={(e) => update("reviewer_name", e.target.value)}/>
              </Field>
              <Field label={t("ui_records_per_page_b39f48")}>
                <select value={form.page_size} onChange={(e) => update("page_size", Number(e.target.value) as Settings["page_size"])}>
                  {[10, 20, 50].map((n) => (<option key={n} value={n}>
                      {n}
                    </option>))}
                </select>
              </Field>
            </div>
          </section>
          <section className="panel">
            <div className="panel-heading">
              <h2>{t("ui_ai_ppe_requirements_0536f0")}</h2>
              <ScanLine size={20}/>
            </div>
            <div className="form-stack">
              <div className="config-summary">
                <span>{t("ui_active_model_3d96cf")}</span>
                <strong>{settings.model_version}</strong>
                <small>
                  {settings.model_ready ? tv("Ready") : tv("Unavailable")}{t("ui__cpu_inference_only_0fbef7")}</small>
                <small className="hash">{t("ui_sha_256__032935")}{settings.model_sha256 || "Unavailable"}
                </small>
              </div>
              <Field label={t("ui_confidence_threshold_0_05_0_95__04165d")}>
                <input type="number" required min="0.05" max="0.95" step="0.01" value={form.confidence} onChange={(e) => update("confidence", Number(e.target.value))}/>
              </Field>
              <Field label={t("ui_inference_image_size_d088ba")}>
                <select value={form.image_size} onChange={(e) => update("image_size", Number(e.target.value) as Settings["image_size"])}>
                  {[320, 480, 640, 800].map((n) => (<option key={n} value={n}>
                      {n}{t("ui_pixels_ab34a4")}{n === 640 ? tv(" (default)") : ""}
                    </option>))}
                </select>
              </Field>
              <label className="checkbox">
                <input type="checkbox" checked={form.require_hardhat} onChange={(e) => update("require_hardhat", e.target.checked)}/>
                <span>{t("ui_hardhat_required_8339a4")}</span>
              </label>
              <label className="checkbox">
                <input type="checkbox" checked={form.require_vest} onChange={(e) => update("require_vest", e.target.checked)}/>
                <span>{t("ui_safety_vest_required_cd2329")}</span>
              </label>
              <p className="caption">{t("ui_disabled_requirements_do_not_generate_potenti_8df034")}</p>
            </div>
          </section>
        </div>
        <div className="settings-save">
          <button className="button primary" disabled={busy}>
            <Check size={18}/>
            {busy ? tv("Saving…") : tv("Save settings")}
          </button>
        </div>
      </form>
    </>);
}
function About() {
    return (<>
      <div className="page-heading">
        <div>
          <p className="eyebrow">{t("ui_mba_mis_611_academic_mvp_348625")}</p>
          <h1>{t("ui_about_safesite_ai_541ea7")}</h1>
          <p>{t("ui_turning_safety_data_into_smarter_decisions__484b0a")}</p>
        </div>
        <span className="brand-icon large">
          <ShieldCheck size={32}/>
        </span>
      </div>
      <section className="panel about-lead">
        <h2>{t("ui_from_a_photograph_to_an_accountable_safety_de_5466f9")}</h2>
        <p>{t("ui_entrance_gate_safety_checks_generate_observat_1f3062")}</p>
        <div className="flow">
          <span>{t("ui_collect_evidence_d9f392")}</span>
          <ChevronRight />
          <span>{t("ui_analyze_on_cpu_6cd484")}</span>
          <ChevronRight />
          <span>{t("ui_human_review_40176d")}</span>
          <ChevronRight />
          <span>{t("ui_act_measure_93766e")}</span>
        </div>
      </section>
      <div className="grid-two">
        <section className="panel prose">
          <h2>{t("ui_what_the_ai_does_4ff2bf")}</h2>
          <p>{t("ui_a_local_yolo_model_detects_people_hardhats_sa_b92a14")}</p>
          <h3>{t("ui_what_management_gains_3148ba")}</h3>
          <p>{t("ui_persistent_inspection_records_traceable_revie_d8f00b")}</p>
          <h3>{t("ui_who_it_supports_495dc3")}</h3>
          <p>{t("ui_safety_officers_hse_supervisors_site_managers_266564")}</p>
        </section>
        <section className="panel prose">
          <h2>{t("ui_human_oversight_is_essential_c146ff")}</h2>
          <p>{t("ui_no_detections_do_not_prove_compliance_ppe_ite_5291e8")}</p>
          <p>{t("ui_safesite_ai_combines_artificial_intelligence__daf18b")}</p>
          <p>{t("certification_limit")}</p><h3>{t("ui_local_data_local_processing_16d384")}</h3>
          <p>{t("ui_photographs_and_records_stay_on_this_computer_e16acd")}</p>
        </section>
      </div>
      <section className="panel prose">
        <h2>{t("ui_future_roadmap_782246")}</h2><p>{t("roadmap_status")}</p>
        <div className="roadmap-grid">{[1,2,3].map(phase=><div key={phase}><h3>{t('roadmap_phase'+phase)}</h3><p>{t('roadmap_body'+phase)}</p></div>)}</div>
      </section>
    </>);
}
function LanguageSelector() {
 const language=useLanguage();
 return <label className="language-selector"><span>{t("language_label")}</span><select aria-label={t("language_label")} value={language} onChange={e=>setLanguage(e.target.value)}><option value="en">English</option><option value="ar">العربية</option></select></label>;
}
function App() {
    useLanguage();
    const [route, setRoute] = useState(location.hash.slice(1) || "dashboard");
    const [menu, setMenu] = useState(false);
    const [collapsed, setCollapsed] = useState(false);
    const [revision, setRevision] = useState(0);
    const [toast, setToast] = useState("");
    const { data: settings, error } = useData<Settings>("/settings", revision);
    useEffect(() => {
        const fn = () => {
            setRoute(location.hash.slice(1) || "dashboard");
            setMenu(false);
            window.scrollTo(0, 0);
        };
        window.addEventListener("hashchange", fn);
        return () => window.removeEventListener("hashchange", fn);
    }, []);
    useEffect(() => {
        if (!toast)
            return;
        const t = setTimeout(() => setToast(""), 6000);
        return () => clearTimeout(t);
    }, [toast]);
    const current = route.split("?")[0].split("/")[0];
    const title = nav.find((n) => n[0] === current)?.[1] || "Inspection record";
    let content: React.ReactNode;
    if (error)
        content = <ErrorBox message={error}/>;
    else if (!settings)
        content = <Loading />;
    else
        switch (current) {
            case "dashboard":
                content = <Dashboard />;
                break;
            case "inspect":
                content = <InspectionPage settings={settings} notify={setToast}/>;
                break;
            case "inspection":
                content = (<DetailLoader id={route.split("/")[1] || ""} settings={settings} notify={setToast}/>);
                break;
            case "history":
                content = <HistoryPage settings={settings}/>;
                break;
            case "violations":
                content = <ViolationsPage settings={settings}/>;
                break;
            case "reports":
                content = <Reports />;
                break;
            case "settings":
                content = (<SettingsPage settings={settings} onSaved={() => setRevision((x) => x + 1)} notify={setToast}/>);
                break;
            case "about":
                content = <About />;
                break;
            default:
                content = (<Empty title={t("ui_page_not_found_bc3023")}>
            <a href="#dashboard">{t("ui_return_to_overview_b401f6")}</a>
          </Empty>);
        }
    return (<div className={`app ${collapsed ? "collapsed" : ""}`}>
      <a className="skip-link" href="#main-content" onClick={(e) => {
            e.preventDefault();
            document.getElementById("main-content")?.focus();
        }}>{t("ui_skip_to_content_1bcaa4")}</a>
      {menu && (<button className="sidebar-backdrop" aria-label={t("ui_close_navigation_917c4c")} onClick={() => setMenu(false)}/>)}
      <aside className={`sidebar ${menu ? "open" : ""}`}>
        <a className="brand" href="#dashboard">
          <span className="brand-icon">
            <ShieldCheck size={25}/>
          </span>
          <span>{t("ui_safesite_1cb4a6")}<b>{t("ui_ai_560040")}</b>
            <small>{t("ui_safety_intelligence_647160")}</small>
          </span>
        </a>
        <div className="workspace-label">{t("ui_workspace_703988")}</div>
        <nav aria-label={t("ui_main_navigation_efd197")}>
          {nav.map(([key, label, Icon]) => (<a key={key} aria-label={present(label)} title={present(label)} href={"#" + key} className={current === key ||
                (key === "history" && current === "inspection")
                ? "active"
                : ""} aria-current={current === key ? "page" : undefined}>
              <Icon size={20}/>
              <span>{present(label)}</span>
            </a>))}
        </nav>
        <div className="sidebar-footer">
          <div>
            <span className="local-dot"/>
            <strong>{t("ui_local_workspace_6caab2")}</strong>
          </div>
          <p>{t("ui_private_processing_on_this_computer_0b1063")}</p>
          <span>{t("ui_academic_mvp_v1_0_877713")}</span>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <div>
            <button className="icon-button menu-toggle" aria-label={t("ui_toggle_navigation_1ec0b0")} onClick={() => window.innerWidth <= 760
            ? setMenu(!menu)
            : setCollapsed(!collapsed)}>
              <Menu size={22}/>
            </button>
            <span className="breadcrumb">{t("ui_workspace_78791e")}<span>{t("ui___42099b")}</span> <strong>{present(title)}</strong>
            </span>
          </div>
          <div className="topbar-right"><LanguageSelector/>
            <span className="local-status">
              <span className={`local-dot ${settings && !settings.model_ready ? "offline" : ""}`}/>
              {settings?.model_ready ? tv("AI ready · CPU") : tv("Checking model")}
            </span>
            <span className="organization">
              {settings?.organization || "SafeSite AI"}
            </span>
            <span className="avatar" aria-hidden="true">{t("ui_ss_6f9458")}</span>
          </div>
        </header>
        <main id="main-content" tabIndex={-1} key={route}>
          {content}
        </main>
        <footer className="footer">
          <span>{t("ui_safesite_ai_intelligent_ppe_compliance_safety_a9f14e")}</span>
          <span>{t("ui_human_reviewed_decisions_traceable_actions__79a04c")}</span>
        </footer>
      </div>
      {toast && (<div className="toast" role="status">
          <Check size={20}/>
          <span>{tv(toast)}</span>
          <button aria-label={t("ui_dismiss_notification_dc83cd")} onClick={() => setToast("")}>
            <X size={17}/>
          </button>
        </div>)}
    </div>);
}
createRoot(document.getElementById("root")!).render(<App />);

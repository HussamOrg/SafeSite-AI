import { present, t, tv, formatDate, formatPeriod, formatNumber, useLanguage, setLanguage, getLanguage, errorText, systemLabel } from './i18n';
import { useEffect, useState } from 'react';
import { Plus, Download, Printer } from 'lucide-react';
import { api } from './api';
import type { Metrics, Inspection } from './types';
function useMetrics(query: string) {
    const [data, setData] = useState<Metrics | null>(null), [error, setError] = useState('');
    useEffect(() => {
        let active = true;
        setData(null);
        setError('');
        api<Metrics>('/reports?' + query).then(d => {
            if (active)
                setData(d);
        }).catch(e => {
            if (active)
                setError(e.message);
        });
        return () => { active = false; };
    }, [query]);
    return { data, error };
}
function Dates({ start, end, setStart, setEnd }: {
    start: string;
    end: string;
    setStart: (x: string) => void;
    setEnd: (x: string) => void;
}) { return <><label className="field"><span>{t("ui_from_3f6605")}</span><input aria-label={t("ui_from_3f6605")} type="date" value={start} onChange={e => setStart(e.target.value)}/></label><label className="field"><span>{t("ui_to_ae79ea")}</span><input aria-label={t("ui_to_ae79ea")} type="date" value={end} min={start} onChange={e => setEnd(e.target.value)}/></label></>; }
function queryDates(start: string, end: string) {
    const p = new URLSearchParams();
    if (start)
        p.set('start', start);
    if (end)
        p.set('end', end);
    return p;
}
function Rate({ value }: {
    value: number | null;
}) { return <>{value === null ? tv('N/A') : t("message_96a83a790c0b", { v0: formatNumber(value) })}</>; }
function Recent({ items }: {
    items: Inspection[];
}) { return items.length ? <div className="table-wrap"><table><thead><tr><th>{t("ui_inspection_d3ce46")}</th><th>{t("ui_location_d219c6")}</th><th>{t("ui_outcome_d3f061")}</th><th>{t("ui_pending_findings_d52e5e")}</th></tr></thead><tbody>{items.map(i => <tr key={i.id}><td><a className="reference" href={`#inspection/${i.id}`}>{i.reference}</a><small>{formatDate(i.created_at)}</small></td><td>{i.site_name}<small>{i.location}</small></td><td><span className="badge neutral">{tv(i.outcome)}</span></td><td>{formatNumber(i.potential_findings)}</td></tr>)}</tbody></table></div> : <div className="empty"><h3>{t("ui_no_inspections_yet_2acd0d")}</h3><p>{t("ui_saved_inspections_will_appear_here__eeae97")}</p></div>; }
function Categories({ m }: {
    m: Metrics;
}) { return <div className="category-list">{m.categories.map(c => <div key={tv(c.name)}><div><span>{t("ui_missing_29ba1e")}{tv(c.name)}</span><strong>{formatNumber(c.count)}</strong></div><div className="progress-track danger-track"><div style={{ width: `${m.confirmed ? c.count / m.confirmed * 100 : 0}%` }}/></div></div>)}{!m.confirmed && <p className="caption">{t("ui_no_confirmed_violations_in_this_period__6c0512")}</p>}</div>; }
export function Dashboard() {
    const [start, setStart] = useState(''), [end, setEnd] = useState('');
    const params = queryDates(start, end);
    const { data: m, error } = useMetrics(params.toString());
    const link = (page: string, status = '') => '#' + page + '?' + new URLSearchParams({ ...Object.fromEntries(params), ...(status ? { status } : {}) });
    return <><div className="page-heading"><div><p className="eyebrow">{t("ui_safety_operations_f62cf9")}</p><h1>{t("ui_overview_0efc2e")}</h1><p>{t("ui_review_exceptions_resolve_unsafe_conditions_k_677a0c")}</p></div><a className="button primary" href="#inspect"><Plus size={18}/>{t("ui_new_inspection_4ad045")}</a></div><div className="toolbar"><Dates {...{ start, end, setStart, setEnd }}/><button className="button subtle" onClick={() => { setStart(''); setEnd(''); }}>{t("ui_all_time_dbad49")}</button></div>{error ? <div role="alert" className="notice error">{errorText(error)}</div> : !m ? <div className="loading" role="status">{t("ui_loading__33ce41")}</div> : <><div className="metric-grid operational-kpis">{[
                ['Total Inspections', m.total, 'Saved inspections', link('history')], ['Confirmed Violations', m.confirmed, 'Human-confirmed findings', link('violations', 'Confirmed')], ['Pending Finding Reviews', m.potential, 'AI findings awaiting review', link('violations', 'Pending Review')], ['Open Violations', m.open, 'Open or in progress', link('violations', 'Unresolved')], ['Resolved Violations', m.resolved, 'Corrected and verified', link('violations', 'Resolved')]
            ].map(([label, value, caption, href]) => <a key={label} href={String(href)} className="metric metric-link"><span>{present(label)}</span><strong>{present(value)}</strong><small>{present(caption)}</small></a>)}</div><div className="grid-two"><section className="panel"><div className="panel-heading"><h2>{t("ui_confirmed_violations_by_type_02bb97")}</h2></div><Categories m={m}/></section><section className="panel"><div className="panel-heading"><div><h2>{t("ui_requires_attention_82d3fc")}</h2><p>{t("ui_pending_findings_and_unresolved_violations_efd4a0")}</p></div><a className="text-link" href={link('violations')}>{t("ui_view_all_931e1a")}</a></div>{m.attention.length ? <div className="action-list">{m.attention.map(v => <a key={v.id} href={`#inspection/${v.inspection_id}`}><div><strong>{v.reference}{t("ui__missing_ee8853")}{tv(v.category)}</strong><small>{v.location}</small></div><span className="badge warning">{v.review_status === 'Pending Review' ? tv(v.review_status) : tv(v.resolution_status)}</span></a>)}</div> : <div className="empty"><h3>{t("ui_no_outstanding_items_f8bef5")}</h3><p>{t("ui_there_are_no_findings_requiring_attention_in__031223")}</p></div>}</section></div><section className="panel"><div className="panel-heading"><h2>{t("ui_recent_inspections_c1b513")}</h2><a className="text-link" href={link('history')}>{t("ui_view_history_dd8f3b")}</a></div><Recent items={m.recent}/></section></>}</>;
}
export function Reports() {
    const [start, setStart] = useState(''), [end, setEnd] = useState(''), [group, setGroup] = useState('day');
    const params = queryDates(start, end);
    params.set('group', group);
    const { data: m, error } = useMetrics(params.toString());
    const max = Math.max(...(m?.trends.flatMap(trend => [trend.inspections, trend.confirmed]) || [1]), 1);
    return <><div className="page-heading"><div><p className="eyebrow">{t("ui_management_information_ff4f0a")}</p><h1>{t("ui_reports_88bc3f")}</h1><p>{t("ui_inspection_activity_confirmed_problems_and_co_ba8cae")}</p></div><button className="button secondary no-print" onClick={() => window.print()}><Printer size={18}/>{t("ui_print_report_20dad9")}</button></div><div className="toolbar no-print"><Dates {...{ start, end, setStart, setEnd }}/><label className="field"><span>{t("ui_group_activity_by_3fc5f2")}</span><select aria-label={t("ui_group_activity_by_3fc5f2")} value={group} onChange={e => setGroup(e.target.value)}><option value="day">{t("ui_day_987b9c")}</option><option value="week">{t("ui_week_f82be6")}</option><option value="month">{t("ui_month_082bc3")}</option></select></label><a className="button secondary export-inspections" href={`/api/reports/export.csv?${params}&lang=${getLanguage()}&kind=inspections`}><Download size={16}/>{t("ui_inspections_csv_b787da")}</a><a className="button secondary export-findings" href={`/api/reports/export.csv?${params}&lang=${getLanguage()}&kind=violations`}><Download size={16}/>{t("ui_findings_csv_a07dc1")}</a></div><p className="report-period">{t("ui_inspection_cohort__39a3d0")}{start ? formatPeriod(start) : tv('All dates')}{t("ui___a16e53")}{end ? formatPeriod(end) : tv('Present')}{t("ui__current_review_and_action_status_for_inspect_0fe1b8")}</p>
        {error ? <div className="notice error" role="alert">{errorText(error)}</div> : !m ? <div className="loading" role="status">{t("ui_loading__33ce41")}</div> : <><section className="panel"><div className="panel-heading"><div><h2>{t("ui_inspection_activity_confirmed_violation_trend_8bef03")}</h2><p>{t("ui_compare_findings_with_inspection_volume_fewer_e6983f")}</p></div></div>{m.trends.length ? <><div className="comparison-chart"><div className="chart-legend"><span><i />{t("ui_inspections_0d7c24")}</span><span><i className="red"/>{t("ui_confirmed_violations_712364")}</span></div>{m.trends.slice(-14).map(trend => <div className="trend-row" key={formatPeriod(trend.date)}><span>{formatPeriod(trend.date)}</span><div><div className="trend-bar" style={{ width: `${trend.inspections / max * 100}%` }}/><div className="trend-bar red" style={{ width: `${trend.confirmed / max * 100}%` }}/></div><strong>{formatNumber(trend.inspections)}{t("ui___0d0c4d")}{formatNumber(trend.confirmed)}</strong></div>)}</div><div className="table-wrap"><table><thead><tr><th>{t("ui_period_170a28")}</th><th>{t("ui_inspections_0d7c24")}</th><th>{t("ui_confirmed_violations_712364")}</th></tr></thead><tbody>{m.trends.map(trend => <tr key={formatPeriod(trend.date)}><td>{formatPeriod(trend.date)}</td><td>{formatNumber(trend.inspections)}</td><td>{formatNumber(trend.confirmed)}</td></tr>)}</tbody></table></div></> : <div className="empty"><h3>{t("ui_no_activity_in_this_period_5cb397")}</h3></div>}</section>
        <div className="grid-two"><section className="panel"><div className="panel-heading"><h2>{t("ui_violations_by_ppe_category_a88ec2")}</h2></div><Categories m={m}/></section><section className="panel"><div className="panel-heading"><h2>{t("ui_corrective_action_performance_ac9f84")}</h2></div><div className="status-list"><div><span>{t("ui_open_violations_ac2098")}</span><strong>{formatNumber(m.open)}</strong></div><div><span>{t("ui_resolved_violations_565967")}</span><strong>{formatNumber(m.resolved)}</strong></div><div><span>{t("ui_violation_resolution_rate_2a7bfc")}</span><strong><Rate value={m.resolution_rate}/></strong></div></div><p className="panel-footnote">{t("ui_resolved_confirmed_violations_all_confirmed_v_b668aa")}</p></section></div>
        <section className="panel"><div className="panel-heading"><div><h2>{t("ui_ai_finding_evaluation_ac7ec6")}</h2><p>{t("ui_confirmation_among_reviewed_ai_alerts_not_ove_2daa82")}</p></div></div><div className="evaluation-grid">{[['Reviewed AI findings', m.ai_reviewed], ['Confirmed AI findings', m.ai_confirmed], ['Rejected AI findings', m.ai_rejected]].map(([label, count]) => <div key={label}><span>{present(label)}</span><strong>{present(count)}</strong></div>)}<div><span>{t("ui_ai_finding_confirmation_rate_8f6c87")}</span><strong><Rate value={m.ai_confirmation_rate}/></strong></div></div><p className="panel-footnote">{t("ui_confirmed_ai_findings_confirmed_and_rejected__e5edd2")}</p></section></>}
    </>;
}

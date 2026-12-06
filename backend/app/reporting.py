from datetime import datetime
from collections import defaultdict
from .database import Inspection, Violation
from sqlalchemy import select

def inspection_dict(i, detail=False):
    result = {k: getattr(i, k) for k in ('id', 'created_at', 'updated_at', 'saved', 'site_name', 'location', 'notes', 'config', 'model_version', 'model_sha256', 'confidence', 'inference_ms', 'width', 'height', 'ai_assessment', 'outcome', 'finalized')}
    result.update(outcome=i.current_outcome, original_outcome=i.outcome, verification_outcome=i.verification_outcome,
                  review_progress='Pending findings' if any(v.review_status == 'Pending Review' for v in i.violations) else ('Findings reviewed' if i.violations else 'No review required'),
                  missing_hardhat=sum(d.class_name == 'NO-Hardhat' for d in i.detections), missing_vest=sum(d.class_name == 'NO-Safety Vest' for d in i.detections))
    result.update(reference='INS-' + i.id[:8].upper(), person_detections=sum(d.class_name == 'Person' for d in i.detections),
                  potential_findings=sum(v.review_status == 'Pending Review' for v in i.violations),
                  confirmed_findings=sum(v.review_status == 'Confirmed' for v in i.violations),
                  detection_count=len(i.detections), original_url=f'/api/images/{i.id}/original', annotated_url=f'/api/images/{i.id}/annotated')
    if detail:
        result['detections'] = [{k: getattr(d, k) for k in ('id', 'class_name', 'confidence', 'box')} for d in i.detections]
        result['violations'] = [violation_dict(v, i) for v in i.violations]
        result['reviews'] = [{k: getattr(r, k) for k in ('id', 'reviewer', 'decision', 'notes', 'created_at')} for r in i.reviews]
    return result

def violation_dict(v, inspection):
    result = {k: getattr(v, k) for k in ('id', 'inspection_id', 'category', 'source', 'confidence', 'review_status', 'resolution_status', 'notes', 'reviewer', 'created_at', 'reviewed_at', 'resolved_at')}
    match = next((d for d in inspection.detections if d.id == v.detection_id), None) if v.source == 'AI' else None
    result.update(detection_id=v.detection_id if match else None, box=match.box if match else None, rejection_reason=v.rejection_reason)
    result.update(reference=f'VIO-{v.id:05}', inspection_reference='INS-' + inspection.id[:8].upper(), site_name=inspection.site_name, location=inspection.location,
                  original_url=f'/api/images/{inspection.id}/original', annotated_url=f'/api/images/{inspection.id}/annotated')
    result['actions'] = [{k: getattr(a, k) for k in ('id', 'description', 'responsible', 'target_date', 'status', 'resolution_notes', 'reviewer', 'created_at', 'enforcement', 'corrective_option')} for a in v.actions]
    return result

def date_query(query, start, end):
    if start:
        query = query.where(Inspection.created_at >= start.isoformat())
    if end:
        query = query.where(Inspection.created_at < end.isoformat() + 'T99')
    return query

def metrics(db, start=None, end=None, group='day'):
    records = db.scalars(date_query(select(Inspection).where(Inspection.saved.is_(True)).order_by(Inspection.created_at), start, end)).all()
    findings = [v for i in records for v in i.violations]
    confirmed = [v for v in findings if v.review_status == 'Confirmed']
    ai_reviewed = [v for v in findings if v.source == 'AI' and v.review_status != 'Pending Review']
    compliant = sum(i.verification_outcome is not None and i.current_outcome == 'Verified Compliant' for i in records)
    noncompliant = sum(i.verification_outcome is not None and i.current_outcome == 'Verified Non-Compliant' for i in records)
    reviewed = sum(i.verification_outcome is not None for i in records)
    resolution_hours = [(datetime.fromisoformat(v.resolved_at) - datetime.fromisoformat(v.reviewed_at)).total_seconds() / 3600 for v in confirmed if v.resolved_at and v.reviewed_at]
    trend = defaultdict(lambda: {'inspections': 0, 'compliant': 0, 'noncompliant': 0, 'confirmed': 0})
    for i in records:
        dt = datetime.fromisoformat(i.created_at)
        key = dt.strftime('%Y-%m') if group == 'month' else (f'{dt.isocalendar().year}-W{dt.isocalendar().week:02}' if group == 'week' else dt.strftime('%Y-%m-%d'))
        t = trend[key]
        t['inspections'] += 1
        t['compliant'] += int(i.verification_outcome is not None and i.current_outcome == 'Verified Compliant')
        t['noncompliant'] += int(i.verification_outcome is not None and i.current_outcome == 'Verified Non-Compliant')
        t['confirmed'] += sum(v.review_status == 'Confirmed' for v in i.violations)
    trends = []
    for key, t in sorted(trend.items()):
        denominator = t['compliant'] + t['noncompliant']
        trends.append({'date': key, **t, 'compliance_rate': round(t['compliant'] / denominator * 100, 1) if denominator else None})
    return {
        'resolution_rate': round(sum(v.resolution_status == 'Resolved' for v in confirmed) / len(confirmed) * 100, 1) if confirmed else None,
        'ai_reviewed': len(ai_reviewed),
        'attention': [violation_dict(v, i) for i in records for v in i.violations if v.review_status == 'Pending Review' or (v.review_status == 'Confirmed' and v.resolution_status != 'Resolved')][:12],
        'total': len(records), 'reviewed': reviewed, 'pending': len(records) - reviewed,
        'compliant': compliant, 'noncompliant': noncompliant,
        'compliance_rate': round(compliant / (compliant + noncompliant) * 100, 1) if compliant + noncompliant else None,
        'review_completion_rate': round(reviewed / len(records) * 100, 1) if records else None,
        'confirmed': len(confirmed), 'open': sum(v.resolution_status != 'Resolved' for v in confirmed),
        'resolved': sum(v.resolution_status == 'Resolved' for v in confirmed),
        'potential': sum(v.source == 'AI' and v.review_status == 'Pending Review' for v in findings),
        'ai_confirmed': sum(v.review_status == 'Confirmed' for v in ai_reviewed),
        'ai_rejected': sum(v.review_status == 'Rejected' for v in ai_reviewed),
        'ai_confirmation_rate': round(sum(v.review_status == 'Confirmed' for v in ai_reviewed) / len(ai_reviewed) * 100, 1) if ai_reviewed else None,
        'average_inference_ms': round(sum(i.inference_ms for i in records) / len(records), 1) if records else None,
        'average_resolution_hours': round(sum(resolution_hours) / len(resolution_hours), 2) if resolution_hours else None,
        'categories': [{'name': c, 'count': sum(v.category == c for v in confirmed)} for c in ('Hardhat', 'Safety Vest')],
        'statuses': [{'name': s, 'count': sum(i.current_outcome == s for i in records)} for s in ('Pending Review', 'Unable to Verify', 'No Violations Detected', 'No Confirmed Violations', 'Verified Compliant', 'Verified Non-Compliant')],
        'trends': trends, 'recent': [inspection_dict(i) for i in reversed(records[-5:])],
        'outstanding': [violation_dict(v, i) for i in records for v in i.violations if v.review_status == 'Confirmed' and v.resolution_status != 'Resolved'][:10],
    }


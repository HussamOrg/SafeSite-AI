"""Management by Exception: outcomes and review progress are separate."""
def category_for(name):
    return {'NO-Hardhat': 'Hardhat', 'NO-Safety Vest': 'Safety Vest'}.get(name)

def required(category, config):
    return config['require_hardhat' if category == 'Hardhat' else 'require_vest']

def assess(detections, config):
    potential = [d for d in detections if category_for(d['class_name']) and required(category_for(d['class_name']), config)]
    if potential:
        return 'Pending Review', 'Potential missing PPE detected.'
    if not any(d['class_name'] == 'Person' for d in detections):
        return 'Unable to Verify', 'No person detected and no required missing-PPE evidence.'
    return 'No Violations Detected', 'No required missing PPE detected; not a verified compliance decision.'

def derive_outcome(statuses, person_count, verification=None):
    if 'Confirmed' in statuses:
        return 'Verified Non-Compliant'
    if verification == 'Unable to Verify':
        return verification
    if 'Pending Review' in statuses:
        return 'Pending Review'
    if verification in ('Verified Compliant', 'Verified Non-Compliant'):
        return verification
    if statuses and all(s == 'Rejected' for s in statuses):
        return 'No Confirmed Violations'
    return 'No Violations Detected' if person_count else 'Unable to Verify'

def refresh_outcome(item):
    item.current_outcome = derive_outcome([v.review_status for v in item.violations],
        sum(d.class_name == 'Person' for d in item.detections), item.verification_outcome)

def validate_review(outcome, violations):
    pending = any(v.review_status == 'Pending Review' for v in violations)
    confirmed = any(v.review_status == 'Confirmed' for v in violations)
    if outcome == 'Verified Compliant' and (pending or confirmed):
        raise ValueError('Verified compliance is not permitted while pending findings or confirmed violations exist, including resolved violations.')
    if outcome == 'Verified Non-Compliant' and not confirmed:
        raise ValueError('Confirm a finding or record a missed violation first.')
    if outcome == 'Unable to Verify' and confirmed:
        raise ValueError('Confirmed violations already establish non-compliance. Remaining findings can still be reviewed.')

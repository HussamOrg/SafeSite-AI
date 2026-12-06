from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator

class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')

class SettingsInput(Input):
    organization: str = Field(min_length=1, max_length=120)
    confidence: float = Field(ge=0.05, le=0.95)
    image_size: Literal[320, 480, 640, 800] = 640
    require_hardhat: bool = True
    require_vest: bool = True
    reviewer_name: str = Field(default='', max_length=120)
    page_size: Literal[10, 20, 50] = 20
    site_name: str = Field(min_length=1, max_length=120)
    locations: list[str] = Field(min_length=1, max_length=20)
    @field_validator('locations')
    @classmethod
    def locations_valid(cls, value):
        value = [x.strip() for x in value]
        if any(not x or len(x) > 120 for x in value) or len(set(value)) != len(value):
            raise ValueError('Locations must be unique, nonempty, and at most 120 characters')
        return value

REJECTION_REASONS = ['Incorrect AI detection', 'Required PPE is present', 'Object incorrectly classified', 'Duplicate detection', 'Insufficient visual evidence', 'Other']
UNABLE_REASONS = ['No person visible', 'Poor image quality', 'PPE obscured or not visible', 'Insufficient visual evidence', 'Other']
ENFORCEMENT = ['No disciplinary action', 'Verbal warning', 'Written warning', 'Issue violation ticket', 'Manually restrict site entry until corrected', 'Other']
CORRECTIVE_OPTIONS = ['No corrective action recorded', 'Provide required PPE', 'Worker instructed to wear required PPE', 'Safety awareness instruction', 'Replace damaged or unsuitable PPE', 'Refer to responsible supervisor', 'Other']

class Decision(Input):
    reviewer: str = Field(min_length=1, max_length=120)
    notes: str = Field(default='', max_length=3000)

class FindingDecision(Decision):
    status: Literal['Confirmed', 'Rejected']
    reason: str | None = None
    @model_validator(mode='after')
    def valid_reason(self):
        if self.status == 'Rejected' and self.reason not in REJECTION_REASONS:
            raise ValueError('Select a rejection reason.')
        if self.status == 'Rejected' and self.reason == 'Other' and not self.notes:
            raise ValueError('Explain the Other rejection reason.')
        return self

class FinalReview(Decision):
    outcome: Literal['Verified Compliant', 'Verified Non-Compliant', 'Unable to Verify']
    photograph_reviewed: Literal[True]
    reason: str | None = None
    @model_validator(mode='after')
    def valid_reason(self):
        if self.outcome == 'Unable to Verify' and self.reason not in UNABLE_REASONS:
            raise ValueError('Select why the photograph cannot be verified.')
        if self.outcome == 'Unable to Verify' and self.reason == 'Other' and not self.notes:
            raise ValueError('Explain the Other reason.')
        return self

class ManualFinding(Decision):
    category: Literal['Hardhat', 'Safety Vest']
    notes: str = Field(min_length=1, max_length=3000)

class ActionInput(Decision):
    enforcement: str = 'No disciplinary action'
    corrective_option: str = 'No corrective action recorded'
    description: str = Field(default='', max_length=3000)
    responsible: str = Field(default='', max_length=120)
    target_date: date | None = None
    status: Literal['Open', 'In Progress', 'Resolved']
    resolution_notes: str = Field(default='', max_length=3000)
    correction_verified: bool = False
    @model_validator(mode='after')
    def validate_action(self):
        if self.enforcement not in ENFORCEMENT or self.corrective_option not in CORRECTIVE_OPTIONS:
            raise ValueError('Choose a supported action option.')
        if 'Other' in (self.enforcement, self.corrective_option) and not self.description:
            raise ValueError('Describe the Other action.')
        if self.status == 'Resolved' and (self.corrective_option == 'No corrective action recorded' or not self.correction_verified):
            raise ValueError('Record a corrective action and verify completion before resolving. A warning alone does not resolve a violation.')
        return self

class Output(BaseModel):
    model_config = ConfigDict(extra='allow')

class DetectionOutput(Output):
    id: int
    class_name: Literal['Person', 'Hardhat', 'NO-Hardhat', 'Safety Vest', 'NO-Safety Vest']
    confidence: float
    box: list[float]

class ActionOutput(Output):
    id: int
    description: str
    responsible: str
    target_date: str | None
    status: str
    resolution_notes: str
    reviewer: str
    created_at: str

class ViolationOutput(Output):
    id: int
    reference: str
    inspection_id: str
    inspection_reference: str
    category: str
    source: Literal['AI', 'Human']
    confidence: float | None
    review_status: str
    resolution_status: str | None
    notes: str
    reviewer: str
    created_at: str
    site_name: str
    location: str
    original_url: str
    annotated_url: str
    actions: list[ActionOutput]

class ReviewOutput(Output):
    id: int
    reviewer: str
    decision: str
    notes: str
    created_at: str

class InspectionOutput(Output):
    id: str
    reference: str
    created_at: str
    updated_at: str
    saved: bool
    site_name: str
    location: str
    notes: str
    config: dict
    model_version: str
    model_sha256: str
    confidence: float
    inference_ms: float
    width: int
    height: int
    ai_assessment: str
    outcome: str
    finalized: bool
    person_detections: int
    potential_findings: int
    confirmed_findings: int
    detection_count: int
    original_url: str
    annotated_url: str
    detections: list[DetectionOutput] = Field(default_factory=list)
    violations: list[ViolationOutput] = Field(default_factory=list)
    reviews: list[ReviewOutput] = Field(default_factory=list)

class InspectionPage(Output):
    items: list[InspectionOutput]
    total: int
    page: int
    page_size: int

class ViolationPage(Output):
    items: list[ViolationOutput]
    total: int
    page: int
    page_size: int

class SettingsOutput(SettingsInput):
    site_id: int
    model_version: str
    model_ready: bool
    model_sha256: str

class MetricsOutput(Output):
    total: int
    reviewed: int
    pending: int
    compliant: int
    noncompliant: int
    compliance_rate: float | None
    review_completion_rate: float | None
    confirmed: int
    open: int
    resolved: int
    potential: int
    ai_confirmed: int
    ai_rejected: int
    ai_confirmation_rate: float | None
    average_inference_ms: float | None
    average_resolution_hours: float | None
    categories: list[dict]
    statuses: list[dict]
    trends: list[dict]
    recent: list[InspectionOutput]
    outstanding: list[ViolationOutput]


# SafeSite AI — MIS 611 project overview

## Business problem and proposed solution

Construction-site entrance checks can produce fragmented observations, inconsistent follow-up, and limited management visibility. A standalone detector does not solve these information-management problems. SafeSite AI connects a photograph and its local AI evidence to persistent inspection records, human verification, accountable corrective actions, and consistently defined management reports.

The objective is to demonstrate a complete input–process–storage–decision–control information cycle in an MBA Management Information Systems project. Operational safety improvement, monetary savings, and model accuracy remain hypotheses requiring evaluation rather than claimed outcomes.

## Stakeholders

Safety officers collect evidence; HSE supervisors verify findings and decisions; responsible departments complete corrective actions; site/operations managers monitor follow-through; owners and senior management review trends. Academic evaluators assess information-system design, accountability, and decision support. People shown in photographs are privacy stakeholders even though the system does not identify them.

## Functional requirements implemented in the design

Photo upload and actual local inference; original/annotated evidence; persistent saved records; review and rejection of AI findings; manual missed findings; separate corrective-action lifecycle; history retrieval; date-filtered KPIs; CSV/print reporting; organization/site/PPE settings with historical snapshots. All automatic findings remain distinct from explicit supervisor decisions.

## Non-functional requirements

Local operation, constrained CPU/RAM use, no external database/cloud dependency, validated uploads, safe image references, coherent response contracts, one inference at a time, no repeated model loading within one server, recoverable persistent data, responsive accessible UI, traceable reviews, and honest scope/security limitations.

## Input–process–output model

```mermaid
flowchart TD
    Input[Photograph + location + notes + configured PPE requirements] --> Validate[Validate and normalize image]
    Validate --> Predict[CPU YOLO detections and confidence]
    Predict --> Evidence[Persistent evidence and potential findings]
    Evidence --> Human[Exception-focused review + optional full-photo verification]
    Human --> Decision[Verified outcome + corrective actions]
    Decision --> Store[(Inspection database + image files)]
    Store --> Output[Dashboard + trends + history + CSV / print reports]
    Output --> Control[Prioritize reviews, assign owners, track resolution]
    Control --> Human
```

## Architecture and database functionality

React/TypeScript provides the presentation layer; FastAPI and the business-rule module handle requests and consistent decisions; the inference service wraps the existing trained model; SQLAlchemy/SQLite persist relational records; local files store photographs. Seven tables distinguish configuration, operational evidence, decisions, and action events. Foreign keys, bounded inputs, transaction boundaries, and immutable evidence references support data integrity.

Model configuration and active PPE requirements are recorded per inspection. Replacing the model or changing settings cannot reinterpret existing records silently. Review and resolution histories provide a lightweight operational audit trail, with explicit acknowledgment that it is not cryptographically tamper-proof.

## Management decision support

Operational users can identify pending reviews and open confirmed findings, assign responsibility, set target dates, and record completion evidence. Managers can compare inspection volume with confirmed violation trends, PPE categories, reviewed AI alert confirmation, and corrective resolution rates. Selective review is not treated as representative site compliance. The reports distinguish inspection, detection, and violation units and avoid worker-level compliance claims.

These mechanisms demonstrate data collection, processing, storage, retrieval, human oversight, reporting, performance measurement, and operational control. They make the product an MIS workflow around AI evidence rather than an object-detection demonstration alone.

## Potential business benefits and evaluation

Potential benefits include easier evidence retrieval, more consistent review procedures, clearer corrective ownership, and more transparent reporting. They are not measured benefits. A pilot should measure review completion, retrieval effort, correction cycle time, usability, false-positive burden, and missed-violation risk against an agreed baseline.

## Risks and future opportunities

Risks include AI errors, over-trust, privacy issues, inconsistent supervisor judgments, limited hardware, inadequate authentication, and loss of local files. Human review, explicit metric definitions, serialized inference, local storage, safe upload handling, and documented backup steps reduce some risks without eliminating them. Future work includes representative model validation, secure identity, stronger audit/retention, scalable reporting, and carefully evaluated temporal/video capabilities.

No fabricated model metrics, citations, regulatory endorsements, or business outcomes are used in this project overview.

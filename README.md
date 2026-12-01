# CareGrid 360

### AI-powered, multilingual healthcare without boundaries

**Team:** The Mavericks  
**Team ID:** `HH-VITB-JHU-2027-00253`  
**Institution:** VIT Bhopal University

CareGrid 360 is an integrated healthcare ecosystem designed to connect patients, clinicians, hospitals, laboratories, and pharmacies. It combines two role-based portals, a shared secure backend, multilingual AI, multimodal clinical document processing, medication safety tools, and offline-first rural access.

> **Prototype status:** This repository currently contains the project brief and presentation materials. Many capabilities described below are proposed or in a prototype stage and are not yet clinically validated.

---

## The Problem

Healthcare services are often fragmented across disconnected systems and care settings. Patients and providers face:

- Language barriers that make symptoms and instructions difficult to understand
- Fragmented reports, prescriptions, and medical histories
- Difficulty finding nearby healthcare facilities and services
- High documentation burdens for clinicians
- Medication duplicates, interactions, and reconciliation gaps
- Confusing post-discharge schedules and follow-up instructions
- Disconnected hospitals, clinics, laboratories, and pharmacies
- Limited connectivity in rural and low-network regions

## The Solution

CareGrid 360 creates a single ecosystem with two interfaces sharing authorized records and a common backend:

| Portal | Purpose |
| --- | --- |
| **Aarogya** | Patient registration, records, document uploads, doctor discovery, appointments, referrals, reminders, scheme guidance, and local-language assistance |
| **CareGrid** | Clinical workspace, patient management, documentation, lab coordination, pharmacy workflow, referrals, prescribing review, handovers, and analytics |

The two portals operate over the same intelligence engine, consent model, role-based permissions, audit trail, and secure document repository.

---

## Key Features

### 1. Multilingual Speech and Translation

- Voice or text symptom capture
- Speech transcription and structured complaint generation
- Doctor-patient conversation transcription
- Report, prescription, and discharge explanations in the patient's language
- Native-language output with English or another supported language for clinicians
- Voice-assisted navigation for limited-literacy users

The target implementation supports 25 Indian languages, including Assamese, Bengali, Gujarati, Hindi, Kannada, Marathi, Punjabi, Tamil, Telugu, and others. Progressive rollout and language-specific clinical testing are still required.

### 2. Geo-Spatial Healthcare Discovery

- Location-based discovery of hospitals, clinics, doctors, laboratories, diagnostic centres, and pharmacies
- Contact details, hours, services, and referral status
- Navigation to the destination of a clinician-requested test
- Referral tracking
- Government scheme discovery and official application links

Directory information is distinct from live availability. Bed capacity and medicine inventory require direct provider integration or verified real-time updates.

### 3. Multimodal Clinical AI

CareGrid 360 proposes a document pipeline that converts unstructured clinical records into clinician-reviewable, evidence-linked information:

1. **Multimodal OCR and NLP** - process paper prescriptions, PDFs, discharge summaries, consultation notes, and handwritten slips
2. **De-identification and SOAP conversion** - mask identifiers and structure notes into Subjective, Objective, Assessment, and Plan
3. **Clinical timeline reconstruction** - merge records and track symptoms, diagnoses, investigations, and medication changes
4. **Evidence traceability** - link every statement to the source document, page, original text, confidence, and evidence status
5. **Pathology mismatch detection** - identify changed terminology, missing sections, and report inconsistencies
6. **Handover gap detection** - find pending investigations, unresolved tasks, medication changes, missing allergies, and unassigned follow-ups

If an item cannot be verified in the supplied records, the system must report **"Not found in supplied records."**

### 4. Medication Safety

- OCR for handwritten and printed prescriptions
- Medication name terminology matching
- Duplicate detection
- Known interaction checks
- Documented allergy conflict alerts
- Dosage and discharge instruction safety checks
- Medication reconciliation across consultation, admission, discharge, and follow-up records

All findings require review by an authorized healthcare professional. The AI does not prescribe, discontinue, or authorize medication.

Medication reconciliation labels items as:

- Newly prescribed
- Discontinued
- Dose changed
- Frequency changed
- Unchanged
- Potentially duplicated

### 5. Wound Progression Prototype

A proposed computer-vision workflow uses standard smartphone images to:

- Capture or upload wound photos
- Normalize lighting and white balance
- Segment wound boundaries
- Extract HSV and CIELAB colour features
- Measure area and boundaries
- Compare progress across dates
- Flag concerning changes for clinician review

The prototype is for visualization and clinician decision support only. It is not clinically validated and must not be used as a diagnosis.

### 6. Rural and Offline-first Care

- Offline symptom capture
- Protected local storage
- Queued synchronization
- Low-bandwidth interface
- Voice navigation
- Referral slips and scheme guidance
- Secure provider sync when connectivity returns

Network-dependent navigation and live services require internet access.

---

## End-to-end Care Flow

```mermaid
flowchart LR
    P[Patient] --> T[AI-assisted triage]
    T --> D[Doctor]
    D --> L[Diagnostic laboratory]
    L --> F[Follow-up]
    F --> P

    T --> R[Referral or test guidance]
    R --> P
```

The follow-up engine estimates missed-appointment risk from historical patterns, prioritizes reminders, and tracks tests and follow-up completion. Triage is transparent and assistive: it suggests urgency categories for trained staff and always requires human review.

---

## System Architecture

```mermaid
flowchart TD
    AP[Aarogya patient portal]
    CP[CareGrid healthcare portal]
    API[FastAPI backend and queues]
    AUTH[Authentication, consent and RBAC]
    DOC[Secure document repository]
    OCR[OCR and NLP engine]
    SAFETY[Medication and safety engines]
    VISION[Wound vision prototype]
    DB[(PostgreSQL)]
    CACHE[(SQLite offline cache)]
    MAP[OpenStreetMap]

    AP --> API
    CP --> API
    API --> AUTH
    API --> DOC
    API --> DB
    AP --> CACHE
    CP --> CACHE
    DOC --> OCR
    OCR --> SAFETY
    OCR --> DB
    OCR --> VISION
    API --> MAP
```

## Planned Technology Stack

| Area | Proposed Technologies |
| --- | --- |
| Client | React, TypeScript, Tailwind CSS |
| Application | Progressive Web App, low-bandwidth responsive UI |
| Backend | Python, FastAPI, asynchronous REST APIs, queues |
| AI/NLP | Hugging Face models, spaCy, EasyOCR |
| Vision | Python, OpenCV, scikit-image, segmentation models, image registration |
| Data | PostgreSQL, vector storage, FHIR-compatible schemas |
| Offline | SQLite cache and queued synchronization |
| Mapping | OpenStreetMap |
| Security | RBAC, consent management, encryption, audit logs, PII de-identification |

---

## Five-phase Roadmap

| Phase | Scope |
| --- | --- |
| 1. Core Foundation | Dual portals, authentication, shared database, and role-based access |
| 2. Clinical NLP | OCR engine, SOAP conversion, and evidence-linked clinical timeline |
| 3. Specialized AI | Medication reconciliation and wound-vision prototype |
| 4. Connected Ecosystem | Facility discovery and offline synchronization |
| 5. Validation and Expansion | Clinician audits, language rollout, and real-world validation |

## Safety and Responsible Use

CareGrid 360 is intended to support healthcare workflows, not replace professional judgment.

- AI findings require authorized professional review
- Emergency and red-flag cases require immediate human triage
- Source evidence and uncertainty must remain visible
- Medication outputs cannot independently prescribe or discontinue treatment
- Wound analysis is not diagnostic
- Patient records require consent, authorization, encryption, auditing, and privacy controls
- Directory data must be clearly identified as static or live
- Language and clinical models require staged testing and regional validation

## Ecosystem Impact

- **Patients:** Local-language literacy and clearer discharge instructions
- **Physicians:** Faster access to structured histories and reduced SOAP documentation burden
- **Health systems:** Connected hospital, laboratory, and pharmacy workflows
- **Rural India:** Low-bandwidth capture and public scheme guidance

## Development Status

The project is at the concept and hackathon prototype stage. Specific implementation status includes:

- Aarogya and CareGrid concepts are defined
- System, data, security, and AI architectures are specified
- 25-language support is a progressive development target, not fully implemented
- FHIR compatibility, provider integrations, live inventory, and live availability are proposed
- Clinical AI and wound vision require validation before operational use

## Repository

No application source or runnable setup exists in this repository yet. As implementation begins, this section should document:

- Setup and environment variables
- Backend and frontend commands
- Test and lint commands
- Database migrations
- Docker or local development workflow
- API and data-model documentation

## Contributing

Contributions should prioritize:

1. Patient safety and clinically accurate terminology
2. Consent, privacy, and secure-by-design practices
3. Evidence traceability and explainability
4. Accessibility and multilingual correctness
5. Offline-first reliability
6. Reproducible testing and clinician review
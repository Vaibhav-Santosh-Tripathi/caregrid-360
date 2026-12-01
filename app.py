import json
import pandas as pd
import streamlit as st
from google import genai
from google.genai import types
from med_check import audit_structured_record, reconcile_medications, build_fhir_bundle

st.set_page_config(page_title="CareGrid 360 — Clinical Intelligence", layout="wide")
st.title("CareGrid 360 — Deep Clinical & Pharmacovigilance Engine")
st.caption("Clinician-in-the-loop prototype | Evidence-traceable extraction + deterministic drug safety | Never diagnoses or prescribes.")

api_key = st.sidebar.text_input("Gemini API Key", type="password")
patient_lang = st.sidebar.selectbox("Patient Explanation Language", ["English", "Hindi", "Marathi"])

col1, col2 = st.columns(2)
with col1:
    current_file = st.file_uploader(
        "1. Current / Discharge Record (JPG, PNG, or PDF) *",
        type=["jpg", "jpeg", "png", "pdf"],
    )
with col2:
    prev_meds_text = st.text_area(
        "2. Optional: Previous / Admission Meds (for Reconciliation)",
        placeholder="Example:\nMetformin 500mg BD\nAtorvastatin 20mg HS",
        height=115,
    )

SYSTEM_PROMPT = f"""
You are CareGrid 360's clinical structuring engine. Never diagnose or prescribe.
Mask any patient name, phone number, Aadhaar/ID, or address as [REDACTED].
CRITICAL EVIDENCE RULE: Every clinical statement MUST include the exact verbatim quote from the document.
If ANY field (such as allergies, vitals, labs, or diagnosis) is absent, write strictly: "Not found in supplied records."

Return ONLY valid JSON with this exact schema:
{{
  "document_type": "Prescription | Lab Report | Discharge Summary | Consultation Note",
  "deidentified_patient_meta": {{"age": "string", "sex": "string", "date": "string"}},
  "vitals": [{{"name": "BP/HR/SpO2/Temp", "value": "string", "status": "Normal | Abnormal | Unknown", "source_quote": "string"}}],
  "labs": [{{"test": "string", "value": "string", "reference_or_flag": "string", "source_quote": "string"}}],
  "allergies": ["string (or 'Not found in supplied records.')"],
  "soap_note": {{
    "subjective": {{"summary": "string", "source_quote": "string"}},
    "objective": {{"summary": "string", "source_quote": "string"}},
    "assessment": {{"summary": "string", "source_quote": "string"}},
    "plan": {{"summary": "string", "source_quote": "string"}}
  }},
  "medications": [
    {{
      "name": "Drug name as written",
      "dose": "e.g., 500 mg",
      "frequency": "e.g., BD / 1-0-1 / HS",
      "route": "Oral / IV / Topical / Not specified",
      "duration": "e.g., 5 days / Ongoing / Not specified",
      "source_quote": "exact text from record"
    }}
  ],
  "red_flag_symptoms": ["list any emergency red flags found, else empty list"],
  "handover_gaps": ["list missing allergies, unclear timings, pending tests, or unassigned follow-ups"],
  "patient_friendly_summary": "Clear, simple discharge/medication checklist translated into {patient_lang} preserving original drug names."
}}
"""


def parse_previous_meds(raw_text: str) -> list[dict]:
    """Quick parser for the optional previous-medications text box."""
    meds = []
    for line in raw_text.strip().splitlines():
        parts = line.strip().split()
        if not parts:
            continue
        name = parts[0]
        dose = parts[1] if len(parts) > 1 else "Not specified"
        freq = " ".join(parts[2:]) if len(parts) > 2 else "Not specified"
        meds.append({"name": name, "dose": dose, "frequency": freq})
    return meds


if current_file and api_key:
    if st.button("Run Deep Clinical Analysis", type="primary"):
        with st.spinner("Running multimodal OCR, evidence-linked SOAP extraction, and deterministic safety audit..."):
            client = genai.Client(api_key=api_key)
            doc_part = types.Part.from_bytes(
                data=current_file.getvalue(),
                mime_type=current_file.type,
            )
            response = client.models.generate_content(
                model="gemini-4-hydrogen",
                contents=[doc_part, SYSTEM_PROMPT],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                ),
            )

            try:
                record = json.loads(response.text)
            except json.JSONDecodeError:
                st.error("Could not parse structured clinical JSON. Raw model output:")
                st.code(response.text)
                st.stop()

            audit = audit_structured_record(record)
            fhir_bundle = build_fhir_bundle(record, audit)

            # Top Emergency Red-Flag Banner
            if record.get("red_flag_symptoms"):
                st.error(
                    "**RED-FLAG SYMPTOMS DETECTED (Immediate Human Triage Required):** "
                    + " | ".join(record["red_flag_symptoms"])
                )

            tab1, tab2, tab3, tab4 = st.tabs([
                "1. Evidence-Linked SOAP",
                "2. Deep Pharmacovigilance Audit",
                "3. Medication Reconciliation",
                "4. Handover Gaps, Patient View & FHIR",
            ])

            # TAB 1: SOAP + Vitals + Labs + Evidence Quotes
            with tab1:
                meta = record.get("deidentified_patient_meta", {})
                st.info(
                    f"**Document Type:** {record.get('document_type', 'Unknown')}  |  "
                    f"**Age/Sex:** {meta.get('age', 'N/A')} / {meta.get('sex', 'N/A')}  |  "
                    f"**Allergies:** {', '.join(record.get('allergies', ['Not found in supplied records.']))}"
                )

                soap = record.get("soap_note", {})
                for section in ["subjective", "objective", "assessment", "plan"]:
                    sec_data = soap.get(section, {})
                    st.markdown(f"**{section.upper()}:** {sec_data.get('summary', 'Not found in supplied records.')}")
                    with st.expander(f"Verify Source Evidence ({section.upper()})"):
                        st.code(sec_data.get("source_quote", "Not found in supplied records."), language=None)

                if record.get("vitals"):
                    st.subheader("Extracted Vitals")
                    st.dataframe(pd.DataFrame(record["vitals"]), use_container_width=True)

                if record.get("labs"):
                    st.subheader("Extracted Lab Values")
                    st.dataframe(pd.DataFrame(record["labs"]), use_container_width=True)

            # TAB 2: Deep Deterministic Pharmacovigilance
            with tab2:
                st.subheader("Normalized Formulary Mapping (Indian Brand → Generic Salt)")
                if audit["normalized_meds"]:
                    df_meds = pd.DataFrame(audit["normalized_meds"])[
                        ["matched_from", "generic", "class", "dose_str", "frequency", "est_daily_mg", "max_daily_mg"]
                    ]
                    df_meds.columns = [
                        "Written Name", "Generic Salt", "Pharmacological Class",
                        "Dose", "Frequency", "Est. Daily (mg)", "Max Ceiling (mg)",
                    ]
                    st.dataframe(df_meds, use_container_width=True)
                if audit["unmapped_meds"]:
                    st.warning(f"Unmapped medications (not yet in prototype formulary): {', '.join(audit['unmapped_meds'])}")

                st.subheader("1. Drug–Drug Interactions (Deterministic Rules)")
                if audit["interaction_alerts"]:
                    for a in audit["interaction_alerts"]:
                        st.error(
                            f"**[{a['severity']}] {a['pair']}**\n\n"
                            f"- **Mechanism:** {a['mechanism']}\n"
                            f"- **Clinical Risk:** {a['clinical_effect']}\n"
                            f"- **Recommended Clinician Action:** {a['action']}"
                        )
                else:
                    st.success("No major drug–drug interactions detected in current formulary.")

                st.subheader("2. Therapeutic Duplication Check")
                if audit["duplication_alerts"]:
                    for d in audit["duplication_alerts"]:
                        st.warning(f"**Duplicate {d['class']}:** {d['drugs']} — {d['reason']}")
                else:
                    st.success("No therapeutic class duplications detected.")

                st.subheader("3. Allergy Cross-Reactivity Check")
                if audit["allergy_alerts"]:
                    for al in audit["allergy_alerts"]:
                        st.error(f"**ALLERGY CONFLICT — {al['drug']}:** {al['reason']}")
                else:
                    st.info("No allergy conflicts flagged (verify if allergies were missing in the source record).")

                st.subheader("4. Dose Ceiling, High-Alert & Renal Monitoring Flags")
                if audit["dose_and_monitoring_flags"]:
                    for flag in audit["dose_and_monitoring_flags"]:
                        st.warning(flag)
                else:
                    st.success("No dose ceiling or high-alert flags triggered.")

            # TAB 3: Medication Reconciliation
            with tab3:
                st.subheader("Cross-Encounter Medication Reconciliation")
                if prev_meds_text.strip():
                    prev_list = parse_previous_meds(prev_meds_text)
                    rec_rows = reconcile_medications(prev_list, record.get("medications", []))
                    st.dataframe(pd.DataFrame(rec_rows), use_container_width=True)
                else:
                    st.info("Paste previous/admission medications in Box 2 above to run automated reconciliation (New, Discontinued, Dose Changed, Unchanged).")

            # TAB 4: Handover Gaps + Patient Language + FHIR Export
            with tab4:
                st.subheader("Handover Gap Checklist (Clinician Review)")
                gaps = record.get("handover_gaps", [])
                if gaps:
                    for g in gaps:
                        st.warning(f"- {g}")
                else:
                    st.success("No handover gaps detected.")

                st.subheader(f"Patient-Friendly Discharge Explanation ({patient_lang})")
                st.success(record.get("patient_friendly_summary", "Not generated."))

                st.subheader("ABDM / HL7 FHIR R4 Interoperability Export")
                st.download_button(
                    label="Download FHIR R4 Bundle (JSON)",
                    data=json.dumps(fhir_bundle, indent=2),
                    file_name="caregrid360_fhir_bundle.json",
                    mime="application/json",
                )
elif current_file and not api_key:
    st.warning("Paste your Gemini API key in the left sidebar first.")
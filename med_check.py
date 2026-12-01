# med_check.py — Deep Deterministic Pharmacovigilance, Reconciliation & FHIR Engine
import re
from datetime import datetime

# 1. Clinical Formulary: Generic -> Class, Indian Brands, Max Daily Adult Dose (mg), Allergy Group, Cautions
DRUG_FORMULARY = {
    "aspirin": {
        "class": "Antiplatelet / Salicylate",
        "brands": ["ecosprin", "disprin", "loprin", "delisprin"],
        "max_daily_mg": 4000,
        "allergy_group": "NSAID/Salicylate",
        "high_alert": False,
        "renal_caution": True,
    },
    "clopidogrel": {
        "class": "Antiplatelet (P2Y12 Inhibitor)",
        "brands": ["clopilet", "deplatt", "clopivas", "plavix", "noklot"],
        "max_daily_mg": 300,
        "allergy_group": "Thienopyridine",
        "high_alert": True,
        "renal_caution": False,
    },
    "warfarin": {
        "class": "Anticoagulant (Vitamin K Antagonist)",
        "brands": ["warf", "uniwarfin", "coumadin"],
        "max_daily_mg": 15,
        "allergy_group": "Coumarin",
        "high_alert": True,
        "renal_caution": True,
    },
    "acenocoumarol": {
        "class": "Anticoagulant (Vitamin K Antagonist)",
        "brands": ["acitrom", "nicoumalone"],
        "max_daily_mg": 12,
        "allergy_group": "Coumarin",
        "high_alert": True,
        "renal_caution": True,
    },
    "ibuprofen": {
        "class": "NSAID",
        "brands": ["brufen", "combiflam", "ibugesic", "flexon"],
        "max_daily_mg": 2400,
        "allergy_group": "NSAID/Salicylate",
        "high_alert": False,
        "renal_caution": True,
    },
    "diclofenac": {
        "class": "NSAID",
        "brands": ["voveran", "dynapar", "diclomol", "reactin"],
        "max_daily_mg": 150,
        "allergy_group": "NSAID/Salicylate",
        "high_alert": False,
        "renal_caution": True,
    },
    "aceclofenac": {
        "class": "NSAID",
        "brands": ["zerodol", "hifenac", "acemiz"],
        "max_daily_mg": 200,
        "allergy_group": "NSAID/Salicylate",
        "high_alert": False,
        "renal_caution": True,
    },
    "paracetamol": {
        "class": "Analgesic / Antipyretic",
        "brands": ["dolo", "crocin", "calpol", "pacimol", "p-650", "acetaminophen"],
        "max_daily_mg": 4000,
        "allergy_group": "Para-aminophenol",
        "high_alert": False,
        "renal_caution": False,
    },
    "metformin": {
        "class": "Antidiabetic (Biguanide)",
        "brands": ["glycomet", "gluconorm", "cetapin", "obimet", "okamet"],
        "max_daily_mg": 2550,
        "allergy_group": "Biguanide",
        "high_alert": False,
        "renal_caution": True,
    },
    "glimepiride": {
        "class": "Antidiabetic (Sulfonylurea)",
        "brands": ["amaryl", "glimer", "gp-1", "gp-2", "zoryl"],
        "max_daily_mg": 8,
        "allergy_group": "Sulfonamide",
        "high_alert": True,
        "renal_caution": True,
    },
    "atorvastatin": {
        "class": "Statin (HMG-CoA Reductase Inhibitor)",
        "brands": ["atorva", "lipitor", "tonact", "storvas", "atocor"],
        "max_daily_mg": 80,
        "allergy_group": "Statin",
        "high_alert": False,
        "renal_caution": False,
    },
    "rosuvastatin": {
        "class": "Statin (HMG-CoA Reductase Inhibitor)",
        "brands": ["rosuvas", "rozavel", "crestor", "rozat"],
        "max_daily_mg": 40,
        "allergy_group": "Statin",
        "high_alert": False,
        "renal_caution": True,
    },
    "telmisartan": {
        "class": "Antihypertensive (ARB)",
        "brands": ["telma", "telsar", "telmikind", "cresar"],
        "max_daily_mg": 80,
        "allergy_group": "ARB",
        "high_alert": False,
        "renal_caution": True,
    },
    "losartan": {
        "class": "Antihypertensive (ARB)",
        "brands": ["losar", "repace", "covance"],
        "max_daily_mg": 100,
        "allergy_group": "ARB",
        "high_alert": False,
        "renal_caution": True,
    },
    "ramipril": {
        "class": "Antihypertensive (ACE Inhibitor)",
        "brands": ["cardace", "ramistar", "hopace"],
        "max_daily_mg": 10,
        "allergy_group": "ACE Inhibitor",
        "high_alert": False,
        "renal_caution": True,
    },
    "spironolactone": {
        "class": "Potassium-Sparing Diuretic",
        "brands": ["aldactone", "lactus"],
        "max_daily_mg": 200,
        "allergy_group": "Aldosterone Antagonist",
        "high_alert": True,
        "renal_caution": True,
    },
    "amlodipine": {
        "class": "Calcium Channel Blocker",
        "brands": ["amlong", "amlokind", "stamlo", "amlopres"],
        "max_daily_mg": 10,
        "allergy_group": "Dihydropyridine",
        "high_alert": False,
        "renal_caution": False,
    },
    "metoprolol": {
        "class": "Beta-Blocker",
        "brands": ["betaloc", "metolar", "seloken", "met-xl"],
        "max_daily_mg": 400,
        "allergy_group": "Beta-Blocker",
        "high_alert": False,
        "renal_caution": False,
    },
    "pantoprazole": {
        "class": "Proton Pump Inhibitor (PPI)",
        "brands": ["pan", "pan-40", "pan-d", "pantocid", "pantop"],
        "max_daily_mg": 80,
        "allergy_group": "Benzimidazole",
        "high_alert": False,
        "renal_caution": False,
    },
    "omeprazole": {
        "class": "Proton Pump Inhibitor (PPI)",
        "brands": ["omez", "ocid", "lomac"],
        "max_daily_mg": 80,
        "allergy_group": "Benzimidazole",
        "high_alert": False,
        "renal_caution": False,
    },
    "amoxicillin": {
        "class": "Antibiotic (Penicillin / Beta-Lactam)",
        "brands": ["augmentin", "mox", "clavam", "almox", "moxikind"],
        "max_daily_mg": 3000,
        "allergy_group": "Beta-Lactam / Penicillin",
        "high_alert": False,
        "renal_caution": True,
    },
    "azithromycin": {
        "class": "Antibiotic (Macrolide)",
        "brands": ["azithral", "azee", "zady", "azimax"],
        "max_daily_mg": 500,
        "allergy_group": "Macrolide",
        "high_alert": False,
        "renal_caution": False,
    },
    "ciprofloxacin": {
        "class": "Antibiotic (Fluoroquinolone)",
        "brands": ["cifran", "ciplox", "cipro"],
        "max_daily_mg": 1500,
        "allergy_group": "Fluoroquinolone",
        "high_alert": False,
        "renal_caution": True,
    },
}

# 2. High-Value Drug-Drug Interaction Matrix with Pharmacology & Clinician Action
INTERACTION_RULES = [
    {
        "pair": ("ibuprofen", "clopidogrel"),
        "severity": "HIGH RISK",
        "mechanism": "Additive inhibition of platelet aggregation (COX-1 + P2Y12) plus NSAID-induced gastric mucosal injury.",
        "clinical_effect": "Markedly elevated risk of upper gastrointestinal hemorrhage.",
        "action": "Hold NSAID for clinician review; consider non-NSAID analgesia or gastroprotection (PPI).",
    },
    {
        "pair": ("diclofenac", "clopidogrel"),
        "severity": "HIGH RISK",
        "mechanism": "NSAID-mediated GI mucosal damage combined with irreversible P2Y12 platelet inhibition.",
        "clinical_effect": "High risk of GI bleeding and cardiovascular thrombotic events.",
        "action": "Flag for prescribing clinician to stop NSAID or switch to safer analgesic.",
    },
    {
        "pair": ("aceclofenac", "clopidogrel"),
        "severity": "HIGH RISK",
        "mechanism": "NSAID-induced gastric mucosal erosion combined with antiplatelet therapy.",
        "clinical_effect": "Elevated risk of severe GI bleeding.",
        "action": "Hold for clinician review before dispensing.",
    },
    {
        "pair": ("omeprazole", "clopidogrel"),
        "severity": "MAJOR",
        "mechanism": "Omeprazole strongly inhibits CYP2C19, blocking conversion of Clopidogrel prodrug into its active metabolite.",
        "clinical_effect": "Reduced antiplatelet efficacy and higher risk of stent thrombosis or recurrent MI.",
        "action": "Clinician review: substitute Omeprazole with Pantoprazole (minimal CYP2C19 inhibition).",
    },
    {
        "pair": ("aspirin", "ibuprofen"),
        "severity": "MAJOR",
        "mechanism": "Competitive reversible binding at platelet COX-1 blocks Aspirin's irreversible acetylation.",
        "clinical_effect": "Loss of Aspirin's cardioprotective effect + increased GI bleed risk.",
        "action": "Avoid regular Ibuprofen with low-dose Aspirin; confirm alternative with clinician.",
    },
    {
        "pair": ("aspirin", "clopidogrel"),
        "severity": "CLINICIAN VERIFY",
        "mechanism": "Dual Antiplatelet Therapy (DAPT) targeting both COX-1 and P2Y12 pathways.",
        "clinical_effect": "Increased systemic and GI bleeding risk (often intentional post-stent/ACS).",
        "action": "Verify intentional DAPT duration and confirm gastroprotection (e.g., Pantoprazole).",
    },
    {
        "pair": ("warfarin", "ibuprofen"),
        "severity": "CONTRAINDICATED / HIGH",
        "mechanism": "Protein-binding displacement + platelet inhibition + GI mucosal injury.",
        "clinical_effect": "Life-threatening hemorrhage and INR spike.",
        "action": "Urgent clinician alert: avoid NSAIDs with Vitamin K antagonists; monitor INR.",
    },
    {
        "pair": ("acenocoumarol", "ibuprofen"),
        "severity": "CONTRAINDICATED / HIGH",
        "mechanism": "Synergistic anticoagulant + antiplatelet/GI mucosal injury (Acitrom + NSAID).",
        "clinical_effect": "Severe risk of internal or GI bleeding.",
        "action": "Urgent clinician alert: hold NSAID and check PT/INR.",
    },
    {
        "pair": ("ramipril", "telmisartan"),
        "severity": "CONTRAINDICATED / HIGH",
        "mechanism": "Dual Renin-Angiotensin-Aldosterone System (RAAS) blockade (ACEi + ARB).",
        "clinical_effect": "Hyperkalemia, severe hypotension, and acute kidney injury.",
        "action": "Flag immediately: dual RAAS blockade is generally contraindicated.",
    },
    {
        "pair": ("ramipril", "spironolactone"),
        "severity": "MAJOR",
        "mechanism": "Additive potassium retention via reduced aldosterone secretion and receptor blockade.",
        "clinical_effect": "Risk of life-threatening hyperkalemia (arrhythmias), especially in CKD.",
        "action": "Verify serum potassium (K+) and creatinine monitoring plan with clinician.",
    },
    {
        "pair": ("telmisartan", "spironolactone"),
        "severity": "MAJOR",
        "mechanism": "ARB + Potassium-sparing diuretic causes additive potassium retention.",
        "clinical_effect": "Elevated risk of hyperkalemia and worsening renal function.",
        "action": "Recommend serum electrolytes and eGFR review by clinician.",
    },
    {
        "pair": ("ramipril", "ibuprofen"),
        "severity": "MODERATE-HIGH",
        "mechanism": "NSAIDs constrict afferent renal arterioles while ACEi dilates efferent arterioles.",
        "clinical_effect": "Reduced antihypertensive effect and risk of acute kidney injury (Triple Whammy risk).",
        "action": "Monitor blood pressure and renal function; minimize NSAID duration.",
    },
    {
        "pair": ("glimepiride", "metoprolol"),
        "severity": "MODERATE / MONITOR",
        "mechanism": "Beta-blockers blunt sympathetic warning signs of hypoglycemia (tachycardia, tremor).",
        "clinical_effect": "Masked hypoglycemia in diabetic patients.",
        "action": "Counsel patient to watch for sweating/dizziness and monitor blood glucose closely.",
    },
    {
        "pair": ("atorvastatin", "azithromycin"),
        "severity": "MODERATE / MONITOR",
        "mechanism": "Macrolides can alter statin clearance and increase systemic statin exposure.",
        "clinical_effect": "Increased risk of myopathy or rhabdomyolysis.",
        "action": "Advise clinician review if patient reports unexplained muscle pain or dark urine.",
    },
    {
        "pair": ("glimepiride", "ciprofloxacin"),
        "severity": "MAJOR",
        "mechanism": "Fluoroquinolones stimulate pancreatic insulin release and inhibit hepatic clearance.",
        "clinical_effect": "Severe, unpredictable hypoglycemia (dysglycemia).",
        "action": "Alert clinician; consider alternative antibiotic or intensive glucose monitoring.",
    },
]

# Frequency multiplier for daily dose estimation
FREQ_MULTIPLIERS = {
    "od": 1, "qd": 1, "once daily": 1, "1-0-0": 1, "0-0-1": 1, "hs": 1, "sos": 1,
    "bd": 2, "bid": 2, "twice daily": 2, "1-0-1": 2,
    "tds": 3, "tid": 3, "thrice daily": 3, "1-1-1": 3,
    "qid": 4, "four times": 4, "1-1-1-1": 4,
}


def normalize_drug_name(raw_name: str) -> str | None:
    """Maps a raw medication name (generic or Indian brand) to its canonical generic salt."""
    if not raw_name:
        return None
    clean = raw_name.lower().strip()
    for generic, info in DRUG_FORMULARY.items():
        if re.search(rf"\b{re.escape(generic)}\b", clean):
            return generic
        for brand in info["brands"]:
            if re.search(rf"\b{re.escape(brand)}\b", clean):
                return generic
    return None


def parse_dose_mg(dose_str: str) -> float | None:
    """Extracts numeric mg value from strings like '850 mg', '0.5g', '500mg'."""
    if not dose_str:
        return None
    s = dose_str.lower().replace(" ", "")
    match_mg = re.search(r"(\d+(?:\.\d+)?)mg", s)
    if match_mg:
        return float(match_mg.group(1))
    match_g = re.search(r"(\d+(?:\.\d+)?)g(?!m)", s)
    if match_g:
        return float(match_g.group(1)) * 1000.0
    return None


def estimate_daily_multiplier(freq_str: str) -> int:
    if not freq_str:
        return 1
    f = freq_str.lower().strip()
    for key, mult in FREQ_MULTIPLIERS.items():
        if key in f:
            return mult
    return 1


def audit_structured_record(record: dict) -> dict:
    """Runs 4 deterministic clinical safety checks on the structured Gemini JSON output."""
    meds_input = record.get("medications", []) or []
    allergies_raw = " ".join(record.get("allergies", []) or []).lower()

    detected = {}  # generic -> metadata + extracted entries
    unmapped_meds = []

    for m in meds_input:
        raw_name = m.get("name", "")
        generic = normalize_drug_name(raw_name)
        if not generic:
            unmapped_meds.append(raw_name)
            continue

        dose_mg = parse_dose_mg(str(m.get("dose", "")))
        freq_mult = estimate_daily_multiplier(str(m.get("frequency", "")))
        est_daily_mg = dose_mg * freq_mult if dose_mg else None

        if generic not in detected:
            detected[generic] = {
                "generic": generic.title(),
                "matched_from": raw_name,
                "class": DRUG_FORMULARY[generic]["class"],
                "dose_str": m.get("dose", "Not specified"),
                "frequency": m.get("frequency", "Not specified"),
                "est_daily_mg": est_daily_mg,
                "max_daily_mg": DRUG_FORMULARY[generic]["max_daily_mg"],
                "allergy_group": DRUG_FORMULARY[generic]["allergy_group"],
                "high_alert": DRUG_FORMULARY[generic]["high_alert"],
                "renal_caution": DRUG_FORMULARY[generic]["renal_caution"],
            }

    # CHECK 1: Drug-Drug Interactions
    interaction_alerts = []
    generics_set = set(detected.keys())
    for rule in INTERACTION_RULES:
        a, b = rule["pair"]
        if a in generics_set and b in generics_set:
            interaction_alerts.append({
                "pair": f"{a.title()} + {b.title()}",
                "severity": rule["severity"],
                "mechanism": rule["mechanism"],
                "clinical_effect": rule["clinical_effect"],
                "action": rule["action"],
            })

    # CHECK 2: Therapeutic Duplication (multiple drugs in same class)
    class_map = {}
    for g, info in detected.items():
        class_map.setdefault(info["class"], []).append(info["generic"])

    duplication_alerts = []
    for drug_class, drugs_in_class in class_map.items():
        if len(drugs_in_class) > 1:
            duplication_alerts.append({
                "class": drug_class,
                "drugs": ", ".join(drugs_in_class),
                "reason": f"Therapeutic duplication: multiple agents from '{drug_class}' prescribed concurrently. Verify intentionality.",
            })

    # CHECK 3: Allergy Cross-Reactivity
    allergy_alerts = []
    allergy_keywords = {
        "penicillin": "Beta-Lactam / Penicillin",
        "amoxicillin": "Beta-Lactam / Penicillin",
        "beta-lactam": "Beta-Lactam / Penicillin",
        "sulfa": "Sulfonamide",
        "sulfonamide": "Sulfonamide",
        "nsaid": "NSAID/Salicylate",
        "aspirin": "NSAID/Salicylate",
        "ibuprofen": "NSAID/Salicylate",
    }
    if allergies_raw and "not found" not in allergies_raw:
        for kw, target_group in allergy_keywords.items():
            if kw in allergies_raw:
                for g, info in detected.items():
                    if info["allergy_group"] == target_group:
                        allergy_alerts.append({
                            "drug": info["generic"],
                            "allergy": kw.title(),
                            "reason": f"Documented '{kw}' allergy conflicts with {info['generic']} (Class/Group: {target_group}).",
                        })

    # CHECK 4: Dose Ceiling & High-Alert / Renal Flags
    dose_and_monitoring_flags = []
    for g, info in detected.items():
        if info["est_daily_mg"] and info["est_daily_mg"] > info["max_daily_mg"]:
            dose_and_monitoring_flags.append(
                f"DOSE CEILING EXCEEDED: {info['generic']} estimated at {int(info['est_daily_mg'])} mg/day "
                f"(Standard adult ceiling: {info['max_daily_mg']} mg/day). Verify dosing immediately."
            )
        if info["high_alert"]:
            dose_and_monitoring_flags.append(
                f"HIGH-ALERT MEDICATION: {info['generic']} ({info['class']}) requires double-check on dose & patient counseling."
            )
        if info["renal_caution"]:
            dose_and_monitoring_flags.append(
                f"RENAL MONITORING: {info['generic']} requires eGFR / Serum Creatinine verification in elderly or CKD patients."
            )

    return {
        "normalized_meds": list(detected.values()),
        "unmapped_meds": unmapped_meds,
        "interaction_alerts": interaction_alerts,
        "duplication_alerts": duplication_alerts,
        "allergy_alerts": allergy_alerts,
        "dose_and_monitoring_flags": dose_and_monitoring_flags,
    }


def reconcile_medications(previous_list: list[dict], current_list: list[dict]) -> list[dict]:
    """Compares Admission/Previous vs. Discharge/Current meds (CareGrid 360 Slide 7)."""
    prev_map = {}
    for m in previous_list:
        g = normalize_drug_name(m.get("name", "")) or m.get("name", "").lower().strip()
        if g:
            prev_map[g] = m

    curr_map = {}
    for m in current_list:
        g = normalize_drug_name(m.get("name", "")) or m.get("name", "").lower().strip()
        if g:
            curr_map[g] = m

    reconciled = []
    all_drugs = sorted(set(prev_map.keys()) | set(curr_map.keys()))

    for drug in all_drugs:
        in_prev = drug in prev_map
        in_curr = drug in curr_map

        if in_curr and not in_prev:
            status = "NEWLY PRESCRIBED"
            detail = f"Added at {curr_map[drug].get('dose', '?')} ({curr_map[drug].get('frequency', '?')})"
        elif in_prev and not in_curr:
            status = "DISCONTINUED / OMITTED"
            detail = f"Previously {prev_map[drug].get('dose', '?')} — confirm if intentionally stopped"
        else:
            p_dose = str(prev_map[drug].get("dose", "")).lower().strip()
            c_dose = str(curr_map[drug].get("dose", "")).lower().strip()
            if p_dose != c_dose:
                status = "DOSE CHANGED"
                detail = f"{prev_map[drug].get('dose', '?')} → {curr_map[drug].get('dose', '?')}"
            else:
                status = "UNCHANGED"
                detail = f"Continued at {curr_map[drug].get('dose', '?')}"

        reconciled.append({
            "Medication (Normalized)": drug.title(),
            "Reconciliation Status": status,
            "Clinical Delta": detail,
        })
    return reconciled


def build_fhir_bundle(record: dict, audit: dict) -> dict:
    """Exports an ABDM/HL7 FHIR R4-aligned JSON Bundle for interoperability demos."""
    entries = []
    for i, med in enumerate(audit["normalized_meds"], start=1):
        entries.append({
            "resource": {
                "resourceType": "MedicationRequest",
                "id": f"med-{i}",
                "status": "draft",
                "intent": "proposal",
                "medicationCodeableConcept": {
                    "text": f"{med['generic']} ({med['class']})"
                },
                "dosageInstruction": [
                    {"text": f"{med['dose_str']} | {med['frequency']}"}
                ],
            }
        })

    return {
        "resourceType": "Bundle",
        "type": "document",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "meta": {
            "profile": ["https://nrces.in/ndhm/fhir/r4/StructureDefinition/DocumentBundle"]
        },
        "caregrid_evidence_summary": record.get("soap_note", {}),
        "caregrid_safety_alerts": {
            "interactions": audit["interaction_alerts"],
            "duplications": audit["duplication_alerts"],
            "allergies": audit["allergy_alerts"],
        },
        "entry": entries,
    }
    
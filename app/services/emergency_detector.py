"""
app/services/emergency_detector.py
==================================
Deterministic red-flag / emergency symptom detector.

Runs independently of the LLM so urgent warnings are always surfaced
immediately — even if BioMistral is slow, offline, or in fallback mode.
"""

import re
from typing import Iterable, Optional

# (pattern, canonical label, severity)
# "critical" -> immediate emergency care recommended
# "urgent"   -> see a doctor as soon as possible
_RED_FLAG_PATTERNS: list[tuple[str, str, str]] = [
    # Cardiac / Chest
    (r"\bchest\s+pain\b", "chest pain", "critical"),
    (r"\bchest\s+pressure\b", "chest pressure", "critical"),
    (r"\bchest\s+tightness\b", "chest tightness", "critical"),
    (r"\bcrushing\s+(?:chest\s+)?pain\b", "crushing chest pain", "critical"),
    (r"\bheart\s+attack\b", "possible heart attack", "critical"),
    (r"\bmyocardial\s+infarction\b", "myocardial infarction", "critical"),
    (r"\bcardiac\s+arrest\b", "cardiac arrest", "critical"),
    (r"\bangina\b", "angina", "urgent"),

    # Respiratory
    (r"\bshortness\s+of\s+breath\b", "shortness of breath", "critical"),
    (r"\bdyspnea\b", "shortness of breath (dyspnea)", "critical"),
    (r"\bdifficulty\s+breathing\b", "difficulty breathing", "critical"),
    (r"\btrouble\s+breathing\b", "trouble breathing", "critical"),
    (r"\bcan(?:'|no)?t\s+breathe\b", "inability to breathe", "critical"),
    (r"\bunable\s+to\s+breathe\b", "inability to breathe", "critical"),
    (r"\bgasping\b", "gasping for air", "critical"),
    (r"\bchoking\b", "choking", "critical"),
    (r"\b(?:blue|bluish)\s+lips\b", "bluish lips (cyanosis)", "critical"),
    (r"\bcyanosis\b", "cyanosis", "critical"),
    (r"\bpulmonary\s+embolism\b", "pulmonary embolism", "critical"),

    # Neurological / Stroke
    (r"\bstroke\b", "possible stroke", "critical"),
    (r"\bfacial\s+droop(?:ing)?\b", "facial drooping", "critical"),
    (r"\bslurred\s+speech\b", "slurred speech", "critical"),
    (r"\bweakness\s+on\s+one\s+side\b", "one-sided weakness", "critical"),
    (r"\bone[- ]sided\s+weakness\b", "one-sided weakness", "critical"),
    (r"\bsudden\s+(?:numbness|weakness|vision\s+loss|confusion)\b", "sudden neurological deficit", "critical"),
    (r"\bseizures?\b", "seizure", "critical"),
    (r"\bconvulsions?\b", "convulsion", "critical"),
    (r"\bunconscious(?:ness)?\b", "loss of consciousness", "critical"),
    (r"\bloss\s+of\s+consciousness\b", "loss of consciousness", "critical"),
    (r"\bunresponsive\b", "unresponsiveness", "critical"),
    (r"\bpassed\s+out\b", "fainting / loss of consciousness", "urgent"),
    (r"\bsyncope\b", "syncope (fainting)", "urgent"),
    (r"\bworst\s+headache\b", "sudden severe headache", "critical"),
    (r"\bsudden\s+severe\s+headache\b", "sudden severe headache", "critical"),
    (r"\bmeningitis\b", "meningitis", "critical"),

    # Bleeding / Allergic / Trauma / Acute
    (r"\bsevere\s+bleeding\b", "severe bleeding", "critical"),
    (r"\buncontrolled\s+bleeding\b", "uncontrolled bleeding", "critical"),
    (r"\bcoughing\s+(?:up\s+)?blood\b", "coughing up blood", "critical"),
    (r"\bhemoptysis\b", "coughing up blood (hemoptysis)", "critical"),
    (r"\bvomiting\s+blood\b", "vomiting blood", "critical"),
    (r"\bhematemesis\b", "vomiting blood (hematemesis)", "critical"),
    (r"\bblood\s+in\s+(?:vomit|stool)\b", "internal bleeding sign", "critical"),
    (r"\banaphylax(?:is|tic)\b", "anaphylaxis", "critical"),
    (r"\bsevere\s+allergic\s+reaction\b", "severe allergic reaction", "critical"),
    (r"\bthroat\s+(?:closing|swelling)\b", "throat swelling", "critical"),
    (r"\bswollen\s+(?:throat|tongue|lips)\b", "airway swelling", "critical"),
    (r"\bsepsis\b", "sepsis", "critical"),
    (r"\bseptic\s+shock\b", "septic shock", "critical"),
    (r"\boverdose\b", "possible overdose", "critical"),
    (r"\bpoisoning\b", "possible poisoning", "critical"),
    (r"\bsevere\s+abdominal\s+pain\b", "severe abdominal pain", "urgent"),
    (r"\bhigh\s+fever\b", "high fever", "urgent"),
    (r"\bconfusion\b", "confusion", "urgent"),
    (r"\bsuicid(?:al|e)\b", "self-harm / suicide risk", "critical"),
    (r"\bself[- ]harm\b", "self-harm risk", "critical"),
]

# High-risk multi-symptom combinations that escalate severity to critical
_COMBO_RULES: list[tuple[set[str], str]] = [
    ({"fever", "stiff neck"}, "fever with stiff neck (possible meningitis)"),
    ({"fever", "neck stiffness"}, "fever with neck stiffness (possible meningitis)"),
    ({"fever", "confusion"}, "fever with confusion (possible severe infection / sepsis)"),
    ({"high fever", "confusion"}, "high fever with confusion (possible severe infection / sepsis)"),
    ({"chest pain", "sweating"}, "chest pain with sweating (possible cardiac emergency)"),
    ({"chest pain", "arm pain"}, "chest pain with arm pain (possible cardiac emergency)"),
    ({"chest pain", "nausea"}, "chest pain with nausea (possible cardiac emergency)"),
]

_NEGATION_RE = re.compile(
    r"\b(?:no|not|without|denies|denied|deny|negative\s+for|never\s+had|absent)\s+(?:\w+\s+){0,2}$",
    re.IGNORECASE,
)


def _is_negated(text: str, match_start: int) -> bool:
    """Return True if a short negation phrase appears immediately before the match."""
    window_start = max(0, match_start - 35)
    prefix = text[window_start:match_start]
    return bool(_NEGATION_RE.search(prefix))


def detect_emergency(
    text: str = "",
    symptoms: Optional[Iterable[str]] = None,
    diagnoses: Optional[Iterable[str]] = None,
) -> Optional[dict]:
    """
    Inspect free text, confirmed symptoms, and top candidate diagnoses for
    emergency or urgent medical red flags.

    Returns a warning dict when a red flag is detected, otherwise None.
    """
    matched_labels: list[str] = []
    seen_labels: set[str] = set()
    severity = "urgent"

    def _add(label: str, level: str) -> None:
        nonlocal severity
        if label not in seen_labels:
            seen_labels.add(label)
            matched_labels.append(label)
        if level == "critical":
            severity = "critical"

    # 1. Free-text scan (respects simple negations like "no chest pain")
    if text:
        text_lower = text.lower()
        for pattern, label, level in _RED_FLAG_PATTERNS:
            for m in re.finditer(pattern, text_lower):
                if not _is_negated(text_lower, m.start()):
                    _add(label, level)
                    break

    # 2. Confirmed symptoms scan (already confirmed by user / extraction)
    normalized_symptoms: set[str] = set()
    if symptoms:
        for sym in symptoms:
            if not sym:
                continue
            sym_lower = sym.lower().strip()
            normalized_symptoms.add(sym_lower)
            for pattern, label, level in _RED_FLAG_PATTERNS:
                if re.search(pattern, sym_lower):
                    _add(label, level)

    # 3. Combination rules across confirmed symptoms + free text
    present_text = (text or "").lower()
    for required_set, combo_label in _COMBO_RULES:
        if all(
            (term in normalized_symptoms)
            or (
                (m := re.search(rf"\b{re.escape(term)}\b", present_text)) is not None
                and not _is_negated(present_text, m.start())
            )
            for term in required_set
        ):
            _add(combo_label, "critical")

    # 4. Critical candidate diagnoses from Neo4j ranking
    if diagnoses:
        for diag in diagnoses:
            if not diag:
                continue
            diag_lower = diag.lower().strip()
            for pattern, label, level in _RED_FLAG_PATTERNS:
                if level == "critical" and re.search(pattern, diag_lower):
                    _add(f"potential condition: {diag}", "urgent")
                    break

    if not matched_labels:
        return None

    if severity == "critical":
        title = "Emergency Warning — Seek Immediate Medical Attention"
        message = (
            "The symptoms or conditions mentioned may indicate a serious medical emergency. "
            "Please consult a doctor or seek emergency medical care as soon as possible."
        )
        action = (
            "Call your local emergency number immediately or go to the nearest emergency "
            "department. Do not delay care or rely solely on this AI assessment."
        )
    else:
        title = "Urgent Warning — Consult a Doctor Soon"
        message = (
            "Some of the symptoms or possible conditions mentioned require prompt medical evaluation. "
            "Please consult a qualified doctor as soon as possible."
        )
        action = (
            "Schedule an urgent medical appointment today, or seek emergency care if symptoms "
            "worsen or become severe."
        )

    return {
        "is_emergency": True,
        "severity": severity,
        "title": title,
        "message": message,
        "action": action,
        "matched_indicators": matched_labels,
    }

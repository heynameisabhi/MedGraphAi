"""
llm/prompt_builder.py
=====================
Converts DiagnosisState (or structured dictionary) into evidence-rich prompts for BioMistral.
"""

from typing import Any, Dict, List
from llm.templates import CLINICAL_REPORT_PROMPT_TEMPLATE


class PromptBuilder:
    """
    Constructs evidence-based clinical prompts for BioMistral from consultation state.
    """

    def build_report_prompt(self, state: Any) -> str:
        """
        Build the full clinical report prompt incorporating graph evidence stats.
        """
        # Extract confirmed/denied symptoms and ranked candidates
        if isinstance(state, dict):
            confirmed = state.get("patientSymptoms", state.get("confirmed_symptoms", []))
            denied = state.get("deniedSymptoms", state.get("denied_symptoms", []))
            top_diseases = state.get("topDiseases", state.get("ranked_diseases", []))
        else:
            confirmed = getattr(state, "confirmed_symptoms", [])
            denied = getattr(state, "denied_symptoms", [])
            top_diseases = getattr(state, "ranked_diseases", [])

        # Format confirmed symptoms
        if confirmed:
            confirmed_str = "\n".join(f"- {s}" for s in confirmed)
        else:
            confirmed_str = "- None reported"

        # Format denied symptoms
        if denied:
            denied_str = "\n".join(f"- {s}" for s in denied)
        else:
            denied_str = "- None"

        # Format differential diagnosis with explicit graph evidence metrics
        diff_lines = []
        if isinstance(top_diseases, list):
            for idx, entry in enumerate(top_diseases[:5], 1):
                if isinstance(entry, dict):
                    name = entry.get("disease", "Unknown")
                    conf = entry.get("confidence", 0.0)
                    # Convert 0-1 scale to percentage if needed for prompt readability
                    conf_pct = conf * 100.0 if conf <= 1.0 and conf > 0 else conf

                    matched_count = entry.get("matchedCount")
                    total_syms = entry.get("totalSymptoms")
                    coverage = entry.get("coverage")
                    weight = entry.get("totalWeight")

                    evidence_parts = []
                    if matched_count is not None and total_syms is not None:
                        evidence_parts.append(f"matched {matched_count} of {total_syms} known symptoms")
                    if coverage is not None:
                        evidence_parts.append(f"coverage: {coverage}%")
                    if weight is not None:
                        evidence_parts.append(f"retrieval weight: {weight:.2f}")

                    evidence_str = f" [{', '.join(evidence_parts)}]" if evidence_parts else ""
                    diff_lines.append(f"{idx}. {name} (Confidence: {conf_pct:.1f}%){evidence_str}")
                else:
                    diff_lines.append(f"{idx}. {entry}")

        diff_str = "\n".join(diff_lines) if diff_lines else "1. Unknown (0.0%)"

        return CLINICAL_REPORT_PROMPT_TEMPLATE.format(
            confirmed_symptoms=confirmed_str,
            denied_symptoms=denied_str,
            differential_diagnosis=diff_str,
        )

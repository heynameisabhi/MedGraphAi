"""
llm/client.py
=============
LLMClient — Single high-level interface for the LLM Service Layer.

Usage
-----
client = LLMClient()
report = client.generate_report(state)
"""

import time
from datetime import datetime, timezone
from typing import Any, Dict, List
from llm.models import ClinicalReport
from llm.prompt_builder import PromptBuilder
from llm.biomistral import BioMistralClient
from llm.parser import ReportParser


class LLMClient:
    """
    Unified client interface for generating evidence-grounded clinical reports via BioMistral.
    """

    def __init__(
        self,
        endpoint: str = None,
        model_name: str = None,
    ):
        self.prompt_builder = PromptBuilder()
        self.llm_backend = BioMistralClient(endpoint=endpoint, model_name=model_name)
        self.parser = ReportParser()

    def generate_report(self, state: Any) -> ClinicalReport:
        """
        Generate a structured ClinicalReport from a DiagnosisState or dict representation.

        Parameters
        ----------
        state : DiagnosisState or dict

        Returns
        -------
        ClinicalReport
        """
        start_time = time.time()

        # 1. Build evidence-rich prompt
        prompt = self.prompt_builder.build_report_prompt(state)

        # 2. Call BioMistral backend
        raw_response, llm_duration = self.llm_backend.generate(prompt)

        # 3. Parse raw output into structured ClinicalReport
        report = self.parser.parse(raw_response)

        # 4. Attach state metadata, standardized confidence, and alternative reasons
        total_duration = time.time() - start_time
        self._populate_metadata(report, state, total_duration)

        return report

    def _populate_metadata(self, report: ClinicalReport, state: Any, duration: float) -> None:
        """Extract top diagnosis, standardize confidence (0.0-1.0), and enrich alternative reasons."""
        if isinstance(state, dict):
            top_diseases = state.get("topDiseases", state.get("ranked_diseases", []))
            confidence_val = state.get("confidence", state.get("top_confidence", 0.0))
        else:
            top_diseases = getattr(state, "ranked_diseases", [])
            confidence_val = getattr(state, "top_confidence", 0.0)

            if not confidence_val and top_diseases and isinstance(top_diseases[0], dict):
                confidence_val = top_diseases[0].get("confidence", 0.0)

        # Standardize confidence to 0.0 - 1.0 float scale (Option B preferred)
        raw_conf = float(confidence_val)
        normalized_conf = raw_conf / 100.0 if raw_conf > 1.0 else raw_conf
        report.confidence = normalized_conf

        # Metadata
        report.generated_at = datetime.now(timezone.utc).isoformat()
        report.model_name = self.llm_backend.model_name
        report.model_version = self.llm_backend.model_version
        report.processing_time = duration

        if top_diseases:
            first = top_diseases[0]
            if isinstance(first, dict):
                report.top_diagnosis = first.get("disease", "Unknown")
            else:
                report.top_diagnosis = str(first)

            # Build enriched alternatives with evidence-based reasoning
            alts = []
            top_matched = first.get("matchedCount") if isinstance(first, dict) else None

            for entry in top_diseases[1:5]:
                if isinstance(entry, dict):
                    disease_name = entry.get("disease", "Unknown")
                    raw_alt_conf = float(entry.get("confidence", 0.0))
                    alt_conf = raw_alt_conf / 100.0 if raw_alt_conf > 1.0 else raw_alt_conf
                    matched = entry.get("matchedCount")

                    # Deduce specific evidence-based reason
                    if top_matched is not None and matched is not None and matched < top_matched:
                        reason = f"Matched fewer patient symptoms ({matched}) than top candidate."
                    elif entry.get("coverage") is not None and entry.get("coverage") < 100:
                        reason = f"Lower symptom coverage ({entry.get('coverage')}%) than top candidate."
                    else:
                        reason = "Lower weighted graph retrieval score."

                    alts.append({
                        "disease": disease_name,
                        "confidence": alt_conf,
                        "reason": reason,
                    })
                else:
                    alts.append({
                        "disease": str(entry),
                        "confidence": 0.0,
                        "reason": "Lower retrieval score.",
                    })
            report.alternatives = alts

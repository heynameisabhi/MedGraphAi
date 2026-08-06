"""
llm/test_llm.py
===============
Unit and integration tests for Phase 7 Improvements: BioMistral LLM Service Layer.

Run from app/ directory:
    python -m llm.test_llm
or:
    python llm/test_llm.py
"""

import sys
import os
import json

# Ensure app directory is on python path
_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from llm import LLMClient, ClinicalReport, PromptBuilder, BioMistralClient, ReportParser
from diagnosis.state import DiagnosisState


def test_prompt_builder():
    print("--- Test 1: PromptBuilder & Graph Evidence ---")
    builder = PromptBuilder()

    # State input test with rich graph evidence
    state = DiagnosisState()
    state.confirmed_symptoms = {"Fever", "Cough", "Dyspnea"}
    state.denied_symptoms = {"Loss of Smell"}
    state.top_confidence = 92.4
    state.ranked_diseases = [
        {"disease": "COVID-19", "confidence": 92.4, "matchedCount": 3, "totalSymptoms": 5, "coverage": 60.0, "totalWeight": 8.5},
        {"disease": "Influenza", "confidence": 42.6, "matchedCount": 2, "totalSymptoms": 6, "coverage": 33.3, "totalWeight": 4.2},
    ]

    prompt = builder.build_report_prompt(state)

    # Verify anti-hallucination instructions & evidence metrics
    assert "CRITICAL INSTRUCTIONS" in prompt
    assert "Do NOT modify or change the diagnosis" in prompt
    assert "matched 3 of 5 known symptoms" in prompt
    assert "coverage: 60.0%" in prompt
    assert "Fever" in prompt
    assert "Loss of Smell" in prompt
    print("[OK] PromptBuilder graph evidence formatting & anti-hallucination rules passed.")


def test_parser():
    print("\n--- Test 2: ReportParser ---")
    parser = ReportParser()

    raw_llm_output = """
### SUMMARY
The patient presents with respiratory distress including fever and cough. Findings align strongly with COVID-19 based on graph match metrics.

### REASONING
The combination of fever and dyspnea matches 3 of 5 symptoms for COVID-19. Influenza received a lower score due to lower symptom coverage.

### RECOMMENDATIONS
- Refer patient for clinical evaluation by a qualified medical professional.
- Note: Specific diagnostic tests or medications are unavailable in the current knowledge graph.

### DISCLAIMER
This report is provided for clinical support only by MedGraphAI and does not replace formal clinical assessment.
"""
    report = parser.parse(raw_llm_output)
    assert "respiratory distress" in report.summary
    assert "3 of 5 symptoms" in report.reasoning
    assert len(report.recommendations) == 2
    assert "MedGraphAI" in report.disclaimer
    print("[OK] Parsing raw LLM response into ClinicalReport passed.")


def test_llm_client_full_pipeline():
    print("\n--- Test 3: LLMClient Full Pipeline & Metadata Improvements ---")
    client = LLMClient()

    state = DiagnosisState()
    state.confirmed_symptoms = {"Fever", "Cough", "Dyspnea"}
    state.denied_symptoms = {"Loss of Smell"}
    state.top_confidence = 92.4
    state.ranked_diseases = [
        {"disease": "COVID-19", "confidence": 92.4, "matchedCount": 3, "totalSymptoms": 5, "coverage": 60.0},
        {"disease": "Influenza", "confidence": 42.6, "matchedCount": 2, "totalSymptoms": 6, "coverage": 33.3},
        {"disease": "Pneumonia", "confidence": 35.1, "matchedCount": 1, "totalSymptoms": 8, "coverage": 12.5},
    ]

    report = client.generate_report(state)

    # 1. Top Diagnosis & Standardized Confidence (0.0 - 1.0 float scale)
    assert report.top_diagnosis == "COVID-19"
    assert report.confidence == 0.924  # Standardized 0.0 to 1.0 float scale

    # 2. Alternative Candidate Reasoning
    assert len(report.alternatives) == 2
    assert report.alternatives[0]["disease"] == "Influenza"
    assert report.alternatives[0]["confidence"] == 0.426
    assert "reason" in report.alternatives[0]
    assert "Matched fewer patient symptoms" in report.alternatives[0]["reason"]

    # 3. Content checks
    assert report.summary != ""
    assert report.reasoning != ""
    assert len(report.recommendations) > 0

    # 4. Extended Metadata checks
    report_dict = report.to_dict()
    assert "metadata" in report_dict
    assert report_dict["metadata"]["modelName"] == "hf.co/BioMistral/BioMistral-7B-GGUF"
    assert report_dict["metadata"]["processingTimeSeconds"] >= 0
    assert "generatedAt" in report_dict["metadata"]

    print("[OK] Full LLMClient pipeline generated ClinicalReport with metadata successfully:")
    print(json.dumps(report_dict, indent=2))


if __name__ == "__main__":
    test_prompt_builder()
    test_parser()
    test_llm_client_full_pipeline()
    print("\nAll Phase 7 Improved LLM tests passed successfully!")

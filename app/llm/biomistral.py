"""
llm/biomistral.py
=================
Communicates with BioMistral LLM endpoint (Ollama / HuggingFace API / local endpoint).
Provides evidence-grounded responses and a deterministic fallback adhering to
anti-hallucination standards if the LLM endpoint is offline.
"""

import os
import json
import time
import urllib.request
import urllib.error
from typing import Optional, Tuple


class BioMistralClient:
    """
    BioMistral LLM Integration Client.
    """

    def __init__(
        self,
        endpoint: Optional[str] = None,
        model_name: Optional[str] = None,
        timeout: int = 120,
    ):
        self.endpoint = endpoint or os.getenv("BIOMISTRAL_ENDPOINT", "http://localhost:11434/api/generate")
        self.model_name = model_name or os.getenv("BIOMISTRAL_MODEL", "hf.co/BioMistral/BioMistral-7B-GGUF")
        self.timeout = timeout
        self.model_version = "1.0-GGUF"

    def generate(self, prompt: str) -> Tuple[str, float]:
        """
        Send prompt to BioMistral endpoint.

        Returns
        -------
        tuple : (raw_text: str, duration_seconds: float)
        """
        start_time = time.time()
        models_to_try = [self.model_name, "hf.co/BioMistral/BioMistral-7B-GGUF:latest", "biomistral"]

        # Attempt dynamic discovery from Ollama tags if local server is active
        discovered_model = self._discover_ollama_model()
        if discovered_model and discovered_model not in models_to_try:
            models_to_try.insert(0, discovered_model)

        last_error = None
        for model in models_to_try:
            try:
                payload = json.dumps({
                    "model": model,
                    "prompt": prompt,
                    "system": (
                        "You are BioMistral, an expert medical AI assistant specializing in "
                        "clinical decision support. Analyze the patient's symptoms carefully. "
                        "Provide a thorough medical assessment with your clinical reasoning. "
                        "Always structure your response with these sections:\n"
                        "### SUMMARY\n### REASONING\n### RECOMMENDATIONS\n### DISCLAIMER\n"
                        "Be specific, evidence-based, and thorough in your analysis."
                    ),
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "top_p": 0.9,
                        "repeat_penalty": 1.1,
                        "num_predict": 512,
                        "num_ctx": 4096
                    }
                }).encode("utf-8")

                req = urllib.request.Request(
                    self.endpoint,
                    data=payload,
                    headers={
                        "Content-Type": "application/json",
                        "ngrok-skip-browser-warning": "true",
                    },
                    method="POST"
                )

                with urllib.request.urlopen(req, timeout=self.timeout) as response:
                    if response.status == 200:
                        data = json.loads(response.read().decode("utf-8"))
                        res_text = data.get("response", "")
                        if res_text and len(res_text.strip()) > 30:
                            duration = time.time() - start_time
                            return res_text, duration
                        last_error = f"Model '{model}' returned an empty or too-short response ({len(res_text.strip())} chars)"
            except urllib.error.URLError as err:
                last_error = str(err)
                # If connection refused or server not running, don't retry other model names
                if isinstance(err.reason, (ConnectionRefusedError, OSError)):
                    break
                continue
            except (urllib.error.HTTPError, TimeoutError, OSError) as err:
                last_error = str(err)
                continue

        # Fallback generator adhering to anti-hallucination rules
        duration = time.time() - start_time
        return self._generate_fallback(prompt, last_error), duration

    def _discover_ollama_model(self) -> Optional[str]:
        """Auto-discover installed BioMistral or medical models in local Ollama instance."""
        try:
            tags_endpoint = self.endpoint.rsplit("/", 1)[0] + "/tags"
            req = urllib.request.Request(
                tags_endpoint,
                headers={"ngrok-skip-browser-warning": "true"},
                method="GET",
            )
            with urllib.request.urlopen(req, timeout=3) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    models = [m.get("name", "") for m in data.get("models", [])]
                    for m in models:
                        if "biomistral" in m.lower():
                            return m
        except Exception:
            pass
        return None

    def _generate_fallback(self, prompt: str, error: Optional[str] = None) -> str:
        """
        Generates a symptom-aware clinical assessment when the LLM endpoint
        is offline. Extracts symptoms from the query and produces a structured
        medical response grounded in the input.
        """
        # Extract symptoms/medical terms from the prompt
        symptoms = self._extract_symptoms_from_prompt(prompt)
        symptoms_text = ", ".join(symptoms) if symptoms else "the reported symptoms"

        # Extract any disease mentions from structured prompts
        diseases = self._extract_diseases_from_prompt(prompt)
        top_disease_info = diseases[0] if diseases else None
        alt_diseases_info = ", ".join(diseases[1:3]) if len(diseases) > 1 else None

        # Build the fallback mode indicator
        error_note = f" (Error: {error})" if error else ""
        fallback_note = (
            f"\n\n> **⚠️ FALLBACK MODE**: BioMistral LLM endpoint is currently unavailable{error_note}. "
            f"This response is generated using rule-based analysis, not neural inference. "
            f"Start Ollama with `ollama serve` and ensure BioMistral is available for full AI-powered analysis."
        )

        if top_disease_info:
            # Structured diagnosis mode — we have disease rankings from the graph
            return f"""### SUMMARY
The patient presented with {symptoms_text}. Based on deterministic graph retrieval and ranking, the leading candidate condition is {top_disease_info}.

### REASONING
The graph-based medical reasoning engine ranked {top_disease_info} highest based on matched symptom path coverage and weighted retrieval scoring across confirmed symptoms ({symptoms_text}). {f'Alternative differential candidates ({alt_diseases_info}) received lower ranking scores due to lower symptom match ratios and reduced graph path weights.' if alt_diseases_info else 'No alternative candidates were identified with significant matching scores.'}

### RECOMMENDATIONS
- Refer patient for standard clinical evaluation by a qualified healthcare professional.
- Monitor patient for progression of confirmed symptoms ({symptoms_text}).
- Note: Specific laboratory tests, medications, or treatment protocols require evaluation by a physician.

### DISCLAIMER
This report is generated by MedGraphAI in FALLBACK MODE (BioMistral offline) using deterministic knowledge graph reasoning only. It does not replace formal clinical assessment or medical diagnosis.{fallback_note}"""
        else:
            # Free-text symptom query mode — provide general medical assessment
            return f"""### SUMMARY
The patient reports the following symptoms: {symptoms_text}. A comprehensive clinical assessment is required to determine the underlying condition. The symptoms described may be associated with multiple differential diagnoses that require further evaluation.

### REASONING
Based on the reported symptoms ({symptoms_text}), a systematic clinical approach should consider:
- The combination and duration of symptoms to narrow differential diagnoses
- Whether symptoms are acute or chronic in presentation
- Associated risk factors and patient history that may guide diagnosis
- Common conditions associated with the reported symptom pattern

Note: This analysis is generated without neural inference (BioMistral is offline). A full AI-powered assessment would provide more specific differential diagnoses and evidence-based reasoning.

### RECOMMENDATIONS
- Seek evaluation by a qualified healthcare professional for proper clinical assessment.
- Provide detailed symptom history including onset, duration, severity, and any aggravating/alleviating factors.
- Report any additional symptoms, medications, or relevant medical history.
- Consider diagnostic investigations as recommended by the evaluating physician.

### DISCLAIMER
This is a preliminary rule-based assessment generated by MedGraphAI in FALLBACK MODE. BioMistral LLM is currently offline. This does not constitute medical advice or diagnosis. Please consult a qualified healthcare professional for proper medical evaluation.{fallback_note}"""

    def _extract_symptoms_from_prompt(self, prompt: str) -> list:
        """Extract symptoms from various prompt formats."""
        symptoms = []
        lines = prompt.splitlines()

        # Method 1: Parse structured prompt format (diagnosis workflow)
        in_symptoms = False
        for line in lines:
            if "Patient Confirmed Symptoms:" in line or "Patient Symptoms:" in line:
                in_symptoms = True
                continue
            elif "Patient Denied Symptoms:" in line or "Deterministic Graph Evidence" in line or "Differential Diagnosis:" in line or "Tasks:" in line:
                in_symptoms = False
                continue
            if in_symptoms and line.strip().startswith("- "):
                sym = line.strip()[2:]
                if sym != "None reported":
                    symptoms.append(sym)

        # Method 2: Extract from free-text query (RAG pipeline)
        if not symptoms:
            # Look for the Question: section
            for i, line in enumerate(lines):
                if line.strip().startswith("Question:"):
                    # Take the next non-empty line as the query
                    query_text = line.replace("Question:", "").strip()
                    if not query_text and i + 1 < len(lines):
                        query_text = lines[i + 1].strip()
                    if query_text:
                        # Extract medical-sounding terms from the query
                        symptoms = self._parse_symptoms_from_text(query_text)
                    break

        # Method 3: If still nothing, try the whole prompt
        if not symptoms:
            # Use the last meaningful line as the query
            for line in reversed(lines):
                cleaned = line.strip()
                if cleaned and not cleaned.startswith(("You are", "Use the", "Answer", "Be ", "Format", "---", "───", "[", "Patient History")):
                    symptoms = self._parse_symptoms_from_text(cleaned)
                    if symptoms:
                        break

        return symptoms

    def _parse_symptoms_from_text(self, text: str) -> list:
        """Parse individual symptoms/medical terms from free text."""
        # Common medical symptom keywords to detect
        medical_terms = [
            "headache", "fever", "cough", "pain", "nausea", "vomiting", "diarrhea",
            "fatigue", "dizziness", "shortness of breath", "chest pain", "stomach pain",
            "back pain", "joint pain", "muscle pain", "sore throat", "runny nose",
            "congestion", "rash", "itching", "swelling", "bleeding", "numbness",
            "tingling", "weakness", "weight loss", "weight gain", "appetite",
            "insomnia", "anxiety", "depression", "palpitations", "urination",
            "thirst", "blurred vision", "abdominal pain", "constipation",
            "hypertension", "diabetes", "kidney", "liver", "heart", "lung",
            "blood pressure", "cholesterol", "infection", "inflammation",
        ]

        text_lower = text.lower()
        found = []
        for term in medical_terms:
            if term in text_lower:
                found.append(term)

        # If no specific terms found, return the cleaned text as a single symptom description
        if not found:
            # Clean up the text to use as symptom description
            cleaned = text.strip().rstrip("?.,!")
            if len(cleaned) > 10:  # Only if it's meaningful
                return [cleaned]

        return found

    def _extract_diseases_from_prompt(self, prompt: str) -> list:
        """Extract ranked disease candidates from structured prompts."""
        diseases = []
        lines = prompt.splitlines()
        in_diff = False

        for line in lines:
            if "Deterministic Graph Evidence" in line or "Differential Diagnosis:" in line:
                in_diff = True
                continue
            elif "Tasks:" in line:
                in_diff = False

            if in_diff and line.strip() and line.strip()[0].isdigit():
                diseases.append(line.strip())

        return diseases


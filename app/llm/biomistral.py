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
        timeout: int = 5,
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
        models_to_try = [self.model_name, "biomistral", "hf.co/BioMistral/BioMistral-7B-GGUF:latest"]

        # Attempt dynamic discovery from Ollama tags if local server is active
        discovered_model = self._discover_ollama_model()
        if discovered_model and discovered_model not in models_to_try:
            models_to_try.insert(0, discovered_model)

        for model in models_to_try:
            try:
                payload = json.dumps({
                    "model": model,
                    "prompt": prompt,
                    "system": (
                        "You are BioMistral, an expert clinical decision support AI. "
                        "Only use supplied graph evidence. Do not invent tests, medications, or complications. "
                        "Always produce sections for SUMMARY, REASONING, RECOMMENDATIONS, and DISCLAIMER."
                    ),
                    "stream": False,
                    "options": {
                        "temperature": 0.2,
                        "top_p": 0.9,
                        "num_predict": 512,
                    }
                }).encode("utf-8")

                req = urllib.request.Request(
                    self.endpoint,
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )

                with urllib.request.urlopen(req, timeout=self.timeout) as response:
                    if response.status == 200:
                        data = json.loads(response.read().decode("utf-8"))
                        res_text = data.get("response", "")
                        if res_text and len(res_text.strip()) > 30:
                            duration = time.time() - start_time
                            return res_text, duration
            except urllib.error.URLError as err:
                # If connection refused or server not running, don't retry other model names
                if isinstance(err.reason, (ConnectionRefusedError, OSError)):
                    break
                continue
            except (urllib.error.HTTPError, TimeoutError, OSError):
                continue

        # Fallback generator adhering to anti-hallucination rules
        duration = time.time() - start_time
        return self._generate_fallback(prompt), duration

    def _discover_ollama_model(self) -> Optional[str]:
        """Auto-discover installed BioMistral or medical models in local Ollama instance."""
        try:
            tags_endpoint = self.endpoint.rsplit("/", 1)[0] + "/tags"
            req = urllib.request.Request(tags_endpoint, method="GET")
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

    def _generate_fallback(self, prompt: str) -> str:
        """
        Generates evidence-grounded clinical report text adhering strictly to
        anti-hallucination requirements when LLM endpoint is offline.
        """
        lines = prompt.splitlines()
        symptoms = []
        diseases = []
        in_symptoms = False
        in_diff = False

        for line in lines:
            if "Patient Confirmed Symptoms:" in line or "Patient Symptoms:" in line:
                in_symptoms = True
                in_diff = False
                continue
            elif "Patient Denied Symptoms:" in line or "Deterministic Graph Evidence" in line or "Differential Diagnosis:" in line:
                in_symptoms = False
                if "Deterministic Graph Evidence" in line or "Differential Diagnosis:" in line:
                    in_diff = True
                continue
            elif "Tasks:" in line:
                in_diff = False

            if in_symptoms and line.strip().startswith("- "):
                sym = line.strip()[2:]
                if sym != "None reported":
                    symptoms.append(sym)
            elif in_diff and line.strip() and line.strip()[0].isdigit():
                diseases.append(line.strip())

        top_disease_info = diseases[0] if diseases else "the primary candidate disease"
        alt_diseases_info = ", ".join(diseases[1:3]) if len(diseases) > 1 else "none"
        symptoms_text = ", ".join(symptoms) if symptoms else "the reported symptoms"

        return f"""### SUMMARY
The patient presented with {symptoms_text}. Based on deterministic graph retrieval and ranking, the leading candidate condition is {top_disease_info}.

### REASONING
The graph-based medical reasoning engine ranked {top_disease_info} highest based on matched symptom path coverage and weighted retrieval scoring across confirmed symptoms ({symptoms_text}). Alternative differential candidates ({alt_diseases_info}) received lower ranking scores due to lower symptom match ratios and reduced graph path weights.

### RECOMMENDATIONS
- Refer patient for standard clinical evaluation by a qualified healthcare professional.
- Monitor patient for progression of confirmed symptoms ({symptoms_text}).
- Note: Specific laboratory tests, medications, or treatment protocols are not defined in the current knowledge graph and must be evaluated by a physician.

### DISCLAIMER
This report is generated by MedGraphAI for decision support only, using deterministic knowledge graph reasoning. It does not replace formal clinical assessment or medical diagnosis."""

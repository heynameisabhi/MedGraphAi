"""
reasoning/biomistral_question_engine.py
=========================================
BioMistralQuestionEngine — Generates clinical follow-up questions using BioMistral
grounded in graph reasoning context retrieved from Neo4j.

Falls back gracefully to deterministic QuestionSelector if BioMistral is unavailable.
"""

import json
from typing import Optional, List, Dict, Any

from reasoning.models import Question
from reasoning.question_selector import QuestionSelector
from llm.biomistral import BioMistralClient


class BioMistralQuestionEngine:
    """
    LLM-guided question engine that uses BioMistral to formulate dynamic,
    clinically natural follow-up questions based on Neo4j graph evidence.
    """

    def __init__(
        self,
        retriever: Any,
        top_k: int = 15,
        biomistral_client: Optional[BioMistralClient] = None,
    ):
        self.retriever = retriever
        self.top_k = top_k
        self.biomistral_client = biomistral_client or BioMistralClient()
        self.fallback_selector = QuestionSelector()

    def get_next_question(self, ranked_diseases: List[Dict[str, Any]], session: Any) -> Optional[Question]:
        """
        Generate the next clinical question via BioMistral grounded in Neo4j graph context.

        Parameters
        ----------
        ranked_diseases : list of dicts with 'disease' key and graph metrics
        session         : PatientSession

        Returns
        -------
        Question or None
        """
        disease_contexts = []
        for entry in ranked_diseases[:self.top_k]:
            disease_name = entry.get("disease")
            if not disease_name:
                continue
            ctx = self.retriever.get_disease_context(disease_name)
            if ctx:
                disease_contexts.append(ctx)

        if not disease_contexts:
            return None

        # Build list of candidate symptoms not yet asked
        symptom_map: Dict[str, List[str]] = {}
        for ctx in disease_contexts[:5]:
            dname = ctx.get("disease", "")
            for s in ctx.get("symptoms", []):
                if s and not session.is_asked(s):
                    if s not in symptom_map:
                        symptom_map[s] = []
                    symptom_map[s].append(dname)

        if not symptom_map:
            return None

        # Attempt BioMistral dynamic question generation
        try:
            question_obj = self._generate_with_biomistral(
                disease_contexts=disease_contexts[:5],
                symptom_map=symptom_map,
                session=session,
            )
            if question_obj:
                return question_obj
        except Exception:
            pass

        # Fallback to deterministic QuestionSelector (Graph RAG)
        q = self.fallback_selector.select(disease_contexts[:5], session, top_k=5)
        if q:
            return q
        return self.fallback_selector.select(disease_contexts, session, top_k=len(disease_contexts))

    def _generate_with_biomistral(
        self,
        disease_contexts: List[Dict[str, Any]],
        symptom_map: Dict[str, List[str]],
        session: Any,
    ) -> Optional[Question]:
        """Formulate LLM prompt and parse BioMistral's question response."""
        confirmed_symptoms = list(getattr(session, "confirmed", getattr(session, "confirmed_symptoms", [])))
        denied_symptoms = list(getattr(session, "denied", getattr(session, "denied_symptoms", [])))
        top_candidates = [ctx.get("disease", "") for ctx in disease_contexts if ctx.get("disease")]

        candidate_symptoms_list = list(symptom_map.keys())[:15]

        prompt = (
            "You are BioMistral, an expert clinical decision support assistant.\n\n"
            "PATIENT CONTEXT:\n"
            f"- Confirmed Symptoms: {', '.join(confirmed_symptoms) if confirmed_symptoms else 'None'}\n"
            f"- Denied Symptoms: {', '.join(denied_symptoms) if denied_symptoms else 'None'}\n\n"
            "TOP DIFFERENTIAL CANDIDATE DISEASES:\n"
            + "\n".join(f"{i+1}. {d}" for i, d in enumerate(top_candidates)) + "\n\n"
            "CANDIDATE SYMPTOMS FROM KNOWLEDGE GRAPH:\n"
            + "\n".join(f"- {s} (associated with: {', '.join(symptom_map[s])})" for s in candidate_symptoms_list) + "\n\n"
            "TASK:\n"
            "Select the single best candidate symptom from the list above that will help differentiate "
            "between the top candidate diseases. Formulate a polite, clear clinical follow-up question.\n\n"
            "OUTPUT FORMAT:\n"
            "Respond ONLY with a JSON object containing keys 'symptom' and 'question':\n"
            "{\n"
            '  "symptom": "<exact_symptom_name_from_candidate_list>",\n'
            '  "question": "<clinical_question_text>"\n'
            "}"
        )

        response_text, _ = self.biomistral_client.generate(prompt)
        if not response_text:
            return None

        # Extract JSON from response
        res_text = response_text.strip()
        json_str = ""
        if "{" in res_text and "}" in res_text:
            json_str = res_text[res_text.find("{"):res_text.rfind("}") + 1]

        if not json_str:
            return None

        data = json.loads(json_str)
        symptom_name = data.get("symptom", "").strip()
        question_text = data.get("question", "").strip()

        if not symptom_name or not question_text:
            return None

        # Verify chosen symptom matches a valid candidate symptom
        matched_symptom = None
        for s in symptom_map.keys():
            if s.lower() == symptom_name.lower():
                matched_symptom = s
                break

        if not matched_symptom:
            matched_symptom = candidate_symptoms_list[0]

        diseases_with = symptom_map.get(matched_symptom, [])
        diseases_without = [d for d in top_candidates if d not in diseases_with]

        return Question(
            symptom=matched_symptom,
            score=5.0,
            diseases_supported=diseases_with,
            diseases_rejected=diseases_without,
            question=question_text,
        )

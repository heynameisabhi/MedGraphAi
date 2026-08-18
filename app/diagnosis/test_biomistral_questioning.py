"""
diagnosis/test_biomistral_questioning.py
==========================================
Unit tests for BioMistral-guided question generation mode and Graph RAG mode preservation.
"""

import sys
import os
import unittest
from unittest.mock import MagicMock

_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from reasoning.question_engine import QuestionEngine
from reasoning.patient_session import PatientSession
from reasoning.models import Question
from reasoning.biomistral_question_engine import BioMistralQuestionEngine


class TestBioMistralQuestioningMode(unittest.TestCase):

    def setUp(self):
        self.mock_retriever = MagicMock()
        self.mock_retriever.get_disease_context.side_effect = lambda dname: {
            "disease": dname,
            "symptoms": ["Dyspnea", "Fever", "Cough", "Chest Pain"]
        }
        self.session = PatientSession()
        self.ranked_diseases = [
            {"disease": "Pneumonia", "score": 0.8},
            {"disease": "Bronchitis", "score": 0.6},
        ]

    def test_default_graph_mode_uses_question_selector(self):
        engine = QuestionEngine(self.mock_retriever)
        q = engine.get_next_question(self.ranked_diseases, self.session, mode="graph")
        self.assertIsNotNone(q)
        self.assertIsInstance(q, Question)
        self.assertIn("Dyspnea", [q.symptom, "Fever", "Cough", "Chest Pain"])

    def test_biomistral_mode_generates_llm_question(self):
        mock_bm_client = MagicMock()
        mock_bm_client.generate.return_value = (
            '{"symptom": "Chest Pain", "question": "Are you experiencing chest pain when breathing?"}',
            0.5
        )

        bm_engine = BioMistralQuestionEngine(
            retriever=self.mock_retriever,
            biomistral_client=mock_bm_client
        )
        q = bm_engine.get_next_question(self.ranked_diseases, self.session)

        self.assertIsNotNone(q)
        self.assertEqual(q.symptom, "Chest Pain")
        self.assertEqual(q.question, "Are you experiencing chest pain when breathing?")

    def test_biomistral_mode_fallback_to_graph_selector_on_error(self):
        mock_bm_client = MagicMock()
        mock_bm_client.generate.side_effect = Exception("LLM offline")

        bm_engine = BioMistralQuestionEngine(
            retriever=self.mock_retriever,
            biomistral_client=mock_bm_client
        )
        q = bm_engine.get_next_question(self.ranked_diseases, self.session)

        # Must fall back gracefully to graph question selector
        self.assertIsNotNone(q)
        self.assertIsInstance(q, Question)


if __name__ == "__main__":
    unittest.main()

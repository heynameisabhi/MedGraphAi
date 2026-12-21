from reasoning.models import Question


class QuestionSelector:
    """
    Builds the symptom matrix across top candidate diseases and selects
    the single most informative question to ask the patient next.

    Information Score = diseases_with_symptom x diseases_without_symptom

    This is maximised when a symptom splits the candidate list evenly
    (e.g. 2 diseases have it, 2 do not -> score = 4), making it the
    most discriminating question to ask.

    Symptoms already confirmed or denied by the patient are excluded.
    """

    def select(self, disease_contexts, session, top_k=5):
        """
        Parameters
        ----------
        disease_contexts : list of dicts from retriever.get_disease_context()
        session          : PatientSession
        top_k            : how many top diseases to consider

        Returns
        -------
        Question or None
        """
        candidates = disease_contexts[:top_k]
        n = len(candidates)

        if n == 0:
            return None

        # Build: symptom -> [disease names that have it]
        symptom_map = {}

        for ctx in candidates:
            disease_name = ctx.get("disease", "")
            for symptom in ctx.get("symptoms", []):
                if symptom is None:
                    continue
                if session.is_asked(symptom):
                    continue
                if symptom not in symptom_map:
                    symptom_map[symptom] = []
                symptom_map[symptom].append(disease_name)

        if not symptom_map:
            return None

        # Common patient-facing symptoms list for relevance weighting
        common_symptoms = {
            "fever", "cough", "dyspnea", "headache", "chest pain", "vomiting", "nausea",
            "fatigue", "neck stiffness", "loss of smell", "chills", "diarrhea", "abdominal pain",
            "sore throat", "dizziness", "myalgia", "shortness of breath", "sweats", "rash",
            "body ache", "congestion", "runny nose"
        }

        # Score each candidate symptom
        best_question = None
        best_score = -1.0
        top_disease_name = candidates[0].get("disease", "") if candidates else ""

        for symptom, diseases_with in symptom_map.items():
            symptom_lower = symptom.lower()
            with_count = len(diseases_with)
            without_count = n - with_count
            info_score = float(with_count * without_count)

            # Boost symptoms that belong to the #1 leading disease candidate
            if top_disease_name in diseases_with:
                info_score += 3.0

            # Boost common patient-facing symptoms over obscure graph nodes
            if any(cs in symptom_lower for cs in common_symptoms):
                info_score += 2.0

            diseases_without = [
                ctx["disease"] for ctx in candidates
                if ctx["disease"] not in diseases_with
            ]

            question_text = self._format_question(symptom)
            # Never repeat the exact same formatted question wording
            if hasattr(session, "is_question_text_asked") and session.is_question_text_asked(question_text):
                continue

            if info_score > best_score:
                best_score = info_score
                best_question = Question(
                    symptom=symptom,
                    score=round(info_score, 2),
                    diseases_supported=diseases_with,
                    diseases_rejected=diseases_without,
                    question=question_text
                )

        return best_question

    def _format_question(self, symptom):
        """Convert a symptom name to a natural clinical question."""
        symptom_lower = symptom.lower().strip()

        templates = {
            "fever":          "Do you have a fever?",
            "cough":          "Are you experiencing a cough?",
            "dyspnea":        "Are you experiencing shortness of breath?",
            "headache":       "Do you have a headache?",
            "chest pain":     "Are you experiencing chest pain?",
            "vomiting":       "Are you experiencing vomiting?",
            "nausea":         "Are you feeling nauseous?",
            "fatigue":        "Are you feeling unusually fatigued?",
            "neck stiffness": "Do you have stiffness in your neck?",
            "loss of smell":  "Have you experienced a loss of smell?",
            "chills":         "Are you experiencing chills?",
            "diarrhea":       "Are you experiencing diarrhea?",
            "abdominal pain": "Are you experiencing abdominal pain?",
            "sore throat":    "Do you have a sore throat?",
            "dizziness":      "Are you feeling dizzy?",
            "congestion":     "Are you experiencing nasal congestion?",
            "myalgia":        "Are you experiencing muscle aches?",
            "rash":           "Do you have a skin rash?",
        }

        # Use friendly template on exact match so compound variants
        # (e.g. "Fever, Unknown Origin") don't collapse to the same question
        if symptom_lower in templates:
            return templates[symptom_lower]

        # Clean awkward formatting like "Abdomen, Acute" -> "acute abdomen"
        clean_symptom = symptom_lower
        if "," in clean_symptom:
            parts = [p.strip() for p in clean_symptom.split(",")]
            clean_symptom = f"{parts[1]} {parts[0]}" if len(parts) == 2 else clean_symptom

        return f"Are you experiencing {clean_symptom}?"

from reasoning.question_selector import QuestionSelector


class QuestionEngine:
    """
    Orchestrates the Dynamic Question Engine (Phase 5).

    Takes the top ranked diseases, retrieves their full symptom context
    from the knowledge graph, builds the symptom matrix via QuestionSelector,
    and returns the single most informative Question to ask the patient next.

    Usage
    -----
    engine = QuestionEngine(retriever)
    question = engine.get_next_question(top_diseases, session)
    """

    def __init__(self, retriever, top_k=15):
        self.retriever = retriever
        self.top_k = top_k
        self.selector = QuestionSelector()

    def get_next_question(self, ranked_diseases, session):
        """
        Parameters
        ----------
        ranked_diseases : list of dicts from DiseaseRanker (with 'disease' key)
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

        # Try selecting from top 5 candidates first
        q = self.selector.select(disease_contexts[:5], session, top_k=5)
        if q:
            return q

        # Fall back to broader top candidate contexts if top 5 symptoms are exhausted
        return self.selector.select(disease_contexts, session, top_k=len(disease_contexts))

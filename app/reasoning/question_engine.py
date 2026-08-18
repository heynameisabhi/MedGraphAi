from reasoning.question_selector import QuestionSelector


class QuestionEngine:
    """
    Orchestrates the Dynamic Question Engine (Phase 5 + BioMistral Mode).

    Takes the top ranked diseases, retrieves their full symptom context
    from the knowledge graph, builds the symptom matrix via QuestionSelector (or BioMistralQuestionEngine),
    and returns the single most informative Question to ask the patient next.

    Usage
    -----
    engine = QuestionEngine(retriever)
    question = engine.get_next_question(top_diseases, session, mode="graph")
    question_bm = engine.get_next_question(top_diseases, session, mode="biomistral")
    """

    def __init__(self, retriever, top_k=15):
        self.retriever = retriever
        self.top_k = top_k
        self.selector = QuestionSelector()
        self._biomistral_engine = None

    def _get_biomistral_engine(self):
        if self._biomistral_engine is None:
            from reasoning.biomistral_question_engine import BioMistralQuestionEngine
            self._biomistral_engine = BioMistralQuestionEngine(
                retriever=self.retriever,
                top_k=self.top_k,
            )
        return self._biomistral_engine

    def get_next_question(self, ranked_diseases, session, mode: str = "graph"):
        """
        Parameters
        ----------
        ranked_diseases : list of dicts from DiseaseRanker (with 'disease' key)
        session         : PatientSession
        mode            : "graph" (default, Graph RAG) or "biomistral" (LLM questioning)

        Returns
        -------
        Question or None
        """
        if mode == "biomistral":
            bm_engine = self._get_biomistral_engine()
            return bm_engine.get_next_question(ranked_diseases, session)

        # Default: Pure Graph RAG question selector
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

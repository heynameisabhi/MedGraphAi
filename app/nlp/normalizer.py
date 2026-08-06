from rapidfuzz import process
try:
    from nlp.synonyms import SYMPTOM_SYNONYMS      # when imported as package
except ImportError:
    from synonyms import SYMPTOM_SYNONYMS           # when run directly from nlp/


class SymptomNormalizer:

    def __init__(self, graph_symptoms):
        self.graph_symptoms = graph_symptoms

    def normalize(self, extracted_terms):
        """Map raw extracted terms to canonical graph symptom names.

        Pipeline per term:
        1. Dictionary lookup  (SYMPTOM_SYNONYMS)
        2. Fuzzy match        (rapidfuzz against graph vocabulary, score ≥ 80)

        Deduplication is applied by canonical name so that two different
        raw terms that resolve to the same graph node are counted only once
        (e.g. "shortness of breath" and "dyspnea" → both resolve to "Dyspnea").
        """
        normalized = []
        seen_canonical: set = set()

        for term in extracted_terms:

            term = term.lower().strip()

            # Step 1: Dictionary lookup
            canonical = SYMPTOM_SYNONYMS.get(term, term)

            # Step 2: Fuzzy match against graph
            if self.graph_symptoms:
                match = process.extractOne(
                    canonical,
                    self.graph_symptoms,
                    score_cutoff=80
                )
                if match:
                    canonical = match[0]
                else:
                    canonical = canonical.title()
            else:
                # No graph vocabulary loaded — use canonical as-is
                pass

            # Deduplicate by canonical name
            if canonical not in seen_canonical:
                seen_canonical.add(canonical)
                normalized.append(canonical)

        return normalized
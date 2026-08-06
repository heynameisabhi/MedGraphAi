import math


class DiseaseRanker:
    """
    Phase 4.1 - Normalized ranking with Bayesian-smoothed coverage confidence.

    Score = (Normalized TFIDF  x 0.30)
          + (Normalized PubMed x 0.20)
          + (CoverageConfidence x 0.50)

    CoverageConfidence uses add-k smoothing:
        coverage_confidence = matchedCount / (totalSymptoms + SMOOTHING_K)

    This rewards diseases that explain many patient symptoms while naturally
    reducing the influence of diseases with sparse graph data, without
    requiring any hard cutoff thresholds.

    As the knowledge graph is enriched, totalSymptoms grows and the
    reliability penalty self-corrects automatically.
    """

    TFIDF_FACTOR      = 0.30
    PUBMED_FACTOR     = 0.20
    COVERAGE_FACTOR   = 0.50

    # Smoothing constant: controls how much sparse diseases are penalised.
    # k=10 means a disease needs at least 10 total symptoms before coverage
    # becomes statistically reliable. Higher k = stronger penalty for sparse data.
    SMOOTHING_K = 10

    def rank(self, candidate_diseases):
        if not candidate_diseases:
            return []

        # Normalisation denominators across the full candidate set
        max_weight = max(d.get('totalWeight', 0) for d in candidate_diseases) or 1
        max_pubmed = max(d.get('pubmedScore', 0) for d in candidate_diseases) or 1

        # Max possible smoothed coverage across candidates (for normalisation)
        max_smoothed = max(
            d.get('matchedCount', 0) / (d.get('totalSymptoms', 1) + self.SMOOTHING_K)
            for d in candidate_diseases
        ) or 1

        ranked = []

        for disease in candidate_diseases:
            weight     = disease.get('totalWeight', 0)
            pubmed     = disease.get('pubmedScore', 0)
            matched    = disease.get('matchedCount', 0)
            total_syms = disease.get('totalSymptoms', 1) or 1

            # --- Normalised signals (0.0 - 1.0) ---
            norm_tfidf  = weight / max_weight
            norm_pubmed = pubmed / max_pubmed

            # --- Bayesian smoothed coverage confidence ---
            # matchedCount / (totalSymptoms + k)
            # Diseases with 1 total symptom are naturally penalised.
            # Diseases with many total symptoms and many matched are rewarded.
            smoothed_coverage = matched / (total_syms + self.SMOOTHING_K)

            # Normalise to 0-1 against best candidate in this retrieval set
            norm_coverage = smoothed_coverage / max_smoothed

            # --- Raw coverage % for display purposes ---
            coverage_pct = round((matched / total_syms) * 100, 2)

            # --- Composite score ---
            score = (
                norm_tfidf  * self.TFIDF_FACTOR  +
                norm_pubmed * self.PUBMED_FACTOR +
                norm_coverage * self.COVERAGE_FACTOR
            )

            disease['coverage']             = coverage_pct
            disease['smoothedCoverage']     = round(smoothed_coverage, 4)
            disease['score']                = round(score, 4)
            ranked.append(disease)

        ranked.sort(key=lambda x: x['score'], reverse=True)

        # Candidate Confidence = composite score percentage (bounded 0-100%)
        for d in ranked:
            d['confidence'] = round(d['score'] * 100, 2)

        return ranked

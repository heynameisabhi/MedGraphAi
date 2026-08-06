class ConfidenceCalculator:

    def calculate(self, ranked):
        if not ranked:
            return ranked

        for disease in ranked:
            disease['confidence'] = round(disease['score'] * 100, 2)

        return ranked

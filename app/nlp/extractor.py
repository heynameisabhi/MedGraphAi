try:
    import spacy
    _HAS_SPACY = True
except ImportError:
    _HAS_SPACY = False

try:
    from nlp.synonyms import SYMPTOM_SYNONYMS      # when imported as package
except ImportError:
    from synonyms import SYMPTOM_SYNONYMS           # when run directly from nlp/

# Common English words that en_core_sci_sm falsely tags as biomedical entities.
# These are never valid symptom names and should be filtered out.
_STOPWORD_BLOCKLIST = {
    "i", "a", "an", "the", "and", "or", "but", "in", "on", "at", "to",
    "for", "of", "with", "by", "from", "is", "it", "my", "me", "we",
    "he", "she", "they", "you", "have", "has", "had", "be", "been",
    "been", "am", "are", "was", "were", "do", "does", "did", "not",
    "no", "so", "if", "as", "up", "out", "also", "some", "its",
}

# Pre-compile synonym phrases sorted longest-first so multi-word phrases
# (e.g. "neck stiffness") are matched before shorter sub-phrases.
_DICT_PHRASES = sorted(SYMPTOM_SYNONYMS.keys(), key=len, reverse=True)


class SymptomExtractor:

    def __init__(self):
        if _HAS_SPACY:
            try:
                self.nlp = spacy.load("en_core_sci_sm")
            except Exception:
                self.nlp = None
        else:
            self.nlp = None

    def extract(self, text):
        """Extract biomedical entities from free text."""
        # Preprocess text to split common unspaced compound terms
        text_lower = text.lower()
        replacements = {
            "chestpain": "chest pain",
            "backpain": "back pain",
            "stomachache": "stomach ache",
            "bellyache": "belly ache",
            "bodypain": "body pain",
            "jointpain": "joint pain",
            "musclepain": "muscle pain",
            "shortnessofbreath": "shortness of breath",
            "sorethroat": "sore throat",
            "runnynose": "runny nose",
        }
        for k, v in replacements.items():
            text_lower = text_lower.replace(k, v)

        entities = []
        seen_texts: set = set()

        # ── Pass 1: spaCy NER (if available) ─────────────────────────────
        if self.nlp is not None:
            doc = self.nlp(text_lower)
            for ent in doc.ents:
                token = ent.text.strip()
                if len(token) < 3 or token.lower() in _STOPWORD_BLOCKLIST:
                    continue
                key = token.lower()
                if key not in seen_texts:
                    seen_texts.add(key)
                    entities.append({"text": token, "label": ent.label_})

        # ── Pass 2: Dictionary phrase scanner ─────────────────────────────
        # For each known synonym phrase, check if it appears verbatim in the
        # lowercased input text. Add it only if not already captured by spaCy.
        for phrase in _DICT_PHRASES:
            if phrase in text_lower and phrase not in seen_texts:
                seen_texts.add(phrase)
                entities.append({"text": phrase, "label": "DICT"})

        return entities
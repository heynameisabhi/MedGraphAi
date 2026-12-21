_SYMPTOM_ALIAS_GROUPS = [
    {"dyspnea", "shortness of breath", "breathlessness", "difficulty breathing"},
    {"fever", "pyrexia"},
    {"headache", "cephalgia"},
    {"myalgia", "muscle pain", "muscle aches", "body ache"},
    {"neck stiffness", "stiff neck", "nuchal rigidity"},
    {"anosmia", "loss of smell"},
    {"vomiting", "emesis"},
    {"nausea", "feeling nauseous"},
]


def _normalize_key(text: str) -> str:
    return (text or "").strip().lower()


def _expand_aliases(key: str) -> set[str]:
    result = {key}
    for group in _SYMPTOM_ALIAS_GROUPS:
        if key in group:
            result.update(group)
    return result


class PatientSession:

    def __init__(self):
        self.confirmed = set()
        self.denied = set()
        self.asked = set()
        self._asked_keys = set()
        self._asked_texts = set()

    def _record_asked_key(self, symptom: str):
        key = _normalize_key(symptom)
        if key:
            self._asked_keys.update(_expand_aliases(key))

    def confirm(self, symptom):
        self.confirmed.add(symptom)
        self.asked.add(symptom)
        self._record_asked_key(symptom)

    def deny(self, symptom):
        self.denied.add(symptom)
        self.asked.add(symptom)
        self._record_asked_key(symptom)

    def mark_asked(self, symptom: str, question_text: str = ""):
        self.asked.add(symptom)
        self._record_asked_key(symptom)
        if question_text:
            self._asked_texts.add(_normalize_key(question_text))

    def is_asked(self, symptom) -> bool:
        key = _normalize_key(symptom)
        if not key:
            return True
        if symptom in self.asked or key in self._asked_keys:
            return True
        return False

    def is_question_text_asked(self, question_text: str) -> bool:
        if not question_text:
            return False
        return _normalize_key(question_text) in self._asked_texts

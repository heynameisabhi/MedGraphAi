class PatientSession:

    def __init__(self):
        self.confirmed = set()
        self.denied = set()
        self.asked = set()

    def confirm(self, symptom):
        self.confirmed.add(symptom)
        self.asked.add(symptom)

    def deny(self, symptom):
        self.denied.add(symptom)
        self.asked.add(symptom)

    def is_asked(self, symptom):
        return symptom in self.asked
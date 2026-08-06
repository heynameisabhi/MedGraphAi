from normalizer import SymptomNormalizer

graph_symptoms = [
    "Fever",
    "Headache",
    "Cough",
    "Dyspnea",
    "Vomiting",
    "Abdominal Pain"
]

normalizer = SymptomNormalizer(graph_symptoms)

extracted = [
    "temperature",
    "dry cough",
    "difficulty breathing",
    "migraine"
]

print(normalizer.normalize(extracted))
from extractor import SymptomExtractor

extractor = SymptomExtractor()

text = """
I have had a high temperature, severe headache, dry cough, sore throat, and difficulty breathing for the past three days.
"""

result = extractor.extract(text)

for item in result:
    print(item)
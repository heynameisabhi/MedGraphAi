from dataclasses import dataclass, field
from typing import List


@dataclass
class Question:
    """
    Represents the single most informative question to ask the patient next.

    symptom            - the symptom being asked about
    score              - information score: diseases_with x diseases_without
    diseases_supported - diseases that contain this symptom
    diseases_rejected  - diseases that do not contain this symptom
    question           - human-readable question text
    """

    symptom: str
    score: int
    diseases_supported: List[str] = field(default_factory=list)
    diseases_rejected: List[str] = field(default_factory=list)
    question: str = ""

    def __repr__(self):
        return (
            f"Question(\n"
            f"  symptom            = '{self.symptom}'\n"
            f"  score              = {self.score}\n"
            f"  diseases_supported = {self.diseases_supported}\n"
            f"  diseases_rejected  = {self.diseases_rejected}\n"
            f"  question           = '{self.question}'\n"
            f")"
        )

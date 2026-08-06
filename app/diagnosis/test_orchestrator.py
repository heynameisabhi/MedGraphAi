"""
diagnosis/test_orchestrator.py
==============================
Integration tests for the DiagnosisOrchestrator (Phase 6).

Run from the app/ directory:
    python -m diagnosis.test_orchestrator

or directly:
    python diagnosis/test_orchestrator.py

Each scenario drives the orchestrator through a multi-turn consultation
and prints the state at every turn so the full pipeline can be validated
visually.
"""

from __future__ import annotations

import sys
import os

# Allow running from project root or app/ directly
_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from diagnosis.orchestrator import DiagnosisOrchestrator

# ── DB credentials (adjust as needed) ────────────────────────────────────────
DB_URI      = "bolt://localhost:7687"
DB_USER     = "neo4j"
DB_PASSWORD = "Ak08@112005"           # ← change or use env var NEO4J_PASSWORD

# ─────────────────────────────────────────────────────────────────────────────

DIVIDER = "=" * 70


def _print_response(label: str, resp) -> None:
    """Pretty-print a DiagnosisResponse."""
    print(f"\n  [{label}]")
    import json
    print("  " + json.dumps(resp.to_dict(), indent=4).replace("\n", "\n  "))


def _print_state(orch) -> None:
    """Print a compact summary of the current DiagnosisState."""
    s = orch.get_state()
    print(f"\n  State snapshot (turn {s.turn_count}):")
    print(f"    confirmed   : {sorted(s.confirmed_symptoms)}")
    print(f"    denied      : {sorted(s.denied_symptoms)}")
    print(f"    asked       : {sorted(s.asked_questions)}")
    print(f"    top disease : {s.top_disease()}")
    print(f"    confidence  : {s.top_confidence}%")
    print(f"    is_ready    : {s.is_ready}")


# ─────────────────────────────────────────────────────────────────────────────
# Scenario helpers
# ─────────────────────────────────────────────────────────────────────────────

def run_scenario(label: str, initial_input: str, follow_up_answers: list) -> None:
    """
    Parameters
    ----------
    label            : human-readable name
    initial_input    : free-text patient complaint
    follow_up_answers: list of (symptom_override_or_None, bool) tuples.
                       symptom_override=None → use whatever the orchestrator
                       returned as the pending symptom.
    """
    print(f"\n{DIVIDER}")
    print(f"Scenario : {label}")
    print(f"Input    : {initial_input!r}")
    print(DIVIDER)

    orch = DiagnosisOrchestrator(
        db_uri=DB_URI, db_username=DB_USER, db_password=DB_PASSWORD
    )

    try:
        # ── Turn 0: start ────────────────────────────────────────────────
        resp = orch.start(initial_input)
        _print_response("start()", resp)
        _print_state(orch)

        if resp.status == "DIAGNOSIS_READY":
            print("\n  --> Diagnosis reached on first turn.")
            return

        # ── Follow-up turns ──────────────────────────────────────────────
        for i, (symptom_override, answer) in enumerate(follow_up_answers, start=1):
            symptom = symptom_override if symptom_override else resp.symptom
            if symptom is None:
                print(f"\n  Turn {i}: No pending symptom — stopping.")
                break

            print(f"\n  Turn {i}: answer(symptom={symptom!r}, response={answer})")
            resp = orch.answer(symptom=symptom, response=answer)
            _print_response(f"answer() turn {i}", resp)
            _print_state(orch)

            if resp.status == "DIAGNOSIS_READY":
                print(f"\n  → Diagnosis reached at turn {i}.")
                break
        else:
            if resp.status != "DIAGNOSIS_READY":
                print("\n  → Max follow-up turns reached without diagnosis.")

    finally:
        orch.close()


# ─────────────────────────────────────────────────────────────────────────────
# Scenarios
# ─────────────────────────────────────────────────────────────────────────────

def main():
    # Scenario 1: COVID-like presentation
    run_scenario(
        label="Respiratory (COVID-like)",
        initial_input="I have fever and cough.",
        follow_up_answers=[
            (None, True),   # confirm whatever is asked
            (None, True),
            (None, False),
            (None, True),
            (None, True),
        ],
    )

    # Scenario 2: Neurological
    run_scenario(
        label="Neurological (Meningitis-like)",
        initial_input="I have severe headache and fever with neck stiffness.",
        follow_up_answers=[
            (None, True),
            (None, False),
            (None, True),
        ],
    )

    # Scenario 3: Gastrointestinal
    run_scenario(
        label="Gastrointestinal",
        initial_input="I have abdominal pain and vomiting.",
        follow_up_answers=[
            (None, True),
            (None, True),
            (None, False),
        ],
    )

    # Scenario 4: Cardiac
    run_scenario(
        label="Cardiac",
        initial_input="I have chest pain and shortness of breath.",
        follow_up_answers=[
            (None, True),
            (None, False),
            (None, True),
        ],
    )

    # Scenario 5: State API check
    print(f"\n{DIVIDER}")
    print("Scenario : get_state() API check")
    print(DIVIDER)
    orch = DiagnosisOrchestrator(db_uri=DB_URI, db_username=DB_USER, db_password=DB_PASSWORD)
    try:
        orch.start("I have fatigue and dizziness.")
        state = orch.get_state()
        print(f"  turn_count          : {state.turn_count}")
        print(f"  confirmed_symptoms  : {state.confirmed_symptoms}")
        print(f"  top_disease()       : {state.top_disease()}")
        print(f"  top_disease_names() : {state.top_disease_names(3)}")
        print(f"  all_known_symptoms(): {state.all_known_symptoms()}")
    finally:
        orch.close()

    print(f"\n{DIVIDER}")
    print("All scenarios complete.")
    print(DIVIDER)


if __name__ == "__main__":
    main()

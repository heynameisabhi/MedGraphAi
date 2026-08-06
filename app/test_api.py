"""
test_api.py
===========
FastAPI REST API Test Suite for MedGraphAI (Phase 8).

Run from app/ directory:
    python -m test_api
or:
    python test_api.py
"""

import sys
import os
import json
from fastapi.testclient import TestClient

# Ensure app directory is on python path
_APP_DIR = os.path.dirname(os.path.abspath(__file__))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from api.main import app

client = TestClient(app)

DIVIDER = "=" * 70


def test_health_check():
    print(f"\n{DIVIDER}\nTest 1: GET /api/v1/health\n{DIVIDER}")
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    print("[OK] Health check endpoint passed.")


def test_start_diagnosis_validation():
    print(f"\n{DIVIDER}\nTest 2: Request Validation Errors\n{DIVIDER}")
    # Empty message test
    response = client.post("/api/v1/diagnosis/start", json={"message": "   "})
    assert response.status_code == 400
    assert "cannot be empty" in response.json()["detail"]
    print("[OK] Empty message validation passed.")

    # Invalid session test
    response = client.get("/api/v1/session/non_existent_id")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]
    print("[OK] Invalid session ID handling passed.")


def test_full_diagnosis_api_workflow():
    print(f"\n{DIVIDER}\nTest 3: Full End-to-End REST API Workflow\n{DIVIDER}")

    # 1. Start diagnosis
    start_payload = {"message": "I have fever and cough."}
    resp = client.post("/api/v1/diagnosis/start", json=start_payload)
    assert resp.status_code == 200
    start_data = resp.json()

    session_id = start_data["sessionId"]
    status_str = start_data["status"]
    assert session_id is not None
    assert status_str in ["QUESTION_REQUIRED", "DIAGNOSIS_READY"]

    print(f"Started consultation | Session ID: {session_id} | Status: {status_str}")
    print(json.dumps(start_data, indent=2))

    # 2. Check session status endpoint
    sess_resp = client.get(f"/api/v1/session/{session_id}")
    assert sess_resp.status_code == 200
    sess_data = sess_resp.json()
    assert sess_data["sessionId"] == session_id
    assert sess_data["turnCount"] == 1
    print("\n[OK] GET /api/v1/session/{sessionId} status passed:")
    print(json.dumps(sess_data, indent=2))

    # 3. Submit answer to question (if question required)
    if status_str == "QUESTION_REQUIRED":
        answer_payload = {"sessionId": session_id, "answer": True}
        ans_resp = client.post("/api/v1/diagnosis/answer", json=answer_payload)
        assert ans_resp.status_code == 200
        ans_data = ans_resp.json()
        print("\n[OK] POST /api/v1/diagnosis/answer passed:")
        print(json.dumps(ans_data, indent=2))

    # 4. Retrieve final report endpoint
    report_resp = client.get(f"/api/v1/diagnosis/report/{session_id}")
    assert report_resp.status_code == 200
    report_data = report_resp.json()

    assert report_data["status"] == "COMPLETE"
    assert "report" in report_data
    assert "evidence" in report_data
    assert "metadata" in report_data["report"]

    print("\n[OK] GET /api/v1/diagnosis/report/{sessionId} passed:")
    print(json.dumps(report_data, indent=2))


if __name__ == "__main__":
    test_health_check()
    test_start_diagnosis_validation()
    test_full_diagnosis_api_workflow()
    print(f"\n{DIVIDER}\nAll Phase 8 FastAPI REST API tests passed successfully!\n{DIVIDER}")

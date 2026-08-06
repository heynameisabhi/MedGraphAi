"""
main.py
=======
Root entry point to launch the MedGraphAI Uvicorn server.

Run:
    python app/main.py
"""

import sys
import os
import uvicorn

# Ensure app directory is on Python path
_APP_DIR = os.path.dirname(os.path.abspath(__file__))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from api.main import app

if __name__ == "__main__":
    print("Starting MedGraphAI REST API server on http://0.0.0.0:8000")
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)

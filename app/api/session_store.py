"""
api/session_store.py
====================
In-Memory Session Store for managing active diagnostic consultation sessions.

Maps sessionId -> DiagnosisOrchestrator instance.
"""

import threading
from typing import Dict, List, Optional
from diagnosis.orchestrator import DiagnosisOrchestrator


class SessionStore:
    """
    Thread-safe in-memory session manager.
    """

    def __init__(self):
        self._store: Dict[str, DiagnosisOrchestrator] = {}
        self._lock = threading.Lock()

    def create_session(self, session_id: str, orchestrator: DiagnosisOrchestrator) -> None:
        """Register a new active consultation session."""
        with self._lock:
            self._store[session_id] = orchestrator

    def get_session(self, session_id: str) -> Optional[DiagnosisOrchestrator]:
        """Retrieve the DiagnosisOrchestrator instance for a given session ID."""
        with self._lock:
            return self._store.get(session_id)

    def session_exists(self, session_id: str) -> bool:
        """Check if a session ID exists in the store."""
        with self._lock:
            return session_id in self._store

    def delete_session(self, session_id: str) -> bool:
        """Remove and close a session."""
        with self._lock:
            orch = self._store.pop(session_id, None)
            if orch:
                try:
                    orch.close()
                except Exception:
                    pass
                return True
            return False

    def list_sessions(self) -> List[str]:
        """Return list of active session IDs."""
        with self._lock:
            return list(self._store.keys())


# Singleton session store instance
session_store = SessionStore()

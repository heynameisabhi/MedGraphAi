from .queries import (
    GET_CANDIDATE_DISEASES,
    GET_DISEASE_CONTEXT
)


class GraphRetriever:

    def __init__(self, db):
        self.db = db

    def get_candidate_diseases(self, symptoms):

        return self.db.execute_query(
            GET_CANDIDATE_DISEASES,
            {"symptoms": symptoms}
        )

    def get_disease_context(self, disease):

        result = self.db.execute_query(
            GET_DISEASE_CONTEXT,
            {"disease": disease}
        )

        return result[0] if result else None
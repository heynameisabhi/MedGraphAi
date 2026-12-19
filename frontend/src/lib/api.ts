import axios from 'axios';
import {
  DiagnosisResponse,
  SessionStatusResponse,
  ReportResponse,
  RAGCompareResponse,
  RAGStatusResponse,
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

const httpClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 600000, // 10 minutes — CPU inference takes a long time
});

export class DiagnosisAPI {
  /**
   * Health Check
   */
  static async checkHealth(): Promise<{ status: string }> {
    const response = await httpClient.get<{ status: string }>('/health');
    return response.data;
  }

  /**
   * Start a new diagnostic consultation session.
   */
  static async start(message: string): Promise<DiagnosisResponse> {
    const response = await httpClient.post<DiagnosisResponse>('/diagnosis/start', {
      message: message.trim(),
    });
    return response.data;
  }

  /**
   * Submit a Yes/No response to the current clarifying question.
   */
  static async answer(sessionId: string, answer: boolean): Promise<DiagnosisResponse> {
    const response = await httpClient.post<DiagnosisResponse>('/diagnosis/answer', {
      sessionId,
      answer,
    });
    return response.data;
  }

  /**
   * Get active consultation session status.
   */
  static async getSessionStatus(sessionId: string): Promise<SessionStatusResponse> {
    const response = await httpClient.get<SessionStatusResponse>(`/session/${sessionId}`);
    return response.data;
  }

  /**
   * Retrieve final BioMistral clinical report & graph evidence.
   */
  static async getReport(sessionId: string): Promise<ReportResponse> {
    const response = await httpClient.get<ReportResponse>(`/diagnosis/report/${sessionId}`);
    return response.data;
  }
}

// ── Naive RAG API ─────────────────────────────────────────────────────────────

export class RAGAPI {
  /**
   * Check if the FAISS vector store is built and ready.
   */
  static async getStatus(): Promise<RAGStatusResponse> {
    const response = await httpClient.get<RAGStatusResponse>('/rag/status');
    return response.data;
  }

  /**
   * Run query through both Direct BioMistral and Naive RAG pipelines.
   * Returns side-by-side responses + retrieved context chunks.
   */
  static async compare(query: string): Promise<RAGCompareResponse> {
    const response = await httpClient.post<RAGCompareResponse>('/rag/compare', { query });
    return response.data;
  }

  /**
   * Direct BioMistral only (no retrieval).
   */
  static async direct(query: string): Promise<{ pipeline: string; query: string; response: string; duration_s: number }> {
    const response = await httpClient.post('/rag/direct', { query });
    return response.data;
  }

  /**
   * Naive RAG only (retrieval + generation).
   */
  static async retrieve(query: string): Promise<{ pipeline: string; query: string; retrieved_chunks: any[]; response: string; duration_s: number }> {
    const response = await httpClient.post('/rag/retrieve', { query });
    return response.data;
  }
}

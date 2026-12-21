export type MessageSender = 'system' | 'user';
export type AssessmentStatus = 'IDLE' | 'QUESTION_REQUIRED' | 'DIAGNOSIS_READY' | 'COMPLETE';

export interface ChatMessage {
  id: string;
  text: string;
  sender: MessageSender;
  timestamp: string;
  symptom?: string;
  isQuestion?: boolean;
  diseasesSupported?: string[];
  diseasesRejected?: string[];
}

export interface DiagnosisStartRequest {
  message: string;
}

export interface AnswerRequest {
  sessionId: string;
  answer: boolean;
}

export interface EmergencyWarning {
  is_emergency: boolean;
  severity: 'critical' | 'urgent' | string;
  title: string;
  message: string;
  action: string;
  matched_indicators: string[];
}

export interface DiagnosisResponse {
  status: 'QUESTION_REQUIRED' | 'DIAGNOSIS_READY';
  sessionId: string;
  question?: string | null;
  symptom?: string | null;
  diagnosis?: string | null;
  confidence: number;
  topDiseases: string[];
  diseasesSupported?: string[];
  diseasesRejected?: string[];
  emergencyWarning?: EmergencyWarning | null;
}

export interface SessionStatusResponse {
  sessionId: string;
  currentQuestion?: string | null;
  pendingSymptom?: string | null;
  confirmedSymptoms: string[];
  deniedSymptoms: string[];
  topDiseases: string[];
  confidence: number;
  isReady: boolean;
  turnCount: number;
}

export interface AlternativeCandidate {
  disease: string;
  confidence: number;
  reason?: string;
}

export interface ClinicalReportMetadata {
  generatedAt: string;
  modelName: string;
  modelVersion: string;
  processingTimeSeconds: number;
}

export interface ClinicalReport {
  topDiagnosis: string;
  confidence: number;
  alternatives: AlternativeCandidate[];
  summary: string;
  reasoning: string;
  recommendations: string[];
  disclaimer: string;
  metadata?: ClinicalReportMetadata;
}

export interface RankedCandidate {
  disease: string;
  matchedSymptoms?: string[];
  matchedCount?: number;
  totalSymptoms?: number;
  coverage?: number;
  confidence: number;
  score?: number;
}

export interface EvidenceData {
  rawInput?: string;
  confirmedSymptoms: string[];
  deniedSymptoms: string[];
  askedQuestions?: string[];
  turnCount?: number;
  topDiseases: string[];
  rankedCandidates?: RankedCandidate[];
}

export interface ReportResponse {
  status: string;
  sessionId: string;
  report: ClinicalReport;
  evidence: EvidenceData;
  emergencyWarning?: EmergencyWarning | null;
}

// ── Naive RAG Types ───────────────────────────────────────────────────────────

export interface RetrievedChunk {
  patient_id: string;
  chunk_id: number;
  source: string;
  score: number;
  text_preview: string;
}

export interface RAGCompareRequest {
  query: string;
}

export interface RAGCompareResponse {
  query: string;
  direct_response: string;
  direct_duration_s: number;
  rag_response: string;
  rag_duration_s: number;
  retrieved_context: RetrievedChunk[];
  emergencyWarning?: EmergencyWarning | null;
}

export interface RAGStatusResponse {
  ready: boolean;
  message: string;
  index_path: string;
  metadata_path: string;
}


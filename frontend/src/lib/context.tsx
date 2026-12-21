import React, { createContext, useContext, useState, useCallback, ReactNode } from 'react';
import { DiagnosisAPI } from './api';
import {
  ChatMessage,
  AssessmentStatus,
  ReportResponse,
  EmergencyWarning,
} from '../types';

interface DiagnosisContextType {
  sessionId: string | null;
  messages: ChatMessage[];
  status: AssessmentStatus;
  confirmedSymptoms: string[];
  deniedSymptoms: string[];
  currentQuestion: string | null;
  pendingSymptom: string | null;
  topDiseases: string[];
  confidence: number;
  isReady: boolean;
  isLoading: boolean;
  isGeneratingReport: boolean;
  reportResponse: ReportResponse | null;
  emergencyWarning: EmergencyWarning | null;
  error: string | null;
  startAssessment: (input: string) => Promise<void>;
  submitAnswer: (answer: boolean) => Promise<void>;
  fetchReport: () => Promise<void>;
  resetAssessment: () => void;
}

const DiagnosisContext = createContext<DiagnosisContextType | undefined>(undefined);

export const DiagnosisProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [status, setStatus] = useState<AssessmentStatus>('IDLE');
  const [confirmedSymptoms, setConfirmedSymptoms] = useState<string[]>([]);
  const [deniedSymptoms, setDeniedSymptoms] = useState<string[]>([]);
  const [currentQuestion, setCurrentQuestion] = useState<string | null>(null);
  const [pendingSymptom, setPendingSymptom] = useState<string | null>(null);
  const [topDiseases, setTopDiseases] = useState<string[]>([]);
  const [confidence, setConfidence] = useState<number>(0);
  const [isReady, setIsReady] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isGeneratingReport, setIsGeneratingReport] = useState<boolean>(false);
  const [reportResponse, setReportResponse] = useState<ReportResponse | null>(null);
  const [emergencyWarning, setEmergencyWarning] = useState<EmergencyWarning | null>(null);
  const [error, setError] = useState<string | null>(null);

  const addMessage = (text: string, sender: 'system' | 'user', extra?: Partial<ChatMessage>) => {
    const newMessage: ChatMessage = {
      id: Math.random().toString(36).substring(2, 9),
      text,
      sender,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      ...extra,
    };
    setMessages((prev) => [...prev, newMessage]);
  };

  const startAssessment = useCallback(async (input: string) => {
    setIsLoading(true);
    setError(null);
    setReportResponse(null);
    setEmergencyWarning(null);

    // Add user initial message
    addMessage(input, 'user');

    try {
      const response = await DiagnosisAPI.start(input);
      setSessionId(response.sessionId);
      setConfidence(response.confidence);
      setTopDiseases(response.topDiseases || []);
      if (response.emergencyWarning) {
        setEmergencyWarning(response.emergencyWarning);
      }

      if (response.status === 'QUESTION_REQUIRED' && response.question) {
        setStatus('QUESTION_REQUIRED');
        setCurrentQuestion(response.question);
        setPendingSymptom(response.symptom || null);
        addMessage(response.question, 'system', {
          isQuestion: true,
          symptom: response.symptom || undefined,
          diseasesSupported: response.diseasesSupported,
          diseasesRejected: response.diseasesRejected,
        });
      } else if (response.status === 'DIAGNOSIS_READY') {
        setStatus('DIAGNOSIS_READY');
        setIsReady(true);
        const diagText = response.diagnosis
          ? `Clinical assessment complete. Preliminary findings indicate ${response.diagnosis}. Generating detailed BioMistral report...`
          : 'Clinical assessment complete. Generating detailed BioMistral report...';
        addMessage(diagText, 'system');
      }

      // Refresh session state
      if (response.sessionId) {
        const sessionState = await DiagnosisAPI.getSessionStatus(response.sessionId);
        setConfirmedSymptoms(sessionState.confirmedSymptoms || []);
        setDeniedSymptoms(sessionState.deniedSymptoms || []);
      }
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Failed to connect to MedGraphAI backend server.';
      setError(msg);
      addMessage(`Error: ${msg}`, 'system');
    } finally {
      setIsLoading(false);
    }
  }, []);

  const submitAnswer = useCallback(async (answer: boolean) => {
    if (!sessionId || isLoading) return;

    setIsLoading(true);
    setError(null);

    const answerLabel = answer ? 'Yes' : 'No';
    addMessage(answerLabel, 'user');

    try {
      const response = await DiagnosisAPI.answer(sessionId, answer);
      setConfidence(response.confidence);
      setTopDiseases(response.topDiseases || []);
      if (response.emergencyWarning) {
        setEmergencyWarning(response.emergencyWarning);
      }

      if (response.status === 'QUESTION_REQUIRED' && response.question) {
        setStatus('QUESTION_REQUIRED');
        setCurrentQuestion(response.question);
        setPendingSymptom(response.symptom || null);
        addMessage(response.question, 'system', {
          isQuestion: true,
          symptom: response.symptom || undefined,
          diseasesSupported: response.diseasesSupported,
          diseasesRejected: response.diseasesRejected,
        });
      } else if (response.status === 'DIAGNOSIS_READY') {
        setStatus('DIAGNOSIS_READY');
        setIsReady(true);
        const diagText = response.diagnosis
          ? `Symptom validation complete. Candidate condition identified: ${response.diagnosis}.`
          : 'Symptom validation complete. Generating clinical report...';
        addMessage(diagText, 'system');
      }

      // Sync confirmed & denied symptoms
      const sessionState = await DiagnosisAPI.getSessionStatus(sessionId);
      setConfirmedSymptoms(sessionState.confirmedSymptoms || []);
      setDeniedSymptoms(sessionState.deniedSymptoms || []);

      // Auto fetch final report if diagnosis is ready
      if (response.status === 'DIAGNOSIS_READY') {
        await fetchReportInternal(sessionId);
      }
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Failed to submit answer.';
      setError(msg);
    } finally {
      setIsLoading(false);
    }
  }, [sessionId, isLoading]);

  const fetchReportInternal = async (activeSessionId: string) => {
    setIsGeneratingReport(true);
    try {
      const report = await DiagnosisAPI.getReport(activeSessionId);
      setReportResponse(report);
      if (report.emergencyWarning) {
        setEmergencyWarning(report.emergencyWarning);
      }
      setStatus('COMPLETE');
    } catch (err: any) {
      console.error('Error fetching clinical report:', err);
    } finally {
      setIsGeneratingReport(false);
    }
  };

  const fetchReport = useCallback(async () => {
    if (sessionId) {
      await fetchReportInternal(sessionId);
    }
  }, [sessionId]);

  const resetAssessment = useCallback(() => {
    setSessionId(null);
    setMessages([]);
    setStatus('IDLE');
    setConfirmedSymptoms([]);
    setDeniedSymptoms([]);
    setCurrentQuestion(null);
    setPendingSymptom(null);
    setTopDiseases([]);
    setConfidence(0);
    setIsReady(false);
    setIsLoading(false);
    setIsGeneratingReport(false);
    setReportResponse(null);
    setEmergencyWarning(null);
    setError(null);
  }, []);

  return (
    <DiagnosisContext.Provider
      value={{
        sessionId,
        messages,
        status,
        confirmedSymptoms,
        deniedSymptoms,
        currentQuestion,
        pendingSymptom,
        topDiseases,
        confidence,
        isReady,
        isLoading,
        isGeneratingReport,
        reportResponse,
        emergencyWarning,
        error,
        startAssessment,
        submitAnswer,
        fetchReport,
        resetAssessment,
      }}
    >
      {children}
    </DiagnosisContext.Provider>
  );
};

export const useDiagnosis = () => {
  const context = useContext(DiagnosisContext);
  if (!context) {
    throw new Error('useDiagnosis must be used within a DiagnosisProvider');
  }
  return context;
};

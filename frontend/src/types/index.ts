export type ContentType = 'text' | 'image' | 'audio' | 'video' | 'multimodal';

export type DetectionVerdict =
  | 'AI-GENERATED'
  | 'REAL / AUTHENTIC'
  | 'Likely AI-Generated'
  | 'Authentic'
  | 'Uncertain'
  | 'Likely Manipulated';

export interface RecentAnalysisItem {
  id: string;
  analysisId?: string;
  fileName: string;
  type: 'Text' | 'Image' | 'Audio' | 'Video' | 'Multimodal';
  result: DetectionVerdict;
  score: number; // e.g. 91
  timeAgo: string;
  timestamp: string;
  size?: string;
  indicators?: string[];
  fileHash?: string;
}

export interface EngineHealthItem {
  id: string;
  name: string;
  status: 'pending' | 'operational' | 'degraded';
  version: string;
  latency?: string;
  type?: string;
}

export interface SystemOverviewData {
  overallHealthScore: number; // e.g. 87
  healthStatusText: string; // e.g. 'Excellent'
  engines: EngineHealthItem[];
  totalScansToday: number;
  aiDetectionRate: number;
}

export interface ModalityBreakdown {
  text?: number | null;
  image?: number | null;
  audio?: number | null;
  video?: number | null;
}

export interface ForensicArtifact {
  name: string;
  description: string;
  anomalyScore: number;
}

export interface ForensicReportItem {
  id: string;
  reportNumber: string;
  analysisId?: string;
  title: string;
  targetFile: string;
  type: ContentType;
  verdict: DetectionVerdict;
  confidenceScore: number;
  generatedDate: string;
  fileHash: string;
  status: 'Ready' | 'Archived' | 'Draft';
  analyst: string;
  summary?: string;
  artifacts?: ForensicArtifact[];
  indicators?: string[];
  breakdown?: ModalityBreakdown;
  processingTime?: number;
}

export interface AnalysisResponsePayload {
  success: boolean;
  analysisId: string;
  type: ContentType;
  verdict: DetectionVerdict;
  confidenceScore: number;
  breakdown?: ModalityBreakdown;
  summary: string;
  artifacts?: ForensicArtifact[];
  fileHash?: string;
  fileSizeFormatted?: string;
  processingTime?: number;
  processedAt: string;
  engineMode?: string;
  prediction?: string;
  confidence?: number;
  class_probabilities?: Record<string, number>;
  classProbabilities?: Record<string, number>;
  is_low_confidence?: boolean;
  warning?: string;
  ai_probability?: number;
  authentic_probability?: number;
}

export interface UserProfile {
  id: string;
  email: string;
  name?: string;
  picture?: string;
  role: string;
  plan: string;
  confidenceThreshold?: number;
  zeroRetention?: boolean;
  google_sub?: string;
}

export interface UserSettings {
  confidenceThreshold: number;
  zeroRetention: boolean;
  email: string;
  name?: string;
}

export interface UserAuthResponse {
  success: boolean;
  token: string;
  access_token?: string;
  token_type?: string;
  user: UserProfile;
}

export interface DemoSampleItem {
  id: string;
  modality: 'image' | 'images' | 'audio' | 'video' | 'text';
  label: 'real' | 'fake';
  filename: string;
  title?: string;
  description?: string;
  available?: boolean;
}

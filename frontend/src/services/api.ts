/**
 * ============================================================================
 * AUTHENTIQ AI - Frontend API Service Integration Layer
 * ============================================================================
 * 
 * Secure integration boundary connecting AUTHENTIQ AI React UI with the
 * FastAPI backend services at http://localhost:8000/api/v1.
 * ============================================================================
 */

import {
  RecentAnalysisItem,
  SystemOverviewData,
  ForensicReportItem,
  AnalysisResponsePayload,
  UserAuthResponse,
  UserProfile,
  UserSettings,
  DemoSampleItem
} from '../types';

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

export function getAuthToken(): string | null {
  return localStorage.getItem('authq_token');
}

export function setAuthSession(token: string, user: UserProfile) {
  localStorage.setItem('authq_token', token);
  localStorage.setItem('authq_user', JSON.stringify(user));
}

export function clearAuthSession() {
  localStorage.removeItem('authq_token');
  localStorage.removeItem('authq_user');
}

export function getStoredUser(): UserProfile | null {
  try {
    const raw = localStorage.getItem('authq_user');
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

/**
 * Robust fetch wrapper with automatic JWT Bearer token attachment and error extraction
 */
async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  const token = getAuthToken();

  const headers = new Headers(options.headers || {});
  if (token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const mergedOptions: RequestInit = {
    ...options,
    headers,
  };

  let res: Response;
  try {
    res = await fetch(url, mergedOptions);
  } catch (networkErr: any) {
    console.error(`[API Network Error] ${options.method || 'GET'} ${url}:`, networkErr);
    throw new Error('Unable to connect to authentication server. Please ensure the backend is running at ' + API_BASE_URL);
  }
  
  if (!res.ok) {
    let errorMessage = `HTTP Error ${res.status}`;
    try {
      const errData = await res.json();
      if (errData?.detail) {
        if (typeof errData.detail === 'string') {
          errorMessage = errData.detail;
        } else if (errData.detail.message) {
          errorMessage = errData.detail.message;
        } else if (Array.isArray(errData.detail)) {
          errorMessage = errData.detail.map((d: any) => d.msg || d.message).join(', ');
        }
      } else if (errData?.error?.message) {
        errorMessage = errData.error.message;
      } else if (errData?.message) {
        errorMessage = errData.message;
      }
    } catch {
      // response wasn't JSON
    }

    if (res.status === 401 && !endpoint.startsWith('/auth/login') && !endpoint.startsWith('/auth/register') && !endpoint.startsWith('/auth/google')) {
      clearAuthSession();
      // Only redirect if we are in browser environment and not already on login page
      if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }

    throw new Error(errorMessage);
  }

  return await res.json();
}

// ----------------------------------------------------------------------------
// Authentication API Endpoints
// ----------------------------------------------------------------------------

export async function registerUser(email: string, password: string, name?: string): Promise<UserAuthResponse> {
  return await request<UserAuthResponse>('/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password, name }),
  });
}

export async function loginUser(email: string, password: string): Promise<UserAuthResponse> {
  return await request<UserAuthResponse>('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
}

export async function demoLoginUser(): Promise<UserAuthResponse> {
  return await request<UserAuthResponse>('/auth/demo', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  });
}

export async function googleAuth(payload: { credential?: string; id_token?: string; access_token?: string }): Promise<UserAuthResponse> {
  return await request<UserAuthResponse>('/auth/google', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
}

export async function getMe(): Promise<UserProfile> {
  return await request<UserProfile>('/auth/me');
}

// ----------------------------------------------------------------------------
// Single-Modality Detection API Endpoints
// ----------------------------------------------------------------------------

export async function analyzeText(text: string, options?: { model?: string }): Promise<AnalysisResponsePayload> {
  return await request<AnalysisResponsePayload>('/detect/text', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, model: options?.model || 'tfidf_lr' }),
  });
}

export async function analyzeImage(file: File): Promise<AnalysisResponsePayload> {
  const formData = new FormData();
  formData.append('file', file);
  return await request<AnalysisResponsePayload>('/detect/image', {
    method: 'POST',
    body: formData,
  });
}

export async function analyzeAudio(file: File): Promise<AnalysisResponsePayload> {
  const formData = new FormData();
  formData.append('file', file);
  return await request<AnalysisResponsePayload>('/detect/audio', {
    method: 'POST',
    body: formData,
  });
}

export async function analyzeVideo(file: File): Promise<AnalysisResponsePayload> {
  const formData = new FormData();
  formData.append('file', file);
  return await request<AnalysisResponsePayload>('/detect/video', {
    method: 'POST',
    body: formData,
  });
}

// ----------------------------------------------------------------------------
// Multimodal Forensic Analysis Endpoint
// ----------------------------------------------------------------------------

export async function analyzeMultimodal(payload: {
  text?: string;
  imageFile?: File | null;
  audioFile?: File | null;
  videoFile?: File | null;
}): Promise<AnalysisResponsePayload> {
  const formData = new FormData();
  if (payload.text && payload.text.trim()) {
    formData.append('text', payload.text.trim());
  }
  if (payload.imageFile) {
    formData.append('imageFile', payload.imageFile);
  }
  if (payload.audioFile) {
    formData.append('audioFile', payload.audioFile);
  }
  if (payload.videoFile) {
    formData.append('videoFile', payload.videoFile);
  }

  return await request<AnalysisResponsePayload>('/detect/multimodal', {
    method: 'POST',
    body: formData,
  });
}

// ----------------------------------------------------------------------------
// History & Evidence Locker API Endpoints
// ----------------------------------------------------------------------------

export async function getRecentAnalyses(typeFilter?: string): Promise<RecentAnalysisItem[]> {
  const queryParam = typeFilter && typeFilter !== 'All' ? `?type=${encodeURIComponent(typeFilter)}` : '';
  return await request<RecentAnalysisItem[]>(`/history${queryParam}`);
}

export async function getHistoryDetail(id: string): Promise<any> {
  return await request<any>(`/history/${id}`);
}

export async function deleteHistoryItem(id: string): Promise<{ success: boolean; message: string }> {
  return await request<{ success: boolean; message: string }>(`/history/${id}`, {
    method: 'DELETE',
  });
}

// ----------------------------------------------------------------------------
// Forensic Reports API Endpoints
// ----------------------------------------------------------------------------

export async function getReports(): Promise<ForensicReportItem[]> {
  return await request<ForensicReportItem[]>('/reports');
}

export async function getReportDetail(id: string): Promise<ForensicReportItem> {
  return await request<ForensicReportItem>(`/reports/${id}`);
}

export async function createReport(analysisId: string, title?: string): Promise<ForensicReportItem> {
  return await request<ForensicReportItem>('/reports', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ analysis_id: analysisId, title }),
  });
}

// ----------------------------------------------------------------------------
// Settings & System Operational Health API Endpoints
// ----------------------------------------------------------------------------

export async function getSettings(): Promise<UserSettings> {
  return await request<UserSettings>('/settings');
}

export async function saveSettings(payload: {
  confidenceThreshold?: number;
  zeroRetention?: boolean;
  name?: string;
}): Promise<UserSettings> {
  return await request<UserSettings>('/settings', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
}

export async function getSystemOverview(): Promise<SystemOverviewData> {
  return await request<SystemOverviewData>('/system/status');
}

// ----------------------------------------------------------------------------
// Demo Sample Library API Endpoints
// ----------------------------------------------------------------------------

export async function getDemoSamples(): Promise<DemoSampleItem[]> {
  return await request<DemoSampleItem[]>('/demo-samples/metadata');
}

export async function fetchDemoSampleFile(sample: DemoSampleItem): Promise<File | string> {
  const folderMod = sample.modality === 'image' || sample.modality === 'images' ? 'images' : sample.modality;
  const url = `${API_BASE_URL}/demo-samples/file/${folderMod}/${sample.label}/${sample.filename}`;
  
  let res: Response;
  try {
    res = await fetch(url);
  } catch {
    throw new Error('Demo sample not available.');
  }

  if (!res.ok) {
    throw new Error('Demo sample not available.');
  }

  if (sample.modality === 'text') {
    return await res.text();
  }

  const blob = await res.blob();
  return new File([blob], sample.filename, {
    type: blob.type || 'application/octet-stream'
  });
}

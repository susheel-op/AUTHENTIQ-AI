import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Mic,
  UploadCloud,
  Sparkles,
  ShieldAlert,
  ShieldCheck,
  RotateCcw,
  FileCheck,
  FileSpreadsheet,
  AlertTriangle,
} from 'lucide-react';
import { analyzeAudio, createReport } from '../services/api';
import { AnalysisResponsePayload } from '../types';
import { DemoSampleSelector } from '../components/DemoSampleSelector';

export const AudioDetection: React.FC = () => {
  const navigate = useNavigate();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResponsePayload | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const getAudioDisplayVerdict = (res: AnalysisResponsePayload) => {
    const v = (res.verdict || res.prediction || '').toUpperCase();
    const isReal =
      v === 'REAL / AUTHENTIC' ||
      v === 'AUTHENTIC' ||
      v === 'REAL' ||
      (v.includes('REAL') && !v.includes('FAKE')) ||
      (v.includes('AUTHENTIC') && !v.includes('AI'));

    if (isReal) {
      return {
        label: 'REAL / AUTHENTIC',
        probabilityType: 'Authentic Probability',
        color: '#16A34A',
        bgColor: 'var(--status-authentic-bg)',
        borderColor: 'var(--status-authentic-border)',
        isReal: true,
      };
    }
    return {
      label: 'AI-GENERATED',
      probabilityType: 'AI-Generated Probability',
      color: '#DC2626',
      bgColor: 'var(--status-manipulated-bg)',
      borderColor: 'var(--status-manipulated-border)',
      isReal: false,
    };
  };

  const formatDisplayText = (textStr?: string | null) => {
    if (!textStr) return '';
    return textStr
      .replace(/\blikely manipulated\b/gi, 'AI-generated')
      .replace(/\bmanipulated\b/gi, 'AI-generated')
      .replace(/\blikely synthetic\b/gi, 'AI-generated')
      .replace(/\bsynthetic voice\b/gi, 'AI-generated voice')
      .replace(/\blikely authentic\b/gi, 'real')
      .replace(/\bauthentic\b/gi, 'real')
      .replace(/\binconclusive\b/gi, 'unable to determine');
  };

  const handleFileChange = (file: File) => {
    setSelectedFile(file);
    setResult(null);
    setErrorMessage(null);
    const url = URL.createObjectURL(file);
    setAudioUrl(url);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileChange(e.dataTransfer.files[0]);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    try {
      setIsAnalyzing(true);
      setErrorMessage(null);
      const res = await analyzeAudio(selectedFile);
      setResult(res);
    } catch (err: any) {
      setErrorMessage(err.message || 'Audio analysis failed. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleClear = () => {
    setSelectedFile(null);
    if (audioUrl) URL.revokeObjectURL(audioUrl);
    setAudioUrl(null);
    setResult(null);
    setErrorMessage(null);
  };

  const handleCreateReport = async () => {
    if (!result) return;
    try {
      await createReport(result.analysisId);
      navigate('/reports');
    } catch (err: any) {
      setErrorMessage('Report creation failed: ' + err.message);
    }
  };

  return (
    <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
      {/* Page Header */}
      <div style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
          <div
            style={{
              width: '36px',
              height: '36px',
              borderRadius: '10px',
              backgroundColor: 'var(--blue-soft-light)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#F59E0B',
            }}
          >
            <Mic size={20} strokeWidth={2.2} />
          </div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
            Audio Detection
          </h1>
        </div>
        <p style={{ fontSize: '0.9rem', color: 'var(--text-navy-muted)' }}>
          Assess synthetic voice cloning, neural vocoder artifacts, and spectral MFCC feature distributions.
        </p>
      </div>

      {errorMessage && (
        <div
          style={{
            padding: '12px 16px',
            borderRadius: '10px',
            backgroundColor: 'rgba(239, 68, 68, 0.1)',
            border: '1px solid rgba(239, 68, 68, 0.3)',
            color: '#EF4444',
            fontSize: '0.85rem',
            fontWeight: 600,
            marginBottom: '20px',
          }}
        >
          {errorMessage}
        </div>
      )}

      {/* Demo Sample Selector */}
      <DemoSampleSelector modality="audio" onSelectFile={handleFileChange} />

      <div style={{ display: 'grid', gridTemplateColumns: result ? '1.2fr 1fr' : '1fr', gap: '24px' }}>
        {/* Upload & Workspace Card */}
        <div
          className="authq-card"
          style={{
            backgroundColor: 'var(--bg-card)',
            borderRadius: '16px',
            border: '1px solid var(--border-card)',
            padding: '24px',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          {!audioUrl ? (
            /* Drag & Drop Zone */
            <div
              onDragOver={(e) => {
                e.preventDefault();
                setIsDragOver(true);
              }}
              onDragLeave={() => setIsDragOver(false)}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
              style={{
                border: `2px dashed ${isDragOver ? '#F59E0B' : 'var(--blue-soft-border)'}`,
                borderRadius: '14px',
                backgroundColor: isDragOver ? 'var(--blue-soft-light)' : 'var(--bg-input-subtle)',
                padding: '48px 24px',
                textAlign: 'center',
                cursor: 'pointer',
                transition: 'all var(--transition-normal)',
                minHeight: '280px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept="audio/wav,audio/mp3,audio/flac,audio/ogg,audio/m4a"
                onChange={(e) => e.target.files?.[0] && handleFileChange(e.target.files[0])}
                style={{ display: 'none' }}
              />

              <div
                style={{
                  width: '56px',
                  height: '56px',
                  borderRadius: '14px',
                  backgroundColor: 'rgba(245, 158, 11, 0.1)',
                  color: '#F59E0B',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginBottom: '16px',
                }}
              >
                <UploadCloud size={28} />
              </div>

              <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-navy-heading)', marginBottom: '4px' }}>
                Drop an audio recording here
              </h3>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-navy-muted)', marginBottom: '16px' }}>
                Supports WAV, MP3, FLAC, M4A, OGG up to 100MB
              </p>

              <button
                type="button"
                className="btn-primary"
                style={{ padding: '8px 20px', fontSize: '0.86rem' }}
                onClick={(e) => {
                  e.stopPropagation();
                  fileInputRef.current?.click();
                }}
              >
                Browse Audio Files
              </button>
            </div>
          ) : (
            /* Audio Player & Details */
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div
                style={{
                  padding: '24px',
                  borderRadius: '12px',
                  backgroundColor: 'var(--bg-app)',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '16px',
                  alignItems: 'center',
                }}
              >
                <audio controls src={audioUrl} style={{ width: '100%' }} />
              </div>

              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '12px 14px',
                  backgroundColor: 'var(--bg-app)',
                  borderRadius: '10px',
                  fontSize: '0.82rem',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <FileCheck size={16} color="#F59E0B" />
                  <span style={{ fontWeight: 600, color: 'var(--text-navy-main)' }}>{selectedFile?.name}</span>
                </div>
                <span style={{ color: 'var(--text-navy-muted)' }}>
                  {selectedFile ? (selectedFile.size / (1024 * 1024)).toFixed(2) : 0} MB
                </span>
              </div>
            </div>
          )}

          {/* Action Bar */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'flex-end',
              gap: '12px',
              marginTop: '20px',
              paddingTop: '16px',
              borderTop: '1px solid var(--border-subtle)',
            }}
          >
            {audioUrl && (
              <button
                type="button"
                onClick={handleClear}
                className="btn-secondary"
                style={{ padding: '9px 18px', fontSize: '0.88rem' }}
              >
                <RotateCcw size={15} />
                <span>Reset</span>
              </button>
            )}

            <button
              type="button"
              onClick={handleAnalyze}
              disabled={!selectedFile || isAnalyzing}
              className="btn-primary"
              style={{
                padding: '9px 24px',
                fontSize: '0.88rem',
                opacity: !selectedFile || isAnalyzing ? 0.6 : 1,
                cursor: !selectedFile || isAnalyzing ? 'not-allowed' : 'pointer',
              }}
            >
              {isAnalyzing ? (
                <>
                  <Sparkles size={16} className="pulse-glow" />
                  <span>Extracting Acoustic Features...</span>
                </>
              ) : (
                <>
                  <Sparkles size={16} />
                  <span>Analyze Audio</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Results Panel */}
        {result && (
          <div
            className="authq-card"
            style={{
              backgroundColor: 'var(--bg-card)',
              borderRadius: '16px',
              border: '1px solid var(--border-card)',
              padding: '24px',
              display: 'flex',
              flexDirection: 'column',
              gap: '18px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
                Forensic Audio Report
              </h3>
              <span
                style={{
                  fontSize: '0.68rem',
                  fontWeight: 600,
                  color: 'var(--text-navy-muted)',
                  backgroundColor: 'var(--bg-pill)',
                  padding: '2px 8px',
                  borderRadius: '6px',
                }}
              >
                ID: {result.analysisId}
              </span>
            </div>

            {/* Verdict */}
            {(() => {
              const displayInfo = getAudioDisplayVerdict(result);
              return (
                <div
                  style={{
                    padding: '16px',
                    borderRadius: '12px',
                    backgroundColor: displayInfo.bgColor,
                    border: `1px solid ${displayInfo.borderColor}`,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '14px',
                  }}
                >
                  <div
                    style={{
                      width: '42px',
                      height: '42px',
                      borderRadius: '10px',
                      backgroundColor: 'var(--bg-card)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: displayInfo.color,
                      flexShrink: 0,
                    }}
                  >
                    {displayInfo.isReal ? <ShieldCheck size={24} /> : <ShieldAlert size={24} />}
                  </div>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontSize: '0.74rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-navy-muted)', letterSpacing: '0.04em' }}>
                      AI & Real Audio Classification
                    </div>
                    <div style={{ fontSize: '1.35rem', fontWeight: 800, color: displayInfo.color, letterSpacing: '0.02em' }}>
                      {displayInfo.label}
                    </div>
                    <div style={{ fontSize: '0.84rem', fontWeight: 600, color: 'var(--text-navy-main)', marginTop: '2px' }}>
                      {result.confidenceScore}% {displayInfo.probabilityType}
                    </div>
                  </div>
                </div>
              );
            })()}

            {/* Low Confidence Warning */}
            {Boolean(result.is_low_confidence || result.warning || result.confidenceScore < 60) && (
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '10px',
                  padding: '12px 14px',
                  borderRadius: '10px',
                  backgroundColor: 'rgba(245, 158, 11, 0.12)',
                  border: '1px solid rgba(245, 158, 11, 0.3)',
                  color: '#D97706',
                  fontSize: '0.82rem',
                  fontWeight: 600,
                }}
              >
                <AlertTriangle size={18} style={{ flexShrink: 0 }} />
                <span>
                  {result.warning ||
                    `Low Confidence Detection: The analysis confidence (${result.confidenceScore}%) is borderline. Further spectral inspection recommended.`}
                </span>
              </div>
            )}

            {/* Artifacts */}
            <div>
              <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-navy-main)', marginBottom: '10px' }}>
                Acoustic & Vocoder Artifacts
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                {result.artifacts?.map((art) => (
                  <div
                    key={art.name}
                    style={{
                      padding: '10px 12px',
                      borderRadius: '8px',
                      backgroundColor: 'var(--bg-app)',
                      border: '1px solid var(--border-subtle)',
                    }}
                  >
                    <div style={{ display: 'flex', border: 'none', justifyContent: 'space-between', fontSize: '0.8rem', fontWeight: 600 }}>
                      <span style={{ color: 'var(--text-navy-main)' }}>{art.name}</span>
                      <span style={{ color: 'var(--blue-primary)' }}>{art.anomalyScore}%</span>
                    </div>
                    <div style={{ fontSize: '0.72rem', color: 'var(--text-navy-muted)', marginTop: '2px' }}>
                      {art.description}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Summary */}
            <div style={{ fontSize: '0.82rem', color: 'var(--text-navy-muted)', lineHeight: 1.5 }}>
              {formatDisplayText(result.summary)}
            </div>

            {/* Create Report Button */}
            <div style={{ marginTop: 'auto', paddingTop: '12px', borderTop: '1px solid var(--border-subtle)', display: 'flex', justifyContent: 'flex-end' }}>
              <button
                type="button"
                onClick={handleCreateReport}
                className="btn-outline-blue"
                style={{ fontSize: '0.82rem', padding: '8px 14px', borderRadius: '8px', display: 'flex', alignItems: 'center', gap: '6px' }}
              >
                <FileSpreadsheet size={15} />
                <span>Generate Official Certificate →</span>
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

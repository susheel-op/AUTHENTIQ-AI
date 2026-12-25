import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  FileText,
  Sparkles,
  ShieldAlert,
  ShieldCheck,
  RotateCcw,
  FileSpreadsheet,
  Clock,
  AlertTriangle,
} from 'lucide-react';
import { analyzeText, createReport } from '../services/api';
import { AnalysisResponsePayload } from '../types';
import { DemoSampleSelector } from '../components/DemoSampleSelector';

type TextModelOption = 'tfidf_lr';

export const TextDetection: React.FC = () => {
  const navigate = useNavigate();
  const [textInput, setTextInput] = useState('');
  const [selectedModel, setSelectedModel] = useState<TextModelOption>('tfidf_lr');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResponsePayload | null>(null);

  const wordCount = textInput.trim() ? textInput.trim().split(/\s+/).length : 0;
  const charCount = textInput.length;

  const getTextDisplayVerdict = (res: AnalysisResponsePayload) => {
    const v = (res.verdict || '').toUpperCase();
    const p = (res.prediction || '').toUpperCase();
    const isReal =
      v === 'REAL / AUTHENTIC' ||
      v === 'AUTHENTIC' ||
      v === 'REAL' ||
      p === 'HUMAN' ||
      p === 'REAL' ||
      (v.includes('REAL') && !v.includes('FAKE') && !v.includes('AI')) ||
      (v.includes('AUTHENTIC') && !v.includes('AI'));

    // Score computation
    let scoreVal: number = res.confidenceScore;
    const probs = res.class_probabilities || res.classProbabilities;
    if (probs) {
      if (isReal) {
        scoreVal = Number(((probs['Human'] ?? probs['REAL'] ?? probs['real'] ?? (1 - (probs['AI'] ?? probs['FAKE'] ?? 0.5))) * 100).toFixed(1));
      } else {
        scoreVal = Number(((probs['AI'] ?? probs['FAKE'] ?? probs['fake'] ?? (1 - (probs['Human'] ?? probs['REAL'] ?? 0.5))) * 100).toFixed(1));
      }
    } else if (res.ai_probability !== undefined && res.authentic_probability !== undefined) {
      scoreVal = isReal ? Number((res.authentic_probability * 100).toFixed(1)) : Number((res.ai_probability * 100).toFixed(1));
    }

    if (isReal) {
      return {
        label: 'REAL / AUTHENTIC',
        probabilityType: 'Authentic Probability',
        color: '#16A34A',
        bgColor: 'var(--status-authentic-bg)',
        borderColor: 'var(--status-authentic-border)',
        isReal: true,
        score: scoreVal,
      };
    }
    return {
      label: 'AI-GENERATED',
      probabilityType: 'AI-Generated Probability',
      color: '#DC2626',
      bgColor: 'var(--status-manipulated-bg)',
      borderColor: 'var(--status-manipulated-border)',
      isReal: false,
      score: scoreVal,
    };
  };

  const formatDisplayText = (textStr?: string | null) => {
    if (!textStr) return '';
    return textStr
      .replace(/\blikely ai-generated\b/gi, 'AI-generated')
      .replace(/\blikely human-written\b/gi, 'authentic')
      .replace(/\blikely authentic\b/gi, 'authentic')
      .replace(/\blikely manipulated\b/gi, 'AI-generated');
  };

  const handleAnalyze = async () => {
    if (!textInput.trim()) return;
    try {
      setIsAnalyzing(true);
      setErrorMessage(null);
      const res = await analyzeText(textInput, { model: selectedModel });
      setResult(res);
    } catch (err: any) {
      setErrorMessage(err.message || 'Text analysis failed. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleClear = () => {
    setTextInput('');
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

  const activeProbs = result?.class_probabilities || result?.classProbabilities;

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
              color: 'var(--blue-primary)',
            }}
          >
            <FileText size={20} strokeWidth={2.2} />
          </div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
            Text Detection
          </h1>
        </div>
        <p style={{ fontSize: '0.9rem', color: 'var(--text-navy-muted)' }}>
          Evaluate text using our trained TF-IDF + Logistic Regression classifier (ai_text_classifier.joblib) with forensic linguistic telemetry.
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
      <DemoSampleSelector
        modality="text"
        onSelectText={(txt) => {
          setTextInput(txt);
          setResult(null);
          setErrorMessage(null);
        }}
      />

      <div style={{ display: 'grid', gridTemplateColumns: result ? '1.2fr 1fr' : '1fr', gap: '24px' }}>
        {/* Editor & Controls Card */}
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
          {/* Active Model Bar */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '12px',
              marginBottom: '16px',
              padding: '10px 14px',
              backgroundColor: 'var(--bg-card-subtle)',
              borderRadius: '12px',
              border: '1px solid var(--border-light)',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-navy-main)' }}>
                Detection Engine:
              </span>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <button
                type="button"
                onClick={() => setSelectedModel('tfidf_lr')}
                style={{
                  padding: '6px 14px',
                  borderRadius: '8px',
                  fontSize: '0.8rem',
                  fontWeight: 700,
                  border: '1px solid var(--blue-primary)',
                  backgroundColor: 'var(--blue-soft-light)',
                  color: 'var(--blue-primary)',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  boxShadow: '0 1px 3px rgba(29, 112, 245, 0.1)',
                }}
              >
                <Sparkles size={14} />
                <span>TF-IDF + Logistic Regression</span>
                <span
                  style={{
                    fontSize: '0.68rem',
                    fontWeight: 700,
                    backgroundColor: 'rgba(29, 112, 245, 0.15)',
                    color: 'var(--blue-primary)',
                    padding: '1px 6px',
                    borderRadius: '4px',
                    marginLeft: '4px',
                  }}
                >
                  Active & Default
                </span>
              </button>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
            <label style={{ fontSize: '0.86rem', fontWeight: 700, color: 'var(--text-navy-main)' }}>
              Source Text Content
            </label>
            <div style={{ fontSize: '0.76rem', color: 'var(--text-navy-muted)' }}>
              <span>{wordCount} words</span>
              <span style={{ margin: '0 6px' }}>•</span>
              <span>{charCount} characters</span>
            </div>
          </div>

          <textarea
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder="Paste or write the text you wish to analyze for synthetic language patterns..."
            rows={12}
            style={{
              width: '100%',
              padding: '16px',
              borderRadius: '12px',
              border: '1px solid var(--border-light)',
              backgroundColor: 'var(--bg-input)',
              color: 'var(--text-navy-main)',
              fontSize: '0.9rem',
              lineHeight: 1.6,
              resize: 'vertical',
              outline: 'none',
              fontFamily: 'inherit',
            }}
          />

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
            {textInput && (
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
              disabled={!textInput.trim() || isAnalyzing}
              className="btn-primary"
              style={{
                padding: '9px 24px',
                fontSize: '0.88rem',
                opacity: !textInput.trim() || isAnalyzing ? 0.6 : 1,
                cursor: !textInput.trim() || isAnalyzing ? 'not-allowed' : 'pointer',
              }}
            >
              {isAnalyzing ? (
                <>
                  <Sparkles size={16} className="pulse-glow" />
                  <span>
                    Evaluating via TF-IDF + Logistic Regression...
                  </span>
                </>
              ) : (
                <>
                  <Sparkles size={16} />
                  <span>Analyze Text</span>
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
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '8px' }}>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
                Forensic Text Report
              </h3>
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                <span
                  style={{
                    fontSize: '0.7rem',
                    fontWeight: 700,
                    color: 'var(--blue-primary)',
                    backgroundColor: 'var(--blue-soft-light)',
                    border: '1px solid rgba(59, 130, 246, 0.3)',
                    padding: '2px 8px',
                    borderRadius: '6px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                  }}
                >
                  <Sparkles size={11} />
                  <span>TF-IDF + Logistic Regression (ai_text_classifier)</span>
                </span>

                {result.processingTime !== undefined && (
                  <span
                    style={{
                      fontSize: '0.68rem',
                      fontWeight: 600,
                      color: 'var(--text-navy-muted)',
                      backgroundColor: 'var(--bg-pill)',
                      padding: '2px 8px',
                      borderRadius: '6px',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '3px',
                    }}
                  >
                    <Clock size={11} />
                    <span>{result.processingTime}s</span>
                  </span>
                )}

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
            </div>

            {/* Verdict */}
            {(() => {
              const displayInfo = getTextDisplayVerdict(result);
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
                      AI & Human Text Classification
                    </div>
                    <div style={{ fontSize: '1.35rem', fontWeight: 800, color: displayInfo.color, letterSpacing: '0.02em' }}>
                      {displayInfo.label}
                    </div>
                    <div style={{ fontSize: '0.84rem', fontWeight: 600, color: 'var(--text-navy-main)', marginTop: '2px' }}>
                      {displayInfo.score}% {displayInfo.probabilityType}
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
                    `Low Confidence Detection: The analysis confidence (${result.confidenceScore}%) is borderline. Additional stylistic verification recommended.`}
                </span>
              </div>
            )}

            {/* Class Probabilities Bar (When Available) */}
            {activeProbs && (
              <div
                style={{
                  padding: '12px 14px',
                  borderRadius: '10px',
                  backgroundColor: 'var(--bg-card-subtle)',
                  border: '1px solid var(--border-light)',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '8px',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-navy-main)' }}>
                  <span>Class Probabilities</span>
                  <span style={{ color: 'var(--text-navy-muted)', fontSize: '0.72rem' }}>
                    Decision Threshold: 50%
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.74rem', marginBottom: '3px' }}>
                      <span style={{ color: '#DC2626', fontWeight: 600 }}>AI-GENERATED</span>
                      <span style={{ fontWeight: 700 }}>{((activeProbs['AI'] ?? activeProbs['FAKE'] ?? 0) * 100).toFixed(1)}%</span>
                    </div>
                    <div style={{ height: '6px', borderRadius: '3px', backgroundColor: 'var(--border-light)', overflow: 'hidden' }}>
                      <div
                        style={{
                          height: '100%',
                          width: `${Math.min(100, (activeProbs['AI'] ?? activeProbs['FAKE'] ?? 0) * 100)}%`,
                          backgroundColor: '#DC2626',
                          borderRadius: '3px',
                        }}
                      />
                    </div>
                  </div>
                  <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.74rem', marginBottom: '3px' }}>
                      <span style={{ color: '#16A34A', fontWeight: 600 }}>REAL / AUTHENTIC</span>
                      <span style={{ fontWeight: 700 }}>{((activeProbs['Human'] ?? activeProbs['REAL'] ?? 0) * 100).toFixed(1)}%</span>
                    </div>
                    <div style={{ height: '6px', borderRadius: '3px', backgroundColor: 'var(--border-light)', overflow: 'hidden' }}>
                      <div
                        style={{
                          height: '100%',
                          width: `${Math.min(100, (activeProbs['Human'] ?? activeProbs['REAL'] ?? 0) * 100)}%`,
                          backgroundColor: '#16A34A',
                          borderRadius: '3px',
                        }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Artifacts */}
            <div>
              <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-navy-main)', marginBottom: '10px' }}>
                Forensic & Model Artifacts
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
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', fontWeight: 600 }}>
                      <span style={{ color: 'var(--text-navy-main)' }}>{art.name}</span>
                      <span style={{ color: 'var(--blue-primary)' }}>{art.anomalyScore}%</span>
                    </div>
                    <div style={{ fontSize: '0.72rem', color: 'var(--text-navy-muted)', marginTop: '2px' }}>
                      {formatDisplayText(art.description)}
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
                <span>Generate Official Certificate 📄</span>
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

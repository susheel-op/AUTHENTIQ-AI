import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Layers,
  FileText,
  Image as ImageIcon,
  Mic,
  Video,
  Sparkles,
  ShieldAlert,
  ShieldCheck,
  RotateCcw,
  Check,
  Plus,
  GitMerge,
  X,
  FileSpreadsheet,
  AlertTriangle,
} from 'lucide-react';
import { analyzeMultimodal, createReport } from '../services/api';
import { AnalysisResponsePayload } from '../types';
import { DemoSampleSelector } from '../components/DemoSampleSelector';

export const MultimodalAnalysis: React.FC = () => {
  const navigate = useNavigate();
  const [selectedText, setSelectedText] = useState('');
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [videoFile, setVideoFile] = useState<File | null>(null);
  
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResponsePayload | null>(null);

  const imageInputRef = useRef<HTMLInputElement>(null);
  const audioInputRef = useRef<HTMLInputElement>(null);
  const videoInputRef = useRef<HTMLInputElement>(null);

  const getMultimodalDisplayVerdict = (res: AnalysisResponsePayload) => {
    const v = (res.verdict || '').toUpperCase();
    const isReal =
      v === 'REAL / AUTHENTIC' ||
      v === 'AUTHENTIC' ||
      v === 'REAL' ||
      (v.includes('REAL') && !v.includes('FAKE') && !v.includes('AI')) ||
      (v.includes('AUTHENTIC') && !v.includes('AI'));

    // Score computation
    let scoreVal: number = res.confidenceScore;
    if (res.ai_probability !== undefined && res.authentic_probability !== undefined) {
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

  const activeCount = [
    Boolean(selectedText && selectedText.trim()),
    Boolean(imageFile),
    Boolean(audioFile),
    Boolean(videoFile)
  ].filter(Boolean).length;

  const handleAnalyze = async () => {
    if (activeCount === 0) {
      setErrorMessage('Please select or input at least one modality (Text, Image, Audio, or Video).');
      return;
    }

    try {
      setIsAnalyzing(true);
      setErrorMessage(null);

      const res = await analyzeMultimodal({
        text: selectedText.trim() ? selectedText.trim() : undefined,
        imageFile: imageFile || undefined,
        audioFile: audioFile || undefined,
        videoFile: videoFile || undefined,
      });

      setResult(res);
    } catch (err: any) {
      setErrorMessage(err.message || 'Multimodal analysis failed. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleReset = () => {
    setSelectedText('');
    setImageFile(null);
    setAudioFile(null);
    setVideoFile(null);
    setResult(null);
    setErrorMessage(null);
  };

  const handleCreateReport = async () => {
    if (!result) return;
    try {
      await createReport(result.analysisId);
      navigate('/reports');
    } catch (err: any) {
      setErrorMessage('Report could not be generated: ' + err.message);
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
              color: 'var(--blue-primary)',
            }}
          >
            <Layers size={20} strokeWidth={2.2} />
          </div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
            Multimodal Analysis
          </h1>
        </div>
        <p style={{ fontSize: '0.9rem', color: 'var(--text-navy-muted)' }}>
          Cross-modal fused verification comparing semantic text, visual imagery, acoustic pitch, and video kinematics.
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
        modality="all"
        onSelectFile={(file, sample) => {
          const mod = sample.modality === 'images' ? 'image' : sample.modality;
          if (mod === 'image') setImageFile(file);
          else if (mod === 'audio') setAudioFile(file);
          else if (mod === 'video') setVideoFile(file);
          setResult(null);
          setErrorMessage(null);
        }}
        onSelectText={(txt) => {
          setSelectedText(txt);
          setResult(null);
          setErrorMessage(null);
        }}
      />

      <div style={{ display: 'grid', gridTemplateColumns: result ? '1.2fr 1fr' : '1fr', gap: '24px' }}>
        {/* Multimodal Workbench */}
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
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-navy-main)' }}>
              Configured Modalities for Cross-Verification
            </h3>
            <span style={{ fontSize: '0.74rem', color: 'var(--blue-primary)', fontWeight: 600 }}>
              {activeCount} / 4 Modalities Selected
            </span>
          </div>

          {/* Hidden File Inputs */}
          <input
            ref={imageInputRef}
            type="file"
            accept="image/png,image/jpeg,image/webp,image/tiff"
            style={{ display: 'none' }}
            onChange={(e) => e.target.files?.[0] && setImageFile(e.target.files[0])}
          />
          <input
            ref={audioInputRef}
            type="file"
            accept="audio/wav,audio/mp3,audio/flac,audio/ogg,audio/m4a"
            style={{ display: 'none' }}
            onChange={(e) => e.target.files?.[0] && setAudioFile(e.target.files[0])}
          />
          <input
            ref={videoInputRef}
            type="file"
            accept="video/mp4,video/webm,video/quicktime,video/x-matroska"
            style={{ display: 'none' }}
            onChange={(e) => e.target.files?.[0] && setVideoFile(e.target.files[0])}
          />

          {/* Modality Cards Grid */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '14px', marginBottom: '20px' }}>
            {/* 1. Text Modality Card */}
            <div
              style={{
                padding: '16px',
                borderRadius: '12px',
                backgroundColor: selectedText.trim() ? 'var(--blue-soft-light)' : 'var(--bg-input-subtle)',
                border: `1px solid ${selectedText.trim() ? 'var(--blue-soft-border)' : 'var(--border-light)'}`,
                display: 'flex',
                flexDirection: 'column',
                gap: '8px',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 700, fontSize: '0.85rem', color: 'var(--text-navy-main)' }}>
                  <FileText size={16} color="var(--blue-primary)" />
                  <span>Text / Transcript</span>
                </div>
                {selectedText.trim() && <Check size={16} color="var(--blue-primary)" strokeWidth={2.5} />}
              </div>
              <input
                type="text"
                value={selectedText}
                onChange={(e) => setSelectedText(e.target.value)}
                placeholder="Enter caption or transcript..."
                style={{
                  width: '100%',
                  padding: '6px 10px',
                  borderRadius: '6px',
                  border: '1px solid var(--border-light)',
                  fontSize: '0.78rem',
                  backgroundColor: 'var(--bg-input)',
                  color: 'var(--text-navy-main)',
                }}
              />
            </div>

            {/* 2. Image Modality Card */}
            <div
              onClick={() => {
                if (!imageFile) {
                  imageInputRef.current?.click();
                }
              }}
              style={{
                padding: '16px',
                borderRadius: '12px',
                backgroundColor: imageFile ? 'var(--blue-soft-light)' : 'var(--bg-input-subtle)',
                border: `1px solid ${imageFile ? 'var(--blue-soft-border)' : 'var(--border-light)'}`,
                cursor: 'pointer',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                minHeight: '100px',
                position: 'relative',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 700, fontSize: '0.85rem', color: 'var(--text-navy-main)' }}>
                  <ImageIcon size={16} color="#06B6D4" />
                  <span>Image Evidence</span>
                </div>
                {imageFile ? (
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      setImageFile(null);
                    }}
                    style={{ background: 'none', border: 'none', color: '#EF4444', cursor: 'pointer', padding: 0 }}
                  >
                    <X size={16} />
                  </button>
                ) : (
                  <Plus size={16} color="var(--text-navy-subtle)" />
                )}
              </div>
              <div style={{ fontSize: '0.74rem', color: imageFile ? 'var(--text-navy-main)' : 'var(--text-navy-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {imageFile ? `${imageFile.name} (${(imageFile.size / (1024 * 1024)).toFixed(1)} MB)` : 'Click to select image file'}
              </div>
            </div>

            {/* 3. Audio Modality Card */}
            <div
              onClick={() => {
                if (!audioFile) {
                  audioInputRef.current?.click();
                }
              }}
              style={{
                padding: '16px',
                borderRadius: '12px',
                backgroundColor: audioFile ? 'var(--blue-soft-light)' : 'var(--bg-input-subtle)',
                border: `1px solid ${audioFile ? 'var(--blue-soft-border)' : 'var(--border-light)'}`,
                cursor: 'pointer',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                minHeight: '100px',
                position: 'relative',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 700, fontSize: '0.85rem', color: 'var(--text-navy-main)' }}>
                  <Mic size={16} color="#F59E0B" />
                  <span>Audio Track</span>
                </div>
                {audioFile ? (
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      setAudioFile(null);
                    }}
                    style={{ background: 'none', border: 'none', color: '#EF4444', cursor: 'pointer', padding: 0 }}
                  >
                    <X size={16} />
                  </button>
                ) : (
                  <Plus size={16} color="var(--text-navy-subtle)" />
                )}
              </div>
              <div style={{ fontSize: '0.74rem', color: audioFile ? 'var(--text-navy-main)' : 'var(--text-navy-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {audioFile ? `${audioFile.name} (${(audioFile.size / (1024 * 1024)).toFixed(1)} MB)` : 'Click to select audio file'}
              </div>
            </div>

            {/* 4. Video Modality Card */}
            <div
              onClick={() => {
                if (!videoFile) {
                  videoInputRef.current?.click();
                }
              }}
              style={{
                padding: '16px',
                borderRadius: '12px',
                backgroundColor: videoFile ? 'var(--blue-soft-light)' : 'var(--bg-input-subtle)',
                border: `1px solid ${videoFile ? 'var(--blue-soft-border)' : 'var(--border-light)'}`,
                cursor: 'pointer',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                minHeight: '100px',
                position: 'relative',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 700, fontSize: '0.85rem', color: 'var(--text-navy-main)' }}>
                  <Video size={16} color="#EC4899" />
                  <span>Video Footage</span>
                </div>
                {videoFile ? (
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      setVideoFile(null);
                    }}
                    style={{ background: 'none', border: 'none', color: '#EF4444', cursor: 'pointer', padding: 0 }}
                  >
                    <X size={16} />
                  </button>
                ) : (
                  <Plus size={16} color="var(--text-navy-subtle)" />
                )}
              </div>
              <div style={{ fontSize: '0.74rem', color: videoFile ? 'var(--text-navy-main)' : 'var(--text-navy-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {videoFile ? `${videoFile.name} (${(videoFile.size / (1024 * 1024)).toFixed(1)} MB)` : 'Click to select video file'}
              </div>
            </div>
          </div>

          {/* Fusion Pipeline Description Card */}
          <div
            style={{
              padding: '14px 16px',
              borderRadius: '12px',
              backgroundColor: 'var(--bg-card-subtle)',
              border: '1px solid var(--border-subtle)',
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
            }}
          >
            <GitMerge size={20} color="var(--blue-primary)" />
            <div style={{ fontSize: '0.78rem', color: 'var(--text-navy-muted)', lineHeight: 1.4 }}>
              The Fusion Engine executes inference only on uploaded modalities and normalizes active weights dynamically to establish the cross-modal forensic index.
            </div>
          </div>

          {/* Action Bar */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'flex-end',
              gap: '12px',
              marginTop: '24px',
              paddingTop: '16px',
              borderTop: '1px solid var(--border-subtle)',
            }}
          >
            <button
              type="button"
              onClick={handleReset}
              className="btn-secondary"
              style={{ padding: '9px 18px', fontSize: '0.88rem' }}
            >
              <RotateCcw size={15} />
              <span>Reset All</span>
            </button>

            <button
              type="button"
              onClick={handleAnalyze}
              disabled={isAnalyzing || activeCount === 0}
              className="btn-primary"
              style={{
                padding: '9px 24px',
                fontSize: '0.88rem',
                opacity: isAnalyzing || activeCount === 0 ? 0.6 : 1,
                cursor: isAnalyzing || activeCount === 0 ? 'not-allowed' : 'pointer',
              }}
            >
              {isAnalyzing ? (
                <>
                  <Sparkles size={16} className="pulse-glow" />
                  <span>Executing Cross-Modal Fusion...</span>
                </>
              ) : (
                <>
                  <Sparkles size={16} />
                  <span>Run Multimodal Analysis</span>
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
                Cross-Modal Synthesis Report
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
              const displayInfo = getMultimodalDisplayVerdict(result);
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
                      AI Detection Result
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
                    `Low Confidence Detection: Fused confidence (${result.confidenceScore}%) is borderline. Cross-modal variance observed.`}
                </span>
              </div>
            )}

            {/* Individual Modality Predictions and Scores */}
            {result.breakdown && (
              <div>
                <div style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-navy-subtle)', marginBottom: '10px', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                  Individual Modality Predictions & Scores
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '10px' }}>
                  {Object.entries(result.breakdown).map(([modality, score]) => {
                    if (score === null || score === undefined) return null;
                    const numScore = Number(score);
                    const isAi = numScore >= 50.0;
                    const modLabel = isAi ? 'AI-GENERATED' : 'REAL / AUTHENTIC';
                    const modColor = isAi ? '#DC2626' : '#16A34A';
                    const modProb = isAi ? numScore : Number((100 - numScore).toFixed(1));
                    const modType = isAi ? 'AI Prob' : 'Auth Prob';
                    return (
                      <div
                        key={modality}
                        style={{
                          padding: '10px 12px',
                          borderRadius: '8px',
                          backgroundColor: 'var(--bg-app)',
                          border: '1px solid var(--border-subtle)',
                          display: 'flex',
                          flexDirection: 'column',
                          gap: '4px',
                        }}
                      >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <span style={{ fontSize: '0.78rem', fontWeight: 700, textTransform: 'capitalize', color: 'var(--text-navy-main)' }}>
                            {modality} Modality
                          </span>
                          <span style={{ fontSize: '0.74rem', fontWeight: 700, color: modColor }}>
                            {numScore}% AI
                          </span>
                        </div>
                        <div style={{ fontSize: '0.72rem', fontWeight: 800, color: modColor }}>
                          {modLabel}
                        </div>
                        <div style={{ fontSize: '0.68rem', color: 'var(--text-navy-muted)' }}>
                          {modProb}% {modType}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Artifacts */}
            <div>
              <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-navy-main)', marginBottom: '10px' }}>
                Forensic Incoherence Indicators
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
                      {art.description}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Summary */}
            <div style={{ fontSize: '0.82rem', color: 'var(--text-navy-muted)', lineHeight: 1.5 }}>
              {result.summary}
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

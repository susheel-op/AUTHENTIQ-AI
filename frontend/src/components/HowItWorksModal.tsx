import React, { useEffect, useState, useRef } from 'react';
import {
  X,
  UploadCloud,
  Cpu,
  ShieldCheck,
  FileText,
  ArrowRight,
  Sparkles,
  CheckCircle2,
  HelpCircle,
  ExternalLink,
  Film,
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';

interface HowItWorksModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const HowItWorksModal: React.FC<HowItWorksModalProps> = ({ isOpen, onClose }) => {
  const navigate = useNavigate();
  const [videoError, setVideoError] = useState<boolean>(false);
  const [activeStep, setActiveStep] = useState<number>(1);
  const videoRef = useRef<HTMLVideoElement | null>(null);

  // Handle ESC key and prevent body scroll
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };

    if (isOpen) {
      window.addEventListener('keydown', handleKeyDown);
      document.body.style.overflow = 'hidden';
    }

    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      document.body.style.overflow = 'unset';
    };
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const steps = [
    {
      number: '01',
      stepNum: 1,
      title: 'Choose Your Content',
      subtitle: 'Upload text, image, audio, or video.',
      description:
        'Select between specialized single-modality engines or multi-asset cross-modal packages (.txt, .jpg, .png, .wav, .mp3, .mp4).',
      icon: UploadCloud,
      badge: 'Multimodal Input',
      color: '#1D70F5',
      accentBg: 'rgba(29, 112, 245, 0.1)',
    },
    {
      number: '02',
      stepNum: 2,
      title: 'Submit for Analysis',
      subtitle: 'The selected detection engine analyzes the content.',
      description:
        'Dedicated neural architectures inspect linguistic perplexity, sensor noise ELA, acoustic vocoders, and temporal frame drift.',
      icon: Cpu,
      badge: 'Neural Engine',
      color: '#06B6D4',
      accentBg: 'rgba(6, 182, 212, 0.1)',
    },
    {
      number: '03',
      stepNum: 3,
      title: 'Review Results',
      subtitle: 'View the analysis and supporting information.',
      description:
        'Examine authenticity probability scores, anomaly breakdowns, spatial heatmaps, and linguistic artifact markers in real-time.',
      icon: ShieldCheck,
      badge: 'Forensic Scoring',
      color: '#10B981',
      accentBg: 'rgba(16, 185, 129, 0.1)',
    },
    {
      number: '04',
      stepNum: 4,
      title: 'Generate a Report',
      subtitle: 'Save and review the forensic analysis.',
      description:
        'Export cryptographically traceable forensic PDF certificates equipped with SHA-256 digital evidence checksums for non-repudiation.',
      icon: FileText,
      badge: 'Certified PDF',
      color: '#8B5CF6',
      accentBg: 'rgba(139, 92, 246, 0.1)',
    },
  ];

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(7, 14, 34, 0.75)',
        backdropFilter: 'blur(8px)',
        WebkitBackdropFilter: 'blur(8px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 9999,
        padding: '20px 16px',
        animation: 'modal-backdrop-in 0.25s ease-out',
      }}
      onClick={onClose}
    >
      <div
        className="authq-card"
        style={{
          width: '100%',
          maxWidth: '860px',
          maxHeight: '92vh',
          backgroundColor: 'var(--bg-card)',
          borderRadius: '24px',
          border: '1px solid var(--border-card)',
          boxShadow: '0 25px 60px -15px rgba(0, 0, 0, 0.4), 0 0 0 1px var(--blue-soft-border)',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
          animation: 'modal-content-in 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
          position: 'relative',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Modal Header */}
        <div
          style={{
            padding: '22px 28px',
            borderBottom: '1px solid var(--border-subtle)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            backgroundColor: 'var(--bg-card)',
            position: 'sticky',
            top: 0,
            zIndex: 10,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div
              style={{
                width: '40px',
                height: '40px',
                borderRadius: '12px',
                backgroundColor: 'var(--blue-soft-light)',
                border: '1px solid var(--blue-soft-border)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'var(--blue-primary)',
              }}
            >
              <Sparkles size={20} strokeWidth={2.2} />
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <h2
                  style={{
                    fontSize: '1.25rem',
                    fontWeight: 800,
                    color: 'var(--text-navy-heading)',
                    letterSpacing: '-0.02em',
                  }}
                >
                  How AUTHENTIQ AI Works
                </h2>
                <span
                  style={{
                    fontSize: '0.7rem',
                    fontWeight: 700,
                    padding: '2px 8px',
                    borderRadius: '6px',
                    backgroundColor: 'var(--blue-soft-light)',
                    color: 'var(--blue-primary)',
                    border: '1px solid var(--blue-soft-border)',
                  }}
                >
                  v1.0 Overview
                </span>
              </div>
              <p
                style={{
                  fontSize: '0.8rem',
                  color: 'var(--text-navy-muted)',
                  marginTop: '2px',
                }}
              >
                Learn how our multimodal forensic pipeline detects synthetic media and generates verifiable evidence.
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close modal"
            style={{
              width: '36px',
              height: '36px',
              borderRadius: '10px',
              backgroundColor: 'var(--bg-card-subtle)',
              border: '1px solid var(--border-light)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--text-navy-muted)',
              transition: 'all var(--transition-fast)',
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.backgroundColor = 'var(--blue-soft-light)';
              e.currentTarget.style.color = 'var(--blue-primary)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.backgroundColor = 'var(--bg-card-subtle)';
              e.currentTarget.style.color = 'var(--text-navy-muted)';
            }}
          >
            <X size={18} />
          </button>
        </div>

        {/* Modal Scrollable Body */}
        <div
          style={{
            padding: '24px 28px',
            overflowY: 'auto',
            display: 'flex',
            flexDirection: 'column',
            gap: '26px',
          }}
        >
          {/* 1. REAL HTML5 Local Video Player Area */}
          <div>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                marginBottom: '10px',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Film size={16} color="var(--blue-primary)" />
                <span
                  style={{
                    fontSize: '0.82rem',
                    fontWeight: 800,
                    textTransform: 'uppercase',
                    letterSpacing: '0.04em',
                    color: 'var(--text-navy-heading)',
                  }}
                >
                  Project Walkthrough Video
                </span>
              </div>
              <span style={{ fontSize: '0.74rem', color: 'var(--text-navy-muted)', fontFamily: 'monospace' }}>
                /videos/how-it-works.mp4
              </span>
            </div>

            <div
              style={{
                width: '100%',
                borderRadius: '16px',
                overflow: 'hidden',
                backgroundColor: '#000000',
                border: '1px solid var(--border-card)',
                boxShadow: '0 10px 30px -5px rgba(0, 0, 0, 0.35)',
                position: 'relative',
              }}
            >
              {!videoError ? (
                <video
                  ref={videoRef}
                  src="/videos/how-it-works.mp4"
                  controls
                  playsInline
                  preload="metadata"
                  style={{
                    width: '100%',
                    maxHeight: '400px',
                    display: 'block',
                    backgroundColor: '#000000',
                  }}
                  onError={() => setVideoError(true)}
                >
                  Your browser does not support HTML5 video playback.
                </video>
              ) : (
                <div
                  style={{
                    padding: '36px 20px',
                    textAlign: 'center',
                    backgroundColor: 'var(--bg-card-subtle)',
                    color: 'var(--text-navy-muted)',
                  }}
                >
                  <p style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-navy-main)', marginBottom: '6px' }}>
                    Video asset not found at <code>/videos/how-it-works.mp4</code>.
                  </p>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-navy-muted)' }}>
                    Ensure <code>how-it-works.mp4</code> is located inside <code>frontend/public/videos/</code>.
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* 2. Visual Flow: Upload -> Analyze -> Verify -> Report */}
          <div>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                marginBottom: '12px',
              }}
            >
              <h3
                style={{
                  fontSize: '0.92rem',
                  fontWeight: 800,
                  color: 'var(--text-navy-heading)',
                  letterSpacing: '-0.01em',
                }}
              >
                Verification Flow
              </h3>
              <span style={{ fontSize: '0.74rem', color: 'var(--text-navy-muted)' }}>
                Click a phase to explore details
              </span>
            </div>

            {/* Visual Workflow Steps Banner */}
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(4, 1fr)',
                gap: '8px',
                backgroundColor: 'var(--bg-card-subtle)',
                padding: '10px',
                borderRadius: '14px',
                border: '1px solid var(--border-light)',
              }}
              className="flow-steps-container"
            >
              {[
                { step: 1, label: 'Upload', icon: UploadCloud },
                { step: 2, label: 'Analyze', icon: Cpu },
                { step: 3, label: 'Verify', icon: ShieldCheck },
                { step: 4, label: 'Report', icon: FileText },
              ].map((item, idx) => {
                const Icon = item.icon;
                const isSelected = activeStep === item.step;
                return (
                  <div
                    key={item.step}
                    onClick={() => setActiveStep(item.step)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      gap: '8px',
                      padding: '10px 8px',
                      borderRadius: '10px',
                      backgroundColor: isSelected ? 'var(--bg-card)' : 'transparent',
                      border: `1px solid ${isSelected ? 'var(--blue-soft-border)' : 'transparent'}`,
                      boxShadow: isSelected ? 'var(--shadow-subtle)' : 'none',
                      cursor: 'pointer',
                      transition: 'all var(--transition-fast)',
                    }}
                  >
                    <div
                      style={{
                        width: '24px',
                        height: '24px',
                        borderRadius: '6px',
                        backgroundColor: isSelected ? 'var(--blue-primary)' : 'var(--bg-pill)',
                        color: isSelected ? '#FFFFFF' : 'var(--text-navy-muted)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '0.72rem',
                        fontWeight: 800,
                      }}
                    >
                      <Icon size={13} strokeWidth={2.5} />
                    </div>
                    <span
                      style={{
                        fontSize: '0.84rem',
                        fontWeight: isSelected ? 700 : 500,
                        color: isSelected ? 'var(--blue-primary)' : 'var(--text-navy-body)',
                      }}
                    >
                      {item.label}
                    </span>
                    {idx < 3 && (
                      <ArrowRight
                        size={14}
                        style={{
                          marginLeft: 'auto',
                          color: 'var(--text-navy-subtle)',
                          opacity: 0.6,
                        }}
                      />
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* 3. Four Step Explanation Cards */}
          <div>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                marginBottom: '14px',
              }}
            >
              <h3
                style={{
                  fontSize: '0.92rem',
                  fontWeight: 800,
                  color: 'var(--text-navy-heading)',
                  letterSpacing: '-0.01em',
                }}
              >
                Step-by-Step Forensics Process
              </h3>
              <span style={{ fontSize: '0.74rem', color: 'var(--blue-primary)', fontWeight: 600 }}>
                4 Systematic Phases
              </span>
            </div>

            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
                gap: '14px',
              }}
            >
              {steps.map((s) => {
                const Icon = s.icon;
                const isCurrent = activeStep === s.stepNum;
                return (
                  <div
                    key={s.number}
                    onClick={() => setActiveStep(s.stepNum)}
                    className="authq-card"
                    style={{
                      padding: '18px 20px',
                      borderRadius: '14px',
                      backgroundColor: isCurrent ? 'var(--bg-card)' : 'var(--bg-card)',
                      border: `1.5px solid ${isCurrent ? s.color : 'var(--border-card)'}`,
                      boxShadow: isCurrent ? `0 8px 24px -4px ${s.color}25` : 'var(--shadow-subtle)',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '10px',
                      cursor: 'pointer',
                      transition: 'all var(--transition-normal)',
                      position: 'relative',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <div
                        style={{
                          width: '36px',
                          height: '36px',
                          borderRadius: '10px',
                          backgroundColor: s.accentBg,
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          color: s.color,
                        }}
                      >
                        <Icon size={18} strokeWidth={2.2} />
                      </div>

                      <span
                        style={{
                          fontSize: '0.7rem',
                          fontWeight: 800,
                          fontFamily: 'monospace',
                          color: s.color,
                          backgroundColor: s.accentBg,
                          padding: '2px 8px',
                          borderRadius: '6px',
                        }}
                      >
                        STEP {s.number}
                      </span>
                    </div>

                    <div>
                      <h4
                        style={{
                          fontSize: '0.92rem',
                          fontWeight: 800,
                          color: 'var(--text-navy-main)',
                          marginBottom: '3px',
                        }}
                      >
                        {s.title}
                      </h4>
                      <p
                        style={{
                          fontSize: '0.8rem',
                          fontWeight: 600,
                          color: s.color,
                          marginBottom: '6px',
                        }}
                      >
                        {s.subtitle}
                      </p>
                      <p
                        style={{
                          fontSize: '0.78rem',
                          color: 'var(--text-navy-muted)',
                          lineHeight: 1.45,
                        }}
                      >
                        {s.description}
                      </p>
                    </div>

                    <div
                      style={{
                        marginTop: 'auto',
                        paddingTop: '8px',
                        borderTop: '1px solid var(--border-subtle)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                      }}
                    >
                      <span
                        style={{
                          fontSize: '0.68rem',
                          fontWeight: 700,
                          color: 'var(--text-navy-subtle)',
                        }}
                      >
                        {s.badge}
                      </span>
                      {isCurrent && (
                        <CheckCircle2 size={14} color={s.color} />
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Educational Disclaimer Banner */}
          <div
            style={{
              padding: '14px 18px',
              borderRadius: '12px',
              backgroundColor: 'var(--blue-soft-light)',
              border: '1px solid var(--blue-soft-border)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '12px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <HelpCircle size={18} color="var(--blue-primary)" style={{ flexShrink: 0 }} />
              <div style={{ fontSize: '0.78rem', color: 'var(--text-navy-muted)', lineHeight: 1.4 }}>
                <strong style={{ color: 'var(--text-navy-main)' }}>Frontend Educational Feature:</strong> AI models
                and GPU detection pipelines run separately on the FastAPI backend layer.
              </div>
            </div>

            <button
              type="button"
              onClick={() => {
                onClose();
                navigate('/about');
              }}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '6px',
                fontSize: '0.78rem',
                fontWeight: 700,
                color: 'var(--blue-primary)',
              }}
            >
              <span>API Specs & Architecture</span>
              <ExternalLink size={13} />
            </button>
          </div>
        </div>

        {/* Modal Footer */}
        <div
          style={{
            padding: '16px 28px',
            borderTop: '1px solid var(--border-subtle)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            backgroundColor: 'var(--bg-card)',
            flexWrap: 'wrap',
            gap: '12px',
          }}
        >
          <div style={{ fontSize: '0.76rem', color: 'var(--text-navy-subtle)' }}>
            Press <kbd style={{ padding: '2px 6px', borderRadius: '4px', backgroundColor: 'var(--bg-pill)', border: '1px solid var(--border-light)', fontSize: '0.72rem' }}>ESC</kbd> or click outside to dismiss
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <button
              type="button"
              onClick={onClose}
              className="btn-secondary"
              style={{ padding: '8px 18px', fontSize: '0.86rem' }}
            >
              Close
            </button>

            <button
              type="button"
              onClick={() => {
                onClose();
                const el = document.getElementById('new-analysis-section');
                if (el) el.scrollIntoView({ behavior: 'smooth' });
                else navigate('/analysis/multimodal');
              }}
              className="btn-primary"
              style={{ padding: '8px 20px', fontSize: '0.86rem' }}
            >
              <span>Explore Detection Engines</span>
              <ArrowRight size={15} />
            </button>
          </div>
        </div>
      </div>

      <style>{`
        @keyframes modal-backdrop-in {
          from { opacity: 0; }
          to { opacity: 1; }
        }
        @keyframes modal-content-in {
          from {
            opacity: 0;
            transform: scale(0.96) translateY(12px);
          }
          to {
            opacity: 1;
            transform: scale(1) translateY(0);
          }
        }
        @media (max-width: 640px) {
          .flow-steps-container {
            grid-template-columns: repeat(2, 1fr) !important;
          }
        }
      `}</style>
    </div>
  );
};

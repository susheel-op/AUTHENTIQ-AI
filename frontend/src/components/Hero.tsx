import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowUpRight, Play, Shield, Check, Sparkles, Activity } from 'lucide-react';

interface HeroProps {
  onStartAnalysisClick?: () => void;
  onHowItWorksClick?: () => void;
}

export const Hero: React.FC<HeroProps> = ({ onStartAnalysisClick, onHowItWorksClick }) => {
  const navigate = useNavigate();

  return (
    <div
      className="authq-card"
      style={{
        background: 'var(--blue-gradient-hero)',
        border: '1px solid #D6E6F9',
        borderRadius: '20px',
        padding: '32px 36px',
        position: 'relative',
        overflow: 'hidden',
        boxShadow: '0 8px 30px -4px rgba(29, 112, 245, 0.08), 0 2px 10px rgba(11, 27, 61, 0.03)',
      }}
    >
      {/* Decorative ambient background glows */}
      <div
        style={{
          position: 'absolute',
          top: '-100px',
          right: '5%',
          width: '350px',
          height: '350px',
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(29, 112, 245, 0.12) 0%, rgba(255, 255, 255, 0) 70%)',
          pointerEvents: 'none',
        }}
      />
      <div
        style={{
          position: 'absolute',
          bottom: '-60px',
          left: '20%',
          width: '250px',
          height: '250px',
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(6, 182, 212, 0.08) 0%, rgba(255, 255, 255, 0) 70%)',
          pointerEvents: 'none',
        }}
      />

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'minmax(0, 1.25fr) minmax(0, 1fr)',
          gap: '32px',
          alignItems: 'center',
          position: 'relative',
          zIndex: 1,
        }}
        className="hero-grid"
      >
        {/* Left Column: Heading, Subtitle, CTA buttons */}
        <div>
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              padding: '4px 12px',
              backgroundColor: 'var(--bg-card)',
              border: '1px solid var(--blue-soft-border)',
              borderRadius: 'var(--radius-full)',
              fontSize: '0.75rem',
              fontWeight: 700,
              color: 'var(--blue-primary)',
              marginBottom: '16px',
              boxShadow: 'var(--shadow-subtle)',
            }}
          >
            <Sparkles size={14} />
            <span>MULTIMODAL FORENSICS ENGINE v1.0</span>
          </div>

          <h1
            style={{
              fontSize: 'clamp(1.8rem, 3.2vw, 2.5rem)',
              fontWeight: 800,
              lineHeight: 1.15,
              color: 'var(--text-navy-heading)',
              letterSpacing: '-0.03em',
              marginBottom: '14px',
            }}
          >
            Detect. Verify.{' '}
            <span
              style={{
                color: 'var(--blue-primary)',
                background: 'linear-gradient(135deg, #1D70F5 0%, #0090FF 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
              }}
            >
              Trust the Truth.
            </span>
          </h1>

          <p
            style={{
              fontSize: '0.96rem',
              color: 'var(--text-navy-muted)',
              lineHeight: 1.6,
              maxWidth: '520px',
              marginBottom: '24px',
            }}
          >
            AUTHENTIQ AI uses advanced multimodal AI to detect AI-generated and manipulated
            content across text, images, audio and video.
          </p>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'center' }}>
            <button
              onClick={
                onStartAnalysisClick
                  ? onStartAnalysisClick
                  : () => {
                      const el = document.getElementById('new-analysis-section');
                      if (el) el.scrollIntoView({ behavior: 'smooth' });
                      else navigate('/analysis/multimodal');
                    }
              }
              className="btn-primary"
              style={{ padding: '11px 24px' }}
            >
              <span>Start New Analysis</span>
              <ArrowUpRight size={17} />
            </button>

            <button
              onClick={onHowItWorksClick ? onHowItWorksClick : () => navigate('/about')}
              className="btn-secondary"
              style={{ padding: '11px 20px' }}
            >
              <Play size={15} style={{ fill: 'var(--blue-primary)', color: 'var(--blue-primary)' }} />
              <span>How It Works</span>
            </button>
          </div>
        </div>

        {/* Right Column: Abstract Cybersecurity Visual + Authenticity Score Card */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '20px',
            flexWrap: 'wrap',
          }}
          className="hero-visual-container"
        >
          {/* Abstract Shield & Orbital Rings Graphic */}
          <div
            style={{
              position: 'relative',
              width: '180px',
              height: '180px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            {/* Outer Orbital Ring */}
            <div
              style={{
                position: 'absolute',
                width: '170px',
                height: '170px',
                borderRadius: '50%',
                border: '1.5px dashed rgba(29, 112, 245, 0.3)',
                animation: 'spin-slow 24s linear infinite',
              }}
            />
            {/* Middle Orbital Ring */}
            <div
              style={{
                position: 'absolute',
                width: '130px',
                height: '130px',
                borderRadius: '50%',
                border: '1.5px solid rgba(29, 112, 245, 0.2)',
              }}
            />
            {/* Glowing circular backdrop platform */}
            <div
              style={{
                position: 'absolute',
                width: '100px',
                height: '100px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, rgba(29, 112, 245, 0.15) 0%, rgba(6, 182, 212, 0.25) 100%)',
                boxShadow: '0 0 30px rgba(29, 112, 245, 0.3)',
              }}
            />
            {/* Center Layered Circular Shield Emblem */}
            <div
              style={{
                position: 'relative',
                zIndex: 2,
                width: '74px',
                height: '74px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, #1D70F5 0%, #0F4CB8 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 8px 24px rgba(29, 112, 245, 0.45)',
              }}
            >
              <Shield size={36} color="#FFFFFF" strokeWidth={2.2} />
              <div
                style={{
                  position: 'absolute',
                  bottom: '8px',
                  right: '8px',
                  width: '20px',
                  height: '20px',
                  borderRadius: '50%',
                  backgroundColor: '#10B981',
                  border: '2px solid #FFFFFF',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <Check size={12} color="#FFFFFF" strokeWidth={3} />
              </div>
            </div>
          </div>

          {/* Live Forensics Engine Status Card */}
          <div
            style={{
              backgroundColor: 'var(--bg-card)',
              border: '1px solid var(--border-card)',
              borderRadius: '16px',
              padding: '16px 20px',
              boxShadow: 'var(--shadow-card)',
              minWidth: '220px',
              flex: '1 1 200px',
              maxWidth: '260px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
              <div style={{ fontSize: '0.72rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-navy-muted)', letterSpacing: '0.04em' }}>
                Forensics Engine
              </div>
              <Activity size={14} color="var(--blue-primary)" />
            </div>

            <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px', marginBottom: '6px' }}>
              <span style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--text-navy-heading)', lineHeight: 1 }}>
                100%
              </span>
              <span
                style={{
                  fontSize: '0.72rem',
                  fontWeight: 700,
                  color: '#16A34A',
                  backgroundColor: 'var(--status-authentic-bg)',
                  border: '1px solid var(--status-authentic-border)',
                  padding: '2px 8px',
                  borderRadius: '12px',
                }}
              >
                Operational
              </span>
            </div>

            <div style={{ fontSize: '0.72rem', color: 'var(--text-navy-muted)', marginBottom: '12px', fontWeight: 600 }}>
              4 Forensic Pipelines Active
            </div>

            {/* Modality Status Items */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {[
                { label: 'Text Forensics', model: 'TF-IDF + LR', color: '#1D70F5' },
                { label: 'Image Forensics', model: 'EfficientNetV2-S', color: '#06B6D4' },
                { label: 'Audio Forensics', model: 'AudioCNN-V10', color: '#F59E0B' },
                { label: 'Video Forensics', model: 'ResNet18 + BiLSTM', color: '#EC4899' },
              ].map((pipe) => (
                <div
                  key={pipe.label}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    fontSize: '0.74rem',
                    padding: '4px 6px',
                    borderRadius: '6px',
                    backgroundColor: 'var(--bg-card-subtle)',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span
                      style={{
                        width: '7px',
                        height: '7px',
                        borderRadius: '50%',
                        backgroundColor: pipe.color,
                        boxShadow: `0 0 6px ${pipe.color}`,
                      }}
                    />
                    <span style={{ fontWeight: 600, color: 'var(--text-navy-main)' }}>{pipe.label}</span>
                  </div>
                  <span style={{ fontSize: '0.66rem', fontWeight: 700, color: '#16A34A' }}>
                    Ready
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <style>{`
        @media (max-width: 900px) {
          .hero-grid {
            grid-template-columns: 1fr !important;
            gap: 24px !important;
          }
          .hero-visual-container {
            justify-content: flex-start !important;
          }
        }
      `}</style>
    </div>
  );
};

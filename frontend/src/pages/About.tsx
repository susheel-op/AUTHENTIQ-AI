import React from 'react';
import {
  Layers,
  Cpu,
  Lock,
  Sparkles,
  Server,
  Zap,
} from 'lucide-react';
import { Logo } from '../components/Logo';

export const About: React.FC = () => {
  return (
    <div style={{ maxWidth: '1000px', margin: '0 auto' }}>
      {/* Brand Hero Box */}
      <div
        className="authq-card"
        style={{
          background: 'var(--blue-gradient-hero)',
          borderRadius: '20px',
          padding: '36px',
          border: '1px solid #D6E6F9',
          marginBottom: '32px',
          textAlign: 'center',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
        }}
      >
        <Logo size="xl" subtitleText="Multimodal Content Forensics" />
        <p
          style={{
            fontSize: '1.1rem',
            fontWeight: 700,
            color: 'var(--blue-primary)',
            marginTop: '16px',
            letterSpacing: '-0.01em',
          }}
        >
          "Securing truth in the age of AI."
        </p>
        <p
          style={{
            fontSize: '0.94rem',
            color: 'var(--text-navy-muted)',
            maxWidth: '680px',
            lineHeight: 1.6,
            marginTop: '10px',
          }}
        >
          AUTHENTIQ AI is an enterprise-grade digital forensics platform engineered to verify authenticity,
          surface synthetic media signatures, and detect deepfakes across text, imagery, acoustic speech, and video assets.
        </p>
      </div>

      {/* Architecture Overview Cards */}
      <div style={{ marginBottom: '32px' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-navy-heading)', marginBottom: '16px' }}>
          Multimodal Detection Architecture
        </h2>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px' }}>
          {[
            {
              title: 'Linguistic Entropy Forensics',
              desc: 'Analyzes Shannon vocabulary entropy, sentence length variation (burstiness), and repetitive syntax structure.',
              icon: Cpu,
            },
            {
              title: 'EfficientNetV2-S Visual Deepfake Classifier',
              desc: 'Inspects latent diffusion artifacts, high-contrast compression boundaries, and RGB spatial frequency features.',
              icon: Sparkles,
            },
            {
              title: 'AudioMLP Acoustic Forensics',
              desc: 'Evaluates 26 acoustic features including MFCCs, spectral roll-off, chroma, RMS energy, and zero-crossing rates.',
              icon: Zap,
            },
            {
              title: 'Sampled Frame & Temporal Drift',
              desc: 'Evaluates uniformly sampled video frames with spatial deepfake detection and computes inter-frame variance.',
              icon: Layers,
            },
          ].map((item, idx) => {
            const Icon = item.icon;
            return (
              <div
                key={idx}
                className="authq-card"
                style={{
                  padding: '20px',
                  borderRadius: '14px',
                  backgroundColor: 'var(--bg-card)',
                  border: '1px solid var(--border-card)',
                }}
              >
                <div
                  style={{
                    width: '38px',
                    height: '38px',
                    borderRadius: '10px',
                    backgroundColor: 'var(--blue-soft-light)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--blue-primary)',
                    marginBottom: '12px',
                  }}
                >
                  <Icon size={20} />
                </div>
                <h3 style={{ fontSize: '0.98rem', fontWeight: 700, color: 'var(--text-navy-main)', marginBottom: '6px' }}>
                  {item.title}
                </h3>
                <p style={{ fontSize: '0.82rem', color: 'var(--text-navy-muted)', lineHeight: 1.5 }}>
                  {item.desc}
                </p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Backend Integration Guide */}
      <div
        className="authq-card"
        style={{
          padding: '28px',
          borderRadius: '16px',
          backgroundColor: 'var(--bg-card)',
          border: '1px solid var(--border-card)',
          marginBottom: '32px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '14px' }}>
          <Server size={22} color="var(--blue-primary)" />
          <h2 style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
            Production FastAPI Integration Contract
          </h2>
        </div>

        <p style={{ fontSize: '0.86rem', color: 'var(--text-navy-muted)', lineHeight: 1.6, marginBottom: '16px' }}>
          The frontend communicates with the FastAPI backend over JWT Bearer authenticated endpoints configured in <code>src/services/api.ts</code>.
        </p>

        <div
          style={{
            backgroundColor: 'var(--bg-input-subtle)',
            border: '1px solid var(--border-light)',
            borderRadius: '10px',
            padding: '16px',
            fontSize: '0.82rem',
            fontFamily: 'monospace',
            color: 'var(--text-navy-main)',
            lineHeight: 1.6,
          }}
        >
          <div>// Live FastAPI Forensic Endpoints:</div>
          <div>POST /api/v1/auth/login {"{ email, password }"}</div>
          <div>POST /api/v1/detect/text {"{ text: string }"} (Bearer Auth)</div>
          <div>POST /api/v1/detect/image {"(multipart/form-data: file)"} (Bearer Auth)</div>
          <div>POST /api/v1/detect/audio {"(multipart/form-data: file)"} (Bearer Auth)</div>
          <div>POST /api/v1/detect/video {"(multipart/form-data: file)"} (Bearer Auth)</div>
          <div>POST /api/v1/detect/multimodal {"(multipart/form-data: text & files)"} (Bearer Auth)</div>
          <div>GET  /api/v1/history (Bearer Auth)</div>
          <div>GET  /api/v1/reports (Bearer Auth)</div>
        </div>
      </div>

      {/* Compliance & Zero Retention Box */}
      <div
        style={{
          padding: '20px 24px',
          borderRadius: '14px',
          backgroundColor: '#F0FDF4',
          border: '1px solid #BBF7D0',
          display: 'flex',
          alignItems: 'center',
          gap: '16px',
        }}
      >
        <Lock size={24} color="#16A34A" />
        <div>
          <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#15803D' }}>
            Zero-Retention & Cryptographic Non-Repudiation
          </h4>
          <p style={{ fontSize: '0.8rem', color: '#166534', marginTop: '2px' }}>
            AUTHENTIQ AI enforces strict zero-retention policies on temporary disk storage and records cryptographic SHA-256 evidence digests.
          </p>
        </div>
      </div>
    </div>
  );
};

import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  FileText,
  Image as ImageIcon,
  Mic,
  Video,
  Layers,
  ArrowRight,
  LucideIcon,
} from 'lucide-react';

interface EngineCardConfig {
  id: string;
  title: string;
  description: string;
  icon: LucideIcon;
  path: string;
  tag: string;
  badgeColor?: string;
}

export const AnalysisCardsSection: React.FC = () => {
  const navigate = useNavigate();

  const engines: EngineCardConfig[] = [
    {
      id: 'text',
      title: 'Text Detection',
      description: 'Detect AI-generated and manipulated text.',
      icon: FileText,
      path: '/detect/text',
      tag: 'LLM & Perplexity',
    },
    {
      id: 'image',
      title: 'Image Detection',
      description: 'Identify AI-generated and manipulated images.',
      icon: ImageIcon,
      path: '/detect/image',
      tag: 'Diffusion & ELA',
    },
    {
      id: 'audio',
      title: 'Audio Detection',
      description: 'Detect synthetic speech, voice cloning and audio manipulations.',
      icon: Mic,
      path: '/detect/audio',
      tag: 'Voice Clone & Pitch',
    },
    {
      id: 'video',
      title: 'Video Detection',
      description: 'Detect deepfakes and video manipulations.',
      icon: Video,
      path: '/detect/video',
      tag: 'Face Warping & Sync',
    },
    {
      id: 'multimodal',
      title: 'Multimodal Analysis',
      description: 'Cross-modal analysis for deeper verification.',
      icon: Layers,
      path: '/analysis/multimodal',
      tag: 'Unified Fusion',
    },
  ];

  return (
    <section id="new-analysis-section" style={{ marginTop: '36px' }}>
      <div style={{ marginBottom: '18px' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
          Start a New Analysis
        </h2>
        <p style={{ fontSize: '0.88rem', color: 'var(--text-navy-muted)', marginTop: '2px' }}>
          Choose the type of content you want to verify
        </p>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '16px',
        }}
        className="engines-grid"
      >
        {engines.map((engine) => {
          const Icon = engine.icon;
          return (
            <div
              key={engine.id}
              onClick={() => navigate(engine.path)}
              className="authq-card authq-card-interactive"
              style={{
                backgroundColor: 'var(--bg-card)',
                border: '1px solid var(--border-card)',
                borderRadius: '16px',
                padding: '22px 20px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                position: 'relative',
                minHeight: '210px',
                cursor: 'pointer',
                transition: 'all var(--transition-normal)',
              }}
            >
              <div>
                {/* Icon & Tag */}
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
                  <div
                    style={{
                      width: '42px',
                      height: '42px',
                      borderRadius: '12px',
                      backgroundColor: 'var(--blue-soft-light)',
                      border: '1px solid var(--blue-soft-border)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: 'var(--blue-primary)',
                    }}
                  >
                    <Icon size={22} strokeWidth={2.1} />
                  </div>
                  <span
                    style={{
                      fontSize: '0.66rem',
                      fontWeight: 600,
                      color: 'var(--text-navy-muted)',
                      backgroundColor: 'var(--bg-pill)',
                      padding: '2px 7px',
                      borderRadius: '6px',
                    }}
                  >
                    {engine.tag}
                  </span>
                </div>

                {/* Title */}
                <h3
                  style={{
                    fontSize: '1rem',
                    fontWeight: 700,
                    color: 'var(--text-navy-main)',
                    marginBottom: '8px',
                  }}
                >
                  {engine.title}
                </h3>

                {/* Description */}
                <p
                  style={{
                    fontSize: '0.82rem',
                    color: 'var(--text-navy-muted)',
                    lineHeight: 1.45,
                  }}
                >
                  {engine.description}
                </p>
              </div>

              {/* Bottom Action Arrow */}
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'flex-end',
                  marginTop: '16px',
                  paddingTop: '12px',
                  borderTop: '1px solid var(--border-subtle)',
                }}
              >
                <div
                  style={{
                    width: '28px',
                    height: '28px',
                    borderRadius: '50%',
                    backgroundColor: 'var(--blue-soft-light)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--blue-primary)',
                    transition: 'transform var(--transition-fast)',
                  }}
                  className="card-arrow-circle"
                >
                  <ArrowRight size={15} strokeWidth={2.4} />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <style>{`
        .authq-card-interactive:hover .card-arrow-circle {
          transform: translateX(4px);
          background-color: var(--blue-primary);
          color: #FFFFFF;
        }
        @media (max-width: 640px) {
          .engines-grid {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </section>
  );
};

import React from 'react';

interface LogoProps {
  size?: 'sm' | 'md' | 'lg' | 'xl';
  showSubtitle?: boolean;
  subtitleText?: string;
  className?: string;
}

export const Logo: React.FC<LogoProps> = ({
  size = 'md',
  showSubtitle = true,
  subtitleText = 'Multimodal Content Forensics',
  className = '',
}) => {
  const iconDimensions = {
    sm: 28,
    md: 36,
    lg: 48,
    xl: 60,
  };

  const dim = iconDimensions[size];

  return (
    <div className={`authq-logo-container ${className}`} style={{ display: 'flex', alignItems: 'center', gap: size === 'sm' ? '10px' : '14px' }}>
      {/* Shield + Fingerprint Biometric Emblem */}
      <div
        className="authq-logo-icon-wrapper"
        style={{
          width: `${dim}px`,
          height: `${dim}px`,
          position: 'relative',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          background: 'linear-gradient(135deg, #1D70F5 0%, #0F4CB8 100%)',
          borderRadius: size === 'sm' ? '8px' : size === 'md' ? '10px' : '14px',
          boxShadow: '0 4px 14px rgba(29, 112, 245, 0.35)',
          flexShrink: 0,
        }}
      >
        <svg
          viewBox="0 0 24 24"
          width={dim * 0.65}
          height={dim * 0.65}
          fill="none"
          stroke="#FFFFFF"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          {/* Shield Outline */}
          <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
          {/* Biometric Fingerprint / Nodes curves */}
          <path d="M12 8a3 3 0 0 0-3 3v1.5a3 3 0 0 0 6 0V11a3 3 0 0 0-3-3z" strokeWidth="1.75" />
          <path d="M9.5 13.5c.7.5 1.5.8 2.5.8s1.8-.3 2.5-.8" strokeWidth="1.5" />
          <circle cx="12" cy="11" r="0.75" fill="#FFFFFF" />
        </svg>
      </div>

      {/* Brand Text */}
      <div style={{ display: 'flex', flexDirection: 'column' }}>
        <div
          style={{
            fontWeight: 800,
            fontSize: size === 'sm' ? '1.05rem' : size === 'md' ? '1.25rem' : size === 'lg' ? '1.5rem' : '1.85rem',
            letterSpacing: '0.04em',
            color: 'var(--text-navy-heading)',
            lineHeight: 1.1,
            display: 'flex',
            alignItems: 'center',
            gap: '4px',
          }}
        >
          <span>AUTHENTIQ</span>
          <span style={{ color: 'var(--blue-primary)', fontWeight: 900 }}>AI</span>
        </div>
        {showSubtitle && (
          <div
            style={{
              fontSize: size === 'sm' ? '0.65rem' : size === 'md' ? '0.72rem' : '0.8rem',
              fontWeight: 600,
              textTransform: 'uppercase',
              letterSpacing: '0.06em',
              color: 'var(--text-navy-muted)',
              marginTop: '2px',
            }}
          >
            {subtitleText}
          </div>
        )}
      </div>
    </div>
  );
};

import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ShieldCheck, ArrowRight } from 'lucide-react';

export const PrivacyBanner: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div
      style={{
        marginTop: '40px',
        padding: '24px 28px',
        backgroundColor: 'var(--bg-card)',
        borderRadius: '16px',
        border: '1px solid var(--border-card)',
        boxShadow: 'var(--shadow-card)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '20px',
        background: 'var(--blue-gradient-card)',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', flex: '1 1 320px' }}>
        <div
          style={{
            width: '46px',
            height: '46px',
            borderRadius: '12px',
            backgroundColor: 'var(--blue-soft-light)',
            border: '1px solid var(--blue-soft-border)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'var(--blue-primary)',
            flexShrink: 0,
            boxShadow: '0 2px 8px rgba(29, 112, 245, 0.15)',
          }}
        >
          <ShieldCheck size={26} strokeWidth={2.2} />
        </div>
        <div>
          <h4
            style={{
              fontSize: '1rem',
              fontWeight: 800,
              color: 'var(--text-navy-heading)',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
            }}
          >
            <span>Privacy First. Security Always.</span>
            <span
              style={{
                fontSize: '0.68rem',
                fontWeight: 700,
                color: '#16A34A',
                backgroundColor: '#DCFCE7',
                padding: '2px 8px',
                borderRadius: '10px',
              }}
            >
              Zero-Retention Policy
            </span>
          </h4>
          <p style={{ fontSize: '0.84rem', color: 'var(--text-navy-muted)', marginTop: '3px' }}>
            Your data is encrypted and never stored without your permission. All inferences adhere to zero-retention guidelines.
          </p>
        </div>
      </div>

      <button
        onClick={() => navigate('/about')}
        className="btn-outline-blue"
        style={{ padding: '10px 18px', borderRadius: '10px', fontWeight: 600 }}
      >
        <span>Learn More</span>
        <ArrowRight size={15} />
      </button>
    </div>
  );
};

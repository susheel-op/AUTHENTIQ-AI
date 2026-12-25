import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  FileSpreadsheet,
  Lock,
  History,
  Cpu,
  ArrowRight,
  LucideIcon,
} from 'lucide-react';

interface QuickActionItem {
  id: string;
  title: string;
  subtitle: string;
  icon: LucideIcon;
  path: string;
  badge?: string;
}

export const QuickActions: React.FC = () => {
  const navigate = useNavigate();

  const actions: QuickActionItem[] = [
    {
      id: 'generate-report',
      title: 'Generate Report',
      subtitle: 'Create forensic report',
      icon: FileSpreadsheet,
      path: '/reports',
    },
    {
      id: 'evidence-locker',
      title: 'Evidence Locker',
      subtitle: 'Secure evidence storage',
      icon: Lock,
      path: '/history',
      badge: 'Encrypted',
    },
    {
      id: 'view-history',
      title: 'View History',
      subtitle: 'Browse all analyses',
      icon: History,
      path: '/history',
    },
    {
      id: 'model-info',
      title: 'Model Info',
      subtitle: 'View AI model information',
      icon: Cpu,
      path: '/about',
    },
  ];

  return (
    <section style={{ marginTop: '36px' }}>
      <div style={{ marginBottom: '16px' }}>
        <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
          Quick Actions
        </h3>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-navy-muted)', marginTop: '2px' }}>
          Accelerate your forensic and verification workflows
        </p>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(230px, 1fr))',
          gap: '16px',
        }}
      >
        {actions.map((act) => {
          const Icon = act.icon;
          return (
            <div
              key={act.id}
              onClick={() => navigate(act.path)}
              className="authq-card authq-card-interactive"
              style={{
                backgroundColor: 'var(--bg-card)',
                borderRadius: '14px',
                border: '1px solid var(--border-card)',
                padding: '18px 20px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                cursor: 'pointer',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
                <div
                  style={{
                    width: '40px',
                    height: '40px',
                    borderRadius: '10px',
                    backgroundColor: 'var(--blue-soft-light)',
                    border: '1px solid var(--blue-soft-border)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--blue-primary)',
                    flexShrink: 0,
                  }}
                >
                  <Icon size={20} strokeWidth={2} />
                </div>
                <div>
                  <div
                    style={{
                      fontSize: '0.92rem',
                      fontWeight: 700,
                      color: 'var(--text-navy-main)',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px',
                    }}
                  >
                    <span>{act.title}</span>
                    {act.badge && (
                      <span
                        style={{
                          fontSize: '0.62rem',
                          fontWeight: 700,
                          backgroundColor: '#EFF6FF',
                          color: 'var(--blue-primary)',
                          padding: '1px 6px',
                          borderRadius: '4px',
                        }}
                      >
                        {act.badge}
                      </span>
                    )}
                  </div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-navy-muted)', marginTop: '2px' }}>
                    {act.subtitle}
                  </div>
                </div>
              </div>

              <div
                style={{
                  color: 'var(--text-navy-subtle)',
                  display: 'flex',
                  alignItems: 'center',
                  transition: 'transform var(--transition-fast)',
                }}
              >
                <ArrowRight size={16} />
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
};

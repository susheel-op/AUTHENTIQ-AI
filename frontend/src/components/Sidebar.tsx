import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  FileText,
  Image as ImageIcon,
  Mic,
  Video,
  Layers,
  History,
  FileSpreadsheet,
  Settings,
  Info,
  Shield,
  X,
} from 'lucide-react';
import { Logo } from './Logo';

interface SidebarProps {
  isOpen?: boolean;
  onClose?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isOpen = true, onClose }) => {
  const navSections = [
    {
      title: 'OVERVIEW',
      items: [
        { label: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
      ],
    },
    {
      title: 'DETECTION ENGINES',
      items: [
        { label: 'Text Detection', path: '/detect/text', icon: FileText },
        { label: 'Image Detection', path: '/detect/image', icon: ImageIcon },
        { label: 'Audio Detection', path: '/detect/audio', icon: Mic },
        { label: 'Video Detection', path: '/detect/video', icon: Video },
        { label: 'Multimodal Analysis', path: '/analysis/multimodal', icon: Layers },
      ],
    },
    {
      title: 'ANALYTICS',
      items: [
        { label: 'History', path: '/history', icon: History },
        { label: 'Reports', path: '/reports', icon: FileSpreadsheet },
      ],
    },
    {
      title: 'SYSTEM',
      items: [
        { label: 'Settings', path: '/settings', icon: Settings },
        { label: 'About', path: '/about', icon: Info },
      ],
    },
  ];

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          className="sidebar-backdrop"
          onClick={onClose}
          style={{
            display: 'none',
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(11, 27, 61, 0.4)',
            backdropFilter: 'blur(4px)',
            zIndex: 40,
          }}
        />
      )}

      <aside
        className={`authq-sidebar ${isOpen ? 'open' : ''}`}
        style={{
          width: '260px',
          backgroundColor: 'var(--bg-sidebar)',
          borderRight: '1px solid var(--border-light)',
          display: 'flex',
          flexDirection: 'column',
          height: '100vh',
          position: 'sticky',
          top: 0,
          zIndex: 50,
          flexShrink: 0,
          transition: 'transform var(--transition-smooth)',
        }}
      >
        {/* Brand Header */}
        <div
          style={{
            padding: '24px 20px 20px',
            borderBottom: '1px solid var(--border-subtle)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <Logo size="sm" subtitleText="CONTENT AUTHENTICITY" />
          {onClose && (
            <button
              onClick={onClose}
              className="sidebar-close-btn"
              style={{
                display: 'none',
                color: 'var(--text-navy-muted)',
                padding: '4px',
                borderRadius: '6px',
              }}
              aria-label="Close sidebar"
            >
              <X size={20} />
            </button>
          )}
        </div>

        {/* Navigation Sections */}
        <div
          style={{
            flex: 1,
            overflowY: 'auto',
            padding: '16px 14px',
            display: 'flex',
            flexDirection: 'column',
            gap: '20px',
          }}
        >
          {navSections.map((section) => (
            <div key={section.title}>
              <div
                style={{
                  fontSize: '0.68rem',
                  fontWeight: 700,
                  letterSpacing: '0.08em',
                  color: 'var(--text-navy-subtle)',
                  padding: '0 12px 6px',
                }}
              >
                {section.title}
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '3px' }}>
                {section.items.map((item) => {
                  const Icon = item.icon;
                  return (
                    <NavLink
                      key={item.path}
                      to={item.path}
                      onClick={() => {
                        if (window.innerWidth < 1024 && onClose) {
                          onClose();
                        }
                      }}
                      style={({ isActive }) => ({
                        display: 'flex',
                        alignItems: 'center',
                        gap: '12px',
                        padding: '9px 12px',
                        borderRadius: '10px',
                        fontSize: '0.88rem',
                        fontWeight: isActive ? 600 : 500,
                        color: isActive ? '#FFFFFF' : 'var(--text-navy-body)',
                        backgroundColor: isActive ? 'var(--blue-primary)' : 'transparent',
                        boxShadow: isActive ? '0 4px 12px rgba(29, 112, 245, 0.28)' : 'none',
                        transition: 'all var(--transition-fast)',
                        textDecoration: 'none',
                      })}
                    >
                      {({ isActive }) => (
                        <>
                          <Icon
                            size={18}
                            strokeWidth={isActive ? 2.2 : 1.9}
                            style={{
                              color: isActive ? '#FFFFFF' : 'var(--text-navy-muted)',
                              transition: 'color var(--transition-fast)',
                            }}
                          />
                          <span>{item.label}</span>
                        </>
                      )}
                    </NavLink>
                  );
                })}
              </div>
            </div>
          ))}
        </div>

        {/* Bottom Version Card */}
        <div style={{ padding: '16px 14px', borderTop: '1px solid var(--border-subtle)' }}>
          <div
            style={{
              padding: '12px 14px',
              backgroundColor: 'var(--bg-card-subtle)',
              border: '1px solid var(--border-light)',
              borderRadius: '12px',
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
            }}
          >
            <div
              style={{
                width: '34px',
                height: '34px',
                borderRadius: '8px',
                backgroundColor: 'var(--blue-soft-light)',
                border: '1px solid var(--blue-soft-border)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'var(--blue-primary)',
                flexShrink: 0,
              }}
            >
              <Shield size={18} strokeWidth={2.2} />
            </div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <div
                style={{
                  fontSize: '0.78rem',
                  fontWeight: 700,
                  color: 'var(--text-navy-main)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                }}
              >
                <span>AUTHENTIQ AI</span>
                <span
                  style={{
                    fontSize: '0.65rem',
                    fontWeight: 700,
                    padding: '1px 5px',
                    backgroundColor: '#E2EEFC',
                    color: 'var(--blue-primary)',
                    borderRadius: '4px',
                  }}
                >
                  v1.0.0
                </span>
              </div>
              <div
                style={{
                  fontSize: '0.7rem',
                  color: 'var(--text-navy-muted)',
                  marginTop: '1px',
                }}
              >
                Forensics Platform
              </div>
            </div>
          </div>
        </div>
      </aside>

      <style>{`
        @media (max-width: 1024px) {
          .authq-sidebar {
            position: fixed !important;
            left: 0;
            top: 0;
            bottom: 0;
            transform: translateX(-100%);
            box-shadow: var(--shadow-floating);
          }
          .authq-sidebar.open {
            transform: translateX(0);
          }
          .sidebar-backdrop {
            display: block !important;
          }
          .sidebar-close-btn {
            display: flex !important;
          }
        }
      `}</style>
    </>
  );
};

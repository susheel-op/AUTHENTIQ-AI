import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { googleLogout } from '@react-oauth/google';
import {
  Search,
  Bell,
  Sliders,
  ChevronDown,
  Menu,
  User,
  LogOut,
  Sparkles,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { ThemeToggle } from './ThemeToggle';

interface HeaderProps {
  onToggleSidebar?: () => void;
}

export const Header: React.FC<HeaderProps> = ({ onToggleSidebar }) => {
  const navigate = useNavigate();
  const { user: currentUser, logout } = useAuth();
  const [searchQuery, setSearchQuery] = useState('');
  const [showNotifications, setShowNotifications] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);

  const notifRef = useRef<HTMLDivElement>(null);
  const userMenuRef = useRef<HTMLDivElement>(null);

  // Close dropdowns on click outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (notifRef.current && !notifRef.current.contains(event.target as Node)) {
        setShowNotifications(false);
      }
      if (userMenuRef.current && !userMenuRef.current.contains(event.target as Node)) {
        setShowUserMenu(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/history?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  return (
    <header
      style={{
        height: 'var(--header-height)',
        backgroundColor: 'var(--bg-header)',
        backdropFilter: 'blur(12px)',
        WebkitBackdropFilter: 'blur(12px)',
        borderBottom: '1px solid var(--border-light)',
        position: 'sticky',
        top: 0,
        zIndex: 30,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '0 24px',
        transition: 'background-color var(--transition-normal), border-color var(--transition-normal)',
      }}
    >
      {/* Left: Mobile Toggle & Search Field */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', flex: 1, maxWidth: '480px' }}>
        <button
          onClick={onToggleSidebar}
          className="header-mobile-toggle"
          style={{
            display: 'none',
            padding: '8px',
            borderRadius: '8px',
            color: 'var(--text-navy-main)',
            backgroundColor: 'var(--bg-card)',
            border: '1px solid var(--border-light)',
          }}
          aria-label="Toggle sidebar"
        >
          <Menu size={20} />
        </button>

        <form onSubmit={handleSearchSubmit} style={{ width: '100%', position: 'relative' }}>
          <div
            style={{
              position: 'relative',
              display: 'flex',
              alignItems: 'center',
              width: '100%',
            }}
          >
            <Search
              size={17}
              style={{
                position: 'absolute',
                left: '14px',
                color: 'var(--text-navy-subtle)',
                pointerEvents: 'none',
              }}
            />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search analyses, reports..."
              style={{
                width: '100%',
                padding: '9px 14px 9px 40px',
                borderRadius: '10px',
                border: '1px solid var(--border-light)',
                backgroundColor: 'var(--bg-input)',
                fontSize: '0.88rem',
                color: 'var(--text-navy-main)',
                transition: 'all var(--transition-fast)',
              }}
              onFocus={(e) => {
                e.target.style.borderColor = 'var(--blue-primary)';
                e.target.style.boxShadow = '0 0 0 3px var(--blue-accent-glow)';
              }}
              onBlur={(e) => {
                e.target.style.borderColor = 'var(--border-light)';
                e.target.style.boxShadow = 'none';
              }}
            />
            <kbd
              style={{
                position: 'absolute',
                right: '12px',
                fontSize: '0.7rem',
                fontWeight: 600,
                color: 'var(--text-navy-subtle)',
                backgroundColor: 'var(--bg-card-subtle)',
                padding: '2px 6px',
                borderRadius: '4px',
                border: '1px solid var(--border-light)',
              }}
            >
              ⌘K
            </kbd>
          </div>
        </form>
      </div>

      {/* Right: Theme Toggle, Settings, Notifications, User Avatar */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        {/* Theme Toggle (Light / Dark) */}
        <ThemeToggle />

        {/* Settings shortcut button */}
        <button
          onClick={() => navigate('/settings')}
          style={{
            width: '38px',
            height: '38px',
            borderRadius: '10px',
            backgroundColor: 'var(--bg-card)',
            border: '1px solid var(--border-light)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'var(--text-navy-muted)',
            transition: 'all var(--transition-fast)',
          }}
          title="Engine Settings"
        >
          <Sliders size={18} />
        </button>

        {/* Notifications Popover */}
        <div style={{ position: 'relative' }} ref={notifRef}>
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            style={{
              width: '38px',
              height: '38px',
              borderRadius: '10px',
              backgroundColor: 'var(--bg-card)',
              border: '1px solid var(--border-light)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--text-navy-muted)',
              position: 'relative',
              transition: 'all var(--transition-fast)',
            }}
            title="Notifications"
          >
            <Bell size={18} />
            <span
              style={{
                position: 'absolute',
                top: '7px',
                right: '7px',
                width: '8px',
                height: '8px',
                borderRadius: '50%',
                backgroundColor: 'var(--blue-primary)',
                border: '2px solid var(--bg-card)',
              }}
            />
          </button>

          {showNotifications && (
            <div
              style={{
                position: 'absolute',
                right: 0,
                top: '48px',
                width: '320px',
                backgroundColor: 'var(--bg-card)',
                borderRadius: '14px',
                border: '1px solid var(--border-light)',
                boxShadow: 'var(--shadow-floating)',
                padding: '14px',
                zIndex: 60,
              }}
            >
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  paddingBottom: '10px',
                  borderBottom: '1px solid var(--border-subtle)',
                }}
              >
                <span style={{ fontWeight: 700, fontSize: '0.88rem', color: 'var(--text-navy-main)' }}>
                  System Notifications
                </span>
                <span style={{ fontSize: '0.72rem', color: 'var(--blue-primary)', fontWeight: 600 }}>
                  2 new
                </span>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '10px' }}>
                <div
                  style={{
                    padding: '10px',
                    borderRadius: '8px',
                    backgroundColor: 'var(--blue-soft-light)',
                    fontSize: '0.78rem',
                  }}
                >
                  <div style={{ fontWeight: 600, color: 'var(--blue-primary)' }}>
                    Multimodal Case 1207 Ready
                  </div>
                  <div style={{ color: 'var(--text-navy-muted)', marginTop: '2px' }}>
                    Forensic cross-correlation scan completed (Score: 93%).
                  </div>
                </div>
                <div
                  style={{
                    padding: '10px',
                    borderRadius: '8px',
                    backgroundColor: 'var(--bg-card-subtle)',
                    fontSize: '0.78rem',
                  }}
                >
                  <div style={{ fontWeight: 600, color: 'var(--text-navy-main)' }}>
                    Forensics Engine Active
                  </div>
                  <div style={{ color: 'var(--text-navy-muted)', marginTop: '2px' }}>
                    FastAPI inference backend connected with live ML model evaluation.
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Divider */}
        <div style={{ width: '1px', height: '24px', backgroundColor: 'var(--border-light)' }} />

        {/* User Profile dropdown */}
        <div style={{ position: 'relative' }} ref={userMenuRef}>
          <button
            onClick={() => setShowUserMenu(!showUserMenu)}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '10px',
              padding: '5px 8px 5px 5px',
              borderRadius: '10px',
              backgroundColor: 'var(--bg-card)',
              border: '1px solid var(--border-light)',
              transition: 'all var(--transition-fast)',
            }}
          >
            {/* Avatar */}
            {currentUser?.picture ? (
              <img
                src={currentUser.picture}
                alt={currentUser.name || 'User'}
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '8px',
                  objectFit: 'cover',
                  boxShadow: '0 2px 6px rgba(29, 112, 245, 0.3)',
                }}
              />
            ) : (
              <div
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '8px',
                  background: 'linear-gradient(135deg, #1D70F5 0%, #0F4CB8 100%)',
                  color: '#FFFFFF',
                  fontWeight: 700,
                  fontSize: '0.9rem',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  boxShadow: '0 2px 6px rgba(29, 112, 245, 0.3)',
                }}
              >
                {(currentUser?.name || currentUser?.email || 'A')[0].toUpperCase()}
              </div>
            )}

            <div style={{ textAlign: 'left', display: 'flex', flexDirection: 'column' }}>
              <div
                style={{
                  fontSize: '0.82rem',
                  fontWeight: 700,
                  color: 'var(--text-navy-main)',
                  lineHeight: 1.1,
                  maxWidth: '120px',
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  whiteSpace: 'nowrap',
                }}
              >
                {currentUser?.name || 'Analyst'}
              </div>
              <div
                style={{
                  fontSize: '0.68rem',
                  fontWeight: 600,
                  color: 'var(--blue-primary)',
                }}
              >
                {currentUser?.plan || 'Pro Forensic Plan'}
              </div>
            </div>

            <ChevronDown size={14} style={{ color: 'var(--text-navy-subtle)', marginLeft: '2px' }} />
          </button>

          {showUserMenu && (
            <div
              style={{
                position: 'absolute',
                right: 0,
                top: '48px',
                width: '240px',
                backgroundColor: 'var(--bg-card)',
                borderRadius: '14px',
                border: '1px solid var(--border-light)',
                boxShadow: 'var(--shadow-floating)',
                padding: '8px',
                zIndex: 60,
                display: 'flex',
                flexDirection: 'column',
                gap: '4px',
              }}
            >
              <div style={{ padding: '8px 10px', borderBottom: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-navy-main)' }}>
                  {currentUser?.name || 'Forensics Analyst'}
                </div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-navy-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {currentUser?.email || 'analyst@authentiq.ai'}
                </div>
              </div>

              <button
                onClick={() => {
                  setShowUserMenu(false);
                  navigate('/settings');
                }}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  padding: '8px 10px',
                  fontSize: '0.82rem',
                  borderRadius: '8px',
                  color: 'var(--text-navy-body)',
                  textAlign: 'left',
                }}
                onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = 'var(--bg-card-subtle)')}
                onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
              >
                <User size={15} />
                <span>Account Profile</span>
              </button>

              <button
                onClick={() => {
                  setShowUserMenu(false);
                  navigate('/about');
                }}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  padding: '8px 10px',
                  fontSize: '0.82rem',
                  borderRadius: '8px',
                  color: 'var(--text-navy-body)',
                  textAlign: 'left',
                }}
                onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = 'var(--bg-card-subtle)')}
                onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
              >
                <Sparkles size={15} />
                <span>Model Architecture</span>
              </button>

              <div style={{ height: '1px', backgroundColor: 'var(--border-subtle)', margin: '4px 0' }} />

              <button
                onClick={async () => {
                  try {
                    googleLogout();
                  } catch (e) {}
                  await logout();
                  setShowUserMenu(false);
                  navigate('/login');
                }}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  padding: '8px 10px',
                  fontSize: '0.82rem',
                  borderRadius: '8px',
                  color: '#EF4444',
                  textAlign: 'left',
                }}
                onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = 'var(--status-ai-bg)')}
                onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
              >
                <LogOut size={15} />
                <span>Sign Out</span>
              </button>
            </div>
          )}
        </div>
      </div>

      <style>{`
        @media (max-width: 1024px) {
          .header-mobile-toggle {
            display: flex !important;
          }
        }
      `}</style>
    </header>
  );
};

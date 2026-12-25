import React, { useState, useEffect } from 'react';
import {
  Settings as SettingsIcon,
  Sliders,
  Bell,
  Shield,
  Save,
  Server,
  CheckCircle,
  Copy,
  Info,
} from 'lucide-react';
import { getSettings, saveSettings, getAuthToken, API_BASE_URL, getStoredUser } from '../services/api';

export const Settings: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'backend' | 'sensitivity' | 'security' | 'general'>('backend');
  const [apiUrl, setApiUrl] = useState(API_BASE_URL);
  const [token, setToken] = useState<string>('');
  const [confidenceThreshold, setConfidenceThreshold] = useState(75);
  const [enableZeroRetention, setEnableZeroRetention] = useState(true);
  const [analystName, setAnalystName] = useState('');
  const [userEmail, setUserEmail] = useState('');
  const [copiedKey, setCopiedKey] = useState(false);
  const [savedNotice, setSavedNotice] = useState(false);

  useEffect(() => {
    const t = getAuthToken() || '';
    setToken(t);
    const u = getStoredUser();
    if (u) {
      setAnalystName(u.name || '');
      setUserEmail(u.email || '');
    }

    const loadSettings = async () => {
      try {
        const s = await getSettings();
        setConfidenceThreshold(s.confidenceThreshold);
        setEnableZeroRetention(s.zeroRetention);
        if (s.name) setAnalystName(s.name);
        if (s.email) setUserEmail(s.email);
      } catch {
        // use defaults
      }
    };
    loadSettings();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await saveSettings({
        confidenceThreshold,
        zeroRetention: enableZeroRetention,
        name: analystName.trim() ? analystName.trim() : undefined,
      });
      setSavedNotice(true);
      setTimeout(() => setSavedNotice(false), 3000);
    } catch (err: any) {
      alert('Failed to save settings: ' + err.message);
    }
  };

  const handleCopyKey = () => {
    if (!token) return;
    navigator.clipboard.writeText(token);
    setCopiedKey(true);
    setTimeout(() => setCopiedKey(false), 2000);
  };

  return (
    <div style={{ maxWidth: '1000px', margin: '0 auto' }}>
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
            <SettingsIcon size={20} strokeWidth={2.2} />
          </div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
            System Settings & API Configuration
          </h1>
        </div>
        <p style={{ fontSize: '0.9rem', color: 'var(--text-navy-muted)' }}>
          Manage multi-engine detection parameters, FastAPI endpoints, and security thresholds.
        </p>
      </div>

      {/* Tabs */}
      <div
        style={{
          display: 'flex',
          gap: '8px',
          borderBottom: '1px solid var(--border-light)',
          marginBottom: '24px',
          overflowX: 'auto',
        }}
      >
        {[
          { id: 'backend', label: 'Backend API Integration', icon: Server },
          { id: 'sensitivity', label: 'Detection Thresholds', icon: Sliders },
          { id: 'security', label: 'Privacy & Retention', icon: Shield },
          { id: 'general', label: 'Analyst Profile', icon: Bell },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '10px 16px',
                fontSize: '0.88rem',
                fontWeight: isActive ? 700 : 500,
                color: isActive ? 'var(--blue-primary)' : 'var(--text-navy-muted)',
                borderBottom: `2px solid ${isActive ? 'var(--blue-primary)' : 'transparent'}`,
                marginBottom: '-1px',
                transition: 'all var(--transition-fast)',
                whiteSpace: 'nowrap',
                background: 'none',
                borderTop: 'none',
                borderLeft: 'none',
                borderRight: 'none',
                cursor: 'pointer',
              }}
            >
              <Icon size={16} />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {savedNotice && (
        <div
          style={{
            padding: '12px 16px',
            borderRadius: '10px',
            backgroundColor: '#F0FDF4',
            border: '1px solid #BBF7D0',
            color: '#15803D',
            fontSize: '0.85rem',
            fontWeight: 600,
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            marginBottom: '20px',
          }}
        >
          <CheckCircle size={16} />
          <span>Configuration saved successfully.</span>
        </div>
      )}

      {/* Content Panels */}
      <form onSubmit={handleSave}>
        {activeTab === 'backend' && (
          <div
            className="authq-card"
            style={{
              backgroundColor: 'var(--bg-card)',
              borderRadius: '16px',
              border: '1px solid var(--border-card)',
              padding: '28px',
              display: 'flex',
              flexDirection: 'column',
              gap: '24px',
            }}
          >
            <div
              style={{
                padding: '14px 16px',
                borderRadius: '10px',
                backgroundColor: 'var(--blue-soft-light)',
                border: '1px solid var(--blue-soft-border)',
                display: 'flex',
                alignItems: 'flex-start',
                gap: '12px',
              }}
            >
              <Info size={18} color="var(--blue-primary)" style={{ flexShrink: 0, marginTop: '2px' }} />
              <div>
                <div style={{ fontSize: '0.84rem', fontWeight: 700, color: 'var(--blue-primary)' }}>
                  Active Backend Connection
                </div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-navy-muted)', marginTop: '2px', lineHeight: 1.45 }}>
                  Connected to FastAPI backend running at <code>{apiUrl}</code> with authenticated JWT session.
                </div>
              </div>
            </div>

            <div className="authq-input-group">
              <label className="authq-label">FastAPI Backend Service Endpoint</label>
              <input
                type="text"
                value={apiUrl}
                onChange={(e) => setApiUrl(e.target.value)}
                placeholder="http://localhost:8000/api/v1"
                className="authq-input"
                style={{ paddingLeft: '14px', fontFamily: 'monospace' }}
              />
            </div>

            <div className="authq-input-group">
              <label className="authq-label">Session Token (Bearer Authentication)</label>
              <div style={{ display: 'flex', gap: '8px' }}>
                <input
                  type="text"
                  readOnly
                  value={token ? `Bearer ${token}` : 'No active session'}
                  className="authq-input"
                  style={{ paddingLeft: '14px', fontFamily: 'monospace', flex: 1, backgroundColor: 'var(--bg-input-subtle)' }}
                />
                <button
                  type="button"
                  onClick={handleCopyKey}
                  className="btn-secondary"
                  style={{ padding: '8px 14px', fontSize: '0.82rem' }}
                >
                  <Copy size={14} />
                  <span>{copiedKey ? 'Copied' : 'Copy'}</span>
                </button>
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '12px' }}>
              <button type="submit" className="btn-primary">
                <Save size={16} />
                <span>Save API Settings</span>
              </button>
            </div>
          </div>
        )}

        {activeTab === 'sensitivity' && (
          <div
            className="authq-card"
            style={{
              backgroundColor: 'var(--bg-card)',
              borderRadius: '16px',
              border: '1px solid var(--border-card)',
              padding: '28px',
              display: 'flex',
              flexDirection: 'column',
              gap: '24px',
            }}
          >
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                <label className="authq-label">AI Manipulation Verdict Threshold ({confidenceThreshold}%)</label>
                <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--blue-primary)' }}>
                  {confidenceThreshold >= 80 ? 'Conservative (Strict)' : 'Balanced'}
                </span>
              </div>
              <input
                type="range"
                min="50"
                max="95"
                value={confidenceThreshold}
                onChange={(e) => setConfidenceThreshold(Number(e.target.value))}
                style={{ width: '100%', accentColor: 'var(--blue-primary)' }}
              />
              <div style={{ fontSize: '0.76rem', color: 'var(--text-navy-muted)', marginTop: '6px' }}>
                Detections with confidence scores above {confidenceThreshold}% will be categorized as "Likely AI-Generated" or "Likely Manipulated".
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '12px' }}>
              <button type="submit" className="btn-primary">
                <Save size={16} />
                <span>Update Sensitivity</span>
              </button>
            </div>
          </div>
        )}

        {activeTab === 'security' && (
          <div
            className="authq-card"
            style={{
              backgroundColor: 'var(--bg-card)',
              borderRadius: '16px',
              border: '1px solid var(--border-card)',
              padding: '28px',
              display: 'flex',
              flexDirection: 'column',
              gap: '20px',
            }}
          >
            <label className="authq-checkbox-label">
              <input
                type="checkbox"
                checked={enableZeroRetention}
                onChange={(e) => setEnableZeroRetention(e.target.checked)}
                className="authq-checkbox"
              />
              <div>
                <div style={{ fontWeight: 700, color: 'var(--text-navy-main)', fontSize: '0.9rem' }}>
                  Enforce Zero-Retention Policy
                </div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-navy-muted)', marginTop: '2px' }}>
                  Discard raw uploaded media files from temporary disk storage immediately after forensic inference completes.
                </div>
              </div>
            </label>

            <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '12px' }}>
              <button type="submit" className="btn-primary">
                <Save size={16} />
                <span>Save Security Policy</span>
              </button>
            </div>
          </div>
        )}

        {activeTab === 'general' && (
          <div
            className="authq-card"
            style={{
              backgroundColor: 'var(--bg-card)',
              borderRadius: '16px',
              border: '1px solid var(--border-card)',
              padding: '28px',
              display: 'flex',
              flexDirection: 'column',
              gap: '20px',
            }}
          >
            <div className="authq-input-group">
              <label className="authq-label">Analyst Display Name</label>
              <input
                type="text"
                value={analystName}
                onChange={(e) => setAnalystName(e.target.value)}
                className="authq-input"
                style={{ paddingLeft: '14px' }}
              />
            </div>

            <div className="authq-input-group">
              <label className="authq-label">Registered Account Email</label>
              <input
                type="email"
                readOnly
                value={userEmail}
                className="authq-input"
                style={{ paddingLeft: '14px', backgroundColor: 'var(--bg-input-subtle)' }}
              />
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '12px' }}>
              <button type="submit" className="btn-primary">
                <Save size={16} />
                <span>Save Profile</span>
              </button>
            </div>
          </div>
        )}
      </form>
    </div>
  );
};

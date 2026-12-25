import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, CheckCircle2, AlertTriangle, Activity, AlertOctagon } from 'lucide-react';
import { getSystemOverview } from '../services/api';
import { SystemOverviewData } from '../types';

export const SystemOverview: React.FC = () => {
  const navigate = useNavigate();
  const [data, setData] = useState<SystemOverviewData | null>(null);
  const [isOffline, setIsOffline] = useState<boolean>(false);

  useEffect(() => {
    let isMounted = true;
    const fetchStatus = async () => {
      try {
        const res = await getSystemOverview();
        if (isMounted) {
          setData(res);
          setIsOffline(false);
        }
      } catch {
        // Truthful fallback state when backend status endpoint is unreachable
        if (isMounted) {
          setIsOffline(true);
          setData({
            overallHealthScore: 0,
            healthStatusText: 'Offline / Backend Unreachable',
            engines: [
              { id: 'engine-text', name: 'Text Engine (TF-IDF + LR)', status: 'degraded', version: 'v1.0.0', latency: 'Offline', type: 'scikit_learn' },
              { id: 'engine-image', name: 'Image Engine (EfficientNetV2-S)', status: 'degraded', version: 'v1.0.0', latency: 'Offline', type: 'trained_model' },
              { id: 'engine-audio', name: 'Audio Engine (AudioCNN-V10)', status: 'degraded', version: 'v1.0.0', latency: 'Offline', type: 'deep_cnn' },
              { id: 'engine-video', name: 'Video Engine (ResNet18 + BiLSTM)', status: 'degraded', version: 'v1.0.0', latency: 'Offline', type: 'spatiotemporal' },
              { id: 'engine-fusion', name: 'Fusion Engine (Decision-Level)', status: 'degraded', version: 'v1.0.0', latency: 'Offline', type: 'fusion' },
            ],
            totalScansToday: 0,
            aiDetectionRate: 0.0,
          });
        }
      }
    };

    fetchStatus();
    return () => {
      isMounted = false;
    };
  }, []);

  const healthScore = data?.overallHealthScore ?? 0;
  const radius = 46;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (healthScore / 100) * circumference;

  const getStatusColor = () => {
    if (isOffline || healthScore === 0) return '#DC2626';
    if (healthScore >= 80) return '#16A34A';
    if (healthScore >= 40) return '#D97706';
    return '#DC2626';
  };

  return (
    <div
      className="authq-card"
      style={{
        backgroundColor: 'var(--bg-card)',
        borderRadius: '16px',
        border: '1px solid var(--border-card)',
        padding: '24px',
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
        <div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
            System Overview
          </h3>
          <p style={{ fontSize: '0.78rem', color: 'var(--text-navy-subtle)', marginTop: '2px' }}>
            Multi-engine operational integrity
          </p>
        </div>

        <button
          onClick={() => navigate('/settings')}
          className="btn-outline-blue"
          style={{ fontSize: '0.8rem', padding: '6px 12px', borderRadius: '8px' }}
        >
          <span>View Details</span>
          <ArrowRight size={14} />
        </button>
      </div>

      {/* Large Circular System Health Visualizer */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '24px',
          padding: '16px 20px',
          backgroundColor: 'var(--bg-card-subtle)',
          borderRadius: '14px',
          border: '1px solid var(--border-light)',
          marginBottom: '20px',
        }}
      >
        {/* SVG Circular Progress Gauge */}
        <div style={{ position: 'relative', width: '108px', height: '108px', flexShrink: 0 }}>
          <svg width="108" height="108" viewBox="0 0 108 108" style={{ transform: 'rotate(-90deg)' }}>
            <circle
              cx="54"
              cy="54"
              r={radius}
              fill="transparent"
              stroke="var(--border-light)"
              strokeWidth="8"
            />
            <circle
              cx="54"
              cy="54"
              r={radius}
              fill="transparent"
              stroke="url(#healthGradient)"
              strokeWidth="8"
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              strokeLinecap="round"
              style={{ transition: 'stroke-dashoffset 1s ease-in-out' }}
            />
            <defs>
              <linearGradient id="healthGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                {isOffline || healthScore < 40 ? (
                  <>
                    <stop offset="0%" stopColor="#DC2626" />
                    <stop offset="100%" stopColor="#EF4444" />
                  </>
                ) : healthScore >= 80 ? (
                  <>
                    <stop offset="0%" stopColor="#1D70F5" />
                    <stop offset="100%" stopColor="#06B6D4" />
                  </>
                ) : (
                  <>
                    <stop offset="0%" stopColor="#D97706" />
                    <stop offset="100%" stopColor="#F59E0B" />
                  </>
                )}
              </linearGradient>
            </defs>
          </svg>

          {/* Center Text */}
          <div
            style={{
              position: 'absolute',
              inset: 0,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <span
              style={{
                fontSize: '1.4rem',
                fontWeight: 800,
                color: 'var(--text-navy-heading)',
                lineHeight: 1,
              }}
            >
              {healthScore}%
            </span>
          </div>
        </div>

        {/* Status Text & Indicator */}
        <div>
          <div
            style={{
              fontSize: '0.74rem',
              fontWeight: 700,
              textTransform: 'uppercase',
              color: 'var(--text-navy-subtle)',
              letterSpacing: '0.04em',
            }}
          >
            System Status
          </div>
          <div
            style={{
              fontSize: '1.2rem',
              fontWeight: 800,
              color: getStatusColor(),
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              marginTop: '2px',
            }}
          >
            <span>{data?.healthStatusText || (isOffline ? 'Offline' : (healthScore >= 80 ? 'Operational' : 'Degraded'))}</span>
          </div>
          <div
            style={{
              fontSize: '0.75rem',
              color: 'var(--text-navy-muted)',
              marginTop: '4px',
              display: 'flex',
              alignItems: 'center',
              gap: '4px',
            }}
          >
            {isOffline ? (
              <>
                <AlertOctagon size={13} color="#DC2626" />
                <span style={{ color: '#DC2626' }}>Backend Unreachable</span>
              </>
            ) : healthScore >= 80 ? (
              <>
                <Activity size={13} color="var(--blue-primary)" />
                <span>FastAPI ML Engines Connected</span>
              </>
            ) : (
              <>
                <AlertTriangle size={13} color="#D97706" />
                <span style={{ color: '#D97706' }}>Partial Engine Availability</span>
              </>
            )}
          </div>
        </div>
      </div>

      {/* Engine Status List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', flex: 1 }}>
        {data?.engines.map((engine) => {
          const isOp = engine.status === 'operational';
          return (
            <div
              key={engine.id}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '8px 12px',
                borderRadius: '8px',
                backgroundColor: 'var(--bg-card)',
                border: '1px solid var(--border-subtle)',
                fontSize: '0.82rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                {isOffline ? (
                  <AlertOctagon size={16} color="#DC2626" strokeWidth={2.2} />
                ) : isOp ? (
                  <CheckCircle2 size={16} color="var(--blue-primary)" strokeWidth={2.2} />
                ) : (
                  <AlertTriangle size={16} color="#D97706" strokeWidth={2.2} />
                )}
                <span style={{ fontWeight: 600, color: 'var(--text-navy-main)' }}>{engine.name}</span>
              </div>

              <span
                style={{
                  fontSize: '0.68rem',
                  fontWeight: 600,
                  color: isOffline ? '#DC2626' : (isOp ? 'var(--blue-primary)' : '#D97706'),
                  backgroundColor: isOffline
                    ? 'rgba(220, 38, 38, 0.1)'
                    : (isOp ? 'var(--blue-soft-light)' : 'rgba(217, 119, 6, 0.1)'),
                  padding: '2px 8px',
                  borderRadius: '6px',
                  border: '1px solid var(--border-light)',
                }}
              >
                {isOffline
                  ? 'Offline / Unknown'
                  : isOp
                  ? `Operational (${engine.latency || 'Ready'})`
                  : 'Degraded / Offline'}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};


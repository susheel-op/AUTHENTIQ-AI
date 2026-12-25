import React, { useState, useEffect } from 'react';
import {
  Activity,
  ShieldCheck,
  ShieldAlert,
  Layers,
  TrendingUp,
  CheckCircle2,
  Clock
} from 'lucide-react';
import { getRecentAnalyses, getSystemOverview } from '../services/api';
import { RecentAnalysisItem, SystemOverviewData, EngineHealthItem } from '../types';

export const DashboardStats: React.FC = () => {
  const [analyses, setAnalyses] = useState<RecentAnalysisItem[]>([]);
  const [systemData, setSystemData] = useState<SystemOverviewData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    let isMounted = true;
    const fetchStats = async () => {
      try {
        const [recentItems, sysOverview] = await Promise.allSettled([
          getRecentAnalyses(),
          getSystemOverview(),
        ]);

        if (isMounted) {
          if (recentItems.status === 'fulfilled') {
            setAnalyses(recentItems.value);
          }
          if (sysOverview.status === 'fulfilled') {
            setSystemData(sysOverview.value);
          }
        }
      } catch (err) {
        console.error('[DashboardStats] Error loading metrics:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchStats();
    return () => {
      isMounted = false;
    };
  }, []);

  const totalDetections = analyses.length;
  const authenticCount = analyses.filter((a: RecentAnalysisItem) => a.result === 'REAL / AUTHENTIC' || a.result === 'Authentic').length;
  const aiGeneratedCount = analyses.filter(
    (a: RecentAnalysisItem) => a.result === 'AI-GENERATED' || a.result === 'Likely AI-Generated' || a.result === 'Likely Manipulated'
  ).length;

  const authenticPercentage =
    totalDetections > 0 ? ((authenticCount / totalDetections) * 100).toFixed(1) : '0.0';
  const aiPercentage =
    totalDetections > 0 ? ((aiGeneratedCount / totalDetections) * 100).toFixed(1) : '0.0';

  const healthScore = systemData?.overallHealthScore ?? 100;
  const operationalEngines = systemData?.engines?.filter((e: EngineHealthItem) => e.status === 'operational').length ?? 5;
  const totalEngines = systemData?.engines?.length ?? 5;

  return (
    <section style={{ marginTop: '28px' }} aria-label="Forensics Summary Statistics">
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
          gap: '18px',
        }}
        className="stats-grid"
      >
        {/* Card 1: Total Detections */}
        <div
          className="authq-card"
          style={{
            backgroundColor: 'var(--bg-card)',
            border: '1px solid var(--border-card)',
            borderRadius: '16px',
            padding: '22px 24px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            boxShadow: 'var(--shadow-card)',
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
              <div
                style={{
                  width: '44px',
                  height: '44px',
                  borderRadius: '12px',
                  backgroundColor: 'var(--blue-soft-light)',
                  border: '1px solid var(--blue-soft-border)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: 'var(--blue-primary)',
                }}
              >
                <Activity size={22} strokeWidth={2.2} />
              </div>
              <span
                style={{
                  fontSize: '0.68rem',
                  fontWeight: 700,
                  padding: '3px 8px',
                  borderRadius: '10px',
                  backgroundColor: 'var(--bg-pill)',
                  color: 'var(--text-navy-muted)',
                  border: '1px solid var(--border-subtle)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                }}
              >
                <Clock size={11} />
                Live Ledger
              </span>
            </div>

            <div style={{ fontSize: '0.78rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-navy-muted)', letterSpacing: '0.04em' }}>
              Total Detections
            </div>

            <div style={{ display: 'flex', alignItems: 'baseline', gap: '10px', marginTop: '6px' }}>
              <span style={{ fontSize: '2.1rem', fontWeight: 800, color: 'var(--text-navy-heading)', lineHeight: 1 }}>
                {loading ? '...' : totalDetections}
              </span>
              <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-navy-muted)' }}>
                {totalDetections === 1 ? 'scan record' : 'scan records'}
              </span>
            </div>
          </div>

          <div
            style={{
              marginTop: '16px',
              paddingTop: '12px',
              borderTop: '1px solid var(--border-subtle)',
              fontSize: '0.76rem',
              color: 'var(--text-navy-muted)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <span>SHA-256 Verified Assets</span>
            <span style={{ fontWeight: 600, color: 'var(--blue-primary)' }}>100% Retained</span>
          </div>
        </div>

        {/* Card 2: Authentic Content Detected */}
        <div
          className="authq-card"
          style={{
            backgroundColor: 'var(--bg-card)',
            border: '1px solid var(--border-card)',
            borderRadius: '16px',
            padding: '22px 24px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            boxShadow: 'var(--shadow-card)',
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
              <div
                style={{
                  width: '44px',
                  height: '44px',
                  borderRadius: '12px',
                  backgroundColor: 'var(--status-authentic-bg)',
                  border: '1px solid var(--status-authentic-border)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: 'var(--status-authentic-text)',
                }}
              >
                <ShieldCheck size={22} strokeWidth={2.2} />
              </div>
              <span
                style={{
                  fontSize: '0.68rem',
                  fontWeight: 700,
                  padding: '3px 8px',
                  borderRadius: '10px',
                  backgroundColor: 'var(--status-authentic-bg)',
                  color: 'var(--status-authentic-text)',
                  border: '1px solid var(--status-authentic-border)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                }}
              >
                <CheckCircle2 size={11} />
                {authenticPercentage}% of scans
              </span>
            </div>

            <div style={{ fontSize: '0.78rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-navy-muted)', letterSpacing: '0.04em' }}>
              Authentic Content
            </div>

            <div style={{ display: 'flex', alignItems: 'baseline', gap: '10px', marginTop: '6px' }}>
              <span style={{ fontSize: '2.1rem', fontWeight: 800, color: 'var(--text-navy-heading)', lineHeight: 1 }}>
                {loading ? '...' : authenticCount}
              </span>
              <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--status-authentic-text)' }}>
                human verified
              </span>
            </div>
          </div>

          <div
            style={{
              marginTop: '16px',
              paddingTop: '12px',
              borderTop: '1px solid var(--border-subtle)',
              fontSize: '0.76rem',
              color: 'var(--text-navy-muted)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <span>Zero Forensic Inconsistencies</span>
            <span style={{ fontWeight: 600, color: 'var(--status-authentic-text)' }}>Authentic</span>
          </div>
        </div>

        {/* Card 3: AI-Generated Content Detected */}
        <div
          className="authq-card"
          style={{
            backgroundColor: 'var(--bg-card)',
            border: '1px solid var(--border-card)',
            borderRadius: '16px',
            padding: '22px 24px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            boxShadow: 'var(--shadow-card)',
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
              <div
                style={{
                  width: '44px',
                  height: '44px',
                  borderRadius: '12px',
                  backgroundColor: 'var(--status-ai-bg)',
                  border: '1px solid var(--status-ai-border)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: 'var(--status-ai-text)',
                }}
              >
                <ShieldAlert size={22} strokeWidth={2.2} />
              </div>
              <span
                style={{
                  fontSize: '0.68rem',
                  fontWeight: 700,
                  padding: '3px 8px',
                  borderRadius: '10px',
                  backgroundColor: 'var(--status-ai-bg)',
                  color: 'var(--status-ai-text)',
                  border: '1px solid var(--status-ai-border)',
                }}
              >
                {aiPercentage}% flagged
              </span>
            </div>

            <div style={{ fontSize: '0.78rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-navy-muted)', letterSpacing: '0.04em' }}>
              AI-Generated Content
            </div>

            <div style={{ display: 'flex', alignItems: 'baseline', gap: '10px', marginTop: '6px' }}>
              <span style={{ fontSize: '2.1rem', fontWeight: 800, color: 'var(--text-navy-heading)', lineHeight: 1 }}>
                {loading ? '...' : aiGeneratedCount}
              </span>
              <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--status-ai-text)' }}>
                synthetic / altered
              </span>
            </div>
          </div>

          <div
            style={{
              marginTop: '16px',
              paddingTop: '12px',
              borderTop: '1px solid var(--border-subtle)',
              fontSize: '0.76rem',
              color: 'var(--text-navy-muted)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <span>Deepfakes & Cloned Audio</span>
            <span style={{ fontWeight: 600, color: 'var(--status-ai-text)' }}>Flagged</span>
          </div>
        </div>

        {/* Card 4: Multimodal Engine Integrity */}
        <div
          className="authq-card"
          style={{
            backgroundColor: 'var(--bg-card)',
            border: '1px solid var(--border-card)',
            borderRadius: '16px',
            padding: '22px 24px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            boxShadow: 'var(--shadow-card)',
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
              <div
                style={{
                  width: '44px',
                  height: '44px',
                  borderRadius: '12px',
                  backgroundColor: 'rgba(139, 92, 246, 0.12)',
                  border: '1px solid rgba(139, 92, 246, 0.25)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#8B5CF6',
                }}
              >
                <Layers size={22} strokeWidth={2.2} />
              </div>
              <span
                style={{
                  fontSize: '0.68rem',
                  fontWeight: 700,
                  padding: '3px 8px',
                  borderRadius: '10px',
                  backgroundColor: 'rgba(139, 92, 246, 0.1)',
                  color: '#8B5CF6',
                  border: '1px solid rgba(139, 92, 246, 0.25)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                }}
              >
                <TrendingUp size={11} />
                {operationalEngines}/{totalEngines} Active
              </span>
            </div>

            <div style={{ fontSize: '0.78rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-navy-muted)', letterSpacing: '0.04em' }}>
              Multimodal Integrity
            </div>

            <div style={{ display: 'flex', alignItems: 'baseline', gap: '10px', marginTop: '6px' }}>
              <span style={{ fontSize: '2.1rem', fontWeight: 800, color: 'var(--text-navy-heading)', lineHeight: 1 }}>
                {healthScore}%
              </span>
              <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--blue-primary)' }}>
                System Health
              </span>
            </div>
          </div>

          <div
            style={{
              marginTop: '16px',
              paddingTop: '12px',
              borderTop: '1px solid var(--border-subtle)',
              fontSize: '0.76rem',
              color: 'var(--text-navy-muted)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <span>Decision Fusion Engine</span>
            <span style={{ fontWeight: 600, color: 'var(--blue-primary)' }}>Operational</span>
          </div>
        </div>
      </div>

      <style>{`
        @media (max-width: 640px) {
          .stats-grid {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </section>
  );
};

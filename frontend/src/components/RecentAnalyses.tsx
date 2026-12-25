import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  FileText,
  Image as ImageIcon,
  Mic,
  Video,
  Layers,
  ArrowRight,
  ShieldAlert,
  ShieldCheck,
  HelpCircle,
  Clock,
} from 'lucide-react';
import { getRecentAnalyses } from '../services/api';
import { RecentAnalysisItem, DetectionVerdict } from '../types';

export const RecentAnalyses: React.FC = () => {
  const navigate = useNavigate();
  const [analyses, setAnalyses] = useState<RecentAnalysisItem[]>([]);

  useEffect(() => {
    let isMounted = true;
    const fetchAnalyses = async () => {
      try {
        const items = await getRecentAnalyses();
        if (isMounted) {
          setAnalyses(items);
        }
      } catch {
        if (isMounted) setAnalyses([]);
      }
    };
    fetchAnalyses();
    return () => {
      isMounted = false;
    };
  }, []);

  const getVerdictBadge = (verdict: DetectionVerdict | string) => {
    switch (verdict) {
      case 'AI-GENERATED':
      case 'Likely AI-Generated':
      case 'Likely Manipulated':
        return (
          <span className="badge-status badge-ai">
            <ShieldAlert size={12} strokeWidth={2.4} />
            {verdict}
          </span>
        );
      case 'REAL / AUTHENTIC':
      case 'Authentic':
        return (
          <span className="badge-status badge-authentic">
            <ShieldCheck size={12} strokeWidth={2.4} />
            {verdict}
          </span>
        );
      case 'Uncertain':
        return (
          <span className="badge-status badge-uncertain">
            <HelpCircle size={12} strokeWidth={2.4} />
            {verdict}
          </span>
        );
      default:
        return <span className="badge-status badge-pending">{verdict}</span>;
    }
  };

  const getScoreColorClass = (score: number, verdict: DetectionVerdict | string) => {
    if (verdict === 'REAL / AUTHENTIC' || verdict === 'Authentic') return 'score-pill-safe';
    if (score >= 85) return 'score-pill-high';
    if (score >= 60) return 'score-pill-mid';
    return 'score-pill-safe';
  };

  const getTypeIcon = (type: string) => {
    switch (type.toLowerCase()) {
      case 'text':
        return <FileText size={15} color="var(--blue-primary)" />;
      case 'image':
        return <ImageIcon size={15} color="#06B6D4" />;
      case 'audio':
        return <Mic size={15} color="#F59E0B" />;
      case 'video':
        return <Video size={15} color="#EC4899" />;
      case 'multimodal':
        return <Layers size={15} color="#8B5CF6" />;
      default:
        return <FileText size={15} color="var(--text-navy-muted)" />;
    }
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
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '18px' }}>
        <div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
            Recent Analyses
          </h3>
          <p style={{ fontSize: '0.78rem', color: 'var(--text-navy-subtle)', marginTop: '2px' }}>
            Latest verified digital assets & forensic evaluations
          </p>
        </div>

        <button
          onClick={() => navigate('/history')}
          className="btn-outline-blue"
          style={{ fontSize: '0.8rem', padding: '6px 12px', borderRadius: '8px' }}
        >
          <span>View All</span>
          <ArrowRight size={14} />
        </button>
      </div>

      {/* Table Container */}
      <div className="authq-table-container" style={{ flex: 1 }}>
        {analyses.length === 0 ? (
          <div
            style={{
              padding: '36px 20px',
              textAlign: 'center',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '8px',
              color: 'var(--text-navy-muted)',
            }}
          >
            <Clock size={28} color="var(--blue-primary)" opacity={0.6} />
            <div style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-navy-main)' }}>No analyses yet</div>
            <div style={{ fontSize: '0.78rem', color: 'var(--text-navy-subtle)', maxWidth: '300px' }}>
              Upload an image, audio, video, or text snippet to perform your first forensic evaluation.
            </div>
          </div>
        ) : (
          <table className="authq-table">
            <thead>
              <tr>
                <th>File / Content</th>
                <th>Type</th>
                <th>Result</th>
                <th>Score</th>
                <th>Time</th>
              </tr>
            </thead>
            <tbody>
              {analyses.slice(0, 5).map((item) => (
                <tr
                  key={item.id}
                  onClick={() => navigate('/history')}
                  style={{ cursor: 'pointer' }}
                  title="Click to view detailed forensic breakdown"
                >
                  {/* File / Content */}
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                      <div
                        style={{
                          width: '32px',
                          height: '32px',
                          borderRadius: '8px',
                          backgroundColor: 'var(--bg-card-subtle)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          flexShrink: 0,
                        }}
                      >
                        {getTypeIcon(item.type)}
                      </div>
                      <div>
                        <div
                          style={{
                            fontWeight: 600,
                            fontSize: '0.86rem',
                            color: 'var(--text-navy-main)',
                            maxWidth: '200px',
                            whiteSpace: 'nowrap',
                            overflow: 'hidden',
                            textOverflow: 'ellipsis',
                          }}
                        >
                          {item.fileName}
                        </div>
                        <div style={{ fontSize: '0.72rem', color: 'var(--text-navy-subtle)' }}>
                          {item.size || 'Analysis Scan'}
                        </div>
                      </div>
                    </div>
                  </td>

                  {/* Type */}
                  <td>
                    <span style={{ fontWeight: 600, fontSize: '0.82rem', color: 'var(--text-navy-muted)' }}>
                      {item.type}
                    </span>
                  </td>

                  {/* Result */}
                  <td>{getVerdictBadge(item.result)}</td>

                  {/* Score */}
                  <td>
                    <span className={`score-pill ${getScoreColorClass(item.score, item.result)}`}>
                      {item.score}%
                    </span>
                  </td>

                  {/* Time */}
                  <td>
                    <span style={{ fontSize: '0.78rem', color: 'var(--text-navy-muted)', whiteSpace: 'nowrap' }}>
                      {item.timestamp || item.timeAgo}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Footer note */}
      <div
        style={{
          marginTop: '16px',
          paddingTop: '12px',
          borderTop: '1px solid var(--border-subtle)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          fontSize: '0.72rem',
          color: 'var(--text-navy-subtle)',
        }}
      >
        <span>Displaying {analyses.slice(0, 5).length} of {analyses.length} live records</span>
        <span style={{ fontWeight: 600, color: 'var(--blue-primary)' }}>Encrypted DB Ledger</span>
      </div>
    </div>
  );
};

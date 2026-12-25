import React, { useState, useEffect, useMemo } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import {
  History as HistoryIcon,
  Search,
  Download,
  ShieldAlert,
  ShieldCheck,
  HelpCircle,
  FileText,
  Image as ImageIcon,
  Mic,
  Video,
  Layers,
  X,
  Trash2,
  FileSpreadsheet,
} from 'lucide-react';
import { getRecentAnalyses, deleteHistoryItem, createReport } from '../services/api';
import { RecentAnalysisItem, DetectionVerdict } from '../types';

export const History: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const initialQuery = searchParams.get('q') || '';

  const [search, setSearch] = useState(initialQuery);
  const [selectedType, setSelectedType] = useState<string>('All');
  const [selectedVerdict, setSelectedVerdict] = useState<string>('All');
  const [activeItem, setActiveItem] = useState<RecentAnalysisItem | null>(null);
  const [items, setItems] = useState<RecentAnalysisItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const filterTypes = ['All', 'Text', 'Image', 'Audio', 'Video', 'Multimodal'];
  const filterVerdicts = ['All', 'AI-GENERATED', 'REAL / AUTHENTIC', 'Likely AI-Generated', 'Authentic', 'Uncertain', 'Likely Manipulated'];

  const fetchItems = async () => {
    try {
      setLoading(true);
      const data = await getRecentAnalyses();
      setItems(data);
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to load analysis history.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchItems();
  }, []);

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!window.confirm('Are you sure you want to remove this record from your forensic history?')) return;
    try {
      await deleteHistoryItem(id);
      setItems((prev) => prev.filter((item) => item.id !== id));
      if (activeItem?.id === id) setActiveItem(null);
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to delete record.');
    }
  };

  const handleCreateReport = async (item: RecentAnalysisItem) => {
    try {
      await createReport(item.analysisId || item.id);
      navigate('/reports');
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to create report.');
    }
  };

  const handleExportCSV = () => {
    if (items.length === 0) {
      alert('No history records available to export.');
      return;
    }
    const headers = ['ID', 'AnalysisID', 'Filename', 'Type', 'Verdict', 'ConfidenceScore', 'FileHash', 'Timestamp'];
    const rows = items.map((i) => [
      i.id,
      i.analysisId || '',
      `"${i.fileName.replace(/"/g, '""')}"`,
      i.type,
      i.result,
      `${i.score}%`,
      i.fileHash || 'N/A',
      i.timestamp
    ]);
    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map((e) => e.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `authentiq_audit_log_${new Date().toISOString().slice(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const filteredItems = useMemo(() => {
    return items.filter((item) => {
      const matchSearch =
        item.fileName.toLowerCase().includes(search.toLowerCase()) ||
        item.result.toLowerCase().includes(search.toLowerCase()) ||
        item.type.toLowerCase().includes(search.toLowerCase());
      const matchType = selectedType === 'All' || item.type.toLowerCase() === selectedType.toLowerCase();
      const matchVerdict = selectedVerdict === 'All' || item.result === selectedVerdict;

      return matchSearch && matchType && matchVerdict;
    });
  }, [items, search, selectedType, selectedVerdict]);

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
    <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
      {/* Header */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: '16px',
          marginBottom: '24px',
        }}
      >
        <div>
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
              <HistoryIcon size={20} strokeWidth={2.2} />
            </div>
            <h1 style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
              Analysis History & Evidence Locker
            </h1>
          </div>
          <p style={{ fontSize: '0.9rem', color: 'var(--text-navy-muted)' }}>
            Complete audit trail of your authenticated scans, SHA-256 evidence hashes, and forensic breakdowns.
          </p>
        </div>

        {/* Export Button */}
        <button
          type="button"
          onClick={handleExportCSV}
          className="btn-secondary"
          style={{ fontSize: '0.86rem', padding: '9px 16px' }}
        >
          <Download size={15} />
          <span>Export Audit Log</span>
        </button>
      </div>

      {errorMessage && (
        <div
          style={{
            padding: '12px 16px',
            borderRadius: '10px',
            backgroundColor: 'rgba(239, 68, 68, 0.1)',
            border: '1px solid rgba(239, 68, 68, 0.3)',
            color: '#EF4444',
            fontSize: '0.85rem',
            fontWeight: 600,
            marginBottom: '20px',
          }}
        >
          {errorMessage}
        </div>
      )}

      {/* Filter Toolbar */}
      <div
        className="authq-card"
        style={{
          backgroundColor: 'var(--bg-card)',
          borderRadius: '14px',
          border: '1px solid var(--border-card)',
          padding: '16px 20px',
          marginBottom: '20px',
          display: 'flex',
          flexDirection: 'column',
          gap: '14px',
        }}
      >
        {/* Search bar */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
          <div style={{ position: 'relative', flex: 1, minWidth: '240px' }}>
            <Search
              size={17}
              style={{ position: 'absolute', left: '12px', top: '11px', color: 'var(--text-navy-subtle)' }}
            />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Filter by filename, keyword, or result..."
              className="authq-input"
              style={{ paddingLeft: '38px', paddingRight: '12px' }}
            />
          </div>
        </div>

        {/* Category Pills */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px', flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.74rem', fontWeight: 700, color: 'var(--text-navy-muted)' }}>
              TYPE:
            </span>
            {filterTypes.map((t) => (
              <button
                key={t}
                onClick={() => setSelectedType(t)}
                style={{
                  fontSize: '0.76rem',
                  fontWeight: selectedType === t ? 700 : 500,
                  padding: '4px 10px',
                  borderRadius: '6px',
                  backgroundColor: selectedType === t ? 'var(--blue-primary)' : 'var(--bg-pill)',
                  color: selectedType === t ? '#FFFFFF' : 'var(--text-navy-body)',
                  transition: 'all var(--transition-fast)',
                }}
              >
                {t}
              </button>
            ))}
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.74rem', fontWeight: 700, color: 'var(--text-navy-muted)' }}>
              VERDICT:
            </span>
            {filterVerdicts.map((v) => (
              <button
                key={v}
                onClick={() => setSelectedVerdict(v)}
                style={{
                  fontSize: '0.76rem',
                  fontWeight: selectedVerdict === v ? 700 : 500,
                  padding: '4px 10px',
                  borderRadius: '6px',
                  backgroundColor: selectedVerdict === v ? 'var(--blue-primary)' : 'var(--bg-pill)',
                  color: selectedVerdict === v ? '#FFFFFF' : 'var(--text-navy-body)',
                  transition: 'all var(--transition-fast)',
                }}
              >
                {v}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Table Card */}
      <div
        className="authq-card"
        style={{
          backgroundColor: 'var(--bg-card)',
          borderRadius: '16px',
          border: '1px solid var(--border-card)',
          overflow: 'hidden',
        }}
      >
        <div className="authq-table-container">
          <table className="authq-table">
            <thead>
              <tr>
                <th>File / Asset Name</th>
                <th>Modality</th>
                <th>Detection Verdict</th>
                <th>Confidence</th>
                <th>Timestamp</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredItems.length === 0 ? (
                <tr>
                  <td colSpan={6} style={{ textAlign: 'center', padding: '36px', color: 'var(--text-navy-muted)' }}>
                    {loading ? 'Loading analysis history...' : 'No analysis records found in your account.'}
                  </td>
                </tr>
              ) : (
                filteredItems.map((item) => (
                  <tr key={item.id} onClick={() => setActiveItem(item)} style={{ cursor: 'pointer' }}>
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
                          <div style={{ fontWeight: 600, fontSize: '0.88rem', color: 'var(--text-navy-main)' }}>
                            {item.fileName}
                          </div>
                          <div style={{ fontSize: '0.72rem', color: 'var(--text-navy-subtle)' }}>
                            {item.size || 'Scan'} • ID: {item.analysisId || item.id}
                          </div>
                        </div>
                      </div>
                    </td>

                    <td>
                      <span style={{ fontWeight: 600, fontSize: '0.82rem', color: 'var(--text-navy-muted)' }}>
                        {item.type}
                      </span>
                    </td>

                    <td>{getVerdictBadge(item.result)}</td>

                    <td>
                      <span
                        className={`score-pill ${
                          item.result === 'REAL / AUTHENTIC' || item.result === 'Authentic'
                            ? 'score-pill-safe'
                            : item.score >= 85
                            ? 'score-pill-high'
                            : 'score-pill-mid'
                        }`}
                      >
                        {item.score}%
                      </span>
                    </td>

                    <td>
                      <div style={{ fontSize: '0.8rem', color: 'var(--text-navy-main)', fontWeight: 500 }}>
                        {item.timestamp || item.timeAgo}
                      </div>
                    </td>

                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            setActiveItem(item);
                          }}
                          className="btn-outline-blue"
                          style={{ padding: '5px 10px', fontSize: '0.78rem', borderRadius: '6px' }}
                        >
                          Inspect
                        </button>
                        <button
                          onClick={(e) => handleDelete(item.id, e)}
                          title="Delete record"
                          style={{
                            padding: '6px',
                            borderRadius: '6px',
                            backgroundColor: 'rgba(239, 68, 68, 0.1)',
                            color: '#EF4444',
                            border: 'none',
                            cursor: 'pointer',
                          }}
                        >
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Details Modal */}
      {activeItem && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(11, 27, 61, 0.65)',
            backdropFilter: 'blur(4px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
            padding: '16px',
          }}
          onClick={() => setActiveItem(null)}
        >
          <div
            className="authq-card"
            style={{
              width: '100%',
              maxWidth: '560px',
              backgroundColor: 'var(--bg-card)',
              borderRadius: '18px',
              padding: '28px',
              boxShadow: 'var(--shadow-floating)',
              position: 'relative',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '18px' }}>
              <div>
                <span style={{ fontSize: '0.72rem', fontWeight: 700, color: 'var(--blue-primary)', textTransform: 'uppercase' }}>
                  Evidence Forensic Inspector
                </span>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--text-navy-heading)', marginTop: '2px' }}>
                  {activeItem.fileName}
                </h3>
              </div>
              <button
                onClick={() => setActiveItem(null)}
                style={{ color: 'var(--text-navy-muted)', padding: '6px', borderRadius: '6px', background: 'none', border: 'none', cursor: 'pointer' }}
              >
                <X size={20} />
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '20px' }}>
              <div style={{ padding: '12px', borderRadius: '10px', backgroundColor: 'var(--bg-app)' }}>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-navy-muted)' }}>VERDICT</div>
                <div style={{ fontWeight: 700, marginTop: '2px' }}>{activeItem.result}</div>
              </div>
              <div style={{ padding: '12px', borderRadius: '10px', backgroundColor: 'var(--bg-app)' }}>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-navy-muted)' }}>CONFIDENCE SCORE</div>
                <div style={{ fontWeight: 700, marginTop: '2px', color: 'var(--blue-primary)' }}>{activeItem.score}%</div>
              </div>
            </div>

            {activeItem.fileHash && (
              <div style={{ marginBottom: '16px', padding: '10px 12px', borderRadius: '8px', backgroundColor: 'var(--bg-app)', fontSize: '0.76rem' }}>
                <div style={{ color: 'var(--text-navy-muted)', fontWeight: 700, marginBottom: '2px' }}>CRYPTOGRAPHIC SHA-256 HASH</div>
                <div style={{ fontFamily: 'monospace', color: 'var(--blue-primary)', wordBreak: 'break-all' }}>{activeItem.fileHash}</div>
              </div>
            )}

            <div style={{ marginBottom: '20px' }}>
              <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-navy-main)', marginBottom: '8px' }}>
                Forensic Indicators:
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                {activeItem.indicators?.map((ind, idx) => (
                  <div
                    key={idx}
                    style={{
                      padding: '8px 12px',
                      borderRadius: '6px',
                      backgroundColor: 'var(--blue-soft-light)',
                      fontSize: '0.78rem',
                      color: 'var(--text-navy-main)',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px',
                    }}
                  >
                    <span style={{ color: 'var(--blue-primary)', fontWeight: 800 }}>•</span>
                    <span>{ind}</span>
                  </div>
                ))}
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', gap: '10px' }}>
              <button
                type="button"
                onClick={() => handleCreateReport(activeItem)}
                className="btn-outline-blue"
                style={{ padding: '8px 14px', fontSize: '0.82rem', display: 'flex', alignItems: 'center', gap: '6px' }}
              >
                <FileSpreadsheet size={15} />
                <span>Generate Official Report</span>
              </button>

              <button
                onClick={() => setActiveItem(null)}
                className="btn-primary"
                style={{ padding: '8px 18px', fontSize: '0.86rem' }}
              >
                Close Inspector
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

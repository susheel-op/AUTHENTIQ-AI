import React, { useState, useEffect, useRef } from 'react';
import {
  FileSpreadsheet,
  Plus,
  ShieldAlert,
  ShieldCheck,
  Printer,
  Download,
  X,
  Loader2,
  CheckCircle2,
  AlertCircle,
  FileText
} from 'lucide-react';
import { getReports, getRecentAnalyses, createReport } from '../services/api';
import { ForensicReportItem, RecentAnalysisItem } from '../types';
import { exportReportToPDF } from '../utils/pdfGenerator';

export const Reports: React.FC = () => {
  const [reports, setReports] = useState<ForensicReportItem[]>([]);
  const [activeReport, setActiveReport] = useState<ForensicReportItem | null>(null);
  const [isCreatingReport, setIsCreatingReport] = useState(false);
  const [availableAnalyses, setAvailableAnalyses] = useState<RecentAnalysisItem[]>([]);
  const [selectedAnalysisId, setSelectedAnalysisId] = useState('');
  const [newTitle, setNewTitle] = useState('');
  const [isExportingPDF, setIsExportingPDF] = useState(false);
  const [loading, setLoading] = useState(true);
  const [toastMessage, setToastMessage] = useState<{ text: string; type: 'success' | 'error' } | null>(null);

  const reportModalRef = useRef<HTMLDivElement>(null);

  const showToast = (text: string, type: 'success' | 'error') => {
    setToastMessage({ text, type });
    setTimeout(() => {
      setToastMessage(null);
    }, 4000);
  };

  const fetchReportsList = async () => {
    try {
      setLoading(true);
      const data = await getReports();
      setReports(data);
    } catch {
      setReports([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReportsList();
  }, []);

  const handleOpenCreateModal = async () => {
    try {
      const analyses = await getRecentAnalyses();
      setAvailableAnalyses(analyses);
      if (analyses.length > 0) {
        setSelectedAnalysisId(analyses[0].analysisId || analyses[0].id);
      }
      setIsCreatingReport(true);
    } catch {
      showToast('Could not load analysis records.', 'error');
    }
  };

  const handlePrint = () => {
    window.print();
  };

  const handleExportPDF = async (report: ForensicReportItem) => {
    if (isExportingPDF) return;
    setIsExportingPDF(true);
    try {
      await exportReportToPDF(report, reportModalRef.current);
      showToast('PDF exported successfully', 'success');
    } catch (err: any) {
      console.error('PDF Export Error:', err);
      showToast('Unable to generate PDF. Please try again.', 'error');
    } finally {
      setIsExportingPDF(false);
    }
  };

  const handleCreateReportSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedAnalysisId) {
      showToast('Please select an analysis record to certify.', 'error');
      return;
    }
    try {
      const newRep = await createReport(selectedAnalysisId, newTitle.trim() ? newTitle.trim() : undefined);
      setReports([newRep, ...reports.filter((r) => r.id !== newRep.id)]);
      setIsCreatingReport(false);
      setNewTitle('');
      showToast('Forensic report certificate generated successfully', 'success');
    } catch (err: any) {
      showToast(err.message || 'Failed to create report', 'error');
    }
  };

  return (
    <div style={{ maxWidth: '1200px', margin: '0 auto', position: 'relative' }}>
      {/* Toast Notification Banner */}
      {toastMessage && (
        <div
          style={{
            position: 'fixed',
            bottom: '24px',
            right: '24px',
            backgroundColor: toastMessage.type === 'success' ? '#10B981' : '#EF4444',
            color: '#FFFFFF',
            padding: '12px 20px',
            borderRadius: '10px',
            boxShadow: 'var(--shadow-floating)',
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            fontSize: '0.88rem',
            fontWeight: 600,
            zIndex: 9999,
            animation: 'fadeIn 0.2s ease-in-out',
          }}
        >
          {toastMessage.type === 'success' ? (
            <CheckCircle2 size={18} />
          ) : (
            <AlertCircle size={18} />
          )}
          <span>{toastMessage.text}</span>
        </div>
      )}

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
              <FileSpreadsheet size={20} strokeWidth={2.2} />
            </div>
            <h1 style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
              Forensic Reports
            </h1>
          </div>
          <p style={{ fontSize: '0.9rem', color: 'var(--text-navy-muted)' }}>
            Cryptographically traceable forensic certificates backed by genuine SHA-256 file hashes.
          </p>
        </div>

        <button
          type="button"
          onClick={handleOpenCreateModal}
          className="btn-primary"
          style={{ padding: '10px 20px', fontSize: '0.88rem' }}
        >
          <Plus size={16} />
          <span>Generate Forensic Report</span>
        </button>
      </div>

      {/* Reports Grid */}
      {reports.length === 0 ? (
        <div
          className="authq-card"
          style={{
            backgroundColor: 'var(--bg-card)',
            borderRadius: '16px',
            border: '1px solid var(--border-card)',
            padding: '48px 24px',
            textAlign: 'center',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '12px',
          }}
        >
          <FileText size={36} color="var(--blue-primary)" opacity={0.6} />
          <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-navy-heading)' }}>
            {loading ? 'Loading reports...' : 'No forensic certificates generated yet'}
          </h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-navy-muted)', maxWidth: '400px' }}>
            Run an analysis on any image, audio, video, or text snippet, then generate an official verification certificate.
          </p>
          <button
            type="button"
            onClick={handleOpenCreateModal}
            className="btn-outline-blue"
            style={{ padding: '8px 18px', fontSize: '0.84rem', marginTop: '8px' }}
          >
            Create from Recent Analysis
          </button>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(340px, 1fr))', gap: '20px' }}>
          {reports.map((rep) => (
            <div
              key={rep.id}
              className="authq-card authq-card-interactive"
              style={{
                backgroundColor: 'var(--bg-card)',
                borderRadius: '16px',
                border: '1px solid var(--border-card)',
                padding: '24px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                cursor: 'pointer',
              }}
              onClick={() => setActiveReport(rep)}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
                  <span
                    style={{
                      fontFamily: 'monospace',
                      fontSize: '0.74rem',
                      fontWeight: 700,
                      color: 'var(--blue-primary)',
                      backgroundColor: 'var(--blue-soft-light)',
                      padding: '2px 8px',
                      borderRadius: '6px',
                    }}
                  >
                    {rep.reportNumber}
                  </span>
                  <span
                    style={{
                      fontSize: '0.68rem',
                      fontWeight: 700,
                      color: '#16A34A',
                      backgroundColor: 'var(--status-authentic-bg)',
                      padding: '2px 8px',
                      borderRadius: '10px',
                    }}
                  >
                    {rep.status}
                  </span>
                </div>

                <h3
                  style={{
                    fontSize: '1.05rem',
                    fontWeight: 700,
                    color: 'var(--text-navy-main)',
                    marginBottom: '8px',
                    lineHeight: 1.35,
                  }}
                >
                  {rep.title}
                </h3>

                <div style={{ fontSize: '0.78rem', color: 'var(--text-navy-muted)', marginBottom: '14px' }}>
                  Evidence: <strong>{rep.targetFile}</strong>
                </div>

                <div
                  style={{
                    padding: '10px 12px',
                    borderRadius: '8px',
                    backgroundColor: rep.verdict === 'Authentic' || rep.verdict === 'REAL / AUTHENTIC' ? 'var(--status-authentic-bg)' : 'var(--status-ai-bg)',
                    border: `1px solid ${rep.verdict === 'Authentic' || rep.verdict === 'REAL / AUTHENTIC' ? 'var(--status-authentic-border)' : 'var(--status-ai-border)'}`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    marginBottom: '16px',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    {rep.verdict === 'Authentic' || rep.verdict === 'REAL / AUTHENTIC' ? (
                      <ShieldCheck size={16} color="#16A34A" />
                    ) : (
                      <ShieldAlert size={16} color="#DC2626" />
                    )}
                    <span style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-navy-main)' }}>
                      {rep.verdict}
                    </span>
                  </div>
                  <span style={{ fontSize: '0.84rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
                    {rep.confidenceScore}%
                  </span>
                </div>
              </div>

              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  paddingTop: '14px',
                  borderTop: '1px solid var(--border-subtle)',
                  fontSize: '0.74rem',
                  color: 'var(--text-navy-subtle)',
                }}
              >
                <span>{rep.generatedDate}</span>
                <span style={{ color: 'var(--blue-primary)', fontWeight: 600 }}>View Certificate →</span>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Report Details Modal */}
      {activeReport && (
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
          onClick={() => setActiveReport(null)}
        >
          <div
            ref={reportModalRef}
            className="authq-card"
            style={{
              width: '100%',
              maxWidth: '640px',
              backgroundColor: 'var(--bg-card)',
              borderRadius: '20px',
              padding: '32px',
              boxShadow: 'var(--shadow-floating)',
              position: 'relative',
              maxHeight: '90vh',
              overflowY: 'auto',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '20px' }}>
              <div>
                <span style={{ fontSize: '0.72rem', fontWeight: 700, color: 'var(--blue-primary)', textTransform: 'uppercase' }}>
                  Forensic Certificate of Analysis
                </span>
                <h2 style={{ fontSize: '1.3rem', fontWeight: 800, color: 'var(--text-navy-heading)', marginTop: '4px' }}>
                  {activeReport.title}
                </h2>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-navy-muted)', marginTop: '2px' }}>
                  Report Number: {activeReport.reportNumber}
                </div>
              </div>
              <button
                type="button"
                onClick={() => setActiveReport(null)}
                style={{ color: 'var(--text-navy-muted)', padding: '6px', borderRadius: '6px', background: 'none', border: 'none', cursor: 'pointer' }}
              >
                <X size={20} />
              </button>
            </div>

            {/* Certificate Box */}
            <div
              style={{
                border: '1px solid var(--border-light)',
                borderRadius: '12px',
                padding: '20px',
                backgroundColor: 'var(--bg-card-subtle)',
                marginBottom: '20px',
              }}
            >
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px', marginBottom: '16px' }}>
                <div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-navy-subtle)', fontWeight: 700 }}>EVIDENCE FILE</div>
                  <div style={{ fontSize: '0.86rem', fontWeight: 600, color: 'var(--text-navy-main)' }}>{activeReport.targetFile}</div>
                </div>
                <div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-navy-subtle)', fontWeight: 700 }}>EVALUATION DATE</div>
                  <div style={{ fontSize: '0.86rem', fontWeight: 600, color: 'var(--text-navy-main)' }}>{activeReport.generatedDate}</div>
                </div>
                <div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-navy-subtle)', fontWeight: 700 }}>ANALYSIS VERDICT</div>
                  <div style={{ fontSize: '0.86rem', fontWeight: 700, color: activeReport.verdict === 'Authentic' || activeReport.verdict === 'REAL / AUTHENTIC' ? '#16A34A' : '#DC2626' }}>
                    {activeReport.verdict} ({activeReport.confidenceScore}%)
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-navy-subtle)', fontWeight: 700 }}>CERTIFIED BY</div>
                  <div style={{ fontSize: '0.86rem', fontWeight: 600, color: 'var(--text-navy-main)' }}>{activeReport.analyst}</div>
                </div>
              </div>

              <div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-navy-subtle)', fontWeight: 700, marginBottom: '4px' }}>
                  SHA-256 DIGITAL EVIDENCE CHECKSUM
                </div>
                <div
                  style={{
                    fontFamily: 'monospace',
                    fontSize: '0.72rem',
                    backgroundColor: 'var(--bg-input)',
                    padding: '8px 10px',
                    borderRadius: '6px',
                    border: '1px solid var(--border-subtle)',
                    wordBreak: 'break-all',
                    color: 'var(--text-navy-muted)',
                  }}
                >
                  {activeReport.fileHash}
                </div>
              </div>
            </div>

            {/* Modal Actions */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px', flexWrap: 'wrap' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <button
                  type="button"
                  disabled={isExportingPDF}
                  onClick={() => handleExportPDF(activeReport)}
                  className="btn-primary"
                  style={{ fontSize: '0.84rem', padding: '8px 16px' }}
                >
                  {isExportingPDF ? (
                    <>
                      <Loader2 size={15} className="animate-spin" />
                      <span>Generating PDF...</span>
                    </>
                  ) : (
                    <>
                      <Download size={15} />
                      <span>Export PDF</span>
                    </>
                  )}
                </button>

                <button
                  type="button"
                  onClick={handlePrint}
                  className="btn-secondary"
                  style={{ fontSize: '0.84rem', padding: '8px 16px' }}
                >
                  <Printer size={15} />
                  <span>Print</span>
                </button>
              </div>

              <button
                type="button"
                onClick={() => setActiveReport(null)}
                className="btn-secondary"
                style={{ padding: '8px 18px', fontSize: '0.86rem' }}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Generate Report Modal */}
      {isCreatingReport && (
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
          onClick={() => setIsCreatingReport(false)}
        >
          <form
            onSubmit={handleCreateReportSubmit}
            className="authq-card"
            style={{
              width: '100%',
              maxWidth: '480px',
              backgroundColor: 'var(--bg-card)',
              borderRadius: '20px',
              padding: '28px',
              boxShadow: 'var(--shadow-floating)',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--text-navy-heading)' }}>
                Generate Forensic Certificate
              </h3>
              <button
                type="button"
                onClick={() => setIsCreatingReport(false)}
                style={{ color: 'var(--text-navy-muted)', background: 'none', border: 'none', cursor: 'pointer' }}
              >
                <X size={20} />
              </button>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', marginBottom: '24px' }}>
              <div className="authq-input-group">
                <label className="authq-label">Select Analysis Record to Certify</label>
                {availableAnalyses.length === 0 ? (
                  <div style={{ fontSize: '0.8rem', color: '#EF4444' }}>
                    No completed analyses found. Please run a scan first.
                  </div>
                ) : (
                  <select
                    value={selectedAnalysisId}
                    onChange={(e) => setSelectedAnalysisId(e.target.value)}
                    className="authq-input"
                    style={{ paddingLeft: '14px' }}
                  >
                    {availableAnalyses.map((a) => (
                      <option key={a.id} value={a.analysisId || a.id}>
                        {a.fileName} ({a.type} • {a.result} • {a.score}%)
                      </option>
                    ))}
                  </select>
                )}
              </div>

              <div className="authq-input-group">
                <label className="authq-label">Certificate Title (Optional)</label>
                <input
                  type="text"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  placeholder="e.g. Official Forensics Certificate — Evidence Analysis"
                  className="authq-input"
                  style={{ paddingLeft: '14px' }}
                />
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
              <button
                type="button"
                onClick={() => setIsCreatingReport(false)}
                className="btn-secondary"
                style={{ padding: '8px 16px', fontSize: '0.86rem' }}
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={availableAnalyses.length === 0}
                className="btn-primary"
                style={{ padding: '8px 20px', fontSize: '0.86rem' }}
              >
                Create Certificate
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};

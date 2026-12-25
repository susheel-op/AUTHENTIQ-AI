import React, { useState, useEffect } from 'react';
import {
  Sparkles,
  FolderOpen,
  Image as ImageIcon,
  Mic,
  Video,
  FileText,
  CheckCircle2,
  AlertCircle,
  Loader2,
  ChevronDown,
  ChevronUp,
  FileDown
} from 'lucide-react';
import { DemoSampleItem } from '../types';
import { getDemoSamples, fetchDemoSampleFile } from '../services/api';

interface DemoSampleSelectorProps {
  modality: 'image' | 'audio' | 'video' | 'text' | 'all';
  onSelectFile?: (file: File, sample: DemoSampleItem) => void;
  onSelectText?: (text: string, sample: DemoSampleItem) => void;
  className?: string;
  defaultExpanded?: boolean;
}

export const DemoSampleSelector: React.FC<DemoSampleSelectorProps> = ({
  modality,
  onSelectFile,
  onSelectText,
  className = '',
  defaultExpanded = true,
}) => {
  const [samples, setSamples] = useState<DemoSampleItem[]>([]);
  const [loadingSamples, setLoadingSamples] = useState<boolean>(true);
  const [activeTab, setActiveTab] = useState<string>(modality === 'all' ? 'all' : modality);
  const [loadingSampleId, setLoadingSampleId] = useState<string | null>(null);
  const [selectedSampleId, setSelectedSampleId] = useState<string | null>(null);
  const [errorNotice, setErrorNotice] = useState<string | null>(null);
  const [isExpanded, setIsExpanded] = useState<boolean>(defaultExpanded);

  useEffect(() => {
    let isMounted = true;
    async function loadMetadata() {
      try {
        setLoadingSamples(true);
        const data = await getDemoSamples();
        if (isMounted) {
          setSamples(data);
        }
      } catch (err: any) {
        console.warn('[DemoSamples] Could not load metadata from backend:', err);
        // Fallback default list if backend endpoint is unavailable
        if (isMounted) {
          setSamples([]);
        }
      } finally {
        if (isMounted) {
          setLoadingSamples(false);
        }
      }
    }
    loadMetadata();
    return () => {
      isMounted = false;
    };
  }, []);

  const filteredSamples = samples.filter((s) => {
    const mod = s.modality === 'images' ? 'image' : s.modality;
    if (modality !== 'all') {
      const targetMod = (modality as string) === 'images' ? 'image' : modality;
      return mod === targetMod;
    }
    if (activeTab === 'all') return true;
    const tabMod = activeTab === 'images' ? 'image' : activeTab;
    return mod === tabMod;
  });

  const handleSelectSample = async (sample: DemoSampleItem) => {
    try {
      setLoadingSampleId(sample.id);
      setErrorNotice(null);

      const result = await fetchDemoSampleFile(sample);
      setSelectedSampleId(sample.id);

      if (sample.modality === 'text') {
        if (onSelectText && typeof result === 'string') {
          onSelectText(result, sample);
        }
      } else {
        if (onSelectFile && result instanceof File) {
          onSelectFile(result, sample);
        }
      }
    } catch (err: any) {
      console.error('[DemoSamples] Selection error:', err);
      setErrorNotice('Demo sample not available.');
    } finally {
      setLoadingSampleId(null);
    }
  };

  const getModalityIcon = (mod: string) => {
    const m = mod === 'images' ? 'image' : mod;
    switch (m) {
      case 'image':
        return <ImageIcon size={15} />;
      case 'audio':
        return <Mic size={15} />;
      case 'video':
        return <Video size={15} />;
      case 'text':
        return <FileText size={15} />;
      default:
        return <Sparkles size={15} />;
    }
  };

  return (
    <div
      className={`authq-card ${className}`}
      style={{
        backgroundColor: 'var(--bg-card)',
        borderRadius: '16px',
        border: '1px solid var(--border-light)',
        padding: '16px 20px',
        marginBottom: '20px',
        boxShadow: 'var(--shadow-card)',
      }}
    >
      {/* Header Toggle */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          cursor: 'pointer',
          userSelect: 'none',
        }}
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div
            style={{
              width: '32px',
              height: '32px',
              borderRadius: '8px',
              backgroundColor: 'var(--blue-soft-light)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--blue-primary)',
            }}
          >
            <FolderOpen size={17} />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontSize: '0.94rem', fontWeight: 700, color: 'var(--text-navy-heading)' }}>
                Demo Sample Library
              </span>
              <span
                style={{
                  fontSize: '0.68rem',
                  fontWeight: 700,
                  padding: '2px 8px',
                  borderRadius: '12px',
                  backgroundColor: 'var(--blue-soft-light)',
                  color: 'var(--blue-primary)',
                }}
              >
                {filteredSamples.length} Samples
              </span>
            </div>
            <div style={{ fontSize: '0.76rem', color: 'var(--text-navy-muted)', marginTop: '2px' }}>
              Test live AI forensics using real & synthetic demonstration files.
            </div>
          </div>
        </div>

        <button
          type="button"
          style={{
            background: 'none',
            border: 'none',
            color: 'var(--text-navy-subtle)',
            cursor: 'pointer',
            padding: '4px',
            display: 'flex',
            alignItems: 'center',
          }}
          aria-label={isExpanded ? 'Collapse samples' : 'Expand samples'}
        >
          {isExpanded ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
        </button>
      </div>

      {/* Expanded Content */}
      {isExpanded && (
        <div style={{ marginTop: '16px', borderTop: '1px solid var(--border-subtle)', paddingTop: '14px' }}>
          {/* Multimodal Filter Tabs */}
          {modality === 'all' && (
            <div style={{ display: 'flex', gap: '8px', marginBottom: '14px', flexWrap: 'wrap' }}>
              {['all', 'image', 'audio', 'video', 'text'].map((tab) => (
                <button
                  key={tab}
                  type="button"
                  onClick={() => setActiveTab(tab)}
                  style={{
                    padding: '5px 12px',
                    borderRadius: '8px',
                    fontSize: '0.78rem',
                    fontWeight: 600,
                    textTransform: 'capitalize',
                    border: '1px solid',
                    cursor: 'pointer',
                    transition: 'all var(--transition-fast)',
                    backgroundColor: activeTab === tab ? 'var(--blue-primary)' : 'var(--bg-card)',
                    color: activeTab === tab ? '#FFFFFF' : 'var(--text-navy-muted)',
                    borderColor: activeTab === tab ? 'var(--blue-primary)' : 'var(--border-light)',
                  }}
                >
                  {tab === 'all' ? 'All Samples' : tab}
                </button>
              ))}
            </div>
          )}

          {/* Error notice if triggered */}
          {errorNotice && (
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '10px 14px',
                borderRadius: '8px',
                backgroundColor: 'rgba(239, 68, 68, 0.1)',
                border: '1px solid rgba(239, 68, 68, 0.25)',
                color: '#EF4444',
                fontSize: '0.8rem',
                fontWeight: 600,
                marginBottom: '12px',
              }}
            >
              <AlertCircle size={15} />
              <span>{errorNotice}</span>
            </div>
          )}

          {/* Loading Indicator */}
          {loadingSamples ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '16px 0', color: 'var(--text-navy-muted)', fontSize: '0.84rem' }}>
              <Loader2 size={16} className="animate-spin" />
              <span>Loading demo sample library...</span>
            </div>
          ) : filteredSamples.length === 0 ? (
            <div style={{ padding: '12px', textAlign: 'center', color: 'var(--text-navy-muted)', fontSize: '0.82rem' }}>
              No demo samples configured for this modality. Place files into <code>demo_samples/{modality}/</code> to populate.
            </div>
          ) : (
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))',
                gap: '10px',
              }}
            >
              {filteredSamples.map((s) => {
                const isSelected = selectedSampleId === s.id;
                const isLoadingThis = loadingSampleId === s.id;
                const isReal = s.label.toLowerCase() === 'real';

                return (
                  <div
                    key={s.id}
                    onClick={() => !isLoadingThis && handleSelectSample(s)}
                    style={{
                      padding: '10px 12px',
                      borderRadius: '10px',
                      border: '1px solid',
                      borderColor: isSelected
                        ? 'var(--blue-primary)'
                        : 'var(--border-light)',
                      backgroundColor: isSelected
                        ? 'var(--blue-soft-light)'
                        : 'var(--bg-card-subtle)',
                      cursor: isLoadingThis ? 'wait' : 'pointer',
                      transition: 'all var(--transition-fast)',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '6px',
                    }}
                    onMouseEnter={(e) => {
                      if (!isSelected) e.currentTarget.style.borderColor = 'var(--blue-soft-border)';
                    }}
                    onMouseLeave={(e) => {
                      if (!isSelected) e.currentTarget.style.borderColor = 'var(--border-light)';
                    }}
                  >
                    {/* Top Row: Icon + Label Badge */}
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: 'var(--text-navy-muted)', fontSize: '0.74rem', fontWeight: 600 }}>
                        {getModalityIcon(s.modality)}
                        <span style={{ textTransform: 'capitalize' }}>{s.modality === 'images' ? 'Image' : s.modality}</span>
                      </div>

                      {/* Reference Badge (Purely educational reference label) */}
                      <span
                        style={{
                          fontSize: '0.64rem',
                          fontWeight: 700,
                          padding: '2px 6px',
                          borderRadius: '6px',
                          letterSpacing: '0.02em',
                          backgroundColor: isReal ? 'rgba(16, 185, 129, 0.12)' : 'rgba(239, 68, 68, 0.12)',
                          color: isReal ? '#10B981' : '#EF4444',
                          border: `1px solid ${isReal ? 'rgba(16, 185, 129, 0.25)' : 'rgba(239, 68, 68, 0.25)'}`,
                        }}
                        title="Reference label for demo purposes only. Model evaluates authentic signals independently."
                      >
                        {isReal ? 'REAL SAMPLE' : 'FAKE SAMPLE'}
                      </span>
                    </div>

                    {/* Title / Filename */}
                    <div style={{ fontSize: '0.84rem', fontWeight: 700, color: 'var(--text-navy-heading)', lineHeight: 1.2 }}>
                      {s.title || s.filename}
                    </div>

                    {/* Description */}
                    {s.description && (
                      <div style={{ fontSize: '0.72rem', color: 'var(--text-navy-muted)', lineHeight: 1.3 }}>
                        {s.description}
                      </div>
                    )}

                    {/* Bottom Action Button */}
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', marginTop: '4px' }}>
                      <button
                        type="button"
                        disabled={isLoadingThis}
                        style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '5px',
                          padding: '4px 10px',
                          borderRadius: '6px',
                          fontSize: '0.72rem',
                          fontWeight: 600,
                          backgroundColor: isSelected ? 'var(--blue-primary)' : 'var(--bg-card)',
                          color: isSelected ? '#FFFFFF' : 'var(--blue-primary)',
                          border: `1px solid ${isSelected ? 'var(--blue-primary)' : 'var(--border-light)'}`,
                          cursor: isLoadingThis ? 'wait' : 'pointer',
                        }}
                      >
                        {isLoadingThis ? (
                          <>
                            <Loader2 size={12} className="animate-spin" />
                            <span>Loading...</span>
                          </>
                        ) : isSelected ? (
                          <>
                            <CheckCircle2 size={12} />
                            <span>Loaded</span>
                          </>
                        ) : (
                          <>
                            <FileDown size={12} />
                            <span>Use Sample</span>
                          </>
                        )}
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

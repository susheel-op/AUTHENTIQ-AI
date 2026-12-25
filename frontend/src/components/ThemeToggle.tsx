import React from 'react';
import { Sun, Moon } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

interface ThemeToggleProps {
  className?: string;
  showLabel?: boolean;
}

export const ThemeToggle: React.FC<ThemeToggleProps> = ({ className = '', showLabel = false }) => {
  const { theme, toggleTheme } = useTheme();
  const isDark = theme === 'dark';

  return (
    <button
      type="button"
      onClick={toggleTheme}
      className={`authq-theme-toggle ${className}`}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '8px',
        width: showLabel ? 'auto' : '38px',
        height: '38px',
        padding: showLabel ? '0 14px' : '0',
        borderRadius: '10px',
        backgroundColor: 'var(--bg-card)',
        border: '1px solid var(--border-light)',
        color: isDark ? '#FBBF24' : '#64748B',
        boxShadow: 'var(--shadow-subtle)',
        cursor: 'pointer',
        transition: 'all var(--transition-fast)',
      }}
      title={isDark ? 'Switch to Light theme' : 'Switch to Dark theme'}
      aria-label={isDark ? 'Switch to Light theme' : 'Switch to Dark theme'}
      onMouseEnter={(e) => {
        e.currentTarget.style.backgroundColor = 'var(--blue-soft-light)';
        e.currentTarget.style.borderColor = 'var(--blue-soft-border)';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.backgroundColor = 'var(--bg-card)';
        e.currentTarget.style.borderColor = 'var(--border-light)';
      }}
    >
      {isDark ? (
        <Sun size={18} strokeWidth={2.2} style={{ color: '#FBBF24' }} />
      ) : (
        <Moon size={18} strokeWidth={2.2} style={{ color: '#475569' }} />
      )}
      {showLabel && (
        <span style={{ fontSize: '0.82rem', fontWeight: 600, color: 'var(--text-navy-main)' }}>
          {isDark ? 'Light' : 'Dark'}
        </span>
      )}
    </button>
  );
};

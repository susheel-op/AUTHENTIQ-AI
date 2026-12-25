import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useGoogleLogin } from '@react-oauth/google';
import { Mail, Lock, Eye, EyeOff, ArrowRight, Shield, User as UserIcon, Zap, AlertCircle } from 'lucide-react';
import { Logo } from '../components/Logo';
import { ThemeToggle } from '../components/ThemeToggle';
import { useAuth } from '../context/AuthContext';
import { isFirebaseConfigured, signInWithGooglePopup } from '../services/firebase';

export const Login: React.FC = () => {
  const navigate = useNavigate();
  const { login, register, demoLogin, googleLogin, isAuthenticated } = useAuth();

  const [isRegisterMode, setIsRegisterMode] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);
  const [authNotice, setAuthNotice] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  // If already authenticated, automatically redirect to dashboard
  useEffect(() => {
    if (isAuthenticated) {
      navigate('/dashboard', { replace: true });
    }
  }, [isAuthenticated, navigate]);

  const googleClientId = import.meta.env.VITE_GOOGLE_CLIENT_ID || '';
  const isGoogleConfigured = !!googleClientId && googleClientId.trim() !== '' && !googleClientId.startsWith('unconfigured');

  const handleDemoAccess = async () => {
    try {
      setLoading(true);
      setAuthNotice(null);
      await demoLogin();
      navigate('/dashboard');
    } catch (err: any) {
      console.error('[AUTH] Demo login error:', err);
      setAuthNotice(err.message || 'Demo authentication failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleFillDemoCredentials = () => {
    setEmail('demo@authentiq.ai');
    setPassword('demo123456');
    setAuthNotice(null);
  };

  const loginWithGoogle = useGoogleLogin({
    flow: 'implicit',
    prompt: 'select_account',
    onSuccess: async (tokenResponse) => {
      try {
        setLoading(true);
        setAuthNotice(null);
        console.log('[AUTH] Google GIS authentication succeeded, token received');
        await googleLogin({ access_token: tokenResponse.access_token });
        console.log('[AUTH] Redirecting to dashboard');
        navigate('/dashboard');
      } catch (err: any) {
        console.error('[AUTH] Google GIS login error:', err);
        const errorMsg = err.message || 'Google authentication could not be verified.';
        setAuthNotice(errorMsg);
      } finally {
        setLoading(false);
      }
    },
    onError: (errorResponse) => {
      setLoading(false);
      if (errorResponse?.error === 'access_denied') {
        setAuthNotice('Google sign-in was cancelled.');
      } else {
        setAuthNotice('Google sign-in failed. Please try again.');
      }
    },
    onNonOAuthError: (nonOAuthError) => {
      setLoading(false);
      if (nonOAuthError?.type === 'popup_closed') {
        setAuthNotice('Google sign-in was cancelled.');
      } else {
        setAuthNotice('Google sign-in popup could not be opened.');
      }
    },
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) return;

    try {
      setLoading(true);
      setAuthNotice(null);

      if (isRegisterMode) {
        await register(email, password, name);
        navigate('/dashboard');
      } else {
        await login(email, password);
        navigate('/dashboard');
      }
    } catch (err: any) {
      console.error('[AUTH] Submit error:', err);
      setAuthNotice(err.message || (isRegisterMode ? 'Registration failed. Please check inputs.' : 'Invalid credentials. Please try again.'));
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleSignIn = async () => {
    if (isFirebaseConfigured) {
      try {
        setLoading(true);
        setAuthNotice(null);
        console.log('[AUTH] Google sign-in started');
        const { idToken } = await signInWithGooglePopup();
        console.log('[AUTH] Google authentication succeeded, verifying with backend...');
        await googleLogin({ credential: idToken });
        console.log('[AUTH] Backend authentication succeeded, redirecting to dashboard');
        navigate('/dashboard');
        return;
      } catch (err: any) {
        console.error('[AUTH] Google sign-in error:', err);
        if (err.code === 'auth/popup-closed-by-user' || err.code === 'auth/cancelled-popup-request') {
          setAuthNotice('Google sign-in was cancelled.');
        } else if (err.message && err.message.includes('Unable to connect')) {
          setAuthNotice('Unable to connect to authentication server. Please ensure the backend is running.');
        } else {
          setAuthNotice(err.message || 'Google authentication could not be verified.');
        }
      } finally {
        setLoading(false);
      }
      return;
    }

    if (isGoogleConfigured) {
      setAuthNotice(null);
      loginWithGoogle();
      return;
    }

    setAuthNotice('Google Sign-In is not configured. Please check your configuration.');
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        width: '100%',
        backgroundColor: 'var(--bg-app)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        position: 'relative',
        overflow: 'hidden',
        padding: '24px 16px',
        transition: 'background-color var(--transition-normal)',
      }}
    >
      {/* Theme toggle in top right of login screen */}
      <div style={{ position: 'absolute', top: '24px', right: '24px', zIndex: 20 }}>
        <ThemeToggle />
      </div>

      {/* Background Soft Blue Gradient Lighting */}
      <div
        style={{
          position: 'absolute',
          top: '-150px',
          left: '50%',
          transform: 'translateX(-50%)',
          width: '800px',
          height: '600px',
          borderRadius: '50%',
          background: 'radial-gradient(ellipse at center, rgba(29, 112, 245, 0.12) 0%, rgba(244, 248, 252, 0) 70%)',
          pointerEvents: 'none',
        }}
      />
      <div
        style={{
          position: 'absolute',
          bottom: '-100px',
          right: '-50px',
          width: '500px',
          height: '500px',
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(6, 182, 212, 0.08) 0%, rgba(244, 248, 252, 0) 70%)',
          pointerEvents: 'none',
        }}
      />

      {/* Decorative Wave Lines (SVG around edges) */}
      <svg
        style={{
          position: 'absolute',
          inset: 0,
          width: '100%',
          height: '100%',
          pointerEvents: 'none',
          opacity: 0.55,
        }}
        viewBox="0 0 1440 900"
        fill="none"
        preserveAspectRatio="none"
      >
        <path
          d="M-100 200 C 300 100, 600 350, 1540 120"
          stroke="rgba(29, 112, 245, 0.12)"
          strokeWidth="1.5"
          strokeDasharray="6 8"
        />
        <path
          d="M-100 450 C 400 300, 900 600, 1540 380"
          stroke="rgba(29, 112, 245, 0.08)"
          strokeWidth="1.5"
        />
        <path
          d="M-100 700 C 500 850, 1000 650, 1540 820"
          stroke="rgba(6, 182, 212, 0.1)"
          strokeWidth="1.5"
        />
      </svg>

      {/* Dot grid patterns in corners */}
      <div
        style={{
          position: 'absolute',
          top: '32px',
          left: '32px',
          width: '120px',
          height: '120px',
          backgroundImage: 'radial-gradient(rgba(29, 112, 245, 0.25) 1.5px, transparent 1.5px)',
          backgroundSize: '16px 16px',
          pointerEvents: 'none',
        }}
      />
      <div
        style={{
          position: 'absolute',
          bottom: '32px',
          right: '32px',
          width: '120px',
          height: '120px',
          backgroundImage: 'radial-gradient(rgba(29, 112, 245, 0.25) 1.5px, transparent 1.5px)',
          backgroundSize: '16px 16px',
          pointerEvents: 'none',
        }}
      />

      {/* Main Authentication Card */}
      <div
        className="authq-card"
        style={{
          width: '100%',
          maxWidth: '540px',
          backgroundColor: 'var(--bg-card)',
          borderRadius: '24px',
          padding: '48px 44px',
          boxShadow: 'var(--shadow-auth-box)',
          border: '1px solid var(--border-card)',
          position: 'relative',
          zIndex: 10,
          boxSizing: 'border-box',
        }}
      >
        {/* Top Logo & Branding */}
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', marginBottom: '32px' }}>
          <Logo size="lg" subtitleText="Multimodal Content Forensics" />
        </div>

        {/* Welcome Text */}
        <div style={{ textAlign: 'center', marginBottom: '24px' }}>
          <h2 style={{ fontSize: '1.65rem', fontWeight: 800, color: 'var(--text-navy-heading)', marginBottom: '8px', letterSpacing: '-0.02em' }}>
            {isRegisterMode ? 'Create an account' : 'Welcome back'}
          </h2>
          <p style={{ fontSize: '0.94rem', color: 'var(--text-navy-muted)', lineHeight: 1.5, maxWidth: '420px', margin: '0 auto' }}>
            {isRegisterMode
              ? 'Register to access authenticated multimodal forensic tools'
              : 'Sign in to continue to your forensic dashboard'}
          </p>
        </div>

        {/* 1-Click Instant Demo Login Button */}
        <button
          type="button"
          onClick={handleDemoAccess}
          disabled={loading}
          style={{
            width: '100%',
            height: '48px',
            padding: '13px 20px',
            borderRadius: '12px',
            background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
            color: '#ffffff',
            fontSize: '0.95rem',
            fontWeight: 700,
            border: 'none',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '9px',
            marginBottom: '16px',
            boxShadow: '0 4px 14px rgba(2, 132, 199, 0.3)',
            cursor: loading ? 'not-allowed' : 'pointer',
            transition: 'transform 0.15s ease, box-shadow 0.15s ease',
          }}
          onMouseOver={(e) => (e.currentTarget.style.transform = 'translateY(-1px)')}
          onMouseOut={(e) => (e.currentTarget.style.transform = 'translateY(0)')}
        >
          <Zap size={19} fill="#ffffff" />
          <span>Instant Demo Access (1-Click)</span>
        </button>

        {/* Auth notice if triggered */}
        {authNotice && (
          <div
            style={{
              padding: '14px 18px',
              borderRadius: '12px',
              backgroundColor: authNotice.includes('Google Sign-In') ? 'rgba(59, 130, 246, 0.08)' : 'rgba(239, 68, 68, 0.1)',
              border: authNotice.includes('Google Sign-In') ? '1px solid rgba(59, 130, 246, 0.3)' : '1px solid rgba(239, 68, 68, 0.3)',
              color: authNotice.includes('Google Sign-In') ? 'var(--text-navy-heading)' : '#EF4444',
              fontSize: '0.88rem',
              fontWeight: 500,
              marginBottom: '18px',
              lineHeight: 1.45,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px', marginBottom: authNotice.includes('Google Sign-In') ? '12px' : '0' }}>
              <AlertCircle size={19} color={authNotice.includes('Google Sign-In') ? '#2563EB' : '#EF4444'} style={{ flexShrink: 0, marginTop: '2px' }} />
              <div>
                <span style={{ fontWeight: 600 }}>{authNotice}</span>
              </div>
            </div>

            {authNotice.includes('Google Sign-In') && (
              <div style={{ display: 'flex', gap: '10px', marginTop: '10px' }}>
                <button
                  type="button"
                  onClick={handleDemoAccess}
                  style={{
                    flex: 1,
                    padding: '8px 12px',
                    borderRadius: '8px',
                    backgroundColor: 'var(--blue-primary)',
                    color: '#ffffff',
                    fontSize: '0.82rem',
                    fontWeight: 600,
                    border: 'none',
                    cursor: 'pointer',
                  }}
                >
                  ⚡ Instant Demo Sign In
                </button>
                <button
                  type="button"
                  onClick={handleFillDemoCredentials}
                  style={{
                    flex: 1,
                    padding: '8px 12px',
                    borderRadius: '8px',
                    backgroundColor: 'transparent',
                    border: '1px solid var(--border-light)',
                    color: 'var(--text-navy-heading)',
                    fontSize: '0.82rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  Fill Credentials
                </button>
              </div>
            )}
          </div>
        )}

        {/* Google Sign In Button */}
        <button
          type="button"
          onClick={handleGoogleSignIn}
          disabled={loading}
          className="btn-secondary"
          style={{
            width: '100%',
            height: '48px',
            padding: '12px 20px',
            borderRadius: '12px',
            border: '1px solid var(--border-light)',
            fontSize: '0.94rem',
            fontWeight: 600,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '12px',
            marginBottom: '18px',
            opacity: loading ? 0.7 : 1,
            cursor: loading ? 'not-allowed' : 'pointer',
          }}
        >
          {/* Official Google 'G' Multi-color SVG */}
          <svg width="20" height="20" viewBox="0 0 24 24">
            <path
              fill="#4285F4"
              d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.66-5.17 3.66-9.17z"
            />
            <path
              fill="#34A853"
              d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.1-6.72-4.93H1.25v3.15C3.26 21.36 7.33 24 12 24z"
            />
            <path
              fill="#FBBC05"
              d="M5.28 14.27c-.25-.72-.38-1.49-.38-2.27s.13-1.55.38-2.27V6.58H1.25C.45 8.18 0 9.98 0 12s.45 3.82 1.25 5.42l4.03-3.15z"
            />
            <path
              fill="#EA4335"
              d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.33 0 3.26 2.64 1.25 6.58l4.03 3.15c.95-2.83 3.6-4.98 6.72-4.98z"
            />
          </svg>
          <span>Continue with Google</span>
        </button>

        {/* Divider: or */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '14px',
            margin: '22px 0',
          }}
        >
          <div style={{ flex: 1, height: '1px', backgroundColor: 'var(--border-light)' }} />
          <span style={{ fontSize: '0.8rem', color: 'var(--text-navy-subtle)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>
            or with email
          </span>
          <div style={{ flex: 1, height: '1px', backgroundColor: 'var(--border-light)' }} />
        </div>

        {/* Sign In / Register Form */}
        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {isRegisterMode && (
            <div className="authq-input-group" style={{ display: 'flex', flexDirection: 'column', gap: '7px' }}>
              <label className="authq-label" style={{ fontSize: '0.88rem', fontWeight: 700, color: 'var(--text-navy-main)' }}>
                Full Name
              </label>
              <div style={{ position: 'relative', display: 'flex', alignItems: 'center', width: '100%' }}>
                <div style={{ position: 'absolute', left: '16px', color: 'var(--text-navy-subtle)', pointerEvents: 'none', display: 'flex', alignItems: 'center' }}>
                  <UserIcon size={19} />
                </div>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Dr. Alex Morgan"
                  className="authq-input"
                  style={{
                    width: '100%',
                    height: '48px',
                    padding: '12px 16px 12px 48px',
                    fontSize: '0.95rem',
                    borderRadius: '12px',
                    boxSizing: 'border-box',
                  }}
                />
              </div>
            </div>
          )}

          {/* Email Field */}
          <div className="authq-input-group" style={{ display: 'flex', flexDirection: 'column', gap: '7px' }}>
            <label className="authq-label" style={{ fontSize: '0.88rem', fontWeight: 700, color: 'var(--text-navy-main)' }}>
              Email address
            </label>
            <div style={{ position: 'relative', display: 'flex', alignItems: 'center', width: '100%' }}>
              <div style={{ position: 'absolute', left: '16px', color: 'var(--text-navy-subtle)', pointerEvents: 'none', display: 'flex', alignItems: 'center' }}>
                <Mail size={19} />
              </div>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@company.com"
                className="authq-input"
                style={{
                  width: '100%',
                  height: '48px',
                  padding: '12px 16px 12px 48px',
                  fontSize: '0.95rem',
                  borderRadius: '12px',
                  boxSizing: 'border-box',
                }}
              />
            </div>
          </div>

          {/* Password Field */}
          <div className="authq-input-group" style={{ display: 'flex', flexDirection: 'column', gap: '7px' }}>
            <label className="authq-label" style={{ fontSize: '0.88rem', fontWeight: 700, color: 'var(--text-navy-main)' }}>
              Password
            </label>
            <div style={{ position: 'relative', display: 'flex', alignItems: 'center', width: '100%' }}>
              <div style={{ position: 'absolute', left: '16px', color: 'var(--text-navy-subtle)', pointerEvents: 'none', display: 'flex', alignItems: 'center' }}>
                <Lock size={19} />
              </div>
              <input
                type={showPassword ? 'text' : 'password'}
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder={isRegisterMode ? 'Minimum 6 characters' : 'Enter your password'}
                className="authq-input"
                style={{
                  width: '100%',
                  height: '48px',
                  padding: '12px 48px 12px 48px',
                  fontSize: '0.95rem',
                  borderRadius: '12px',
                  boxSizing: 'border-box',
                }}
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                style={{
                  position: 'absolute',
                  right: '14px',
                  color: 'var(--text-navy-subtle)',
                  padding: '6px',
                  display: 'flex',
                  alignItems: 'center',
                  background: 'none',
                  border: 'none',
                  cursor: 'pointer',
                }}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff size={19} /> : <Eye size={19} />}
              </button>
            </div>
          </div>

          {!isRegisterMode && (
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                fontSize: '0.88rem',
                marginTop: '2px',
              }}
            >
              <label className="authq-checkbox-label" style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  className="authq-checkbox"
                  style={{ width: '16px', height: '16px', cursor: 'pointer' }}
                />
                <span style={{ color: 'var(--text-navy-main)' }}>Remember me</span>
              </label>

              <button
                type="button"
                onClick={handleFillDemoCredentials}
                style={{
                  fontSize: '0.85rem',
                  fontWeight: 600,
                  color: 'var(--blue-primary)',
                  background: 'none',
                  border: 'none',
                  cursor: 'pointer',
                  padding: 0,
                  textDecoration: 'none',
                }}
              >
                ⚡ Auto-fill demo credentials
              </button>
            </div>
          )}

          {/* Primary Submit Button */}
          <button
            type="submit"
            disabled={loading}
            className="btn-primary"
            style={{
              width: '100%',
              height: '50px',
              padding: '13px 20px',
              fontSize: '1.02rem',
              fontWeight: 700,
              borderRadius: '12px',
              marginTop: '10px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '9px',
              opacity: loading ? 0.7 : 1,
              cursor: loading ? 'not-allowed' : 'pointer',
            }}
          >
            <span>{loading ? 'Authenticating...' : isRegisterMode ? 'Create Account' : 'Sign In'}</span>
            <ArrowRight size={19} />
          </button>
        </form>

        {/* Bottom Link: Toggle Sign In / Register */}
        <div style={{ textAlign: 'center', marginTop: '28px', fontSize: '0.92rem', color: 'var(--text-navy-muted)' }}>
          <span>{isRegisterMode ? 'Already have an account? ' : 'New here? '}</span>
          <button
            type="button"
            onClick={() => {
              setIsRegisterMode(!isRegisterMode);
              setAuthNotice(null);
            }}
            style={{ fontWeight: 700, color: 'var(--blue-primary)', background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}
          >
            {isRegisterMode ? 'Sign In' : 'Create an account'}
          </button>
        </div>
      </div>

      {/* Bottom Page Tagline with Shield */}
      <div
        style={{
          marginTop: '36px',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          fontSize: '0.88rem',
          fontWeight: 600,
          color: 'var(--text-navy-muted)',
          zIndex: 10,
        }}
      >
        <Shield size={18} color="var(--blue-primary)" strokeWidth={2.2} />
        <span>Securing truth in the age of AI.</span>
      </div>
    </div>
  );
};


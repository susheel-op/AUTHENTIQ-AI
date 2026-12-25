import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { UserProfile } from '../types';
import {
  getAuthToken,
  getStoredUser,
  setAuthSession,
  clearAuthSession,
  getMe,
  loginUser,
  registerUser,
  demoLoginUser,
  googleAuth
} from '../services/api';
import { firebaseSignOut } from '../services/firebase';

interface AuthContextType {
  user: UserProfile | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<UserProfile>;
  register: (email: string, password: string, name?: string) => Promise<UserProfile>;
  demoLogin: () => Promise<UserProfile>;
  googleLogin: (payload: { credential?: string; id_token?: string; access_token?: string }) => Promise<UserProfile>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<UserProfile | null>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [token, setToken] = useState<string | null>(() => getAuthToken());
  const [user, setUser] = useState<UserProfile | null>(() => getStoredUser());
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(() => Boolean(getAuthToken()));

  // Initialize session on mount by validating token with backend /auth/me
  useEffect(() => {
    let isMounted = true;

    async function initAuth() {
      const storedToken = getAuthToken();
      if (!storedToken) {
        if (isMounted) {
          setUser(null);
          setToken(null);
          setIsAuthenticated(false);
          setIsLoading(false);
        }
        return;
      }

      try {
        console.log('[AUTH] Validating session with backend /auth/me...');
        const profile = await getMe();
        if (isMounted && profile) {
          setUser(profile);
          setToken(storedToken);
          setIsAuthenticated(true);
          setAuthSession(storedToken, profile);
          console.log(`[AUTH] Session validated for user: ${profile.email}`);
        }
      } catch (err: any) {
        console.warn('[AUTH] Stored session invalid or expired:', err.message);
        if (isMounted) {
          clearAuthSession();
          setUser(null);
          setToken(null);
          setIsAuthenticated(false);
        }
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    }

    initAuth();

    return () => {
      isMounted = false;
    };
  }, []);

  const login = useCallback(async (email: string, password: string): Promise<UserProfile> => {
    console.log('[AUTH] Initiating password login...');
    const res = await loginUser(email, password);
    if (!res || !res.success || !res.token) {
      throw new Error('Authentication failed. No access token returned.');
    }
    const appToken: string = res.token || res.access_token || '';
    setAuthSession(appToken, res.user);
    setToken(appToken);
    setUser(res.user);
    setIsAuthenticated(true);
    console.log(`[AUTH] Successfully logged in as ${res.user.email}`);
    return res.user;
  }, []);

  const register = useCallback(async (email: string, password: string, name?: string): Promise<UserProfile> => {
    console.log('[AUTH] Initiating registration...');
    const res = await registerUser(email, password, name);
    if (!res || !res.success || !res.token) {
      throw new Error('Registration failed. No access token returned.');
    }
    const appToken: string = res.token || res.access_token || '';
    setAuthSession(appToken, res.user);
    setToken(appToken);
    setUser(res.user);
    setIsAuthenticated(true);
    console.log(`[AUTH] Successfully registered as ${res.user.email}`);
    return res.user;
  }, []);

  const demoLogin = useCallback(async (): Promise<UserProfile> => {
    console.log('[AUTH] Initiating instant demo login...');
    const res = await demoLoginUser();
    if (!res || !res.success || !res.token) {
      throw new Error('Demo login failed. No access token returned.');
    }
    const appToken: string = res.token || res.access_token || '';
    setAuthSession(appToken, res.user);
    setToken(appToken);
    setUser(res.user);
    setIsAuthenticated(true);
    console.log(`[AUTH] Successfully logged in as demo user: ${res.user.email}`);
    return res.user;
  }, []);

  const googleLogin = useCallback(async (payload: { credential?: string; id_token?: string; access_token?: string }): Promise<UserProfile> => {
    console.log('[AUTH] Sending Google token to backend for cryptographic verification...');
    const res = await googleAuth(payload);
    if (!res || !res.success || !res.token) {
      throw new Error('Google authentication verification failed.');
    }
    const appToken: string = res.token || res.access_token || '';
    setAuthSession(appToken, res.user);
    setToken(appToken);
    setUser(res.user);
    setIsAuthenticated(true);
    console.log(`[AUTH] Backend authentication succeeded. Session stored for Google user: ${res.user.email}`);
    return res.user;
  }, []);

  const logout = useCallback(async (): Promise<void> => {
    console.log('[AUTH] Signing out user...');
    try {
      await firebaseSignOut();
    } catch (e) {
      // Ignore Firebase signOut error on frontend cleanup
    }
    clearAuthSession();
    setUser(null);
    setToken(null);
    setIsAuthenticated(false);
    console.log('[AUTH] Authentication state cleared.');
  }, []);

  const refreshUser = useCallback(async (): Promise<UserProfile | null> => {
    const currentToken = getAuthToken();
    if (!currentToken) return null;
    try {
      const profile = await getMe();
      setUser(profile);
      setAuthSession(currentToken, profile);
      return profile;
    } catch (err) {
      console.warn('[AUTH] Failed to refresh user profile:', err);
      return null;
    }
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated,
        isLoading,
        login,
        register,
        demoLogin,
        googleLogin,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

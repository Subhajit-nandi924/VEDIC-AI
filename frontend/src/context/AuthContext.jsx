import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { apiFetch, clearStoredTokens, getStoredTokens, setStoredTokens } from '../services/api';
import { useTheme } from './ThemeContext';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const themeCtx = useTheme();

  const applyUserTheme = useCallback(
    (u) => {
      if (u?.profile?.theme && themeCtx?.setTheme) {
        themeCtx.setTheme(u.profile.theme);
      }
    },
    [themeCtx]
  );

  const loadUser = useCallback(async () => {
    const { accessToken } = getStoredTokens();
    if (!accessToken) {
      setLoading(false);
      return;
    }
    try {
      const data = await apiFetch('/api/auth/me');
      setUser(data.user);
      applyUserTheme(data.user);
    } catch {
      clearStoredTokens();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, [applyUserTheme]);

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  const register = async (payload) => {
    const data = await apiFetch('/api/auth/register', { method: 'POST', body: payload, skipAuth: true });
    setStoredTokens(data.access_token, data.refresh_token);
    setUser(data.user);
    applyUserTheme(data.user);
    return data.user;
  };

  const login = async (payload) => {
    const data = await apiFetch('/api/auth/login', { method: 'POST', body: payload, skipAuth: true });
    setStoredTokens(data.access_token, data.refresh_token);
    setUser(data.user);
    applyUserTheme(data.user);
    return data.user;
  };

  const googleLogin = async (idToken) => {
    const data = await apiFetch('/api/auth/google', { method: 'POST', body: { id_token: idToken }, skipAuth: true });
    setStoredTokens(data.access_token, data.refresh_token);
    setUser(data.user);
    applyUserTheme(data.user);
    return data.user;
  };

  const logout = async () => {
    try {
      await apiFetch('/api/auth/logout', { method: 'POST' });
    } catch {
      // clear locally regardless
    }
    clearStoredTokens();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, setUser, loading, refreshUser: loadUser, register, login, googleLogin, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}

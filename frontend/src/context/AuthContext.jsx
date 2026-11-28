import React, { createContext, useContext, useState, useEffect } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('insightai_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState(() => localStorage.getItem('insightai_token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const initAuth = async () => {
      const storedToken = localStorage.getItem('insightai_token');
      if (storedToken) {
        try {
          const res = await authAPI.getMe();
          setUser(res.data);
          localStorage.setItem('insightai_user', JSON.stringify(res.data));
        } catch (err) {
          console.error("Auth check failed:", err);
          logout();
        }
      }
      setLoading(false);
    };
    initAuth();
  }, []);

  const login = async (email, password) => {
    const res = await authAPI.login({ email, password });
    const { access_token, refresh_token, user: loggedUser } = res.data;
    localStorage.setItem('insightai_token', access_token);
    localStorage.setItem('insightai_refresh_token', refresh_token);
    localStorage.setItem('insightai_user', JSON.stringify(loggedUser));
    setToken(access_token);
    setUser(loggedUser);
    return loggedUser;
  };

  const register = async (email, password, fullName, role = 'Customer') => {
    const res = await authAPI.register({ email, password, full_name: fullName, role });
    const { access_token, refresh_token, user: newUser } = res.data;
    localStorage.setItem('insightai_token', access_token);
    localStorage.setItem('insightai_refresh_token', refresh_token);
    localStorage.setItem('insightai_user', JSON.stringify(newUser));
    setToken(access_token);
    setUser(newUser);
    return newUser;
  };

  const logout = () => {
    localStorage.removeItem('insightai_token');
    localStorage.removeItem('insightai_refresh_token');
    localStorage.removeItem('insightai_user');
    setToken(null);
    setUser(null);
  };

  const updateUser = (updated) => {
    setUser(updated);
    localStorage.setItem('insightai_user', JSON.stringify(updated));
  };

  const value = {
    user,
    token,
    loading,
    login,
    register,
    logout,
    updateUser,
    isAuthenticated: !!token && !!user,
    isAdmin: user?.role === 'Admin',
    isAgent: user?.role === 'Support Agent' || user?.role === 'Admin',
    isCustomer: user?.role === 'Customer',
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

import { createContext, useContext, useMemo, useState } from 'react';
import api, { errorMessage } from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem('absa_user');
    return raw ? JSON.parse(raw) : null;
  });

  const persist = (token, usr) => {
    localStorage.setItem('absa_token', token);
    localStorage.setItem('absa_user', JSON.stringify(usr));
    setUser(usr);
  };

  const login = async (email, password) => {
    const { data } = await api.post('/auth/login', { email, password });
    persist(data.access_token, data.user);
    return data.user;
  };

  const register = async (email, password, full_name) => {
    const { data } = await api.post('/auth/register', { email, password, full_name });
    if (data.access_token) persist(data.access_token, data.user);
    return data;
  };

  const logout = () => {
    localStorage.removeItem('absa_token');
    localStorage.removeItem('absa_user');
    setUser(null);
  };

  const value = useMemo(() => ({ user, login, register, logout, errorMessage }), [user]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);

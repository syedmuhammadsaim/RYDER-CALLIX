import { createContext, useContext, useState, useEffect } from "react";
import { api, setToken, clearToken, getToken } from "./api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const t = getToken();
    if (!t) { setLoading(false); return; }
    api.me().then(setUser).catch(() => clearToken()).finally(() => setLoading(false));
  }, []);

  const login = async (email, password) => {
    const r = await api.login({ email, password });
    setToken(r.access_token);
    const u = await api.me();
    setUser(u);
    return u;
  };
  const register = async (email, full_name, password) => {
    const r = await api.register({ email, full_name, password });
    setToken(r.access_token);
    const u = await api.me();
    setUser(u);
    return u;
  };
  const logout = () => { clearToken(); setUser(null); };

  return <AuthContext.Provider value={{ user, loading, login, register, logout }}>{children}</AuthContext.Provider>;
}

export function useAuth() { return useContext(AuthContext); }
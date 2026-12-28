import { createContext, useContext, useEffect, useState } from "react";
import { api, getToken, setToken } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [farmer, setFarmer] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = getToken();
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .getProfile()
      .then((res) => setFarmer(res.farmer))
      .catch(() => {
        setToken("");
        setFarmer(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const login = async (email, password) => {
    const res = await api.login({ email, password });
    setToken(res.token);
    setFarmer(res.farmer);
    return res.farmer;
  };

  const register = async (payload) => {
    const res = await api.register(payload);
    setToken(res.token);
    setFarmer(res.farmer);
    return res.farmer;
  };

  const logout = () => {
    setToken("");
    setFarmer(null);
  };

  const refreshProfile = async () => {
    const res = await api.getProfile();
    setFarmer(res.farmer);
    return res;
  };

  const updateProfile = async (payload) => {
    const res = await api.updateProfile(payload);
    setFarmer(res.farmer);
    return res.farmer;
  };

  return (
    <AuthContext.Provider value={{ farmer, loading, login, register, logout, refreshProfile, updateProfile }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}

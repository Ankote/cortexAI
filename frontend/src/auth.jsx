import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api, getToken, setToken, setUnauthorizedHandler } from "./api";
import { ENDPOINTS } from "./config";

const USER_KEY = "cortexai_user";
const AuthContext = createContext(null);

const displayName = (me) =>
  [me?.first_name, me?.last_name].filter(Boolean).join(" ") || me?.email || "";

export function AuthProvider({ children }) {
  const [token, setTokenState] = useState(getToken());
  const [userLabel, setUserLabel] = useState(localStorage.getItem(USER_KEY) || "");
  const [profile, setProfile] = useState(null);

  const logout = useCallback(() => {
    setToken(null);
    localStorage.removeItem(USER_KEY);
    setTokenState(null);
    setUserLabel("");
  }, []);

  // If the API answers 401 (token expired), log the user out.
  useEffect(() => {
    setUnauthorizedHandler(logout);
  }, [logout]);

  // Ask the server who is logged in, so the name is always up to date
  // (it does not depend on what was saved at login time).
  useEffect(() => {
    if (!token) {
      setProfile(null);
      return;
    }
    api.get(ENDPOINTS.me).then(setProfile).catch(() => {});
  }, [token]);

  // Ask the backend who is logged in. This gives the real "First Last" name,
  // after a login and also after a page reload.
  useEffect(() => {
    if (!token) return undefined;
    let cancelled = false;
    api
      .get(ENDPOINTS.me)
      .then((me) => {
        const label = displayName(me);
        if (cancelled || !label) return;
        localStorage.setItem(USER_KEY, label);
        setUserLabel(label);
      })
      .catch(() => {
        // keep the label we already have
      });
    return () => {
      cancelled = true;
    };
  }, [token]);

  // The backend logs in with the email address (USERNAME_FIELD = "email").
  const login = useCallback(async (email, password) => {
    const data = await api.post(ENDPOINTS.login, { email, password }, { auth: false });
    const newToken = data?.access || data?.token || data?.key;
    if (!newToken) throw new Error("The server did not return a login token.");
    setToken(newToken);
    localStorage.setItem(USER_KEY, email);
    setTokenState(newToken);
    setUserLabel(email); // replaced by the real name as soon as /me answers
  }, []);

  // The account starts inactive. The user must click the link in the email first,
  // so we do NOT log in here.
  const signup = useCallback(async (fields) => {
    // fields: {email, username, first_name, last_name, password}
    await api.post(ENDPOINTS.register, fields, { auth: false });
  }, []);

  const profileName = [profile?.first_name, profile?.last_name].filter(Boolean).join(" ");
  const displayName = profileName || userLabel;

  const value = useMemo(
    () => ({ isLoggedIn: Boolean(token), username: displayName, login, signup, logout }),
    [token, displayName, login, signup, logout]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);

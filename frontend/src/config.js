// All backend paths live here. If your Django URLs are different, change them in this file only.
export const ENDPOINTS = {
  login: "/api/token/", // SimpleJWT. Body: {email, password}. Returns {access, refresh}
  register: "/api/accounts/register/", // Body: {email, username, password}
  me: "/api/accounts/me/", // current user: {email, username, first_name, last_name}
  verify: (userId, token) => `/api/accounts/verify/${userId}/${token}/`,
  me: "/api/accounts/me/", // returns {email, username, first_name, last_name}
  documents: "/api/documents/",
  upload: "/api/documents/upload/",
  ask: "/api/documents/ask/",
  remove: (id) => `/api/documents/${id}/delete/`,
};

// Same limits as the backend settings (MAX_UPLOAD_SIZE_MB and MAX_PDF_PAGES).
export const MAX_UPLOAD_MB = 20;
export const MAX_QUESTION_LENGTH = 500;
export const POLL_INTERVAL_MS = 3000;

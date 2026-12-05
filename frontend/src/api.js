const TOKEN_KEY = "cortexai_token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);

export function setToken(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

let onUnauthorized = () => {};
export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler;
}

// DRF sends errors in different shapes: {"detail": "..."} or {"field": ["..."]}.
// This turns both into one readable sentence.
function readableMessage(data, status) {
  if (data && typeof data.detail === "string") return data.detail;
  if (data && typeof data === "object") {
    const parts = Object.values(data).flatMap((value) =>
      Array.isArray(value) ? value : [String(value)]
    );
    if (parts.length) return parts.join(" ");
  }
  if (status === 429) return "Too many requests. Please wait a moment and try again.";
  if (status === 503) return "The service is temporarily unavailable. Please try again.";
  if (status >= 500) return "Something went wrong on the server. Please try again.";
  return "Something went wrong. Please try again.";
}

export class ApiError extends Error {
  constructor(status, data) {
    super(readableMessage(data, status));
    this.status = status;
    this.fields = data && typeof data === "object" && !data.detail ? data : {};
  }
}

// First error message for one form field, or "".
export function fieldError(error, name) {
  const value = error?.fields?.[name];
  if (!value) return "";
  return Array.isArray(value) ? value.join(" ") : String(value);
}

async function request(path, { method = "GET", body, auth = true } = {}) {
  const headers = {};
  const token = getToken();
  if (auth && token) headers.Authorization = `Bearer ${token}`;

  const isForm = body instanceof FormData;
  if (body && !isForm) headers["Content-Type"] = "application/json";

  let response;
  try {
    response = await fetch(path, {
      method,
      headers,
      body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
    });
  } catch {
    throw new ApiError(0, { detail: "Cannot reach the server. Check your connection." });
  }

  if (response.status === 204) return null;

  let data = null;
  try {
    data = await response.json();
  } catch {
    // not JSON (for example an HTML error page): keep data as null
  }

  if (!response.ok) {
    if (response.status === 401 && auth) onUnauthorized();
    throw new ApiError(response.status, data);
  }
  return data;
}

export const api = {
  get: (path) => request(path),
  post: (path, body, options) => request(path, { method: "POST", body, ...options }),
  del: (path) => request(path, { method: "DELETE" }),
};

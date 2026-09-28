const API_BASE_URL = "http://127.0.0.1:8000";

async function request(path, { method = "GET", body, token } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  let data = null;
  try {
    data = await response.json();
  } catch {
    // some responses (like a 204 on delete) have no JSON body
  }

  if (!response.ok) {
    const message =
      typeof data?.detail === "string"
        ? data.detail
        : `Request failed (${response.status})`;
    throw new Error(message);
  }

  return data;
}

export const authApi = {
  signup: (username, email, password) =>
    request("/auth/signup", { method: "POST", body: { username, email, password } }),

  login: (username, password) =>
    request("/auth/login", { method: "POST", body: { username, password } }),

  me: (token) => request("/auth/me", { token }),
};

export const papersApi = {
  search: (query) => request(`/papers/search?q=${encodeURIComponent(query)}`),

  save: (paper, token) =>
    request("/papers/save", { method: "POST", body: paper, token }),

  saved: (token) => request("/papers/saved", { token }),

  unsave: (savedId, token) =>
    request(`/papers/saved/${savedId}`, { method: "DELETE", token }),
};
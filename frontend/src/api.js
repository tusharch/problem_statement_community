const BASE = "";

function headers(isJson = true) {
  const h = {};
  if (isJson) h["Content-Type"] = "application/json";
  const token = localStorage.getItem("token");
  if (token) h.Authorization = `Bearer ${token}`;
  return h;
}

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const d = data.detail;
    const msg = Array.isArray(d) ? d[0]?.msg : d;
    throw new Error(msg || data.message || "Request failed");
  }
  return data;
}

export const api = {
  login: (login, password) =>
    request("/api/auth/login", {
      method: "POST",
      headers: headers(),
      body: JSON.stringify({ login, password }),
    }),
  register: (formData) =>
    fetch("/api/auth/register", {
      method: "POST",
      body: formData,
    }).then(async (res) => {
      const data = await res.json();
      if (!res.ok) {
        const d = data.detail;
        throw new Error(Array.isArray(d) ? d[0]?.msg || "Registration failed" : d || "Registration failed");
      }
      return data;
    }),
  me: () => request("/api/auth/me", { headers: headers() }),
  getUser: (username) =>
    request(`/api/auth/users/${username}`, { headers: headers() }),
  home: () => request("/api/problems/home", { headers: headers() }),
  problems: (params) => {
    const q = new URLSearchParams(params).toString();
    return request(`/api/problems?${q}`, { headers: headers() });
  },
  problem: (id) => request(`/api/problems/${id}`, { headers: headers() }),
  comments: (id) =>
    request(`/api/problems/${id}/comments`, { headers: headers() }),
  addComment: (id, body) =>
    request(`/api/problems/${id}/comments`, {
      method: "POST",
      headers: headers(),
      body: JSON.stringify({ body }),
    }),
  react: (id, value) =>
    request(`/api/problems/${id}/react/${value}`, {
      method: "POST",
      headers: headers(),
    }),
  connectProblem: (id, message) => {
    const fd = new FormData();
    if (message) fd.append("message", message);
    return fetch(`/api/problems/${id}/connect`, {
      method: "POST",
      headers: { Authorization: headers().Authorization },
      body: fd,
    }).then((r) => {
      if (!r.ok) return r.json().then((d) => Promise.reject(new Error(d.detail)));
      return r.json();
    });
  },
  createProblem: (formData) =>
    fetch("/api/problems", {
      method: "POST",
      headers: { Authorization: headers().Authorization },
      body: formData,
    }).then(async (res) => {
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Failed");
      return data;
    }),
  searchPeople: (params) => {
    const q = new URLSearchParams(params).toString();
    return request(`/api/search/people?${q}`, { headers: headers() });
  },
  connections: () => request("/api/connections", { headers: headers() }),
  connectUser: (username, message) => {
    const fd = new FormData();
    fd.append("message", message || "");
    return fetch(`/api/connections/users/${username}`, {
      method: "POST",
      headers: { Authorization: headers().Authorization },
      body: fd,
    });
  },
  manageConnection: (id, action) =>
    request(`/api/connections/${id}/${action}`, {
      method: "POST",
      headers: headers(),
    }),
  myPosts: () => request("/api/connections/profile/posts", { headers: headers() }),
  myComments: () =>
    request("/api/connections/profile/comments", { headers: headers() }),
  inboxPartners: () => request("/api/inbox/partners", { headers: headers() }),
  inboxThread: (username) =>
    request(`/api/inbox/${username}`, { headers: headers() }),
  sendMessage: (username, body) =>
    request(`/api/inbox/${username}`, {
      method: "POST",
      headers: headers(),
      body: JSON.stringify({ body }),
    }),
};

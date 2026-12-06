const BASE = import.meta.env.VITE_API || "http://127.0.0.1:8000";

async function call(path, options = {}) {
  const res = await fetch(BASE + path, options);
  if (!res.ok) {
    let msg = res.statusText;
    try {
      const data = await res.json();
      msg = data.detail || msg;
    } catch {}
    throw new Error(msg);
  }
  return res.json();
}

const json = (method, body) => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const api = {
  uploadCv: (file) => {
    const form = new FormData();
    form.append("file", file);
    return call("/profile/upload", { method: "POST", body: form });
  },
  matches: (profile) => call("/matches", json("POST", profile)),
  founder: (id) => call(`/founders/${id}`),
  draft: (profile, founder_id) => call("/draft", json("POST", { profile, founder_id })),
  saveDraft: (id, subject, body) => call(`/outreach/${id}`, json("PUT", { subject, body })),
  emlUrl: (id) => `${BASE}/outreach/${id}/eml`,
  sendTest: (id) => call(`/outreach/${id}/send-test`, { method: "POST" }),
  tracker: () => call("/outreach"),
  setStatus: (id, status) => call(`/outreach/${id}/status`, json("PATCH", { status })),
};

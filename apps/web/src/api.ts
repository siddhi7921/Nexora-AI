export interface AuthSession {
  access_token: string;
  user_id: string;
  email: string;
  full_name: string;
  organization_id: string;
  organization_name: string;
  role: string;
}

export interface DocumentItem {
  id: string;
  title: string;
  filename: string;
  file_size_bytes: number;
  page_count: number;
  status: string;
  error_message?: string | null;
  created_at: string;
}

export interface Citation {
  document_id: string;
  title: string;
  page_number: number;
  snippet: string;
  score: number;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
}

export interface ConversationItem {
  id: string;
  title: string;
  created_at: string;
}

const API_BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");
const API = `${API_BASE}/api/v1`;

async function req<T>(path: string, opts: RequestInit = {}, token?: string): Promise<T> {
  if (!API_BASE && window.location.hostname !== "localhost" && window.location.hostname !== "127.0.0.1") {
    throw new Error(
      "Backend API URL (VITE_API_URL) is not configured on this deployment yet. Deploy apps/api (e.g., via render.yaml) and set VITE_API_URL in Vercel Environment Variables."
    );
  }
  const headers: Record<string, string> = { ...(opts.headers as Record<string, string> || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (!(opts.body instanceof FormData)) headers["Content-Type"] = "application/json";

  const res = await fetch(`${API}${path}`, { ...opts, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Request failed (${res.status})`);
  return data as T;
}

export const api = {
  register: (payload: { full_name: string; email: string; password: string; organization_name?: string }) =>
    req<AuthSession>("/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload: { email: string; password: string }) =>
    req<AuthSession>("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  listDocs: (token: string) => req<DocumentItem[]>("/documents", {}, token),
  uploadDoc: (token: string, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return req<{ id: string; status: string; duplicate?: boolean }>("/documents/upload", { method: "POST", body: form }, token);
  },
  deleteDoc: (token: string, id: string) => req<{ deleted: boolean }>(`/documents/${id}`, { method: "DELETE" }, token),
  ask: (token: string, question: string, conversation_id?: string | null) =>
    req<{ conversation_id: string; answer: string; citations: Citation[] }>(
      "/ai/ask",
      { method: "POST", body: JSON.stringify({ question, conversation_id: conversation_id || null }) },
      token
    ),
  listConversations: (token: string) => req<ConversationItem[]>("/ai/conversations", {}, token),
  getConversation: (token: string, id: string) =>
    req<{ id: string; title: string; messages: ChatMessage[] }>(`/ai/conversations/${id}`, {}, token),
};

import React, { useEffect, useState } from "react";
import {
  Brain,
  FileText,
  History,
  LayoutDashboard,
  LogOut,
  MessageSquare,
  Moon,
  Settings,
  Sun,
  Trash2,
  Upload,
} from "lucide-react";
import { api, AuthSession, ChatMessage, ConversationItem, DocumentItem } from "./api";

type View = "landing" | "login" | "register" | "dashboard" | "documents" | "chat" | "history" | "settings";

export default function App() {
  const [session, setSession] = useState<AuthSession | null>(() => {
    const saved = localStorage.getItem("nexora_session");
    return saved ? (JSON.parse(saved) as AuthSession) : null;
  });
  const [view, setView] = useState<View>(() => (session ? "dashboard" : "landing"));
  const [light, setLight] = useState(false);

  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [convs, setConvs] = useState<ConversationItem[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [question, setQuestion] = useState("");
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [errMsg, setErrMsg] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const [fullName, setFullName] = useState("");
  const [orgName, setOrgName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  useEffect(() => {
    document.body.classList.toggle("light", light);
  }, [light]);

  useEffect(() => {
    if (!session) return;
    api.listDocs(session.access_token).then(setDocs).catch(() => {});
    api.listConversations(session.access_token).then(setConvs).catch(() => {});
  }, [session]);

  const saveSession = (s: AuthSession) => {
    setSession(s);
    localStorage.setItem("nexora_session", JSON.stringify(s));
    setErrMsg(null);
    setView("dashboard");
  };

  const logout = () => {
    setSession(null);
    localStorage.removeItem("nexora_session");
    setDocs([]);
    setConvs([]);
    setMessages([]);
    setActiveConvId(null);
    setView("landing");
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErrMsg(null);
    try {
      const s = await api.register({ full_name: fullName, email, password, organization_name: orgName || undefined });
      saveSession(s);
    } catch (err) {
      setErrMsg((err as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErrMsg(null);
    try {
      const s = await api.login({ email, password });
      saveSession(s);
    } catch (err) {
      setErrMsg((err as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const handleUpload = async (file?: File) => {
    if (!file || !session) return;
    setBusy(true);
    setErrMsg(null);
    setStatusMsg(null);
    try {
      const res = await api.uploadDoc(session.access_token, file);
      setStatusMsg(res.duplicate ? "Document already indexed." : `Uploaded (${res.status}).`);
      setDocs(await api.listDocs(session.access_token));
    } catch (err) {
      setErrMsg((err as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!session) return;
    await api.deleteDoc(session.access_token, id);
    setDocs((prev) => prev.filter((d) => d.id !== id));
  };

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!session || !question.trim()) return;
    const q = question.trim();
    setQuestion("");
    setMessages((prev) => [...prev, { role: "user", content: q }]);
    setBusy(true);
    setErrMsg(null);
    try {
      const res = await api.ask(session.access_token, q, activeConvId);
      setActiveConvId(res.conversation_id);
      setMessages((prev) => [...prev, { role: "assistant", content: res.answer, citations: res.citations }]);
      setConvs(await api.listConversations(session.access_token));
    } catch (err) {
      setErrMsg((err as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const openConversation = async (id: string) => {
    if (!session) return;
    const detail = await api.getConversation(session.access_token, id);
    setActiveConvId(detail.id);
    setMessages(detail.messages);
    setView("chat");
  };

  if (!session && view === "landing") {
    return (
      <div style={{ maxWidth: 960, margin: "0 auto", padding: "4rem 1.5rem" }}>
        <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "4rem" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.6rem", fontWeight: 700, fontSize: "1.2rem" }}>
            <Brain color="#4f46e5" /> NEXORA AI
          </div>
          <div style={{ display: "flex", gap: "0.75rem" }}>
            <button className="btn btn-ghost" onClick={() => setView("login")}>Login</button>
            <button className="btn btn-primary" onClick={() => setView("register")}>Get Started</button>
          </div>
        </header>
        <section style={{ textAlign: "center", marginBottom: "4rem" }}>
          <span className="badge">Nexora Brain — MVP Preview</span>
          <h1 style={{ fontSize: "clamp(2rem, 5vw, 3.25rem)", margin: "1rem 0" }}>
            Intelligence That Works for You.
          </h1>
          <p style={{ color: "var(--muted)", maxWidth: 620, margin: "0 auto 2rem", lineHeight: 1.6 }}>
            Upload company PDFs, SOPs, resumes, and contracts. Ask questions in plain English and get
            grounded answers with exact source citations — built for lean teams with predictable INR pricing.
          </p>
          <button className="btn btn-primary" onClick={() => setView("register")}>Start Free Workspace</button>
        </section>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))", gap: "1rem" }}>
          <div className="card"><h3>Cited RAG Answers</h3><p style={{ color: "var(--muted)" }}>Every response references exact documents and page numbers.</p></div>
          <div className="card"><h3>Tenant Isolation</h3><p style={{ color: "var(--muted)" }}>Organization-scoped storage, chunks, and embeddings.</p></div>
          <div className="card"><h3>Transparent INR Pricing</h3><p style={{ color: "var(--muted)" }}>Starter ₹499/mo · Business ₹1,999/mo · Automation Pilots from ₹2,999.</p></div>
        </div>
      </div>
    );
  }

  if (!session) {
    const isRegister = view === "register";
    return (
      <div style={{ maxWidth: 420, margin: "5rem auto", padding: "0 1rem" }}>
        <div className="card">
          <h2 style={{ marginTop: 0 }}>{isRegister ? "Create workspace" : "Sign in to Nexora Brain"}</h2>
          {errMsg && <p style={{ color: "var(--danger)" }}>{errMsg}</p>}
          <form onSubmit={isRegister ? handleRegister : handleLogin} style={{ display: "grid", gap: "0.75rem" }}>
            {isRegister && (
              <>
                <input className="input" placeholder="Full name" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
                <input className="input" placeholder="Organization name (optional)" value={orgName} onChange={(e) => setOrgName(e.target.value)} />
              </>
            )}
            <input className="input" type="email" placeholder="Work email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            <input className="input" type="password" placeholder="Password (min 8 chars)" value={password} onChange={(e) => setPassword(e.target.value)} required />
            <button className="btn btn-primary" disabled={busy}>{busy ? "Please wait..." : isRegister ? "Register" : "Login"}</button>
          </form>
          <p style={{ color: "var(--muted)", fontSize: "0.9rem", marginBottom: 0 }}>
            {isRegister ? "Already have an account? " : "New to Nexora Brain? "}
            <button className="btn btn-ghost" style={{ padding: "0.2rem 0.5rem" }} onClick={() => setView(isRegister ? "login" : "register")}>
              {isRegister ? "Login" : "Register"}
            </button>
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", fontWeight: 700, marginBottom: "1rem" }}>
          <Brain size={20} color="#4f46e5" /> Nexora Brain
        </div>
        <button className={`nav-item ${view === "dashboard" ? "active" : ""}`} onClick={() => setView("dashboard")}><LayoutDashboard size={16} /> Dashboard</button>
        <button className={`nav-item ${view === "documents" ? "active" : ""}`} onClick={() => setView("documents")}><FileText size={16} /> Documents</button>
        <button className={`nav-item ${view === "chat" ? "active" : ""}`} onClick={() => setView("chat")}><MessageSquare size={16} /> AI Chat</button>
        <button className={`nav-item ${view === "history" ? "active" : ""}`} onClick={() => setView("history")}><History size={16} /> History</button>
        <button className={`nav-item ${view === "settings" ? "active" : ""}`} onClick={() => setView("settings")}><Settings size={16} /> Settings</button>
        <div style={{ marginTop: "auto", display: "grid", gap: "0.4rem" }}>
          <button className="nav-item" onClick={() => setLight((v) => !v)}>{light ? <Moon size={16} /> : <Sun size={16} />} {light ? "Dark" : "Light"} Theme</button>
          <button className="nav-item" onClick={logout}><LogOut size={16} /> Logout</button>
        </div>
      </aside>

      <main className="main-area">
        {errMsg && <div className="card" style={{ borderColor: "var(--danger)", color: "var(--danger)", marginBottom: "1rem" }}>{errMsg}</div>}
        {statusMsg && <div className="card" style={{ borderColor: "var(--success)", color: "var(--success)", marginBottom: "1rem" }}>{statusMsg}</div>}

        {view === "dashboard" && (
          <div>
            <h1 style={{ marginTop: 0 }}>Welcome, {session.full_name}</h1>
            <p style={{ color: "var(--muted)" }}>Workspace: {session.organization_name} · Role: {session.role}</p>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "1rem", marginTop: "1.5rem" }}>
              <div className="card"><div style={{ color: "var(--muted)" }}>Indexed Documents</div><h2>{docs.length}</h2></div>
              <div className="card"><div style={{ color: "var(--muted)" }}>Conversations</div><h2>{convs.length}</h2></div>
              <div className="card"><div style={{ color: "var(--muted)" }}>AI Mode</div><h2 style={{ fontSize: "1.1rem" }}>Local Mock RAG</h2></div>
            </div>
          </div>
        )}

        {view === "documents" && (
          <div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
              <h2 style={{ margin: 0 }}>Documents</h2>
              <label className="btn btn-primary">
                <Upload size={16} /> Upload PDF
                <input type="file" accept="application/pdf,.pdf" hidden onChange={(e) => handleUpload(e.target.files?.[0])} />
              </label>
            </div>
            {docs.length === 0 ? (
              <div className="card" style={{ color: "var(--muted)" }}>No documents yet. Upload a PDF to start asking cited questions.</div>
            ) : (
              <div style={{ display: "grid", gap: "0.75rem" }}>
                {docs.map((d) => (
                  <div key={d.id} className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <strong>{d.filename}</strong>
                      <div style={{ color: "var(--muted)", fontSize: "0.85rem" }}>
                        {d.page_count} page(s) · {(d.file_size_bytes / 1024).toFixed(1)} KB
                      </div>
                    </div>
                    <div style={{ display: "flex", alignItems: "center", gap: "0.6rem" }}>
                      <span className={`badge ${d.status === "ready" ? "badge-ok" : d.status === "failed" ? "badge-err" : ""}`}>{d.status}</span>
                      <button className="btn btn-danger" onClick={() => handleDelete(d.id)} aria-label="Delete document"><Trash2 size={14} /></button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {view === "chat" && (
          <div style={{ display: "grid", gap: "1rem" }}>
            <h2 style={{ margin: 0 }}>AI Knowledge Chat</h2>
            <div className="card" style={{ minHeight: 320, display: "grid", gap: "0.75rem", alignContent: "start" }}>
              {messages.length === 0 ? (
                <p style={{ color: "var(--muted)" }}>Ask a question about your uploaded PDFs.</p>
              ) : (
                messages.map((m, i) => (
                  <div key={i} style={{ padding: "0.75rem", borderRadius: "0.5rem", background: m.role === "user" ? "var(--surface-2)" : "transparent", border: "1px solid var(--border)" }}>
                    <strong style={{ fontSize: "0.8rem", color: "var(--accent)" }}>{m.role === "user" ? "You" : "Nexora Brain"}</strong>
                    <p style={{ whiteSpace: "pre-wrap", margin: "0.35rem 0 0" }}>{m.content}</p>
                    {m.citations && m.citations.length > 0 && (
                      <div style={{ marginTop: "0.6rem", display: "flex", flexWrap: "wrap", gap: "0.4rem" }}>
                        {m.citations.map((c, ci) => (
                          <span key={ci} className="badge">{c.title} · p.{c.page_number} ({c.score})</span>
                        ))}
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
            <form onSubmit={handleAsk} style={{ display: "flex", gap: "0.6rem" }}>
              <input className="input" placeholder="Ask a question..." value={question} onChange={(e) => setQuestion(e.target.value)} />
              <button className="btn btn-primary" disabled={busy}>{busy ? "Thinking..." : "Ask"}</button>
            </form>
          </div>
        )}

        {view === "history" && (
          <div>
            <h2 style={{ marginTop: 0 }}>Conversation History</h2>
            {convs.length === 0 ? (
              <div className="card" style={{ color: "var(--muted)" }}>No conversations yet.</div>
            ) : (
              <div style={{ display: "grid", gap: "0.6rem" }}>
                {convs.map((c) => (
                  <button key={c.id} className="card" style={{ textAlign: "left", cursor: "pointer", color: "var(--text)" }} onClick={() => openConversation(c.id)}>
                    <strong>{c.title}</strong>
                  </button>
                ))}
              </div>
            )}
          </div>
        )}

        {view === "settings" && (
          <div className="card">
            <h2 style={{ marginTop: 0 }}>Settings</h2>
            <p><strong>Name:</strong> {session.full_name}</p>
            <p><strong>Email:</strong> {session.email}</p>
            <p><strong>Organization:</strong> {session.organization_name}</p>
            <p><strong>Role:</strong> {session.role}</p>
          </div>
        )}
      </main>
    </div>
  );
}

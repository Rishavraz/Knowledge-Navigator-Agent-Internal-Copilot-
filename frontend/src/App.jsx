// frontend/src/App.jsx ??
import { useState, useRef, useEffect } from "react";
import axios from "axios";

const API = "http://localhost:8000/api";

// ── Intent config ─────────────────────────────────────────────────────────
const INTENT_META = {
  POLICY_SEARCH:     { icon: "📋", color: "#6366f1", label: "Policy" },
  TECHNICAL_DOCS:    { icon: "⚙️", color: "#10b981", label: "Technical" },
  SUMMARY_REQUEST:   { icon: "📝", color: "#f59e0b", label: "Summary" },
  TASK_AUTOMATION:   { icon: "🤖", color: "#ec4899", label: "Automation" },
  SHAREPOINT_QUERY:  { icon: "🗂️", color: "#3b82f6", label: "SharePoint" },
  EMAIL_SEARCH:      { icon: "📧", color: "#8b5cf6", label: "Email" },
  GENERAL_KNOWLEDGE: { icon: "💡", color: "#14b8a6", label: "Knowledge" },
};

const SOURCE_ICONS = {
  SharePoint: "🗂️", Upload: "📄", Teams: "💬", Email: "📧", Default: "📎"
};

// ── Markdown-lite renderer ───────────────────────────────────────────────
function MDText({ text }) {
  if (!text) return null;
  return (
    <div style={{ lineHeight: 1.7, color: "#e2e8f0" }}>
      {text.split("\n").map((line, i) => {
        if (line.startsWith("## ")) return <div key={i} style={{ fontWeight: 700, fontSize: 15, color: "#67e8f9", marginTop: 12, marginBottom: 4 }}>{line.slice(3)}</div>;
        if (line.startsWith("# ")) return <div key={i} style={{ fontWeight: 800, fontSize: 17, color: "#67e8f9", marginTop: 14, marginBottom: 6 }}>{line.slice(2)}</div>;
        if (line.startsWith("**") && line.endsWith("**")) return <div key={i} style={{ fontWeight: 700, color: "#f0f9ff" }}>{line.slice(2, -2)}</div>;
        if (line.startsWith("- ") || line.startsWith("• ")) return <div key={i} style={{ display: "flex", gap: 8, paddingLeft: 8, marginBottom: 2 }}><span style={{ color: "#38bdf8" }}>›</span><span>{line.slice(2)}</span></div>;
        if (/^\d+\.\s/.test(line)) return <div key={i} style={{ display: "flex", gap: 8, paddingLeft: 8, marginBottom: 2 }}><span style={{ color: "#38bdf8", minWidth: 20 }}>{line.match(/^\d+/)[0]}.</span><span>{line.replace(/^\d+\.\s/, "")}</span></div>;
        if (line.startsWith("📎")) return <div key={i} style={{ marginTop: 12, paddingTop: 8, borderTop: "1px solid rgba(255,255,255,0.1)", fontSize: 12, color: "#94a3b8" }}>{line}</div>;
        if (line.trim() === "") return <div key={i} style={{ height: 6 }} />;
        // Inline bold
        const parts = line.split(/\*\*(.*?)\*\*/g);
        return <div key={i} style={{ marginBottom: 2 }}>{parts.map((p, j) => j % 2 === 1 ? <strong key={j} style={{ color: "#f0f9ff" }}>{p}</strong> : p)}</div>;
      })}
    </div>
  );
}

const QUICK_QUERIES = [
  "What is the remote work policy?",
  "How many days of annual leave do I get?",
  "What are the IT security requirements?",
  "Generate onboarding checklist for Software Engineer",
  "Explain the code review process",
];

const TABS = [
  { id: "chat", icon: "💬", label: "Chat" },
  { id: "upload", icon: "📤", label: "Ingest Docs" },
  { id: "summary", icon: "📝", label: "Summarize" },
  { id: "onboarding", icon: "🚀", label: "Onboarding" },
];

export default function App() {
  const [tab, setTab] = useState("chat");
  const [messages, setMessages] = useState([{
    role: "assistant",
    text: "**Welcome to HCLTech Knowledge Navigator** 👋\n\nI'm your AI-powered enterprise assistant connected to:\n- 🗂️ SharePoint & Teams documents\n- 📄 Internal policy library\n- 📧 Outlook knowledge base\n\nAsk me anything about company policies, technical docs, or internal processes. I'll find the answer and cite my sources.",
  }]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [health, setHealth] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // Upload state
  const [uploadFile, setUploadFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [uploading, setUploading] = useState(false);

  // Summary state
  const [summaryText, setSummaryText] = useState("");
  const [summaryType, setSummaryType] = useState("meeting");
  const [summaryResult, setSummaryResult] = useState(null);
  const [summarizing, setSummarizing] = useState(false);

  // Onboarding state
  const [obRole, setObRole] = useState("");
  const [obDept, setObDept] = useState("");
  const [obResult, setObResult] = useState("");
  const [obLoading, setObLoading] = useState(false);

  const messagesEnd = useRef(null);
  const fileInput = useRef(null);

  useEffect(() => { messagesEnd.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);
  useEffect(() => {
    axios.get(`${API}/health`).then(r => setHealth(r.data)).catch(() => {});
  }, []);

  const sendMessage = async (text) => {
    const q = text || input.trim();
    if (!q || loading) return;
    const history = messages
      .filter(m => m.role === "user" || m.role === "assistant")
      .slice(-6)
      .map(m => ({ role: m.role, content: m.text }));

    setMessages(p => [...p, { role: "user", text: q }]);
    setInput("");
    setLoading(true);

    try {
      const res = await axios.post(`${API}/chat`, {
        query: q,
        conversation_history: history,
        enable_actions: true,
      });
      const d = res.data;
      setMessages(p => [...p, {
        role: "assistant",
        text: d.answer,
        sources: d.sources,
        intent: d.intent,
        confidence: d.confidence,
        actions: d.suggested_actions,
        related: d.related_documents,
      }]);
    } catch {
      setMessages(p => [...p, { role: "assistant", text: "⚠️ Could not connect to the backend. Make sure the API is running on port 8000." }]);
    }
    setLoading(false);
  };

  const handleUpload = async () => {
    if (!uploadFile) return;
    setUploading(true);
    setUploadStatus("⏳ Uploading and indexing into Azure AI Search...");
    const form = new FormData();
    form.append("file", uploadFile);
    try {
      const r = await axios.post(`${API}/ingest`, form);
      setUploadStatus(`✅ ${r.data.message} — ${r.data.chunks_indexed} chunks indexed`);
      setUploadFile(null);
      axios.get(`${API}/health`).then(r => setHealth(r.data)).catch(() => {});
    } catch (e) {
      setUploadStatus(`❌ ${e.response?.data?.detail || "Upload failed"}`);
    }
    setUploading(false);
  };

  const handleSummary = async () => {
    if (!summaryText.trim()) return;
    setSummarizing(true);
    setSummaryResult(null);
    try {
      const r = await axios.post(`${API}/summarize`, { content: summaryText, summary_type: summaryType });
      setSummaryResult(r.data);
    } catch { setSummaryResult({ summary: "❌ Summarization failed.", key_decisions: [], action_items: [], follow_ups: [] }); }
    setSummarizing(false);
  };

  const handleOnboarding = async () => {
    if (!obRole.trim()) return;
    setObLoading(true);
    setObResult("");
    try {
      const r = await axios.post(`${API}/onboarding-checklist`, { role: obRole, department: obDept });
      setObResult(r.data.checklist);
    } catch { setObResult("❌ Failed to generate checklist."); }
    setObLoading(false);
  };

  // ── Styles ────────────────────────────────────────────────────────────
  const styles = {
    app: { display: "flex", height: "100vh", background: "#020617", fontFamily: "'DM Sans', 'Segoe UI', system-ui, sans-serif", overflow: "hidden" },
    sidebar: {
      width: sidebarOpen ? 240 : 64, transition: "width 0.3s ease",
      background: "linear-gradient(180deg, #0f172a 0%, #0d1b2a 100%)",
      borderRight: "1px solid rgba(56,189,248,0.12)",
      display: "flex", flexDirection: "column", flexShrink: 0,
    },
    logo: { padding: sidebarOpen ? "20px 16px 16px" : "20px 12px 16px", borderBottom: "1px solid rgba(255,255,255,0.06)", transition: "padding 0.3s" },
    main: { flex: 1, display: "flex", flexDirection: "column", overflow: "hidden" },
    header: {
      background: "rgba(15,23,42,0.95)", backdropFilter: "blur(12px)",
      borderBottom: "1px solid rgba(56,189,248,0.1)",
      padding: "12px 20px", display: "flex", alignItems: "center", justifyContent: "space-between", flexShrink: 0,
    },
    chatArea: { flex: 1, overflowY: "auto", padding: "20px 20px 8px", display: "flex", flexDirection: "column", gap: 16 },
    inputArea: { padding: "12px 20px 16px", borderTop: "1px solid rgba(56,189,248,0.08)", background: "rgba(15,23,42,0.95)", flexShrink: 0 },
    msgUser: {
      alignSelf: "flex-end", maxWidth: 560,
      background: "linear-gradient(135deg, #0ea5e9 0%, #6366f1 100%)",
      borderRadius: "18px 18px 4px 18px", padding: "12px 16px",
      color: "#fff", fontSize: 14, lineHeight: 1.6,
    },
    msgBot: {
      alignSelf: "flex-start", maxWidth: 680,
      background: "rgba(255,255,255,0.04)", border: "1px solid rgba(56,189,248,0.15)",
      borderRadius: "4px 18px 18px 18px", padding: "14px 16px",
      backdropFilter: "blur(8px)",
    },
    input: {
      flex: 1, background: "rgba(255,255,255,0.06)", border: "1px solid rgba(56,189,248,0.2)",
      borderRadius: 12, padding: "12px 16px", color: "#e2e8f0", fontSize: 14,
      outline: "none", fontFamily: "inherit",
    },
    sendBtn: {
      background: "linear-gradient(135deg, #0ea5e9, #6366f1)",
      border: "none", borderRadius: 12, padding: "12px 22px",
      color: "#fff", fontWeight: 700, cursor: "pointer", fontSize: 14,
    },
    tabBtn: (active) => ({
      display: "flex", alignItems: "center", gap: 10, padding: sidebarOpen ? "10px 14px" : "10px",
      borderRadius: 10, cursor: "pointer", transition: "all 0.2s", fontSize: 14,
      fontWeight: active ? 700 : 400, color: active ? "#38bdf8" : "#64748b",
      background: active ? "rgba(56,189,248,0.1)" : "transparent",
      border: active ? "1px solid rgba(56,189,248,0.25)" : "1px solid transparent",
      margin: "2px 0", whiteSpace: "nowrap", overflow: "hidden",
    }),
    card: { background: "rgba(255,255,255,0.04)", border: "1px solid rgba(56,189,248,0.12)", borderRadius: 16, padding: 24 },
    label: { fontSize: 13, color: "#94a3b8", marginBottom: 6, display: "block", fontWeight: 500 },
    textArea: {
      width: "100%", background: "rgba(255,255,255,0.06)", border: "1px solid rgba(56,189,248,0.2)",
      borderRadius: 12, padding: 12, color: "#e2e8f0", fontSize: 14, resize: "vertical",
      fontFamily: "inherit", boxSizing: "border-box", minHeight: 120, outline: "none",
    },
    actionBtn: {
      background: "linear-gradient(135deg, #0ea5e9, #6366f1)", border: "none",
      borderRadius: 10, padding: "10px 20px", color: "#fff", fontWeight: 700,
      cursor: "pointer", fontSize: 14, marginTop: 10,
    },
  };

  const StatPill = ({ label, value, color = "#38bdf8" }) => (
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
      <span style={{ fontSize: 11, color: "#64748b" }}>{label}</span>
      <span style={{ fontSize: 11, fontWeight: 700, color }}>{value}</span>
    </div>
  );

  return (
    <div style={styles.app}>
      {/* ── Sidebar ── */}
      <div style={styles.sidebar}>
        {/* Logo */}
        <div style={styles.logo}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div style={{
              width: 36, height: 36, borderRadius: 10, flexShrink: 0,
              background: "linear-gradient(135deg, #0ea5e9, #6366f1)",
              display: "flex", alignItems: "center", justifyContent: "center",
              fontWeight: 900, fontSize: 14, color: "#fff",
            }}>AI</div>
            {sidebarOpen && (
              <div>
                <div style={{ fontWeight: 800, fontSize: 13, color: "#f0f9ff", lineHeight: 1.2 }}>Knowledge</div>
                <div style={{ fontWeight: 800, fontSize: 13, color: "#38bdf8", lineHeight: 1.2 }}>Navigator</div>
              </div>
            )}
          </div>
          {sidebarOpen && health && (
            <div style={{ marginTop: 14, background: "rgba(56,189,248,0.06)", borderRadius: 10, padding: "10px 12px" }}>
              <StatPill label="Documents indexed" value={health.documents_indexed?.toLocaleString() ?? "—"} />
              <StatPill label="Azure AI Search" value={health.azure_services?.["Azure AI Search"] ?? "—"} color={health.azure_services?.["Azure AI Search"] === "connected" ? "#10b981" : "#f59e0b"} />
              <StatPill label="Azure OpenAI" value={health.azure_services?.["Azure OpenAI"] ?? "—"} color={health.azure_services?.["Azure OpenAI"] === "connected" ? "#10b981" : "#f59e0b"} />
            </div>
          )}
        </div>

        {/* Nav */}
        <nav style={{ flex: 1, padding: "12px 10px", overflowY: "auto" }}>
          <div style={{ fontSize: 10, color: "#334155", textTransform: "uppercase", letterSpacing: 1.5, marginBottom: 8, paddingLeft: 4 }}>
            {sidebarOpen ? "Navigation" : ""}
          </div>
          {TABS.map(t => (
            <button key={t.id} style={styles.tabBtn(tab === t.id)} onClick={() => setTab(t.id)}>
              <span style={{ fontSize: 18, flexShrink: 0 }}>{t.icon}</span>
              {sidebarOpen && <span>{t.label}</span>}
            </button>
          ))}
        </nav>

        {/* Collapse toggle */}
        <button
          onClick={() => setSidebarOpen(p => !p)}
          style={{ margin: "0 10px 16px", padding: "8px", background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.08)", borderRadius: 8, cursor: "pointer", color: "#64748b", fontSize: 16 }}
        >
          {sidebarOpen ? "◀" : "▶"}
        </button>
      </div>

      {/* ── Main ── */}
      <div style={styles.main}>

        {/* Header */}
        <div style={styles.header}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <div>
              <div style={{ fontWeight: 800, fontSize: 16, color: "#f0f9ff" }}>
                {TABS.find(t => t.id === tab)?.icon} {TABS.find(t => t.id === tab)?.label}
              </div>
              <div style={{ fontSize: 12, color: "#64748b" }}>
                HCLTech · Azure AI Search + GPT-4o + AI Foundry
              </div>
            </div>
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            {["Enterprise Knowledge Hub", "RAG", "Azure OpenAI"].map(tag => (
              <span key={tag} style={{ fontSize: 11, background: "rgba(56,189,248,0.1)", color: "#38bdf8", border: "1px solid rgba(56,189,248,0.2)", padding: "3px 10px", borderRadius: 20, fontWeight: 600 }}>{tag}</span>
            ))}
          </div>
        </div>

        {/* ── Chat Tab ── */}
        {tab === "chat" && (
          <>
            <div style={styles.chatArea}>
              {/* Quick prompts (first load) */}
              {messages.length <= 1 && (
                <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 8 }}>
                  {QUICK_QUERIES.map((q, i) => (
                    <button key={i} onClick={() => sendMessage(q)} style={{
                      background: "rgba(56,189,248,0.07)", border: "1px solid rgba(56,189,248,0.2)",
                      borderRadius: 20, padding: "7px 14px", color: "#94a3b8", fontSize: 12,
                      cursor: "pointer", transition: "all 0.2s",
                    }} onMouseOver={e => e.target.style.color = "#38bdf8"}
                      onMouseOut={e => e.target.style.color = "#94a3b8"}
                    >{q}</button>
                  ))}
                </div>
              )}

              {messages.map((msg, i) => (
                <div key={i} style={{ display: "flex", justifyContent: msg.role === "user" ? "flex-end" : "flex-start" }}>
                  {msg.role === "assistant" && (
                    <div style={{ width: 32, height: 32, borderRadius: "50%", background: "linear-gradient(135deg,#0ea5e9,#6366f1)", display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontSize: 12, fontWeight: 800, marginRight: 8, marginTop: 4, flexShrink: 0 }}>AI</div>
                  )}
                  <div style={msg.role === "user" ? styles.msgUser : styles.msgBot}>
                    {msg.role === "user"
                      ? <div style={{ fontSize: 14, lineHeight: 1.6 }}>{msg.text}</div>
                      : <MDText text={msg.text} />
                    }

                    {/* Intent badge + confidence */}
                    {msg.intent && (
                      <div style={{ marginTop: 10, display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
                        {(() => { const m = INTENT_META[msg.intent] || INTENT_META.GENERAL_KNOWLEDGE; return (
                          <span style={{ fontSize: 11, background: m.color + "22", color: m.color, border: `1px solid ${m.color}44`, padding: "2px 10px", borderRadius: 20, fontWeight: 700 }}>{m.icon} {m.label}</span>
                        ); })()}
                        {msg.confidence > 0 && (
                          <span style={{ fontSize: 11, color: "#64748b" }}>Confidence: {Math.round(msg.confidence * 100)}%</span>
                        )}
                      </div>
                    )}

                    {/* Sources */}
                    {msg.sources?.length > 0 && (
                      <div style={{ marginTop: 10, paddingTop: 10, borderTop: "1px solid rgba(255,255,255,0.07)" }}>
                        <div style={{ fontSize: 11, color: "#475569", fontWeight: 700, marginBottom: 4 }}>SOURCES</div>
                        {msg.sources.map((s, j) => (
                          <div key={j} style={{ display: "flex", gap: 8, alignItems: "flex-start", marginBottom: 4 }}>
                            <span style={{ fontSize: 14 }}>{SOURCE_ICONS[s.source_type] || SOURCE_ICONS.Default}</span>
                            <div>
                              <div style={{ fontSize: 12, color: "#e2e8f0", fontWeight: 600 }}>{s.title}</div>
                              <div style={{ fontSize: 11, color: "#64748b" }}>
                                {s.source_type}{s.page && s.page !== "N/A" ? ` · Page ${s.page}` : ""} · {Math.round(s.relevance_score * 100)}% match
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Suggested actions */}
                    {msg.actions?.length > 0 && (
                      <div style={{ marginTop: 10 }}>
                        <div style={{ fontSize: 11, color: "#475569", fontWeight: 700, marginBottom: 6 }}>SUGGESTED ACTIONS</div>
                        <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                          {msg.actions.map((a, j) => (
                            <button key={j} style={{ fontSize: 11, background: "rgba(99,102,241,0.15)", color: "#a5b4fc", border: "1px solid rgba(99,102,241,0.3)", padding: "4px 10px", borderRadius: 16, cursor: "pointer" }}>{a}</button>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Related docs */}
                    {msg.related?.length > 0 && (
                      <div style={{ marginTop: 8, fontSize: 11, color: "#475569" }}>
                        Related: {msg.related.map((r, j) => <span key={j} style={{ color: "#38bdf8", marginLeft: 4 }}>"{r}"</span>)}
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {loading && (
                <div style={{ display: "flex", gap: 8, alignItems: "flex-start" }}>
                  <div style={{ width: 32, height: 32, borderRadius: "50%", background: "linear-gradient(135deg,#0ea5e9,#6366f1)", display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontSize: 12, fontWeight: 800, flexShrink: 0 }}>AI</div>
                  <div style={styles.msgBot}>
                    <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
                      {[0, 1, 2].map(j => (
                        <div key={j} style={{ width: 7, height: 7, borderRadius: "50%", background: "#38bdf8", animation: `bounce 1s ${j * 0.15}s infinite`, opacity: 0.8 }} />
                      ))}
                      <span style={{ fontSize: 12, color: "#64748b", marginLeft: 6 }}>Searching Azure AI Search...</span>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEnd} />
            </div>

            {/* Input */}
            <div style={styles.inputArea}>
              <div style={{ display: "flex", gap: 10 }}>
                <input
                  style={styles.input}
                  value={input}
                  onChange={e => setInput(e.target.value)}
                  onKeyDown={e => e.key === "Enter" && !e.shiftKey && sendMessage()}
                  placeholder="Ask about policies, technical docs, SharePoint files..."
                  disabled={loading}
                />
                <button style={{ ...styles.sendBtn, opacity: loading || !input.trim() ? 0.4 : 1 }} onClick={() => sendMessage()} disabled={loading || !input.trim()}>
                  Send →
                </button>
              </div>
              <div style={{ marginTop: 8, fontSize: 11, color: "#334155", textAlign: "center" }}>
                Retrieval-Augmented Generation · Azure AI Search + GPT-4o · Citation Grounded
              </div>
            </div>
          </>
        )}

        {/* ── Upload Tab ── */}
        {tab === "upload" && (
          <div style={{ flex: 1, overflowY: "auto", padding: 32 }}>
            <div style={{ maxWidth: 680, margin: "0 auto" }}>
              <h2 style={{ color: "#f0f9ff", fontWeight: 800, fontSize: 22, marginBottom: 4 }}>Ingest Documents</h2>
              <p style={{ color: "#64748b", fontSize: 14, marginBottom: 24 }}>
                Upload PDF, DOCX, or TXT files. They're chunked, embedded via Azure OpenAI, and indexed into Azure AI Search — available instantly for queries.
              </p>

              <div style={styles.card}>
                <div
                  onClick={() => fileInput.current?.click()}
                  style={{
                    border: "2px dashed rgba(56,189,248,0.3)", borderRadius: 14, padding: "40px 20px",
                    textAlign: "center", cursor: "pointer", background: "rgba(56,189,248,0.03)",
                    transition: "all 0.2s",
                  }}
                  onMouseOver={e => e.currentTarget.style.borderColor = "rgba(56,189,248,0.6)"}
                  onMouseOut={e => e.currentTarget.style.borderColor = "rgba(56,189,248,0.3)"}
                >
                  <div style={{ fontSize: 48, marginBottom: 12 }}>📤</div>
                  <div style={{ color: "#38bdf8", fontWeight: 700, fontSize: 16 }}>Click to upload</div>
                  <div style={{ color: "#475569", fontSize: 13, marginTop: 4 }}>PDF · DOCX · TXT · MD</div>
                  <input ref={fileInput} type="file" accept=".pdf,.docx,.txt,.md" style={{ display: "none" }} onChange={e => { setUploadFile(e.target.files[0]); setUploadStatus(""); }} />
                </div>

                {uploadFile && (
                  <div style={{ marginTop: 16, padding: "12px 16px", background: "rgba(56,189,248,0.08)", borderRadius: 10, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <div style={{ color: "#e2e8f0", fontSize: 14 }}>📄 {uploadFile.name}</div>
                    <div style={{ color: "#64748b", fontSize: 12 }}>{(uploadFile.size / 1024).toFixed(0)} KB</div>
                  </div>
                )}

                <button onClick={handleUpload} disabled={!uploadFile || uploading} style={{ ...styles.actionBtn, opacity: !uploadFile || uploading ? 0.4 : 1 }}>
                  {uploading ? "Indexing..." : "Upload & Index to Azure AI Search"}
                </button>

                {uploadStatus && (
                  <div style={{ marginTop: 12, padding: "10px 14px", background: "rgba(255,255,255,0.04)", borderRadius: 10, color: "#94a3b8", fontSize: 13 }}>{uploadStatus}</div>
                )}
              </div>

              {/* SharePoint sync */}
              <div style={{ ...styles.card, marginTop: 20 }}>
                <div style={{ fontWeight: 700, color: "#f0f9ff", marginBottom: 8 }}>🗂️ Sync from SharePoint</div>
                <p style={{ color: "#64748b", fontSize: 13, marginBottom: 12 }}>Configure SHAREPOINT_* env variables, then sync all documents from your SharePoint site into the knowledge base.</p>
                <button onClick={async () => { try { const r = await axios.post(`${API}/sync-sharepoint`); setUploadStatus(r.data.message); } catch(e) { setUploadStatus("❌ " + (e.response?.data?.detail || "Sync failed")); }}} style={styles.actionBtn}>
                  Sync SharePoint Documents
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ── Summary Tab ── */}
        {tab === "summary" && (
          <div style={{ flex: 1, overflowY: "auto", padding: 32 }}>
            <div style={{ maxWidth: 680, margin: "0 auto" }}>
              <h2 style={{ color: "#f0f9ff", fontWeight: 800, fontSize: 22, marginBottom: 4 }}>Multi-Document Summarizer</h2>
              <p style={{ color: "#64748b", fontSize: 14, marginBottom: 24 }}>Paste meeting transcripts, email threads, or documents. Get structured summaries with decisions and action items.</p>

              <div style={styles.card}>
                <label style={styles.label}>Content Type</label>
                <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
                  {["meeting", "document", "email_thread"].map(t => (
                    <button key={t} onClick={() => setSummaryType(t)} style={{
                      padding: "6px 14px", borderRadius: 20, fontSize: 12, fontWeight: 600, cursor: "pointer",
                      background: summaryType === t ? "rgba(56,189,248,0.2)" : "rgba(255,255,255,0.04)",
                      color: summaryType === t ? "#38bdf8" : "#64748b",
                      border: `1px solid ${summaryType === t ? "rgba(56,189,248,0.4)" : "rgba(255,255,255,0.08)"}`,
                    }}>{t.replace("_", " ").toUpperCase()}</button>
                  ))}
                </div>
                <label style={styles.label}>Paste content to summarize</label>
                <textarea style={styles.textArea} placeholder="Paste meeting transcript, document text, or email thread here..." value={summaryText} onChange={e => setSummaryText(e.target.value)} rows={8} />
                <button onClick={handleSummary} disabled={!summaryText.trim() || summarizing} style={{ ...styles.actionBtn, opacity: !summaryText.trim() || summarizing ? 0.4 : 1 }}>
                  {summarizing ? "Summarizing with GPT-4o..." : "Generate Structured Summary"}
                </button>
              </div>

              {summaryResult && (
                <div style={{ ...styles.card, marginTop: 20 }}>
                  <div style={{ fontWeight: 800, color: "#38bdf8", marginBottom: 16, fontSize: 16 }}>📋 Summary Results</div>
                  <div style={{ marginBottom: 16 }}>
                    <div style={{ fontSize: 11, fontWeight: 700, color: "#475569", textTransform: "uppercase", letterSpacing: 1, marginBottom: 8 }}>Executive Summary</div>
                    <div style={{ color: "#e2e8f0", fontSize: 14, lineHeight: 1.7 }}>{summaryResult.summary}</div>
                  </div>
                  {[["Key Decisions", summaryResult.key_decisions, "#10b981"], ["Action Items", summaryResult.action_items, "#f59e0b"], ["Follow-ups", summaryResult.follow_ups, "#6366f1"]].map(([title, items, color]) => items?.length > 0 && (
                    <div key={title} style={{ marginBottom: 16 }}>
                      <div style={{ fontSize: 11, fontWeight: 700, color: "#475569", textTransform: "uppercase", letterSpacing: 1, marginBottom: 8 }}>{title}</div>
                      {items.map((item, j) => (
                        <div key={j} style={{ display: "flex", gap: 10, marginBottom: 6, alignItems: "flex-start" }}>
                          <div style={{ width: 8, height: 8, borderRadius: "50%", background: color, marginTop: 6, flexShrink: 0 }} />
                          <div style={{ color: "#cbd5e1", fontSize: 14, lineHeight: 1.6 }}>{item}</div>
                        </div>
                      ))}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ── Onboarding Tab ── */}
        {tab === "onboarding" && (
          <div style={{ flex: 1, overflowY: "auto", padding: 32 }}>
            <div style={{ maxWidth: 680, margin: "0 auto" }}>
              <h2 style={{ color: "#f0f9ff", fontWeight: 800, fontSize: 22, marginBottom: 4 }}>Onboarding Checklist Generator</h2>
              <p style={{ color: "#64748b", fontSize: 14, marginBottom: 24 }}>Generate a personalised onboarding plan grounded in HCLTech's internal documentation.</p>

              <div style={styles.card}>
                <label style={styles.label}>Job Role *</label>
                <input value={obRole} onChange={e => setObRole(e.target.value)} placeholder="e.g. Software Engineer, Project Manager, Data Analyst" style={{ ...styles.textArea, minHeight: "auto", height: 44, resize: "none" }} />
                <label style={{ ...styles.label, marginTop: 14 }}>Department (optional)</label>
                <input value={obDept} onChange={e => setObDept(e.target.value)} placeholder="e.g. Engineering, HR, Finance" style={{ ...styles.textArea, minHeight: "auto", height: 44, resize: "none" }} />
                <button onClick={handleOnboarding} disabled={!obRole.trim() || obLoading} style={{ ...styles.actionBtn, opacity: !obRole.trim() || obLoading ? 0.4 : 1 }}>
                  {obLoading ? "Generating with GPT-4o..." : "Generate Onboarding Checklist"}
                </button>
              </div>

              {obResult && (
                <div style={{ ...styles.card, marginTop: 20 }}>
                  <div style={{ fontWeight: 800, color: "#38bdf8", marginBottom: 14, fontSize: 16 }}>🚀 Onboarding Plan for {obRole}</div>
                  <MDText text={obResult} />
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800;900&display=swap');
        * { box-sizing: border-box; }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: rgba(56,189,248,0.2); border-radius: 3px; }
        @keyframes bounce { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-4px)} }
        input::placeholder { color: #334155; }
        textarea::placeholder { color: #334155; }
        input:focus { border-color: rgba(56,189,248,0.5) !important; }
        textarea:focus { border-color: rgba(56,189,248,0.5) !important; }
      `}</style>
    </div>
  );
}

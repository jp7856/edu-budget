import { useState, useEffect, useCallback, useRef } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const API_BASE = "http://localhost:8000";

async function apiFetch(path, options) {
  const res = await fetch(API_BASE + path, options);
  if (!res.ok) throw new Error("HTTP " + res.status);
  return res.json();
}

function extractRows(data) {
  if (!data) return [];
  if (Array.isArray(data)) return data;
  if (Array.isArray(data.results)) return data.results;
  if (data.results && Array.isArray(data.results.hits)) return data.results.hits;
  if (Array.isArray(data.hits)) return data.hits;
  if (typeof data === "object") return [data];
  return [];
}

function Badge({ status }) {
  const map = {
    pending:  { label: "대기", cls: "badge badge-pending" },
    approved: { label: "승인", cls: "badge badge-approved" },
    excluded: { label: "제외", cls: "badge badge-excluded" },
    on_hold:  { label: "보류", cls: "badge badge-hold" },
  };
  const info = map[status] || { label: status || "-", cls: "badge badge-pending" };
  return <span className={info.cls}>{info.label}</span>;
}

function StatusMsg({ type, msg }) {
  if (!msg) return null;
  return <div className={"status-msg " + type}>{msg}</div>;
}

function TabDashboard({ onGoCollect }) {
  const [health, setHealth] = useState(null);
  const [offices, setOffices] = useState([]);
  const [keywords, setKeywords] = useState([]);
  const [candidates, setCandidates] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(function () {
    Promise.all([
      apiFetch("/health").catch(function () { return { status: "error" }; }),
      apiFetch("/offices").catch(function () { return []; }),
      apiFetch("/keywords").catch(function () { return []; }),
      apiFetch("/candidates").catch(function () { return []; }),
    ]).then(function (results) {
      setHealth(results[0]);
      setOffices(extractRows(results[1]));
      setKeywords(extractRows(results[2]));
      setCandidates(extractRows(results[3]));
      setLoading(false);
    });
  }, []);

  if (loading) return <div className="loading">로딩 중…</div>;

  const pending = candidates.filter(function (c) { return c.status === "pending" || !c.status; }).length;

  return (
    <div className="tab-content">
      <h2>대시보드</h2>
      <div className="card-grid">
        <div className="card">
          <div className="card-value">{offices.length}</div>
          <div className="card-label">등록된 교육청</div>
        </div>
        <div className="card">
          <div className="card-value">{keywords.length}</div>
          <div className="card-label">키워드</div>
        </div>
        <div className="card">
          <div className="card-value">{candidates.length}</div>
          <div className="card-label">수집 후보</div>
        </div>
        <div className="card card-highlight">
          <div className="card-value">{pending}</div>
          <div className="card-label">검수 대기</div>
        </div>
      </div>

      <div className="dash-status">
        <span className={"dot " + (health && health.ok ? "dot-ok" : "dot-err")} />
        백엔드 상태: {health && health.ok ? "정상" : "오류"}
      </div>

      <button className="btn btn-primary btn-lg" onClick={onGoCollect}>
        ▶ 지금 수집 실행
      </button>
    </div>
  );
}

function TabOffices() {
  const [offices, setOffices] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(function () {
    apiFetch("/offices")
      .then(function (data) { setOffices(extractRows(data)); setLoading(false); })
      .catch(function () { setLoading(false); });
  }, []);

  if (loading) return <div className="loading">로딩 중…</div>;

  return (
    <div className="tab-content">
      <h2>교육청 URL 목록</h2>
      <p className="sub">총 {offices.length}개</p>
      <div className="table-wrap">
        <table>
          <thead><tr><th>#</th><th>교육청명</th><th>URL</th></tr></thead>
          <tbody>
            {offices.map(function (o, i) {
              return (
                <tr key={i}>
                  <td>{i + 1}</td>
                  <td>{o.name || "-"}</td>
                  <td><a href={o.base_url || "#"} target="_blank" rel="noreferrer">{o.base_url || "-"}</a></td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function TabKeywords() {
  const [keywords, setKeywords] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(function () {
    apiFetch("/keywords")
      .then(function (data) { setKeywords(extractRows(data)); setLoading(false); })
      .catch(function () { setLoading(false); });
  }, []);

  if (loading) return <div className="loading">로딩 중…</div>;

  return (
    <div className="tab-content">
      <h2>키워드 목록</h2>
      <p className="sub">총 {keywords.length}개</p>
      <div className="keyword-list">
        {keywords.map(function (k, i) {
          const word = typeof k === "string" ? k : (k.keyword || k.word || k.name || JSON.stringify(k));
          return <span className="keyword-chip" key={i}>{word}</span>;
        })}
      </div>
    </div>
  );
}

function TabCollector() {
  return (
    <div className="tab-content">
      <h2>수집기</h2>
      <p>수집 기능이 비활성화되어 있습니다.</p>
    </div>
  );
}

function TabQueue() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(function () {
    apiFetch("/candidates")
      .then(function (data) { setRows(extractRows(data)); setLoading(false); })
      .catch(function () { setLoading(false); });
  }, []);

  if (loading) return <div className="loading">로딩 중…</div>;

  return (
    <div className="tab-content">
      <h2>검수 큐</h2>
      <p className="sub">총 {rows.length}건</p>
    </div>
  );
}

function TabChat() {
  const [messages, setMessages] = useState([
    { role: "assistant", text: "안녕하세요! 전국 교육청 공지사항을 표로 정리해드립니다.\n\n예: \"디지털 선도학교 예산 정리해줘\", \"각 교육청 급식 관련 공지 비교해줘\"" }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [region, setRegion] = useState("");
  const bottomRef = useRef(null);

  const REGIONS = ["", "서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종", "경기", "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주"];

  useEffect(function () {
    if (bottomRef.current) bottomRef.current.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function send() {
    if (!input.trim() || loading) return;
    const query = input.trim();
    setInput("");
    setMessages(function (prev) { return [...prev, { role: "user", text: query }]; });
    setLoading(true);

    try {
      const res = await fetch(API_BASE + "/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json; charset=utf-8" },
        body: JSON.stringify({ query: query, region: region || null, n_results: 10 }),
      });
      const data = await res.json();
      setMessages(function (prev) { return [...prev, { role: "assistant", structured: data.structured, sources: data.sources }]; });
    } catch (e) {
      setMessages(function (prev) { return [...prev, { role: "assistant", text: "오류: " + e.message }]; });
    }
    setLoading(false);
  }

  function downloadCSV(table, filename) {
    if (!table || !table.rows || table.rows.length === 0) return;
    let csv = "\ufeff";
    csv += table.columns.join(",") + "\n";
    table.rows.forEach(function (row) {
      csv += row.map(function (cell) {
        const s = String(cell || "").replace(/"/g, '""');
        return '"' + s + '"';
      }).join(",") + "\n";
    });
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename + ".csv";
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div style={{ width: "100%", maxWidth: "100%", padding: "1rem 2rem", boxSizing: "border-box" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
        <h2 style={{ margin: 0, fontSize: "1.5rem" }}>💬 AI 챗봇 (표 정리)</h2>
        <select value={region} onChange={function (e) { setRegion(e.target.value); }}
          style={{ padding: "0.5rem 1rem", borderRadius: "8px", border: "1px solid #ccc", fontSize: "0.9rem" }}>
          {REGIONS.map(function (r) { return <option key={r} value={r}>{r || "전체 지역"}</option>; })}
        </select>
      </div>

      <div style={{
        border: "1px solid #e2e8f0",
        borderRadius: "12px",
        height: "calc(100vh - 240px)",
        minHeight: "500px",
        overflowY: "auto",
        padding: "1.5rem 2rem",
        marginBottom: "1rem",
        background: "#f8fafc"
      }}>
        {messages.map(function (m, i) {
          return (
            <div key={i} style={{ marginBottom: "1.5rem", textAlign: m.role === "user" ? "right" : "left" }}>
              {m.text && (
                <div style={{
                  display: "inline-block",
                  maxWidth: m.role === "user" ? "70%" : "100%",
                  padding: "1rem 1.5rem",
                  borderRadius: m.role === "user" ? "18px 18px 4px 18px" : "18px 18px 18px 4px",
                  background: m.role === "user" ? "#3b82f6" : "#fff",
                  color: m.role === "user" ? "#fff" : "#1e293b",
                  boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
                  whiteSpace: "pre-wrap", textAlign: "left", fontSize: "0.95rem", lineHeight: "1.6"
                }}>
                  {m.text}
                </div>
              )}

              {m.structured && (
                <div style={{
                  display: "block",
                  width: "100%",
                  padding: "1.5rem",
                  borderRadius: "12px",
                  background: "#fff",
                  color: "#1e293b",
                  boxShadow: "0 2px 8px rgba(0,0,0,0.08)",
                  textAlign: "left",
                  fontSize: "0.95rem"
                }}>
                  {m.structured.summary && (
                    <div style={{ marginBottom: "1.25rem", padding: "1rem 1.25rem", background: "#eff6ff", borderRadius: "8px", borderLeft: "4px solid #3b82f6" }}>
                      <div style={{ fontSize: "0.85rem", color: "#3b82f6", fontWeight: "700", marginBottom: "6px" }}>📋 요약</div>
                      <div style={{ lineHeight: "1.7" }}>{m.structured.summary}</div>
                    </div>
                  )}

                  {m.structured.table && m.structured.table.rows && m.structured.table.rows.length > 0 && (
                    <div style={{ marginBottom: "1.25rem" }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.75rem" }}>
                        <div style={{ fontSize: "0.85rem", color: "#475569", fontWeight: "700" }}>📊 정리 결과 ({m.structured.table.rows.length}건)</div>
                        <button
                          onClick={function () { downloadCSV(m.structured.table, "chat_result_" + i); }}
                          style={{ padding: "0.5rem 1rem", fontSize: "0.85rem", background: "#10b981", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontWeight: "600" }}
                        >
                          📥 CSV 다운로드
                        </button>
                      </div>
                      <div style={{ overflowX: "auto", borderRadius: "8px", border: "1px solid #e2e8f0" }}>
                        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.9rem" }}>
                          <thead>
                            <tr style={{ background: "#f1f5f9" }}>
                              {m.structured.table.columns.map(function (col, j) {
                                return <th key={j} style={{ padding: "0.8rem 1rem", textAlign: "left", borderBottom: "2px solid #cbd5e1", fontWeight: "700", color: "#334155" }}>{col}</th>;
                              })}
                            </tr>
                          </thead>
                          <tbody>
                            {m.structured.table.rows.map(function (row, j) {
                              return (
                                <tr key={j} style={{ borderBottom: "1px solid #f1f5f9", background: j % 2 === 0 ? "#fff" : "#fafbfc" }}>
                                  {row.map(function (cell, k) {
                                    return <td key={k} style={{ padding: "0.8rem 1rem", verticalAlign: "top", lineHeight: "1.5" }}>{cell}</td>;
                                  })}
                                </tr>
                              );
                            })}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  )}

                  {m.structured.insights && m.structured.insights.length > 0 && (
                    <div style={{ marginBottom: "1.25rem", padding: "1rem 1.25rem", background: "#fef3c7", borderRadius: "8px", borderLeft: "4px solid #f59e0b" }}>
                      <div style={{ fontSize: "0.85rem", color: "#92400e", fontWeight: "700", marginBottom: "8px" }}>💡 핵심 인사이트</div>
                      <ul style={{ margin: 0, paddingLeft: "1.5rem", lineHeight: "1.8" }}>
                        {m.structured.insights.map(function (ins, j) {
                          return <li key={j}>{ins}</li>;
                        })}
                      </ul>
                    </div>
                  )}

                  {m.sources && m.sources.length > 0 && (
                    <details style={{ marginTop: "1rem", padding: "0.75rem 1rem", background: "#f8fafc", borderRadius: "8px" }}>
                      <summary style={{ cursor: "pointer", fontSize: "0.85rem", color: "#64748b", fontWeight: "600" }}>
                        📎 참고 공지 ({m.sources.length}개)
                      </summary>
                      <div style={{ marginTop: "0.75rem", paddingLeft: "0.5rem" }}>
                        {m.sources.map(function (s, j) {
                          return (
                            <div key={j} style={{ marginBottom: "6px", fontSize: "0.85rem" }}>
                              <a href={s.url} target="_blank" rel="noreferrer" style={{ color: "#3b82f6", textDecoration: "none" }}>
                                [{s.region}] {s.title}
                              </a>
                            </div>
                          );
                        })}
                      </div>
                    </details>
                  )}
                </div>
              )}
            </div>
          );
        })}
        {loading && (
          <div style={{ textAlign: "left" }}>
            <div style={{ display: "inline-block", padding: "1rem 1.5rem", background: "#fff", borderRadius: "18px", boxShadow: "0 1px 3px rgba(0,0,0,0.1)", color: "#64748b" }}>
              ⏳ 데이터 분석 및 표 생성 중... (10~20초 소요)
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div style={{ display: "flex", gap: "0.75rem" }}>
        <input
          value={input}
          onChange={function (e) { setInput(e.target.value); }}
          onKeyDown={function (e) { if (e.key === "Enter") send(); }}
          placeholder="예: 디지털 선도학교 예산 정리해줘"
          style={{ flex: 1, padding: "0.9rem 1.25rem", borderRadius: "10px", border: "1px solid #e2e8f0", fontSize: "0.95rem", outline: "none" }}
        />
        <button onClick={send} disabled={loading}
          style={{ padding: "0.9rem 2rem", background: loading ? "#94a3b8" : "#3b82f6", color: "#fff", border: "none", borderRadius: "10px", cursor: loading ? "not-allowed" : "pointer", fontWeight: "700", fontSize: "0.95rem" }}>
          전송
        </button>
      </div>
    </div>
  );
}

function TabSettings() {
  return (
    <div className="tab-content">
      <h2>설정</h2>
      <div className="settings-section">
        <h3>백엔드 연결</h3>
        <p>주소: <code>{API_BASE}</code></p>
      </div>
    </div>
  );
}

const TABS = [
  { id: "dashboard", label: "대시보드" },
  { id: "offices",   label: "교육청 URL" },
  { id: "keywords",  label: "키워드" },
  { id: "collector", label: "수집기" },
  { id: "queue",     label: "검수 큐" },
  { id: "chat",      label: "💬 AI 챗봇" },
  { id: "settings",  label: "설정" },
];

function App() {
  const [activeTab, setActiveTab] = useState("chat");

  return (
    <div style={{ minHeight: "100vh", background: "#fff", display: "flex", flexDirection: "column" }}>
      <header style={{
        padding: "0.75rem 2rem",
        borderBottom: "1px solid #e2e8f0",
        background: "#fff",
        display: "flex",
        alignItems: "center",
        gap: "1rem"
      }}>
        <span style={{ fontSize: "1.25rem", fontWeight: "700" }}>📋 전국 교육청 예산사업 수집기</span>
      </header>

      <nav style={{
        display: "flex",
        gap: "0.25rem",
        padding: "0 2rem",
        borderBottom: "1px solid #e2e8f0",
        background: "#f8fafc"
      }}>
        {TABS.map(function (t) {
          return (
            <button
              key={t.id}
              onClick={function () { setActiveTab(t.id); }}
              style={{
                padding: "0.75rem 1.25rem",
                background: activeTab === t.id ? "#fff" : "transparent",
                color: activeTab === t.id ? "#3b82f6" : "#64748b",
                border: "none",
                borderBottom: activeTab === t.id ? "2px solid #3b82f6" : "2px solid transparent",
                cursor: "pointer",
                fontSize: "0.9rem",
                fontWeight: activeTab === t.id ? "700" : "500",
                marginBottom: "-1px"
              }}
            >
              {t.label}
            </button>
          );
        })}
      </nav>

      <main style={{ flex: 1, overflow: "auto" }}>
        {activeTab === "dashboard" && <TabDashboard />}
        {activeTab === "offices"   && <TabOffices />}
        {activeTab === "keywords"  && <TabKeywords />}
        {activeTab === "collector" && <TabCollector />}
        {activeTab === "queue"     && <TabQueue />}
        {activeTab === "chat"      && <TabChat />}
        {activeTab === "settings"  && <TabSettings />}
      </main>
    </div>
  );
}

const root = createRoot(document.getElementById("root"));
root.render(<App />);

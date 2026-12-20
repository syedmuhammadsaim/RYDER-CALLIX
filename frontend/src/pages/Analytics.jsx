import { useEffect, useState } from "react";
import { api } from "../api";
import Layout from "../components/Layout";

export default function Analytics() {
  const [data, setData] = useState(null);
  useEffect(() => { api.analytics().then(setData).catch(()=>setData(null)); }, []);
  if (!data) return <Layout><div className="empty-state">Loading...</div></Layout>;
  return (
    <Layout>
      <h1>Analytics</h1>
      <div className="grid grid-3" style={{marginTop:16}}>
        <div className="card stat-card"><div className="stat-value">{data.total_calls}</div><div className="stat-label">Total</div></div>
        <div className="card stat-card"><div className="stat-value">{data.answered_calls}</div><div className="stat-label">Answered</div></div>
        <div className="card stat-card"><div className="stat-value">{data.missed_calls}</div><div className="stat-label">Missed</div></div>
        <div className="card stat-card"><div className="stat-value">{data.active_calls}</div><div className="stat-label">Active</div></div>
        <div className="card stat-card"><div className="stat-value">{data.avg_duration}s</div><div className="stat-label">Avg Duration</div></div>
        <div className="card stat-card"><div className="stat-value">{data.ai_success_rate}%</div><div className="stat-label">AI Success</div></div>
      </div>
    </Layout>
  );
}
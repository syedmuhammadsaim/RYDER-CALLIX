import { useEffect, useState } from "react";
import { api } from "../api";
import { Link } from "react-router-dom";
import Layout from "../components/Layout";

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [business, setBusiness] = useState(null);
  useEffect(() => {
    api.analytics().then(setData).catch(()=>setData(null));
    api.business().then(setBusiness).catch(()=>{});
  }, []);
  return (
    <Layout>
      <div>
        <h1>Overview</h1>
        {business && <p style={{color:"var(--muted)"}}>{business.name}</p>}
        {!data ? <div className="empty-state"><h3>No data yet</h3><p>Make your first call to see analytics.</p></div> : (
          <div className="grid grid-4" style={{marginTop:20}}>
            <div className="card stat-card"><div className="stat-value">{data.total_calls}</div><div className="stat-label">Total Calls</div></div>
            <div className="card stat-card"><div className="stat-value">{data.answered_calls}</div><div className="stat-label">Answered</div></div>
            <div className="card stat-card"><div className="stat-value">{data.missed_calls}</div><div className="stat-label">Missed</div></div>
            <div className="card stat-card"><div className="stat-value">{data.active_calls}</div><div className="stat-label">Active</div></div>
            <div className="card stat-card"><div className="stat-value">{data.avg_duration}s</div><div className="stat-label">Avg Duration</div></div>
            <div className="card stat-card"><div className="stat-value">{data.ai_success_rate}%</div><div className="stat-label">AI Success Rate</div></div>
          </div>
        )}
        <h2 style={{marginTop:32}}>Recent Activity</h2>
        {(!data || !data.recent_activity || data.recent_activity.length===0) ? (
          <div className="empty-state"><h3>No recent calls</h3></div>
        ) : (
          <div className="card" style={{marginTop:12}}>
            <table className="table">
              <thead><tr><th>ID</th><th>Customer</th><th>Status</th><th>Started</th></tr></thead>
              <tbody>
                {data.recent_activity.map((r)=>(
                  <tr key={r.id}><td>{r.id}</td><td>{r.customer}</td><td><span className="badge badge-info">{r.status}</span></td><td>{new Date(r.started_at).toLocaleString()}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <div style={{marginTop:24,display:"flex",gap:12}}>
          <Link to="/app/ai-config" className="btn btn-primary">Configure AI</Link>
          <Link to="/app/calls" className="btn btn-secondary">View Calls</Link>
        </div>
      </div>
    </Layout>
  );
}
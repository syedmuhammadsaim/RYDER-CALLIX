import { useEffect, useState } from "react";
import { api } from "../api";
import { Link } from "react-router-dom";
import Layout from "../components/Layout";

export default function Calls() {
  const [calls, setCalls] = useState([]);
  const [status, setStatus] = useState("");
  const [search, setSearch] = useState("");
  const load = () => api.calls({ status: status || undefined, search: search || undefined }).then(setCalls).catch(()=>setCalls([]));
  useEffect(() => { load(); }, [status]);
  return (
    <Layout>
      <h1>Call History</h1>
      <div style={{display:"flex",gap:12,margin:"12px 0"}}>
        <input placeholder="Search customer" value={search} onChange={e=>setSearch(e.target.value)} style={{padding:10,borderRadius:8,border:"1px solid var(--border)"}} />
        <button className="btn btn-secondary" onClick={load}>Search</button>
        <select value={status} onChange={e=>setStatus(e.target.value)} style={{padding:10,borderRadius:8}}>
          <option value="">All</option>
          <option value="completed">Completed</option>
          <option value="in_progress">In Progress</option>
          <option value="escalated">Escalated</option>
          <option value="missed">Missed</option>
        </select>
      </div>
      {calls.length === 0 ? <div className="empty-state"><h3>No calls yet</h3></div> : (
        <div className="card">
          <table className="table">
            <thead><tr><th>ID</th><th>Customer</th><th>Status</th><th>Duration</th><th>Started</th><th></th></tr></thead>
            <tbody>
              {calls.map(c=>(
                <tr key={c.id}>
                  <td>{c.id}</td><td>{c.customer_name}</td>
                  <td><span className="badge badge-info">{c.status}</span></td>
                  <td>{c.duration_seconds}s</td>
                  <td>{new Date(c.started_at).toLocaleString()}</td>
                  <td><Link to={`/app/calls/${c.id}`}>View</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Layout>
  );
}
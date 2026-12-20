import { Link } from "react-router-dom";
export default function Layout({ children }) {
  return (
    <div className="dashboard-layout">
      <aside className="sidebar">
        <Link to="/app">Overview</Link>
        <Link to="/app/calls">Call History</Link>
        <Link to="/app/analytics">Analytics</Link>
        <Link to="/app/escalations">Escalations</Link>
        <Link to="/app/ai-config">AI Config</Link>
        <Link to="/app/settings">Settings</Link>
        <div style={{marginTop:"auto",paddingTop:20,borderTop:"1px solid var(--border)",marginTop:20}}>
          <Link to="/" style={{color:"var(--muted)"}}>Visit Website</Link>
        </div>
      </aside>
      <div className="main-content">{children}</div>
    </div>
  );
}
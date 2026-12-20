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
      </aside>
      <div className="main-content">{children}</div>
    </div>
  );
}
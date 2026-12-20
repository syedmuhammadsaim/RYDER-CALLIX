import { NavLink, Link } from "react-router-dom";
import { useAuth } from "../auth";

const nav = [
  { to: "/app", label: "Overview", icon: "📊" },
  { to: "/app/calls", label: "Call History", icon: "📞" },
  { to: "/app/analytics", label: "Analytics", icon: "📈" },
  { to: "/app/escalations", label: "Escalations", icon: "🚨" },
  { to: "/app/ai-config", label: "AI Config", icon: "🤖" },
  { to: "/app/settings", label: "Settings", icon: "⚙️" },
];

export default function Layout({ children }) {
  const { user, logout } = useAuth();
  const initial = (user?.full_name || user?.email || "U").charAt(0).toUpperCase();
  return (
    <div className="dashboard-layout">
      <aside className="sidebar">
        <Link to="/" className="sidebar-brand" target="_blank" rel="noopener">
          <img src="/ryder-logo.jpg" alt="RYDER-CALLIX" className="sidebar-logo-img" />
          <span className="sidebar-brand-text">RYDER-CALLIX</span>
        </Link>
        <div className="sidebar-section-label">Menu</div>
        <nav className="sidebar-nav">
          {nav.map((n) => (
            <NavLink
              key={n.to}
              to={n.to}
              end={n.to === "/app"}
              className={({ isActive }) => "sidebar-link" + (isActive ? " active" : "")}
            >
              <span className="sidebar-icon">{n.icon}</span>
              <span>{n.label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-spacer" />
        <div className="sidebar-user">
          <div className="sidebar-avatar">{initial}</div>
          <div className="sidebar-user-info">
            <div className="sidebar-user-name">{user?.full_name || "User"}</div>
            <div className="sidebar-user-email">{user?.email}</div>
          </div>
        </div>
        <div className="sidebar-actions">
          <button className="btn btn-secondary sidebar-btn" onClick={logout}>Logout</button>
          <Link to="/" target="_blank" rel="noopener" className="btn btn-primary sidebar-btn">Visit Website</Link>
        </div>
      </aside>
      <div className="main-content">{children}</div>
    </div>
  );
}

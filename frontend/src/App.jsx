import { BrowserRouter, Routes, Route, Link, Navigate, useLocation } from "react-router-dom";
import { AuthProvider, useAuth } from "./auth";
import "./index.css";

import Home from "./pages/Home";
import Features from "./pages/Features";
import HowItWorks from "./pages/HowItWorks";
import LiveDemo from "./pages/LiveDemo";
import About from "./pages/About";
import Contact from "./pages/Contact";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Privacy from "./pages/Privacy";
import Terms from "./pages/Terms";
import Dashboard from "./pages/Dashboard";
import Calls from "./pages/Calls";
import CallDetail from "./pages/CallDetail";
import AIConfig from "./pages/AIConfig";
import SettingsPage from "./pages/Settings";
import Escalations from "./pages/Escalations";
import AnalyticsPage from "./pages/Analytics";

function Navbar() {
  const { user, logout } = useAuth();
  return (
    <nav className="navbar">
      <div className="container">
        <Link to="/" className="brand">
          <span style={{width:36,height:36,borderRadius:11,background:"linear-gradient(135deg,#ff6b8a,#b8a4ff)",display:"inline-flex",alignItems:"center",justifyContent:"center",color:"#fff",fontWeight:800,boxShadow:"0 6px 16px rgba(255,107,138,.35)"}}>R</span>
          <span className="gradient-text">RYDER-CALLIX</span>
        </Link>
        <div className="nav-links">
          <Link to="/features">Features</Link>
          <Link to="/how-it-works">How It Works</Link>
          <Link to="/live-demo">Live Demo</Link>
          <Link to="/about">About</Link>
          {user ? (
            <>
              <Link to="/app" className="btn btn-mint nav-cta" style={{padding:"9px 18px"}}>Dashboard</Link>
              <button className="btn btn-secondary" onClick={logout} style={{padding:"9px 18px"}}>Logout</button>
            </>
          ) : (
            <>
              <Link to="/login">Login</Link>
              <Link to="/register" className="btn btn-primary nav-cta" style={{padding:"9px 18px"}}>Get Started</Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}

function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-grid">
          <div>
            <div className="brand" style={{marginBottom:10,display:"flex",alignItems:"center",gap:10}}>
              <span style={{width:34,height:34,borderRadius:10,background:"linear-gradient(135deg,#ff6b8a,#b8a4ff)",display:"inline-flex",alignItems:"center",justifyContent:"center",color:"#fff",fontWeight:800,fontSize:15,boxShadow:"0 6px 16px rgba(255,107,138,.3)"}}>R</span>
              <span className="gradient-text">RYDER-CALLIX</span>
            </div>
            <p style={{color:"var(--muted)",maxWidth:320,marginBottom:16}}>Every Call. Smarter Conversations. AI-powered voice call center for modern businesses.</p>
            <div className="social">
              <a href="#" aria-label="Twitter">𝕏</a>
              <a href="#" aria-label="LinkedIn">in</a>
              <a href="#" aria-label="GitHub">GH</a>
            </div>
          </div>
          <div>
            <h4>Product</h4>
            <Link to="/features">Features</Link>
            <Link to="/how-it-works">How It Works</Link>
            <Link to="/live-demo">Live Demo</Link>
          </div>
          <div>
            <h4>Company</h4>
            <Link to="/about">About</Link>
            <Link to="/contact">Contact</Link>
          </div>
          <div>
            <h4>Legal</h4>
            <Link to="/privacy">Privacy Policy</Link>
            <Link to="/terms">Terms</Link>
          </div>
          <div>
            <h4>Stay updated</h4>
            <p style={{color:"var(--muted)",fontSize:13,marginBottom:10}}>Get product news and updates.</p>
            <div className="newsletter">
              <input type="email" placeholder="you@company.com" />
              <button className="btn btn-primary" style={{padding:"8px 18px",fontSize:13}}>Subscribe</button>
            </div>
          </div>
        </div>
        <div style={{borderTop:"1px solid var(--border)",marginTop:40,paddingTop:20,display:"flex",justifyContent:"space-between",flexWrap:"wrap",gap:10,color:"var(--muted)",fontSize:13,position:"relative",zIndex:1}}>
          <span>© 2026 RYDER-CALLIX. All rights reserved.</span>
          <span>Every Call. Smarter Conversations.</span>
        </div>
      </div>
    </footer>
  );
}

function Protected({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="container" style={{padding:40}}>Loading...</div>;
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

function AppShell() {
  const location = useLocation();
  const hideChrome = location.pathname === "/login" || location.pathname === "/register" || location.pathname.startsWith("/app");
  return (
    <>
      {!hideChrome && <Navbar />}
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/features" element={<Features />} />
          <Route path="/how-it-works" element={<HowItWorks />} />
          <Route path="/live-demo" element={<LiveDemo />} />
          <Route path="/about" element={<About />} />
          <Route path="/contact" element={<Contact />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/privacy" element={<Privacy />} />
          <Route path="/terms" element={<Terms />} />
          <Route path="/app" element={<Protected><Dashboard /></Protected>} />
          <Route path="/app/calls" element={<Protected><Calls /></Protected>} />
          <Route path="/app/calls/:id" element={<Protected><CallDetail /></Protected>} />
          <Route path="/app/ai-config" element={<Protected><AIConfig /></Protected>} />
          <Route path="/app/escalations" element={<Protected><Escalations /></Protected>} />
          <Route path="/app/analytics" element={<Protected><AnalyticsPage /></Protected>} />
          <Route path="/app/settings" element={<Protected><SettingsPage /></Protected>} />
        </Routes>
      {!hideChrome && <Footer />}
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppShell />
      </AuthProvider>
    </BrowserRouter>
  );
}
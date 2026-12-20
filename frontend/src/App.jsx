import { BrowserRouter, Routes, Route, Link, Navigate } from "react-router-dom";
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
        <Link to="/" className="brand">RYDER-CALLIX</Link>
        <div className="nav-links">
          <Link to="/features">Features</Link>
          <Link to="/how-it-works">How It Works</Link>
          <Link to="/live-demo">Live Demo</Link>
          {user ? (
            <>
              <Link to="/app">Dashboard</Link>
              <button className="btn btn-secondary" onClick={logout} style={{padding:"8px 16px"}}>Logout</button>
            </>
          ) : (
            <>
              <Link to="/login">Login</Link>
              <Link to="/register" className="btn btn-primary" style={{padding:"8px 16px"}}>Get Started</Link>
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
            <div className="brand" style={{marginBottom:8}}>RYDER-CALLIX</div>
            <p style={{color:"var(--muted)"}}>Every Call. Smarter Conversations.</p>
          </div>
          <div>
            <h4>Product</h4>
            <Link to="/features">Features</Link><br/>
            <Link to="/how-it-works">How It Works</Link><br/>
            <Link to="/live-demo">Live Demo</Link>
          </div>
          <div>
            <h4>Company</h4>
            <Link to="/about">About</Link><br/>
            <Link to="/contact">Contact</Link>
          </div>
          <div>
            <h4>Legal</h4>
            <Link to="/privacy">Privacy Policy</Link><br/>
            <Link to="/terms">Terms</Link>
          </div>
        </div>
        <p style={{textAlign:"center",color:"var(--muted)",marginTop:32,fontSize:13}}>© 2026 RYDER-CALLIX. All rights reserved.</p>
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

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Navbar />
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
        <Footer />
      </AuthProvider>
    </BrowserRouter>
  );
}
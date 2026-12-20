import { Link } from "react-router-dom";

export default function Home() {
  return (
    <>
      <section className="hero">
        <div className="container">
          <h1>Every Call. <span className="gradient-text">Smarter Conversations.</span></h1>
          <p>RYDER-CALLIX is an AI-powered voice call center that answers customers, resolves queries, and escalates when needed — 24/7.</p>
          <div style={{display:"flex",gap:12,justifyContent:"center",flexWrap:"wrap"}}>
            <Link to="/register" className="btn btn-primary">Start Free</Link>
            <Link to="/live-demo" className="btn btn-secondary">Try Live Demo</Link>
          </div>
          <div style={{marginTop:40}} className="waveform" style={{justifyContent:"center",display:"flex"}}>
            <span style={{height:12}}></span><span></span><span></span><span></span><span></span><span></span><span></span>
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container">
          <h2 className="section-title">Why RYDER-CALLIX?</h2>
          <p className="section-sub">A complete platform for AI voice support.</p>
          <div className="grid grid-3">
            {[
              {t:"AI Voice Agent", d:"Real-time browser voice conversations with speech-to-text and text-to-speech."},
              {t:"Smart FAQs", d:"Answer business questions instantly from your configured knowledge base."},
              {t:"Human Handoff", d:"Escalate complex cases to a human with full context preserved."},
              {t:"Call Analytics", d:"Track calls, durations, success rates and trends from real data."},
              {t:"Multi-language", d:"English and Roman Urdu support, subject to provider capability."},
              {t:"Secure", d:"Per-user data isolation, hashed passwords, protected routes."},
            ].map((f,i)=>(
              <div key={i} className="card feature-card">
                <h3>{f.t}</h3>
                <p style={{color:"var(--muted)"}}>{f.d}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="section" style={{background:"var(--surface)"}}>
        <div className="container">
          <h2 className="section-title">How it works</h2>
          <div className="grid grid-4">
            {["Customer speaks","AI transcribes","Gemini responds","Voice replies"].map((s,i)=>(
              <div key={i} className="card" style={{textAlign:"center"}}>
                <div style={{fontSize:32,fontWeight:700,color:"var(--coral)"}}>{i+1}</div>
                <div style={{fontWeight:600,marginTop:8}}>{s}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container" style={{textAlign:"center"}}>
          <h2 className="section-title">Ready to transform your calls?</h2>
          <Link to="/register" className="btn btn-primary">Get Started Today</Link>
        </div>
      </section>
    </>
  );
}
export default function HowItWorks() {
  const steps = [
    {t:"Sign up", d:"Create your business account in seconds."},
    {t:"Configure AI", d:"Add business info, FAQs, personality and voice."},
    {t:"Test agent", d:"Try the live voice demo from your browser."},
    {t:"Go live", d:"Share with customers and monitor analytics."},
  ];
  return (
    <section className="section">
      <div className="container">
        <h1 className="section-title">How It Works</h1>
        <div className="grid grid-2">
          {steps.map((s,i)=>(
            <div key={i} className="card">
              <div style={{fontSize:24,fontWeight:700,color:"var(--coral)",marginBottom:8}}>{i+1}. {s.t}</div>
              <p style={{color:"var(--muted)"}}>{s.d}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
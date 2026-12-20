export default function Features() {
  const features = [
    "Real-time browser voice conversations",
    "Deepgram speech-to-text and text-to-speech",
    "Gemini-powered natural responses",
    "Business FAQ management",
    "AI personality and instructions",
    "Call history and transcripts",
    "Call summaries and durations",
    "Human escalation workflow",
    "Analytics and reports",
    "Per-user data isolation",
    "Secure authentication",
    "Responsive dashboard",
  ];
  return (
    <section className="section">
      <div className="container">
        <h1 className="section-title">Features</h1>
        <p className="section-sub">Everything you need to run an AI call center.</p>
        <div className="grid grid-3">
          {features.map((f,i)=>(
            <div key={i} className="card"><h3 style={{fontSize:16}}>{f}</h3></div>
          ))}
        </div>
      </div>
    </section>
  );
}
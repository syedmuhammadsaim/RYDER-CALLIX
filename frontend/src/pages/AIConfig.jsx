import { useEffect, useState } from "react";
import { api } from "../api";
import Layout from "../components/Layout";

export default function AIConfig() {
  const [cfg, setCfg] = useState(null);
  const [faqs, setFaqs] = useState([]);
  const [business, setBusiness] = useState({ name: "", description: "" });
  const [q, setQ] = useState(""); const [a, setA] = useState("");
  const [msg, setMsg] = useState("");

  const load = () => {
    api.aiConfig().then(setCfg).catch(()=>{});
    api.faqs().then(setFaqs).catch(()=>setFaqs([]));
    api.business().then(setBusiness).catch(()=>{});
  };
  useEffect(() => { load(); }, []);

  const saveBusiness = async (e) => {
    e.preventDefault();
    await api.updateBusiness(business);
    setMsg("Business saved");
  };
  const saveCfg = async (e) => {
    e.preventDefault();
    await api.updateAIConfig(cfg);
    setMsg("AI config saved");
  };
  const addFaq = async (e) => {
    e.preventDefault();
    await api.createFaq({ question: q, answer: a });
    setQ(""); setA(""); load();
  };
  const delFaq = async (id) => { await api.deleteFaq(id); load(); };

  if (!cfg) return <Layout><div className="empty-state">Loading...</div></Layout>;

  return (
    <Layout>
      <h1>AI Configuration</h1>
      {msg && <div style={{color:"var(--mint)",marginBottom:12}}>{msg}</div>}

      <div className="card" style={{marginBottom:16}}>
        <h2>Business</h2>
        <form onSubmit={saveBusiness}>
          <div className="form-group"><label>Name</label><input value={business.name} onChange={e=>setBusiness({...business,name:e.target.value})} /></div>
          <div className="form-group"><label>Description</label><textarea value={business.description} onChange={e=>setBusiness({...business,description:e.target.value})} /></div>
          <button className="btn btn-primary" type="submit">Save</button>
        </form>
      </div>

      <div className="card" style={{marginBottom:16}}>
        <h2>AI Settings</h2>
        <form onSubmit={saveCfg}>
          <div className="form-group"><label>Personality</label><input value={cfg.personality} onChange={e=>setCfg({...cfg,personality:e.target.value})} /></div>
          <div className="form-group"><label>Language</label>
            <select value={cfg.language} onChange={e=>setCfg({...cfg,language:e.target.value})}>
              <option>English</option><option>Roman Urdu</option><option>English and Roman Urdu</option>
            </select>
          </div>
          <div className="form-group"><label>Voice</label>
            <select value={cfg.voice} onChange={e=>setCfg({...cfg,voice:e.target.value})}>
              <option value="female">Female</option><option value="male">Male</option>
            </select>
          </div>
          <div className="form-group"><label>Greeting</label><textarea value={cfg.greeting} onChange={e=>setCfg({...cfg,greeting:e.target.value})} /></div>
          <div className="form-group"><label>Business Info</label><textarea value={cfg.business_info} onChange={e=>setCfg({...cfg,business_info:e.target.value})} /></div>
          <div className="form-group"><label>Custom Instructions</label><textarea value={cfg.custom_instructions} onChange={e=>setCfg({...cfg,custom_instructions:e.target.value})} /></div>
          <div className="form-group"><label>Escalation Rules</label><textarea value={cfg.escalation_rules} onChange={e=>setCfg({...cfg,escalation_rules:e.target.value})} /></div>
          <button className="btn btn-primary" type="submit">Save</button>
        </form>
      </div>

      <div className="card">
        <h2>FAQs</h2>
        <form onSubmit={addFaq} style={{marginBottom:16}}>
          <div className="form-group"><label>Question</label><input value={q} onChange={e=>setQ(e.target.value)} required /></div>
          <div className="form-group"><label>Answer</label><textarea value={a} onChange={e=>setA(e.target.value)} required /></div>
          <button className="btn btn-mint" type="submit">Add FAQ</button>
        </form>
        {faqs.length === 0 ? <div className="empty-state">No FAQs yet</div> :
          faqs.map(f=>(
            <div key={f.id} style={{padding:12,borderBottom:"1px solid var(--border)",display:"flex",justifyContent:"space-between",alignItems:"center"}}>
              <div><strong>{f.question}</strong><br/><span style={{color:"var(--muted)"}}>{f.answer}</span></div>
              <button className="btn btn-secondary" onClick={()=>delFaq(f.id)}>Delete</button>
            </div>
          ))
        }
      </div>
    </Layout>
  );
}
import { useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../auth";
import { useNavigate } from "react-router-dom";
import Layout from "../components/Layout";

export default function Settings() {
  const [s, setS] = useState({ notifications_email: true, notifications_calls: true, data_retention_days: 90 });
  const { logout } = useAuth();
  const nav = useNavigate();
  useEffect(() => { api.settings().then(setS).catch(()=>{}); }, []);
  const save = async (e) => { e.preventDefault(); await api.updateSettings(s); alert("Saved"); };
  const del = async () => {
    if (!confirm("Delete account?")) return;
    await api.deleteAccount(); logout(); nav("/");
  };
  const exp = async () => {
    const d = await api.exportData();
    const blob = new Blob([JSON.stringify(d, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = "export.json"; a.click();
  };
  return (
    <Layout>
      <h1>Settings</h1>
      <div className="card" style={{marginBottom:16}}>
        <h2>Notifications</h2>
        <form onSubmit={save}>
          <div className="form-group"><label><input type="checkbox" checked={s.notifications_email} onChange={e=>setS({...s,notifications_email:e.target.checked})} /> Email notifications</label></div>
          <div className="form-group"><label><input type="checkbox" checked={s.notifications_calls} onChange={e=>setS({...s,notifications_calls:e.target.checked})} /> Call notifications</label></div>
          <div className="form-group"><label>Data retention (days)</label><input type="number" value={s.data_retention_days} onChange={e=>setS({...s,data_retention_days:+e.target.value})} /></div>
          <button className="btn btn-primary" type="submit">Save</button>
        </form>
      </div>
      <div className="card" style={{marginBottom:16}}>
        <h2>Data</h2>
        <button className="btn btn-secondary" onClick={exp}>Export Data</button>
      </div>
      <div className="card">
        <h2>Danger Zone</h2>
        <button className="btn btn-secondary" style={{background:"#fee",color:"var(--coral)"}} onClick={del}>Delete Account</button>
      </div>
    </Layout>
  );
}
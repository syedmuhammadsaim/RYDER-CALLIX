import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

export default function Register() {
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const { register } = useAuth();
  const nav = useNavigate();
  const submit = async (e) => {
    e.preventDefault(); setErr("");
    try { await register(email, name, password); nav("/app"); }
    catch (ex) { setErr(ex.message); }
  };
  return (
    <section className="section">
      <div className="container" style={{maxWidth:420}}>
        <h1 className="section-title">Register</h1>
        <form onSubmit={submit} className="card">
          {err && <div style={{color:"var(--coral)",marginBottom:12}}>{err}</div>}
          <div className="form-group"><label>Full Name</label><input value={name} onChange={e=>setName(e.target.value)} required /></div>
          <div className="form-group"><label>Email</label><input type="email" value={email} onChange={e=>setEmail(e.target.value)} required /></div>
          <div className="form-group"><label>Password</label><input type="password" value={password} onChange={e=>setPassword(e.target.value)} required /></div>
          <button className="btn btn-primary" type="submit" style={{width:"100%"}}>Create Account</button>
        </form>
        <p style={{textAlign:"center",marginTop:16,color:"var(--muted)"}}><a href="/">Back to Home</a></p>
      </div>
    </section>
  );
}
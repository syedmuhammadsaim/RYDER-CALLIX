import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api";
import Layout from "../components/Layout";

export default function CallDetail() {
  const { id } = useParams();
  const [call, setCall] = useState(null);
  useEffect(() => { api.callDetail(id).then(setCall).catch(()=>setCall(null)); }, [id]);
  if (!call) return <Layout><div className="empty-state"><h3>Loading...</h3></div></Layout>;
  return (
    <Layout>
      <h1>Call #{call.id}</h1>
      <div className="card" style={{marginBottom:16}}>
        <p><strong>Customer:</strong> {call.customer_name}</p>
        <p><strong>Status:</strong> {call.status}</p>
        <p><strong>Duration:</strong> {call.duration_seconds}s</p>
        <p><strong>Summary:</strong> {call.summary || "—"}</p>
      </div>
      <h2>Transcript</h2>
      <div className="card">
        {(call.transcripts || []).length === 0 ? <div className="empty-state">No transcript</div> :
          call.transcripts.map(t=>(
            <div key={t.id} className={`transcript-line ${t.role}`}>{t.role}: {t.text}</div>
          ))
        }
      </div>
    </Layout>
  );
}
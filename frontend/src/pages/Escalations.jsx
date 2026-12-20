import { useEffect, useState } from "react";
import { api } from "../api";
import Layout from "../components/Layout";

export default function Escalations() {
  const [items, setItems] = useState([]);
  const load = () => api.escalations().then(setItems).catch(()=>setItems([]));
  useEffect(() => { load(); }, []);
  return (
    <Layout>
      <h1>Escalations</h1>
      {items.length === 0 ? <div className="empty-state"><h3>No escalations</h3></div> :
        <div className="card">
          <table className="table">
            <thead><tr><th>ID</th><th>Customer</th><th>Status</th><th>Summary</th><th></th></tr></thead>
            <tbody>
              {items.map(e=>(
                <tr key={e.id}>
                  <td>{e.id}</td><td>{e.customer_name}</td><td>{e.status}</td><td>{e.summary}</td>
                  <td>{e.status !== "resolved" && <button className="btn btn-secondary" onClick={async()=>{await api.resolveEscalation(e.id);load();}}>Resolve</button>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      }
    </Layout>
  );
}
import { useState } from "react";
export default function Contact() {
  const [sent, setSent] = useState(false);
  return (
    <section className="section">
      <div className="container" style={{maxWidth:520}}>
        <h1 className="section-title">Contact</h1>
        {!sent ? (
          <form onSubmit={(e)=>{e.preventDefault();setSent(true);}} className="card">
            <div className="form-group"><label>Name</label><input required /></div>
            <div className="form-group"><label>Email</label><input type="email" required /></div>
            <div className="form-group"><label>Message</label><textarea rows={4} required /></div>
            <button className="btn btn-primary" type="submit">Send</button>
          </form>
        ) : <div className="card">Thanks! We will get back to you.</div>}
      </div>
    </section>
  );
}
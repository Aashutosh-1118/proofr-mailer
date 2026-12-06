import { useEffect, useState } from "react";
import { api } from "./api";

const initials = (name) =>
  name.split(" ").map((w) => w[0]).slice(0, 2).join("").toUpperCase();
const list = (s) => (s || "").split(/[;,]/).map((x) => x.trim()).filter(Boolean);

export default function FounderScreen({ id, match, profile, run }) {
  const [f, setF] = useState(null);
  const [mail, setMail] = useState(null);
  const [note, setNote] = useState("");

  useEffect(() => {
    setF(null);
    setMail(null);
    setNote("");
    if (!id) return;
    (async () => {
      const founder = await run(() => api.founder(id));
      if (!founder) return;
      setF(founder);
      const draft = await run(() => api.draft(profile, id));
      if (draft) setMail(draft);
    })();
  }, [id]);

  if (!id) return <section className="card"><p>Pick a person from step 2.</p></section>;
  if (!f) return <section className="card"><p>Loading...</p></section>;

  async function save() {
    const ok = await run(() => api.saveDraft(mail.outreach_id, mail.subject, mail.body));
    if (ok) setNote("Saved.");
  }
  async function sendTest() {
    await run(() => api.saveDraft(mail.outreach_id, mail.subject, mail.body));
    const ok = await run(() => api.sendTest(mail.outreach_id));
    if (ok) setNote(`Test email sent to ${ok.sent_to}. Check your inbox.`);
  }

  const chips = match ? match.why_relevant.split("; ") : [];
  const past = list(f.past_companies);
  const colleges = list(f.college);

  return (
    <div className="review">
      <section className="card email-card">
        {!mail && <p className="muted">Writing a draft...</p>}
        {mail && (
          <>
            <div className="email-subject">
              <span className="field-label">Subject</span>
              <input value={mail.subject} onChange={(e) => setMail({ ...mail, subject: e.target.value })} />
            </div>
            <textarea
              className="email-body"
              rows={13}
              value={mail.body}
              onChange={(e) => setMail({ ...mail, body: e.target.value })}
            />
            <div className="email-foot">
              <span className="muted">Test sends go only to your own address.</span>
              <div className="actions">
                <button onClick={save}>Save edits</button>
                <a className="btn" href={api.emlUrl(mail.outreach_id)} onClick={save}>Download .eml</a>
                <button className="primary" onClick={sendTest}>Send test to myself</button>
              </div>
            </div>
            {note && <p className="ok">{note}</p>}
          </>
        )}
      </section>

      <aside className="card profile-card">
        <div className="profile-top">
          <span className="avatar big">{initials(f.name)}</span>
          <div>
            <div className="profile-name">{f.name}</div>
            <div className="muted">{f.role} at {f.startup_name}</div>
            <div className="muted small">{f.city}</div>
          </div>
        </div>
        {!!chips.length && (
          <div className="chips">
            {chips.map((c) => <span key={c} className="chip">{c}</span>)}
          </div>
        )}

        <h4>Experience</h4>
        <ol className="timeline">
          <li>
            <strong>{f.role}, {f.startup_name}</strong>
            <span className="muted small">{f.stage} · {f.city}</span>
            <span className="small">{f.description}</span>
          </li>
          {past.map((p) => (
            <li key={p}><strong>{p}</strong><span className="muted small">Earlier role</span></li>
          ))}
          {colleges.map((c) => (
            <li key={c}><strong>{c}</strong><span className="muted small">Education</span></li>
          ))}
          {!past.length && !colleges.length && (
            <li><span className="muted small">No earlier background is listed on the public source.</span></li>
          )}
        </ol>
        {f.interests && <p className="small"><strong>Interests:</strong> {f.interests}</p>}
        <p className="small muted">Source: <a href={f.source_url} target="_blank" rel="noreferrer">public company page</a></p>
      </aside>
    </div>
  );
}

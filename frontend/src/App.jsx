import { useEffect, useState } from "react";
import { api } from "./api";
import ProfileWizard from "./ProfileWizard";
import PeopleScreen from "./People";
import FounderScreen from "./Founder";

const EMPTY = { name: "", college: "", city: "", past_companies: [], skills: [], interests: [] };
const STATUSES = ["drafted", "sent", "replied", "no_reply", "meeting_booked"];
const toList = (s) => s.split(",").map((x) => x.trim()).filter(Boolean);

function load() {
  try {
    return { ...EMPTY, ...JSON.parse(localStorage.getItem("profile") || "{}") };
  } catch {
    return EMPTY;
  }
}

export default function App() {
  const [tab, setTab] = useState("profile");
  const [profile, setProfile] = useState(load);
  const [matches, setMatches] = useState([]);
  const [founderId, setFounderId] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    localStorage.setItem("profile", JSON.stringify(profile));
  }, [profile]);

  async function run(fn) {
    setError("");
    setBusy(true);
    try {
      return await fn();
    } catch (e) {
      setError(e.message || "Something went wrong. Is the backend running?");
    } finally {
      setBusy(false);
    }
  }

  async function findPeople() {
    const res = await run(() => api.matches(profile));
    if (res) {
      setMatches(res);
      setTab("people");
    }
  }

  // Opening step 2 with no results yet runs the search with whatever profile is filled in.
  function goTo(key) {
    if (key === "people" && !matches.length) findPeople();
    else setTab(key);
  }

  return (
    <div className="shell">
      <aside className="rail">
        <div className="brand">Proofr Mailer</div>
        {STEP_CARDS.map(([key, num, title, text]) => (
          <button key={key} className={tab === key ? "step active" : "step"} onClick={() => goTo(key)}>
            <span className="step-num">{num}</span>
            <span className="step-title">{title}</span>
            <span className="step-text">{text}</span>
          </button>
        ))}
        <button className={tab === "tracker" ? "track active" : "track"} onClick={() => setTab("tracker")}>
          Track outreach
        </button>
      </aside>

      <main className="stage">
        {error && <div className="error">{error}</div>}
        {busy && <div className="busy">Working...</div>}

        {tab === "profile" && <ProfileWizard profile={profile} setProfile={setProfile} run={run} onNext={findPeople} />}
        {tab === "people" && (
          <PeopleScreen
            matches={matches}
            onOpen={(id) => {
              setFounderId(id);
              setTab("founder");
            }}
            onBack={() => setTab("profile")}
          />
        )}
        {tab === "founder" && <FounderScreen id={founderId} match={matches.find((m) => m.founder_id === founderId)} profile={profile} run={run} />}
        {tab === "tracker" && <TrackerScreen run={run} />}
      </main>
    </div>
  );
}

const STEP_CARDS = [
  ["profile", "1", "Add your background", "Upload your CV and tell us a little about yourself."],
  ["people", "2", "Find the right founders", "See founders ranked by relevance and what you have in common."],
  ["founder", "3", "Review and send emails", "We write a personal email from those connections. You review and send it."],
];

function TrackerScreen({ run }) {
  const [rows, setRows] = useState([]);
  const refresh = () => run(() => api.tracker()).then((r) => r && setRows(r));
  useEffect(() => { refresh(); }, []);

  async function change(id, status) {
    await run(() => api.setStatus(id, status));
    refresh();
  }

  return (
    <section className="card">
      <h2>Outreach tracker</h2>
      {!rows.length && <p className="muted">Nothing here yet. Write a draft in step 3.</p>}
      {!!rows.length && (
        <table>
          <thead>
            <tr><th>Person</th><th>Startup</th><th>Subject</th><th>Status</th></tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}>
                <td>{r.founder}</td>
                <td>{r.startup}</td>
                <td>{r.subject}</td>
                <td>
                  <select value={r.status} onChange={(e) => change(r.id, e.target.value)}>
                    {STATUSES.map((s) => <option key={s} value={s}>{s.replace("_", " ")}</option>)}
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}

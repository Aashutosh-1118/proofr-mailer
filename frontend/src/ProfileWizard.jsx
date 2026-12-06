import { useState } from "react";
import { api } from "./api";

const toList = (s) => s.split(",").map((x) => x.trim()).filter(Boolean);

const STEPS = [
  { title: "Upload your CV", hint: "We will read it and fill in what we can. You can fix anything after." },
  { title: "What is your name, and which city are you in?", hint: "Founders in your city are easier to meet." },
  { title: "Where did you study and work?", hint: "A shared college or company is the strongest reason for a founder to reply." },
  { title: "What are you good at?", hint: "Separate items with commas." },
  { title: "What do you spend real time on outside college or work?", hint: "Write a few lines in your own words. We pick out the interests." },
];

const STOP = new Set("about after again also always because been before being between both came come could each every from have here into just like made make many more most much must only other over really some such than that their them then there these they this those through very want went were what when where which while will with would your i'm i've and the for are but not you all can had has her him his its our out she was who why how get got lot".split(" "));
const keywords = (text) => {
  const seen = [];
  (text.toLowerCase().match(/[a-z][a-z+#.]{3,}/g) || []).forEach((w) => {
    if (!STOP.has(w) && !seen.includes(w)) seen.push(w);
  });
  return seen.slice(0, 12);
};

const ROWS = [
  ["name", "Name"],
  ["city", "City"],
  ["college", "College"],
  ["past_companies", "Past companies"],
  ["skills", "Skills"],
  ["interests", "Interests"],
];

const show = (v) => (Array.isArray(v) ? v.join(", ") : v || "");

export default function ProfileWizard({ profile, setProfile, run, onNext }) {
  const [step, setStep] = useState(0);
  const [cvKeys, setCvKeys] = useState([]);
  const set = (k, v) => setProfile({ ...profile, [k]: v });
  const last = step === STEPS.length - 1;

  async function onFile(e) {
    const file = e.target.files[0];
    if (!file) return;
    const res = await run(() => api.uploadCv(file));
    if (res) {
      setProfile({ ...profile, ...res });
      setCvKeys(Object.keys(res).filter((k) => show(res[k])));
      setStep(1);
    }
  }

  const fromCv = ROWS.filter(([k]) => cvKeys.includes(k) && show(profile[k]));
  const fromAnswers = ROWS.filter(([k]) => !cvKeys.includes(k) && show(profile[k]));

  return (
    <div className="wizard">
      <section className="card wizard-main">
        <div className="progress"><div style={{ width: `${((step + 1) / STEPS.length) * 100}%` }} /></div>
        <h2>{STEPS[step].title}</h2>
        <p className="muted">{STEPS[step].hint}</p>

        {step === 0 && (
          <>
            <input type="file" accept=".pdf,.txt" onChange={onFile} />
            <p className="muted">No CV handy? Skip this and answer a few questions instead.</p>
          </>
        )}
        {step === 1 && (
          <>
            <label>Name<input value={profile.name} onChange={(e) => set("name", e.target.value)} /></label>
            <label>City<input value={profile.city} onChange={(e) => set("city", e.target.value)} /></label>
          </>
        )}
        {step === 2 && (
          <>
            <label>College<input value={profile.college} onChange={(e) => set("college", e.target.value)} /></label>
            <label>
              Past companies
              <input value={profile.past_companies.join(", ")} onChange={(e) => set("past_companies", toList(e.target.value))} />
            </label>
          </>
        )}
        {step === 3 && (
          <>
            <label>
              Skills
              <input value={profile.skills.join(", ")} onChange={(e) => set("skills", toList(e.target.value))} />
            </label>
          </>
        )}
        {step === 4 && (
          <>
            <textarea
              className="about"
              rows={6}
              placeholder="For example: I play chess, I build small apps on weekends, and I volunteer with an NGO."
              value={profile.about || ""}
              onChange={(e) => setProfile({ ...profile, about: e.target.value, interests: keywords(e.target.value) })}
            />
            {!!profile.interests.length && (
              <div className="chips">
                {profile.interests.map((k) => <span key={k} className="chip">{k}</span>)}
              </div>
            )}
          </>
        )}

        <div className="actions wizard-actions">
          <button className="back" disabled={step === 0} onClick={() => setStep(step - 1)} aria-label="Back">&larr;</button>
          {last ? (
            <button className="primary wide" onClick={onNext}>Find the right founders &rarr;</button>
          ) : (
            <button className="primary wide" onClick={() => setStep(step + 1)}>{step === 0 ? "Skip for now" : "Continue"} &rarr;</button>
          )}
        </div>
      </section>

      <aside className="card read-panel">
        <h3>What we read</h3>
        {!fromCv.length && !fromAnswers.length && <p className="muted">Nothing yet. Upload a CV or answer the questions.</p>}
        {!!fromCv.length && <div className="read-label">From your CV</div>}
        {fromCv.map(([k, label]) => (
          <div className="read-row" key={k}><span>{label}</span><strong>{show(profile[k])}</strong></div>
        ))}
        {!!fromAnswers.length && <div className="read-label answers">From your answers</div>}
        {fromAnswers.map(([k, label]) => (
          <div className="read-row answer" key={k}><span>{label}</span><strong>{show(profile[k])}</strong></div>
        ))}
      </aside>
    </div>
  );
}

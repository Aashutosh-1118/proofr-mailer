const initials = (name) =>
  name.split(" ").map((w) => w[0]).slice(0, 2).join("").toUpperCase();

export default function PeopleScreen({ matches, onOpen, onBack }) {
  if (!matches.length) {
    return (
      <section className="card">
        <p>No results yet. Add your background first.</p>
        <button onClick={onBack}>Go to step 1</button>
      </section>
    );
  }
  return (
    <section>
      <div className="people-head">
        <h2>People</h2>
        <span className="muted"><strong>{matches.length}</strong> ranked for you</span>
      </div>
      <div className="table-card">
        <table className="people-table">
          <thead>
            <tr>
              <th>Rank</th>
              <th>Person</th>
              <th>Role</th>
              <th>Company</th>
              <th>Location</th>
              <th>Connection</th>
            </tr>
          </thead>
          <tbody>
            {matches.map((m, i) => (
              <tr key={m.founder_id} className={i === 0 ? "first" : ""} onClick={() => onOpen(m.founder_id)}>
                <td className="rank">{i + 1}</td>
                <td>
                  <span className="person">
                    <span className="avatar">{initials(m.name)}</span>
                    <span className="person-name">{m.name}</span>
                  </span>
                </td>
                <td>{m.role}</td>
                <td>{m.startup}</td>
                <td>{m.city}</td>
                <td>
                  <div className="conn">{m.connection}</div>
                  <div className="conn-why">{m.why_relevant}</div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api } from "../api";

export default function PeopleSearch() {
  const [params, setParams] = useSearchParams();
  const [people, setPeople] = useState([]);
  const [q, setQ] = useState(params.get("q") || "");
  const [industry, setIndustry] = useState(params.get("industry") || "");
  const [technical, setTechnical] = useState(params.get("technical") || "");

  useEffect(() => {
    const p = {};
    if (params.get("q")) p.q = params.get("q");
    if (params.get("industry")) p.industry = params.get("industry");
    if (params.get("technical")) p.technical = params.get("technical");
    api.searchPeople(p).then(setPeople);
  }, [params]);

  const submit = (e) => {
    e.preventDefault();
    const next = new URLSearchParams();
    if (q) next.set("q", q);
    if (industry) next.set("industry", industry);
    if (technical) next.set("technical", technical);
    setParams(next);
  };

  return (
    <>
      <h1>People</h1>
      <div className="tab-bar">
        <Link to="/search">Projects</Link>
        <Link to="/search/people" className="active">
          People
        </Link>
      </div>
      <form className="filter-bar" onSubmit={submit}>
        <div className="form-group">
          <label>Name</label>
          <input value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
        <div className="form-group">
          <label>Industry</label>
          <input value={industry} onChange={(e) => setIndustry(e.target.value)} />
        </div>
        <div className="form-group">
          <label>Background</label>
          <select value={technical} onChange={(e) => setTechnical(e.target.value)}>
            <option value="">Any</option>
            <option value="yes">Technical</option>
            <option value="no">Non-technical</option>
          </select>
        </div>
        <button className="btn btn-secondary" type="submit">
          Search
        </button>
      </form>
      {people.map((p) => (
        <Link key={p.id} to={`/users/${p.username}`} className="card" style={{ display: "block" }}>
          <strong>{p.full_name}</strong>
          <p className="meta" style={{ marginTop: "0.35rem" }}>
            {p.technical_label}
            {p.industry ? ` · ${p.industry}` : ""}
            {p.location ? ` · ${p.location}` : ""}
          </p>
        </Link>
      ))}
      {!people.length && <p className="empty">No people found.</p>}
    </>
  );
}

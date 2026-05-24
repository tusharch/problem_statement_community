import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api } from "../api";
import ProblemCard from "../components/ProblemCard";

export default function Search() {
  const [params, setParams] = useSearchParams();
  const [problems, setProblems] = useState([]);
  const [q, setQ] = useState(params.get("q") || "");
  const [tag, setTag] = useState(params.get("tag") || "");
  const [industry, setIndustry] = useState(params.get("industry") || "");
  const [sort, setSort] = useState(params.get("sort") || "newest");

  const load = () => {
    const p = { sort };
    if (q) p.q = q;
    if (tag) p.tag = tag;
    if (industry) p.industry = industry;
    api.problems(p).then(setProblems);
  };

  useEffect(() => {
    load();
  }, [params]);

  const submit = (e) => {
    e.preventDefault();
    const next = new URLSearchParams();
    if (q) next.set("q", q);
    if (tag) next.set("tag", tag);
    if (industry) next.set("industry", industry);
    next.set("sort", sort);
    setParams(next);
  };

  return (
    <>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1>Projects</h1>
        <Link to="/problems/new" className="btn btn-primary btn-sm">
          + Post
        </Link>
      </div>
      <div className="tab-bar">
        <Link to="/search" className="active">
          Projects
        </Link>
        <Link to="/search/people">People</Link>
      </div>
      <form className="filter-bar" onSubmit={submit}>
        <div className="form-group">
          <label>Keywords</label>
          <input value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
        <div className="form-group">
          <label>Tag</label>
          <input value={tag} onChange={(e) => setTag(e.target.value)} />
        </div>
        <div className="form-group">
          <label>Industry</label>
          <input value={industry} onChange={(e) => setIndustry(e.target.value)} />
        </div>
        <div className="form-group">
          <label>Sort</label>
          <select value={sort} onChange={(e) => setSort(e.target.value)}>
            <option value="newest">Most recent</option>
            <option value="liked">Most liked</option>
            <option value="commented">Most commented</option>
            <option value="hot">Hot</option>
            <option value="pain">Highest pain</option>
          </select>
        </div>
        <button className="btn btn-secondary" type="submit">
          Search
        </button>
      </form>
      {problems.map((p) => (
        <ProblemCard key={p.id} problem={p} />
      ))}
      {!problems.length && <p className="empty">No problems found.</p>}
    </>
  );
}

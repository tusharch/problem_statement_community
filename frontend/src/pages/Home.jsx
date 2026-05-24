import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../auth";
import { api } from "../api";
import ProblemCard from "../components/ProblemCard";
import Landing from "./Landing";

export default function Home() {
  const { user, loading } = useAuth();
  const [data, setData] = useState(null);

  useEffect(() => {
    if (!user) return;
    api.home().then(setData).catch(console.error);
  }, [user]);

  if (loading) return <p className="empty">Loading…</p>;
  if (!user) return <Landing />;

  return (
    <>
      <section className="hero">
        <h1>Welcome back, {user.first_name}.</h1>
        <p>Explore problems or post one the community can sharpen.</p>
        <div className="hero-actions">
          <Link to="/search" className="btn btn-primary">
            Browse projects
          </Link>
          <Link to="/problems/new" className="btn btn-secondary">
            Post a problem
          </Link>
        </div>
      </section>
      {data && (
        <>
          <h2 className="section-title">Recent</h2>
          {data.recent.map((p) => (
            <ProblemCard key={p.id} problem={p} />
          ))}
          <h2 className="section-title">Most liked</h2>
          {data.top_liked.map((p) => (
            <ProblemCard key={p.id} problem={p} />
          ))}
        </>
      )}
    </>
  );
}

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
        <p className="hint" style={{ marginBottom: "0.5rem" }}>
          Welcome back, {user.first_name}.
        </p>
        <h1>The Home of Unsolved Problems</h1>
        <p>
          Most startup communities start with ideas. We start with problems and use cases.
          Create a profile with your background, discover important real-world problems,
          validate them with a community, and connect with founders capable of building
          solutions.
        </p>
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

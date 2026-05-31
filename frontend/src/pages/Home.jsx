import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../auth";
import { api } from "../api";
import ProblemCard from "../components/ProblemCard";

export default function Home() {
  const { user, loading } = useAuth();
  const [data, setData] = useState(null);

  useEffect(() => {
    api.home().then(setData).catch(console.error);
  }, []);

  if (loading) return <p className="empty">Loading…</p>;

  return (
    <div className="home-page">
      <section className="hero hero--home">
        {user && (
          <p className="hint" style={{ marginBottom: "0.5rem" }}>
            Welcome back, {user.first_name}.
          </p>
        )}
        <h1>The Home of Unsolved Problems</h1>
        <p>
          Most startup communities start with ideas. We start with problems and use cases.
          Create a profile with your background, discover important real-world problems,
          validate them with a community, and connect with founders capable of building
          solutions.
        </p>
        <div className="hero-actions">
          {user ? (
            <>
              <Link to="/search" className="btn btn-primary">
                Browse projects
              </Link>
              <Link to="/problems/new" className="btn btn-secondary">
                Post a problem
              </Link>
            </>
          ) : (
            <>
              <Link to="/login" className="btn btn-secondary">
                Sign in
              </Link>
              <Link to="/register" className="btn btn-primary">
                Sign up
              </Link>
            </>
          )}
        </div>
      </section>

      {data && (
        <div className="home-feed">
          <section className="home-feed__section">
            <h2 className="section-title">Recent</h2>
            {data.recent.length > 0 ? (
              <div className="home-feed__grid">
                {data.recent.map((p) => (
                  <ProblemCard key={p.id} problem={p} />
                ))}
              </div>
            ) : (
              <p className="empty">No problems posted yet.</p>
            )}
          </section>
          <section className="home-feed__section">
            <h2 className="section-title">Most liked</h2>
            {data.top_liked.length > 0 ? (
              <div className="home-feed__grid">
                {data.top_liked.map((p) => (
                  <ProblemCard key={p.id} problem={p} />
                ))}
              </div>
            ) : (
              <p className="empty">No likes yet.</p>
            )}
          </section>
        </div>
      )}
      {!data && !loading && <p className="empty">Loading problems…</p>}
    </div>
  );
}

import { Link } from "react-router-dom";

export default function ProblemCard({ problem }) {
  return (
    <article className="card">
      <h3>
        <Link to={`/problems/${problem.id}`}>{problem.title}</Link>
      </h3>
      <p style={{ color: "var(--muted)", fontSize: "0.9rem" }}>
        {problem.industry} · Pain {problem.pain_level}/10
      </p>
      <p>{problem.summary}</p>
      <div className="meta">
        <span>👍 {problem.like_count}</span>
        <span>💬 {problem.comment_count}</span>
        <span>
          by{" "}
          <Link to={`/users/${problem.author.username}`}>
            {problem.author.full_name}
          </Link>
        </span>
        {problem.tag_list?.map((t) => (
          <span key={t} className="tag">
            {t}
          </span>
        ))}
      </div>
    </article>
  );
}

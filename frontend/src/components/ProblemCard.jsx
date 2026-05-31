import { Link } from "react-router-dom";
import ThumbUpIcon from "./ThumbUpIcon";
import CommentIcon from "./CommentIcon";

export default function ProblemCard({ problem }) {
  return (
    <article className="card problem-card">
      <div className="problem-card__header">
        <span className="problem-card__pain">Pain {problem.pain_level}/10</span>
        <span className="problem-card__industry">{problem.industry}</span>
      </div>
      <h3 className="problem-card__title">
        <Link to={`/problems/${problem.id}`}>{problem.title}</Link>
      </h3>
      <p className="problem-card__summary">{problem.summary}</p>
      <div className="problem-card__meta">
        <span className="meta-like">
          <ThumbUpIcon size={15} className="icon-like" />
          {problem.like_count}
        </span>
        <span className="meta-comment">
          <CommentIcon size={15} className="icon-comment" />
          {problem.comment_count}
        </span>
        <span className="problem-card__author">
          by{" "}
          <Link to={`/users/${problem.author.username}`}>
            {problem.author.full_name}
          </Link>
        </span>
      </div>
      {problem.tag_list?.length > 0 && (
        <div className="problem-card__tags">
          {problem.tag_list.map((t) => (
            <span key={t} className="tag tag--card">
              {t}
            </span>
          ))}
        </div>
      )}
    </article>
  );
}

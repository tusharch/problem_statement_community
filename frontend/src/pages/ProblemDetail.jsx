import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useAuth } from "../auth";
import { api } from "../api";
import ThumbUpIcon from "../components/ThumbUpIcon";

export default function ProblemDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const [problem, setProblem] = useState(null);
  const [comments, setComments] = useState([]);
  const [text, setText] = useState("");
  const [msg, setMsg] = useState("");

  const load = () => {
    api.problem(id).then(setProblem);
    api.comments(id).then(setComments);
  };

  useEffect(() => {
    load();
  }, [id]);

  if (!problem) return <p className="empty">Loading…</p>;

  const react = async (v) => {
    await api.react(id, v);
    load();
  };

  const postComment = async (e) => {
    e.preventDefault();
    await api.addComment(id, text);
    setText("");
    load();
  };

  const connect = async () => {
    await api.connectProblem(id, msg);
    setMsg("");
    alert("Connection request sent");
  };

  return (
    <>
      <div className="meta">
        <span className="tag">Pain {problem.pain_level}/10</span>
        <span className="tag">{problem.industry}</span>
        <Link to={`/users/${problem.author.username}`}>{problem.author.full_name}</Link>
      </div>
      <h1 style={{ margin: "0.5rem 0 1rem" }}>{problem.title}</h1>
      <div className="body-block">{problem.body}</div>
      {problem.attachments?.length > 0 && (
        <p>
          {problem.attachments.map((a) => (
            <a key={a.url} href={a.url} target="_blank" rel="noreferrer" style={{ marginRight: "1rem" }}>
              {a.name}
            </a>
          ))}
        </p>
      )}
      <div className="reaction-bar">
        <button
          type="button"
          className={`btn btn-secondary btn-sm reaction-btn reaction-btn--like ${problem.user_reaction === 1 ? "active" : ""}`}
          onClick={() => react(1)}
        >
          <ThumbUpIcon size={18} className="icon-like" />
          {problem.like_count}
        </button>
        <button
          type="button"
          className={`btn btn-secondary btn-sm ${problem.user_reaction === -1 ? "active" : ""}`}
          onClick={() => react(-1)}
        >
          👎 {problem.dislike_count}
        </button>
      </div>
      {user && user.id !== problem.author.id && (
        <div className="card" style={{ marginTop: "1rem" }}>
          <p className="hint">Connect with {problem.author.full_name}</p>
          <textarea value={msg} onChange={(e) => setMsg(e.target.value)} rows={2} placeholder="Optional message" />
          <button type="button" className="btn btn-primary btn-sm" style={{ marginTop: "0.5rem" }} onClick={connect}>
            Send connection request
          </button>
        </div>
      )}
      <h2 className="section-title">Comments</h2>
      {comments.map((c) => (
        <div key={c.id} className="card">
          <p className="meta">
            <Link to={`/users/${c.author.username}`}>{c.author.full_name}</Link>
          </p>
          <p>{c.body}</p>
        </div>
      ))}
      <form className="form-card" onSubmit={postComment} style={{ marginTop: "1rem" }}>
        <div className="form-group">
          <label>Add comment</label>
          <textarea value={text} onChange={(e) => setText(e.target.value)} required minLength={5} rows={3} />
        </div>
        <button className="btn btn-primary" type="submit">
          Post
        </button>
      </form>
    </>
  );
}

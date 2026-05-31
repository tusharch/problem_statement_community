import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../auth";
import { api } from "../api";
import ProblemCard from "../components/ProblemCard";

export default function Profile() {
  const { user } = useAuth();
  const [tab, setTab] = useState("posts");
  const [posts, setPosts] = useState([]);
  const [comments, setComments] = useState([]);
  const [connections, setConnections] = useState([]);

  useEffect(() => {
    api.myPosts().then(setPosts);
    api.myComments().then(setComments);
    api.connections().then(setConnections);
  }, []);

  const accept = async (id) => {
    await api.manageConnection(id, "accept");
    api.connections().then(setConnections);
  };

  return (
    <>
      <div className="profile-header">
        {user.photo_url ? (
          <img src={user.photo_url} alt="" className="avatar" />
        ) : (
          <div className="avatar-ph">{user.first_name[0]}</div>
        )}
        <div>
          <h1>{user.full_name}</h1>
          <p className="meta">
            @{user.username} · {user.technical_label} · {user.industry}
          </p>
          <p className="meta">{user.location}</p>
          {user.linkedin_url && (
            <a href={user.linkedin_url} target="_blank" rel="noreferrer">
              LinkedIn
            </a>
          )}
        </div>
      </div>
      <div className="tab-bar">
        <button type="button" className={tab === "posts" ? "active" : ""} onClick={() => setTab("posts")}>
          My posts
        </button>
        <button type="button" className={tab === "comments" ? "active" : ""} onClick={() => setTab("comments")}>
          My comments
        </button>
        <button type="button" className={tab === "connections" ? "active" : ""} onClick={() => setTab("connections")}>
          Connections
        </button>
      </div>
      {tab === "posts" && posts.map((p) => <ProblemCard key={p.id} problem={p} />)}
      {tab === "comments" &&
        comments.map((c) => (
          <div key={c.id} className="card">
            <Link to={`/problems/${c.problem_id}`}>{c.problem_title}</Link>
            <p>{c.body}</p>
          </div>
        ))}
      {tab === "connections" &&
        connections.map((c) => {
          const other =
            c.requester.id === user.id ? c.recipient : c.requester;
          return (
            <div key={c.id} className="card">
              <Link to={`/users/${other.username}`}>{other.full_name}</Link>
              <span className="tag" style={{ marginLeft: "0.5rem" }}>
                {c.status}
              </span>
              {c.status === "pending" && c.recipient.id === user.id && (
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  style={{ marginLeft: "0.5rem" }}
                  onClick={() => accept(c.id)}
                >
                  Accept
                </button>
              )}
              {c.status === "accepted" && (
                <Link to={`/inbox/${other.username}`} className="btn btn-secondary btn-sm" style={{ marginLeft: "0.5rem" }}>
                  Message
                </Link>
              )}
            </div>
          );
        })}
    </>
  );
}

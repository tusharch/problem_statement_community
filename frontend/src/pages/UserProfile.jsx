import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import ProblemCard from "../components/ProblemCard";

export default function UserProfile() {
  const { username } = useParams();
  const [user, setUser] = useState(null);
  const [posts, setPosts] = useState([]);

  useEffect(() => {
    api.getUser(username).then(setUser);
    api.problems({ q: "", sort: "newest" }).then((all) =>
      setPosts(all.filter((p) => p.author.username === username))
    );
  }, [username]);

  const connect = async () => {
    await fetch(`/api/connections/users/${username}`, {
      method: "POST",
      headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
      body: new FormData(),
    });
    alert("Request sent");
  };

  if (!user) return <p className="empty">Loading…</p>;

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
            {user.technical_label} · {user.industry} · {user.location}
          </p>
          {user.linkedin_url && (
            <a href={user.linkedin_url} target="_blank" rel="noreferrer">
              LinkedIn
            </a>
          )}
          <button type="button" className="btn btn-secondary btn-sm" style={{ marginTop: "0.75rem" }} onClick={connect}>
            Connect
          </button>
        </div>
      </div>
      <h2 className="section-title">Posts</h2>
      {posts.map((p) => (
        <ProblemCard key={p.id} problem={p} />
      ))}
      {!posts.length && <p className="empty">No posts yet.</p>}
    </>
  );
}

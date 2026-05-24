import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

export default function Inbox() {
  const [partners, setPartners] = useState([]);

  useEffect(() => {
    api.inboxPartners().then(setPartners);
  }, []);

  return (
    <>
      <h1>Inbox</h1>
      <p className="hint" style={{ marginBottom: "1rem" }}>
        Message accepted connections only.
      </p>
      {partners.map((p) => (
        <Link key={p.id} to={`/inbox/${p.username}`} className="card" style={{ display: "block" }}>
          {p.full_name} <span className="meta">@{p.username}</span>
        </Link>
      ))}
      {!partners.length && <p className="empty">No conversations yet.</p>}
    </>
  );
}

import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useAuth } from "../auth";
import { api } from "../api";

export default function InboxThread() {
  const { username } = useParams();
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState("");

  const load = () => api.inboxThread(username).then(setMessages);

  useEffect(() => {
    load();
  }, [username]);

  const send = async (e) => {
    e.preventDefault();
    await api.sendMessage(username, text);
    setText("");
    load();
  };

  return (
    <>
      <p>
        <Link to="/inbox">← Inbox</Link>
      </p>
      <h1 style={{ margin: "0.5rem 0 1rem" }}>@{username}</h1>
      <div className="chat-thread">
        {messages.map((m) => (
          <div
            key={m.id}
            className={`chat-bubble ${m.sender_id === user.id ? "mine" : ""}`}
          >
            <p>{m.body}</p>
          </div>
        ))}
      </div>
      <form className="form-card" onSubmit={send}>
        <div className="form-group">
          <label>Message</label>
          <textarea value={text} onChange={(e) => setText(e.target.value)} required rows={3} />
        </div>
        <button className="btn btn-primary" type="submit">
          Send
        </button>
      </form>
    </>
  );
}

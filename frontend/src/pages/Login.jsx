import { useState } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "../auth";
import Logo from "../components/Logo";

export default function Login() {
  const { login, user } = useAuth();
  const nav = useNavigate();
  const loc = useLocation();
  const [err, setErr] = useState("");

  if (user) {
    nav(loc.state?.from || "/");
    return null;
  }

  const submit = async (e) => {
    e.preventDefault();
    setErr("");
    const fd = new FormData(e.target);
    try {
      await login(fd.get("login"), fd.get("password"));
      nav(loc.state?.from || "/");
    } catch (ex) {
      setErr(ex.message);
    }
  };

  return (
    <>
      <Logo variant="auth" />
      <h1 style={{ marginBottom: "1rem", textAlign: "center" }}>Sign in</h1>
      <form className="form-card" onSubmit={submit}>
        {err && <p className="error">{err}</p>}
        <div className="form-group">
          <label>Username or email</label>
          <input name="login" required />
        </div>
        <div className="form-group">
          <label>Password</label>
          <input name="password" type="password" required />
        </div>
        <button className="btn btn-primary" type="submit">
          Sign in
        </button>
        <p className="hint" style={{ marginTop: "1rem" }}>
          New? <Link to="/register">Create a free account</Link>
        </p>
      </form>
    </>
  );
}

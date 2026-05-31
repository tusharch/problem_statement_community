import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import FileUpload from "../components/FileUpload";
import TechSelect from "../components/TechSelect";
import Logo from "../components/Logo";

export default function Register() {
  const { register } = useAuth();
  const nav = useNavigate();
  const [tech, setTech] = useState("");
  const [err, setErr] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setErr("");
    if (!tech) {
      setErr("Select technical or non-technical.");
      return;
    }
    const fd = new FormData(e.target);
    fd.set("is_technical", tech);
    try {
      await register(fd);
      nav("/");
    } catch (ex) {
      setErr(ex.message);
    }
  };

  return (
    <>
      <Logo variant="auth" />
      <h1 style={{ marginBottom: "0.5rem", textAlign: "center" }}>Sign up</h1>
      <p className="hint" style={{ marginBottom: "1.5rem" }}>
        Free to join. All fields marked * are required.
      </p>
      <form className="form-card form-wide" onSubmit={submit} style={{ maxWidth: 720 }}>
        {err && <p className="error">{err}</p>}
        <div className="form-row">
          <div className="form-group">
            <label>Username *</label>
            <input name="username" required minLength={3} />
          </div>
          <div className="form-group">
            <label>Email *</label>
            <input name="email" type="email" required />
          </div>
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Password *</label>
            <input name="password" type="password" required minLength={8} />
          </div>
          <div className="form-group">
            <label>First name *</label>
            <input name="first_name" required />
          </div>
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Last name *</label>
            <input name="last_name" required />
          </div>
          <div className="form-group">
            <label>Location *</label>
            <input name="location" required placeholder="City, Country" />
          </div>
        </div>
        <div className="form-group">
          <label>LinkedIn URL *</label>
          <input name="linkedin_url" type="url" required placeholder="https://linkedin.com/in/you" />
        </div>
        <div className="form-group">
          <label>Industry *</label>
          <input name="industry" required placeholder="e.g. Fintech, Healthcare" />
        </div>
        <TechSelect value={tech} onChange={setTech} />
        <FileUpload
          name="photo"
          label="Profile photo"
          hint="JPG, PNG or WebP"
          accept="image/*"
          optional
        />
        <p className="section-title">Resume or experience + education</p>
        <FileUpload
          name="resume"
          label="Resume"
          hint="PDF or Word"
          accept=".pdf,.doc,.docx"
          optional
        />
        <div className="form-group">
          <label>Experience</label>
          <textarea name="experience" rows={4} placeholder="Required if no resume" />
        </div>
        <div className="form-group">
          <label>Education</label>
          <textarea name="education" rows={3} placeholder="Required if no resume" />
        </div>
        <button className="btn btn-primary" type="submit">
          Create account
        </button>
        <p className="hint" style={{ marginTop: "1rem" }}>
          Have an account? <Link to="/login">Sign in</Link>
        </p>
      </form>
    </>
  );
}

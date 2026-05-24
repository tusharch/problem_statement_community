import { useNavigate } from "react-router-dom";
import { api } from "../api";

export default function NewProblem() {
  const nav = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const files = e.target.attachments?.files;
    if (files?.length) {
      for (const f of files) fd.append("attachments", f);
    }
    const p = await api.createProblem(fd);
    nav(`/problems/${p.id}`);
  };

  return (
    <>
      <h1 style={{ marginBottom: "1rem" }}>Post a problem</h1>
      <form className="form-card" onSubmit={submit} style={{ maxWidth: 720 }}>
        <div className="form-group">
          <label>Title * (max 200)</label>
          <input name="title" required maxLength={200} minLength={10} />
        </div>
        <div className="form-group">
          <label>Domain / industry *</label>
          <input name="industry" required />
        </div>
        <div className="form-group">
          <label>Description *</label>
          <textarea name="body" required minLength={80} rows={12} />
        </div>
        <div className="form-group">
          <label>Pain rating * (1–10)</label>
          <input name="pain_level" type="number" min={1} max={10} defaultValue={7} required />
        </div>
        <div className="form-group">
          <label>Tags</label>
          <input name="tags" placeholder="comma-separated" />
        </div>
        <div className="form-group">
          <label>Attachments (optional)</label>
          <input name="attachments" type="file" multiple accept="image/*,.pdf" />
        </div>
        <button className="btn btn-primary" type="submit">
          Publish
        </button>
      </form>
    </>
  );
}

import { useState } from "react";

export default function FileUpload({ name, label, hint, accept, onChange, optional }) {
  const [fileName, setFileName] = useState("");

  return (
    <div className="form-group">
      <label>{label}{optional ? " (optional)" : ""}</label>
      <div className={`file-upload ${fileName ? "has-file" : ""}`}>
        <input
          type="file"
          name={name}
          accept={accept}
          onChange={(e) => {
            const f = e.target.files?.[0];
            setFileName(f?.name || "");
            onChange?.(f);
          }}
        />
        <div className="file-upload-icon">📷</div>
        <div className="file-upload-label">Click to upload</div>
        <div className="file-upload-hint">{hint || "or drag and drop"}</div>
        {fileName && <div className="file-name">{fileName}</div>}
      </div>
    </div>
  );
}

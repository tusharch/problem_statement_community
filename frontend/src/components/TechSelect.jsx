export default function TechSelect({ value, onChange, required = true }) {
  return (
    <div className="form-group">
      <label>Background {required && "*"}</label>
      <div className="tech-select">
        <div className="tech-option">
          <input
            type="radio"
            name="is_technical"
            id="tech-yes"
            value="yes"
            checked={value === "yes"}
            onChange={() => onChange("yes")}
            required={required}
          />
          <label htmlFor="tech-yes">
            <strong>Technical</strong>
            <span>Engineering, product, data</span>
          </label>
        </div>
        <div className="tech-option">
          <input
            type="radio"
            name="is_technical"
            id="tech-no"
            value="no"
            checked={value === "no"}
            onChange={() => onChange("no")}
          />
          <label htmlFor="tech-no">
            <strong>Non-technical</strong>
            <span>Ops, sales, domain expert</span>
          </label>
        </div>
      </div>
    </div>
  );
}

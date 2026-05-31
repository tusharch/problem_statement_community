import { useEffect, useRef, useState } from "react";

export default function LocationInput({ required = false }) {
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const wrapRef = useRef(null);

  useEffect(() => {
    const q = query.trim();
    if (q.length < 2) {
      setSuggestions([]);
      setOpen(false);
      return;
    }

    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await fetch(`/api/locations/search?q=${encodeURIComponent(q)}`);
        if (!res.ok) throw new Error("search failed");
        const data = await res.json();
        setSuggestions(data);
        setOpen(data.length > 0);
      } catch {
        setSuggestions([]);
        setOpen(false);
      } finally {
        setLoading(false);
      }
    }, 400);

    return () => clearTimeout(timer);
  }, [query]);

  useEffect(() => {
    const onClickOutside = (e) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", onClickOutside);
    return () => document.removeEventListener("mousedown", onClickOutside);
  }, []);

  const pick = (value) => {
    setQuery(value);
    setOpen(false);
  };

  return (
    <div className="form-group location-input" ref={wrapRef}>
      <label>Location {required ? "*" : ""}</label>
      <input
        name="location"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onFocus={() => suggestions.length > 0 && setOpen(true)}
        required={required}
        placeholder="Start typing any city in the world…"
        autoComplete="off"
        aria-autocomplete="list"
        aria-expanded={open}
      />
      {open && suggestions.length > 0 && (
        <ul className="location-input__list" role="listbox">
          {suggestions.map((place) => (
            <li key={place}>
              <button type="button" role="option" onClick={() => pick(place)}>
                {place}
              </button>
            </li>
          ))}
        </ul>
      )}
      <p className="hint" style={{ marginTop: "0.35rem" }}>
        {loading ? "Searching cities…" : "Pick a suggestion or enter your own city and country."}
      </p>
    </div>
  );
}

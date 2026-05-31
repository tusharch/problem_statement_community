import { useEffect, useRef, useState } from "react";

export default function LocationInput({ required = false }) {
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [activeIndex, setActiveIndex] = useState(-1);
  const wrapRef = useRef(null);
  const abortRef = useRef(null);

  useEffect(() => {
    const q = query.trim();
    if (q.length < 2) {
      abortRef.current?.abort();
      setSuggestions([]);
      setOpen(false);
      setLoading(false);
      setActiveIndex(-1);
      return;
    }

    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;
    setLoading(true);
    setOpen(true);

    fetch(`/api/locations/search?q=${encodeURIComponent(q)}`, { signal: controller.signal })
      .then((res) => {
        if (!res.ok) throw new Error("search failed");
        return res.json();
      })
      .then((data) => {
        setSuggestions(data);
        setActiveIndex(data.length ? 0 : -1);
      })
      .catch((err) => {
        if (err.name !== "AbortError") {
          setSuggestions([]);
          setActiveIndex(-1);
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });

    return () => controller.abort();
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
    setSuggestions([]);
    setOpen(false);
    setActiveIndex(-1);
  };

  const onKeyDown = (e) => {
    if (!open || !suggestions.length) return;

    if (e.key === "ArrowDown") {
      e.preventDefault();
      setActiveIndex((i) => (i + 1) % suggestions.length);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActiveIndex((i) => (i <= 0 ? suggestions.length - 1 : i - 1));
    } else if (e.key === "Enter" && activeIndex >= 0) {
      e.preventDefault();
      pick(suggestions[activeIndex]);
    } else if (e.key === "Escape") {
      setOpen(false);
    }
  };

  const showList = open && query.trim().length >= 2;

  return (
    <div className="form-group location-input" ref={wrapRef}>
      <label>Location {required ? "*" : ""}</label>
      <div className="location-input__field">
        <input
          name="location"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onFocus={() => query.trim().length >= 2 && setOpen(true)}
          onKeyDown={onKeyDown}
          required={required}
          placeholder="Search city…"
          autoComplete="off"
          spellCheck={false}
          aria-autocomplete="list"
          aria-expanded={showList}
          aria-controls="location-suggestions"
        />
        {loading && <span className="location-input__spinner" aria-hidden />}
      </div>
      {showList && (
        <ul className="location-input__list" id="location-suggestions" role="listbox">
          {suggestions.length > 0 ? (
            suggestions.map((place, index) => (
              <li key={place} role="option" aria-selected={index === activeIndex}>
                <button
                  type="button"
                  className={index === activeIndex ? "is-active" : ""}
                  onMouseDown={(e) => e.preventDefault()}
                  onClick={() => pick(place)}
                >
                  {place}
                </button>
              </li>
            ))
          ) : (
            !loading && (
              <li className="location-input__empty" role="option">
                No cities found
              </li>
            )
          )}
        </ul>
      )}
    </div>
  );
}

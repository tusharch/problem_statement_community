import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <section className="hero">
      <h1>Validate problems before you build solutions.</h1>
      <p>
        Foundry is a community for problem statements, honest feedback, and
        meaningful connections — not generic pitch decks.
      </p>
      <div className="hero-actions">
        <Link to="/register" className="btn btn-primary">
          Sign up free
        </Link>
        <Link to="/login" className="btn btn-secondary">
          Sign in
        </Link>
      </div>
    </section>
  );
}

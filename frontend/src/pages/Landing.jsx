import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <section className="hero">
      <h1>The Home of Unsolved Problems</h1>
      <p>
        Most startup communities start with ideas. We start with problems and use cases.
        Create a profile with your background, discover important real-world problems,
        validate them with a community, and connect with founders capable of building
        solutions.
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

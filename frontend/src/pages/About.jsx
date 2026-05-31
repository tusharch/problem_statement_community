import { Link } from "react-router-dom";
import { useAuth } from "../auth";

export default function About() {
  const { user } = useAuth();
  return (
    <>
      <h1>About Deligan</h1>
      <div className="body-block" style={{ marginTop: "1rem" }}>
        <p>
          Deligan is a community for <strong>problem statements</strong> — not product pitches.
          Post real pains, get comments and reactions, and connect with people who care.
        </p>
        <p style={{ marginTop: "1rem" }}>
          Free to join. Browse projects and people after you sign in.
        </p>
      </div>
      {!user && (
        <Link to="/register" className="btn btn-primary" style={{ marginTop: "1.5rem" }}>
          Sign up free
        </Link>
      )}
    </>
  );
}

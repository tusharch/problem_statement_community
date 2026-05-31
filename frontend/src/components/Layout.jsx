import { Link, Outlet } from "react-router-dom";
import { useAuth } from "../auth";

export default function Layout() {
  const { user, logout } = useAuth();

  return (
    <>
      <nav className="nav">
        <div className="container nav-inner">
          <Link to="/" className="logo">
            Del<em>igan</em>
          </Link>
          <div className="nav-links">
            {user ? (
              <>
                <Link to="/search">Projects</Link>
                <Link to="/search/people">People</Link>
                <Link to="/about">About</Link>
                <Link to="/inbox">Inbox</Link>
                <Link to="/profile">{user.username}</Link>
                <button type="button" className="btn btn-secondary btn-sm" onClick={logout}>
                  Sign out
                </button>
              </>
            ) : (
              <>
                <Link to="/about">About</Link>
                <Link to="/login">Sign in</Link>
                <Link to="/register" className="btn btn-primary btn-sm">
                  Sign up
                </Link>
              </>
            )}
          </div>
        </div>
      </nav>
      <div className="container" style={{ paddingTop: "1rem", paddingBottom: "2rem" }}>
        <Outlet />
      </div>
      <footer>
        <div className="container">Deligan — validate problems before you build.</div>
      </footer>
    </>
  );
}

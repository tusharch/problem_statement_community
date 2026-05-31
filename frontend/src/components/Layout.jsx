import { Link, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../auth";
import Logo from "./Logo";

export default function Layout() {
  const { user, logout } = useAuth();
  const { pathname } = useLocation();
  const isHome = pathname === "/";

  return (
    <>
      <nav className="nav">
        <div className={`${isHome ? "container-wide" : "container"} nav-inner`}>
          <Logo variant="nav" />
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
                <Link to="/login" className="btn btn-secondary btn-sm">Sign in</Link>
                <Link to="/register" className="btn btn-primary btn-sm">
                  Sign up
                </Link>
              </>
            )}
          </div>
        </div>
      </nav>
      <div
        className={isHome ? "container-wide" : "container"}
        style={{ paddingTop: "1rem", paddingBottom: "2rem" }}
      >
        <Outlet />
      </div>
      <footer>
        <div className={`${isHome ? "container-wide" : "container"} footer-inner`}>
          <Logo variant="footer" />
        </div>
      </footer>
    </>
  );
}

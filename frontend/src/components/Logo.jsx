import { Link } from "react-router-dom";

const LOGO_SRC = "/deligan-logo.png";

export default function Logo({ variant = "nav", className = "" }) {
  const isFooter = variant === "footer";
  const isAuth = variant === "auth";

  const img = (
    <img
      src={LOGO_SRC}
      alt="Deligan"
      className={`logo-img logo-img--${variant} ${className}`.trim()}
    />
  );

  if (isAuth) {
    return <div className="logo-wrap logo-wrap--auth">{img}</div>;
  }

  if (isFooter) {
    return (
      <div className="logo-wrap logo-wrap--footer">
        {img}
        <span className="logo-tagline">Validate problems before you build.</span>
      </div>
    );
  }

  return (
    <Link to="/" className={`logo logo-link ${className}`.trim()} aria-label="Deligan home">
      {img}
    </Link>
  );
}

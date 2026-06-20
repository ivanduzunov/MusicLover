import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function NavBar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const onLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <header className="top-nav">
      <Link to="/" className="brand-link">
        MusicLover
      </Link>
      <nav className="nav-actions">
        {!user && (
          <Link to="/login" className="button secondary">
            Login
          </Link>
        )}
        {user && (
          <>
            <Link to="/my-artists" className="button secondary">
              My Artists
            </Link>
            <button type="button" onClick={onLogout} className="button ghost">
              Logout
            </button>
          </>
        )}
      </nav>
    </header>
  );
}

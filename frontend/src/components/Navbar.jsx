import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function linkClass({ isActive }) {
  return isActive ? "nav-link active" : "nav-link";
}

export default function Navbar() {
  const { user, logout } = useAuth();

  return (
    <header className="navbar">
      <div className="navbar-left">
        <span className="brand">ResearchLens</span>
        <nav className="nav-links">
          <NavLink to="/search" className={linkClass}>
            Search
          </NavLink>
          <NavLink to="/recommendations" className={linkClass}>
            For you
          </NavLink>
          <NavLink to="/saved" className={linkClass}>
            Saved
          </NavLink>
          {user?.is_admin && (
            <NavLink to="/admin" className={linkClass}>
              Admin
            </NavLink>
          )}
        </nav>
      </div>

      <div className="navbar-right">
        <span className="user-label">{user?.username}</span>
        <button className="btn-outline" onClick={logout}>
          Log out
        </button>
      </div>
    </header>
  );
}
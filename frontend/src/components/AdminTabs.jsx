import { NavLink } from "react-router-dom";

function tabClass({ isActive }) {
  return isActive ? "admin-tab active" : "admin-tab";
}

export default function AdminTabs() {
  return (
    <nav className="admin-tabs" aria-label="Admin sections">
      <NavLink to="/admin" end className={tabClass}>
        Dashboard
      </NavLink>
      <NavLink to="/admin/users" className={tabClass}>
        Users
      </NavLink>
    </nav>
  );
}
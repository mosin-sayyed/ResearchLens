import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

// Only a convenience for the UI. The real protection is on the server:
// every /admin endpoint rejects anyone who isn't an admin.
export default function AdminRoute({ children }) {
  const { isAuthenticated, user, loading } = useAuth();

  if (loading) return <div className="loading-screen">Loading…</div>;
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  if (!user?.is_admin) return <Navigate to="/search" replace />;

  return children;
}
import { useState, useEffect } from "react";
import { useAuth } from "../context/AuthContext";
import { adminApi } from "../api/client";
import Navbar from "../components/Navbar";
import AdminTabs from "../components/AdminTabs";
import "./admin.css";

export default function AdminUsers() {
  const { token, user: me } = useAuth();

  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("");
  const [busyId, setBusyId] = useState(null);

  useEffect(() => {
    adminApi
      .users(token)
      .then(setUsers)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [token]);

  async function handleToggleAdmin(u) {
    setError("");
    setBusyId(u.id);
    try {
      const updated = await adminApi.setAdmin(u.id, !u.is_admin, token);
      setUsers((prev) => prev.map((x) => (x.id === updated.id ? updated : x)));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  }

  async function handleDelete(u) {
    const ok = window.confirm(
      `Delete ${u.username}? This also deletes their ${u.saved_count} saved papers and ` +
        `${u.search_count} logged searches. This can't be undone.`
    );
    if (!ok) return;

    setError("");
    setBusyId(u.id);
    try {
      await adminApi.deleteUser(u.id, token);
      setUsers((prev) => prev.filter((x) => x.id !== u.id));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  }

  const q = filter.trim().toLowerCase();
  const visible = q
    ? users.filter(
        (u) => u.username.toLowerCase().includes(q) || u.email.toLowerCase().includes(q)
      )
    : users;

  return (
    <div className="page">
      <Navbar />

      <main className="content admin-content">
        <h2 className="page-title">Admin</h2>
        <AdminTabs />

        {error && <div className="error-banner">{error}</div>}

        <div className="user-toolbar">
          <input
            type="search"
            className="user-filter"
            placeholder="Filter by username or email"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            aria-label="Filter users"
          />
          {!loading && (
            <span className="status-text">
              {visible.length} of {users.length} users
            </span>
          )}
        </div>

        {loading && <p className="status-text">Loading…</p>}

        {!loading && visible.length === 0 && (
          <p className="empty-state">No users match that filter.</p>
        )}

        {!loading && visible.length > 0 && (
          <div className="table-wrap">
            <table className="admin-table">
              <thead>
                <tr>
                  <th scope="col">User</th>
                  <th scope="col">Role</th>
                  <th scope="col">Joined</th>
                  <th scope="col">Saved</th>
                  <th scope="col">Searches</th>
                  <th scope="col">Actions</th>
                </tr>
              </thead>
              <tbody>
                {visible.map((u) => {
                  const isMe = me && u.id === me.id;
                  return (
                    <tr key={u.id}>
                      <td>
                        <div className="user-name">
                          {u.username}
                          {isMe && <span className="you-tag">You</span>}
                        </div>
                        <div className="user-email">{u.email}</div>
                      </td>
                      <td>
                        {u.is_admin ? <span className="role-badge">Admin</span> : "User"}
                      </td>
                      <td>
                        {u.created_at ? new Date(u.created_at).toLocaleDateString() : "—"}
                      </td>
                      <td>{u.saved_count}</td>
                      <td>{u.search_count}</td>
                      <td>
                        {isMe ? (
                          <span className="muted">—</span>
                        ) : (
                          <div className="table-actions">
                            <button
                              className="btn-outline btn-small"
                              disabled={busyId === u.id}
                              onClick={() => handleToggleAdmin(u)}
                            >
                              {u.is_admin ? "Remove admin" : "Make admin"}
                            </button>
                            <button
                              className="btn-danger btn-small"
                              disabled={busyId === u.id || u.is_admin}
                              title={u.is_admin ? "Remove admin rights first" : ""}
                              onClick={() => handleDelete(u)}
                            >
                              Delete
                            </button>
                          </div>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </main>
    </div>
  );
}
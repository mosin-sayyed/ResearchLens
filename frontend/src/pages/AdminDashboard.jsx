import { useState, useEffect } from "react";
import { useAuth } from "../context/AuthContext";
import { adminApi } from "../api/client";
import Navbar from "../components/Navbar";
import AdminTabs from "../components/AdminTabs";
import "./admin.css";

const BAR_AREA_PX = 110;

function weekday(dateString) {
  return new Date(`${dateString}T00:00:00`).toLocaleDateString(undefined, {
    weekday: "short",
  });
}

function Stat({ value, label }) {
  return (
    <div className="stat">
      <div className="stat-value">{value}</div>
      <div className="stat-label">{label}</div>
    </div>
  );
}

export default function AdminDashboard() {
  const { token } = useAuth();

  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    adminApi
      .stats(token)
      .then(setStats)
      .catch((err) => setError(err.message));
  }, [token]);

  const maxDaily = stats ? Math.max(1, ...stats.signups_by_day.map((d) => d.count)) : 1;

  return (
    <div className="page">
      <Navbar />

      <main className="content admin-content">
        <h2 className="page-title">Admin</h2>
        <AdminTabs />

        {error && <div className="error-banner">{error}</div>}
        {!stats && !error && <p className="status-text">Loading…</p>}

        {stats && (
          <>
            <h3 className="admin-section-title">Totals</h3>
            <div className="stat-grid">
              <Stat value={stats.total_users} label="Users" />
              <Stat value={stats.total_admins} label="Admins" />
              <Stat value={stats.total_saved_papers} label="Saved papers" />
              <Stat value={stats.total_searches} label="Searches logged" />
            </div>

            <h3 className="admin-section-title">Last 7 days</h3>
            <div className="stat-grid">
              <Stat value={stats.new_users_7d} label="New users" />
              <Stat value={stats.saved_papers_7d} label="Papers saved" />
              <Stat value={stats.searches_7d} label="Searches" />
            </div>

            <h3 className="admin-section-title">New sign-ups per day</h3>
            <div
              className="bars"
              role="img"
              aria-label={`New sign-ups per day: ${stats.signups_by_day
                .map((d) => `${weekday(d.date)} ${d.count}`)
                .join(", ")}`}
            >
              {stats.signups_by_day.map((d) => (
                <div className="bar-col" key={d.date}>
                  <span className="bar-count">{d.count}</span>
                  <div className="bar-track">
                    <div
                      className={d.count === 0 ? "bar bar-zero" : "bar"}
                      style={{ height: `${Math.round((d.count / maxDaily) * BAR_AREA_PX)}px` }}
                    />
                  </div>
                  <span className="bar-label">{weekday(d.date)}</span>
                </div>
              ))}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
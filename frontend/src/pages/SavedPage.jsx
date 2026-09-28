import { useState, useEffect } from "react";
import { useAuth } from "../context/AuthContext";
import { papersApi } from "../api/client";
import Navbar from "../components/Navbar";
import PaperCard from "../components/PaperCard";

export default function SavedPage() {
  const { token } = useAuth();

  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    papersApi
      .saved(token)
      .then(setPapers)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [token]);

  async function handleRemove(savedId) {
    setError("");
    try {
      await papersApi.unsave(savedId, token);
      setPapers((prev) => prev.filter((p) => p.id !== savedId));
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="page">
      <Navbar />

      <main className="content">
        <h2 className="page-title">Saved papers</h2>

        {error && <div className="error-banner">{error}</div>}
        {loading && <p className="status-text">Loading…</p>}

        {!loading && papers.length === 0 && !error && (
          <p className="empty-state">
            You haven't saved any papers yet. Search for something and click Save.
          </p>
        )}

        <div className="results">
          {papers.map((paper) => (
            <PaperCard
              key={paper.id}
              paper={paper}
              actionLabel="Remove"
              actionClass="btn-danger"
              onAction={() => handleRemove(paper.id)}
            />
          ))}
        </div>
      </main>
    </div>
  );
}
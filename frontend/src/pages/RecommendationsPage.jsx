import { useState, useEffect } from "react";
import { useAuth } from "../context/AuthContext";
import { papersApi } from "../api/client";
import Navbar from "../components/Navbar";
import PaperCard from "../components/PaperCard";
import "./recommendations.css";

export default function RecommendationsPage() {
  const { token } = useAuth();

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  // maps a paper's external id -> our saved-row id (same idea as the search page)
  const [savedMap, setSavedMap] = useState({});

  useEffect(() => {
    let cancelled = false;
    papersApi
      .recommendations(token, refreshKey > 0)
      .then((result) => {
        if (!cancelled) setData(result);
      })
      .catch((err) => {
        if (!cancelled) setError(err.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [token, refreshKey]);

  useEffect(() => {
    papersApi
      .saved(token)
      .then((list) => {
        const map = {};
        list.forEach((p) => {
          map[p.external_id] = p.id;
        });
        setSavedMap(map);
      })
      .catch(() => {
        // not critical — cards just won't show as pre-saved
      });
  }, [token]);

  function handleRefresh() {
    setLoading(true);
    setError("");
    setRefreshKey((k) => k + 1);
  }

  async function handleToggleSave(paper) {
    setError("");
    const savedId = savedMap[paper.id];
    try {
      if (savedId) {
        await papersApi.unsave(savedId, token);
        setSavedMap((prev) => {
          const next = { ...prev };
          delete next[paper.id];
          return next;
        });
      } else {
        const saved = await papersApi.save(
          {
            id: paper.id,
            source: paper.source,
            title: paper.title,
            authors: paper.authors,
            abstract: paper.abstract,
            published: paper.published,
            paper_url: paper.paper_url,
            pdf_url: paper.pdf_url,
          },
          token
        );
        setSavedMap((prev) => ({ ...prev, [paper.id]: saved.id }));
      }
    } catch (err) {
      setError(err.message);
    }
  }

  const hasProfile = data && (data.saved_count > 0 || data.recent_queries.length > 0);

  let basedOn = "";
  if (hasProfile) {
    const parts = [];
    if (data.saved_count > 0) {
      parts.push(`${data.saved_count} saved ${data.saved_count === 1 ? "paper" : "papers"}`);
    }
    if (data.recent_queries.length > 0) {
      parts.push(
        `your recent searches (${data.recent_queries.map((q) => `“${q}”`).join(", ")})`
      );
    }
    basedOn = `Based on ${parts.join(" and ")}.`;
  }

  return (
    <div className="page">
      <Navbar />

      <main className="content">
        <div className="rec-header">
          <h2 className="page-title">Recommended for you</h2>
          <button className="btn-outline" onClick={handleRefresh} disabled={loading}>
            Refresh
          </button>
        </div>

        {error && <div className="error-banner">{error}</div>}

        {loading && (
          <p className="status-text">
            Looking for papers that match your interests. This can take several seconds…
          </p>
        )}

        {!loading && hasProfile && <p className="status-text">{basedOn}</p>}

        {!loading && data && data.keywords.length > 0 && (
          <p className="rec-topics">
            Topics picked up from your saved papers: {data.keywords.join(", ")}
          </p>
        )}

        {!loading && data && !hasProfile && (
          <p className="empty-state">
            Save a few papers or run some searches, then come back here. Recommendations
            are built from them.
          </p>
        )}

        {!loading && data && hasProfile && data.results.length === 0 && (
          <p className="empty-state">
            No new papers found right now. Try saving a few more papers, then refresh.
          </p>
        )}

        <div className="results">
          {!loading &&
            data &&
            data.results.map((paper) => {
              const isSaved = Boolean(savedMap[paper.id]);
              return (
                <div key={paper.id}>
                  {paper.matched_terms.length > 0 && (
                    <p className="rec-reason">
                      Matches your interests: {paper.matched_terms.join(", ")}
                    </p>
                  )}
                  <PaperCard
                    paper={{ ...paper, relevance_score: paper.score }}
                    actionLabel={isSaved ? "Saved ✓" : "Save"}
                    actionClass={isSaved ? "btn-saved" : "btn-primary"}
                    onAction={() => handleToggleSave(paper)}
                  />
                </div>
              );
            })}
        </div>
      </main>
    </div>
  );
}
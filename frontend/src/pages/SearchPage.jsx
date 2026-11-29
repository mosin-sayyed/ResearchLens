import { useState, useEffect } from "react";
import { useAuth } from "../context/AuthContext";
import { papersApi } from "../api/client";
import Navbar from "../components/Navbar";
import PaperCard from "../components/PaperCard";

export default function SearchPage() {
  const { token } = useAuth();

  const [query, setQuery] = useState("");
  const [searchedQuery, setSearchedQuery] = useState("");
  const [results, setResults] = useState([]);
  const [breakdown, setBreakdown] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // maps a paper's external id -> our internal saved-row id, so each card
  // knows whether it's already saved (and which row to delete if unsaved)
  const [savedMap, setSavedMap] = useState({});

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

  async function handleSearch(e) {
    e.preventDefault();
    const q = query.trim();
    if (!q) return;

    setLoading(true);
    setError("");
    try {
      const data = await papersApi.search(q, token);
      setResults(data.results);
      setBreakdown(data.source_breakdown);
      setSearchedQuery(q);
    } catch (err) {
      setError(err.message);
      setResults([]);
      setBreakdown(null);
    } finally {
      setLoading(false);
    }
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

  return (
    <div className="page">
      <Navbar />

      <main className="content">
        <form className="search-form" onSubmit={handleSearch}>
          <input
            type="text"
            placeholder="Search research papers, e.g. cyber crime detection"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? "Searching…" : "Search"}
          </button>
        </form>

        {error && <div className="error-banner">{error}</div>}

        {loading && (
          <p className="status-text">
            Searching arXiv and OpenAlex — this can take several seconds…
          </p>
        )}

        {!loading && searchedQuery && results.length > 0 && (
          <p className="status-text">
            {results.length} results for “{searchedQuery}”
            {breakdown &&
              ` (arXiv: ${breakdown.arxiv ?? 0}, OpenAlex: ${breakdown.openalex ?? 0})`}
          </p>
        )}

        <div className="results">
          {results.map((paper) => {
            const isSaved = Boolean(savedMap[paper.id]);
            return (
              <PaperCard
                key={paper.id}
                paper={paper}
                actionLabel={isSaved ? "Saved ✓" : "Save"}
                actionClass={isSaved ? "btn-saved" : "btn-primary"}
                onAction={() => handleToggleSave(paper)}
              />
            );
          })}
        </div>

        {!loading && !searchedQuery && (
          <p className="empty-state">
            Search for a topic to find research papers from arXiv and OpenAlex.
          </p>
        )}
      </main>
    </div>
  );
}
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import "./landing.css";

// Real results this app returned for the query "openai" (top three by match score).
const SAMPLE_RESULTS = [
  {
    source: "openalex",
    sourceLabel: "OpenAlex",
    year: "2022",
    score: "0.27",
    title: "openai: R Wrapper for OpenAI API",
    authors: "Iegor Rudnytskyi",
    abstract:
      "An R wrapper of OpenAI API endpoints … This package covers Models, Completions, Chat, Edits, Images, Embeddings, Audio, Files…",
  },
  {
    source: "arxiv",
    sourceLabel: "arXiv",
    year: "2016",
    score: "0.23",
    title: "OpenAI Gym",
    authors: "Greg Brockman, Vicki Cheung, Ludwig Pettersson +4 more",
    abstract:
      "OpenAI Gym is a toolkit for reinforcement learning research. It includes a growing collection of benchmark problems that expose a common interface…",
  },
  {
    source: "arxiv",
    sourceLabel: "arXiv",
    year: "2025",
    score: "0.16",
    title: "An Empirical Study of OpenAI API Discussions on Stack Overflow",
    authors: "Xiang Chen, Jibin Wang, Chaoyang Gao +2 more",
    abstract:
      "The rapid advancement of large language models (LLMs), represented by OpenAI's GPT series, has significantly impacted various domains…",
  },
];

const STEPS = [
  {
    title: "Search a topic",
    text: "Type a topic or a few keywords, like “cyber crime detection”.",
  },
  {
    title: "Read the ranked results",
    text: "Each result shows its source, authors, an expandable abstract and a match score.",
  },
  {
    title: "Save what matters",
    text: "Save papers to your own list and come back to them on the Saved page.",
  },
];

function Actions({ loading, isAuthenticated }) {
  if (loading) return null;

  if (isAuthenticated) {
    return (
      <>
        <Link className="lp-btn lp-btn-primary" to="/search">
          Go to search
        </Link>
        <Link className="lp-btn lp-btn-secondary" to="/saved">
          Saved papers
        </Link>
      </>
    );
  }

  return (
    <>
      <Link className="lp-btn lp-btn-primary" to="/signup">
        Create an account
      </Link>
      <Link className="lp-btn lp-btn-secondary" to="/login">
        Log in
      </Link>
    </>
  );
}

export default function LandingPage() {
  const { isAuthenticated, loading } = useAuth();

  return (
    <div className="landing">
      <header className="lp-header lp-wrap">
        <span className="lp-brand">ResearchLens</span>
        <nav className="lp-header-actions" aria-label="Account">
          {!loading &&
            (isAuthenticated ? (
              <Link className="lp-btn lp-btn-primary lp-btn-small" to="/search">
                Go to search
              </Link>
            ) : (
              <>
                <Link className="lp-link" to="/login">
                  Log in
                </Link>
                <Link className="lp-btn lp-btn-primary lp-btn-small" to="/signup">
                  Sign up
                </Link>
              </>
            ))}
        </nav>
      </header>

      <main>
        <section className="lp-hero lp-wrap">
          <div className="lp-hero-text">
            <h1>One search across arXiv and OpenAlex</h1>
            <p className="lp-lead">
              ResearchLens pulls papers from both sources, keeps only the ones with a
              full abstract, and ranks them by how closely they match your topic.
            </p>
            <div className="lp-actions">
              <Actions loading={loading} isAuthenticated={isAuthenticated} />
            </div>
          </div>

          <div
            className="lp-demo"
            role="img"
            aria-label="Example search for “openai” showing three results from arXiv and OpenAlex, each with a match score"
          >
            <div className="lp-demo-search" aria-hidden="true">
              <span className="lp-demo-query">openai</span>
              <span className="lp-demo-go">Search</span>
            </div>
            <ol className="lp-rows" aria-hidden="true">
              {SAMPLE_RESULTS.map((r, i) => (
                <li className="lp-row" style={{ "--i": i }} key={r.title}>
                  <div className="lp-row-meta">
                    <span className={`lp-badge lp-badge-${r.source}`}>{r.sourceLabel}</span>
                    <span>{r.year}</span>
                    <span>Match score: {r.score}</span>
                  </div>
                  <p className="lp-row-title">{r.title}</p>
                  <p className="lp-row-authors">{r.authors}</p>
                  <p className="lp-row-abstract">{r.abstract}</p>
                  <span className="lp-fake-btn">Save</span>
                </li>
              ))}
            </ol>
            <p className="lp-demo-caption">Top three results for “openai”.</p>
          </div>
        </section>

        <section className="lp-section">
          <div className="lp-wrap">
            <h2>Two sources, different strengths</h2>
            <div className="lp-sources">
              <div className="lp-source">
                <span className="lp-badge lp-badge-arxiv">arXiv</span>
                <p>
                  Preprints in computer science, physics, mathematics and related fields.
                  Every paper has the author’s full abstract and a PDF.
                </p>
              </div>
              <div className="lp-source">
                <span className="lp-badge lp-badge-openalex">OpenAlex</span>
                <p>
                  Published papers across all fields, from medicine to economics.
                  Abstracts can be short, and not every paper has a PDF link.
                </p>
              </div>
            </div>
          </div>
        </section>

        <section className="lp-section">
          <div className="lp-wrap">
            <h2>How it works</h2>
            <ol className="lp-steps">
              {STEPS.map((s) => (
                <li key={s.title}>
                  <h3>{s.title}</h3>
                  <p>{s.text}</p>
                </li>
              ))}
            </ol>
            <p className="lp-note">
              Search works best with topic phrases such as “cyber crime detection”. Papers
              use formal terms, so casual wording may match fewer results.
            </p>
          </div>
        </section>

        <section className="lp-section">
          <div className="lp-wrap">
            <h2>Start with a search</h2>
            <div className="lp-actions">
              <Actions loading={loading} isAuthenticated={isAuthenticated} />
            </div>
          </div>
        </section>
      </main>

      <footer className="lp-footer">
        <div className="lp-wrap">ResearchLens · Papers come from arXiv and OpenAlex.</div>
      </footer>
    </div>
  );
}
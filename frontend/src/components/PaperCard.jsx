import { useState } from "react";

const ABSTRACT_PREVIEW_CHARS = 300;

const SOURCE_LABELS = {
  arxiv: "arXiv",
  openalex: "OpenAlex",
};

export default function PaperCard({ paper, actionLabel, actionClass = "btn-primary", onAction }) {
  const [expanded, setExpanded] = useState(false);

  const authors = paper.authors || [];
  const shownAuthors =
    authors.slice(0, 3).join(", ") +
    (authors.length > 3 ? ` +${authors.length - 3} more` : "");

  const year = paper.published ? String(paper.published).slice(0, 4) : "";
  const abstract = paper.abstract || "";
  const isLong = abstract.length > ABSTRACT_PREVIEW_CHARS;
  const abstractText =
    expanded || !isLong
      ? abstract
      : abstract.slice(0, ABSTRACT_PREVIEW_CHARS).trimEnd() + "…";

  return (
    <article className="paper-card">
      <div className="paper-meta">
        <span className={`badge badge-${paper.source}`}>
          {SOURCE_LABELS[paper.source] || paper.source}
        </span>
        {year && <span className="meta-text">{year}</span>}
        {typeof paper.relevance_score === "number" && (
          <span className="meta-text">Match score: {paper.relevance_score.toFixed(2)}</span>
        )}
      </div>

      <h3 className="paper-title">{paper.title}</h3>
      <p className="paper-authors">{shownAuthors}</p>

      <p className="paper-abstract">{abstractText}</p>
      {isLong && (
        <button className="link-button" onClick={() => setExpanded(!expanded)}>
          {expanded ? "Show less" : "Show more"}
        </button>
      )}

      <div className="paper-actions">
        <div className="paper-links">
          {paper.paper_url && (
            <a href={paper.paper_url} target="_blank" rel="noreferrer">
              View paper
            </a>
          )}
          {paper.pdf_url && (
            <a href={paper.pdf_url} target="_blank" rel="noreferrer">
              PDF
            </a>
          )}
        </div>
        <button className={actionClass} onClick={onAction}>
          {actionLabel}
        </button>
      </div>
    </article>
  );
}
import { Children, useState } from "react";
import ReactMarkdown from "react-markdown";
import { api } from "../api";
import { ENDPOINTS, MAX_QUESTION_LENGTH } from "../config";

// The model writes citations like [1], [1, 4] or [1][2].
// Turn each number into a small pill, so "[1, 4]" becomes two pills: 1 and 4.
const CITATION = /(\[\d+(?:\s*,\s*\d+)*\])/g;

function withCitations(children) {
  return Children.map(children, (child) => {
    if (typeof child !== "string") return child;
    return child.split(CITATION).map((part, index) => {
      const match = part.match(/^\[(\d+(?:\s*,\s*\d+)*)\]$/);
      if (!match) return part;
      return (
        <span className="cites" key={index}>
          {match[1].split(/\s*,\s*/).map((number) => (
            <sup className="cite" key={number}>{number}</sup>
          ))}
        </span>
      );
    });
  });
}

// Safe Markdown: bold, italics, bullet lists. No raw HTML is allowed.
const wrap = (Tag) =>
  function Wrapped({ children }) {
    return <Tag>{withCitations(children)}</Tag>;
  };

const MARKDOWN_COMPONENTS = {
  p: wrap("p"),
  li: wrap("li"),
  strong: wrap("strong"),
  em: wrap("em"),
};

export default function AskPanel({ hasReadyDocuments }) {
  const [question, setQuestion] = useState("");
  const [asked, setAsked] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const text = question.trim();
    if (!text || busy) return;

    setBusy(true);
    setError("");
    try {
      const data = await api.post(ENDPOINTS.ask, { question: text });
      setAsked(text);
      setResult(data);
    } catch (err) {
      setResult(null);
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const refused = result && result.sources.length === 0;

  return (
    <main className="ask" id="ask">
      <h1 className="serif hero">Ask anything<br />your documents know.</h1>

      <form className="ask-box" onSubmit={handleSubmit}>
        <label htmlFor="question" className="sr-only">Your question</label>
        <input
          id="question"
          value={question}
          maxLength={MAX_QUESTION_LENGTH}
          placeholder="What would you like to know?"
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button className="btn btn-primary" type="submit" disabled={busy || !question.trim()}>
          {busy ? "Thinking…" : "Ask"}
        </button>
      </form>

      {!hasReadyDocuments && !result && (
        <p className="muted">Add a PDF in your library first. Once it is ready, you can ask about it.</p>
      )}

      <div aria-live="polite">
        {error && <div className="alert" role="alert">{error}</div>}

        {result && (
          <>
            <section className="answer-card">
              <div className="answer-head">
                <span className="eyebrow">Answer</span>
                <span className="muted small answer-question">{asked}</span>
              </div>
              {refused ? (
                <p className="answer-refusal">{result.answer}</p>
              ) : (
                <div className="answer-body">
                  <ReactMarkdown components={MARKDOWN_COMPONENTS}>{result.answer}</ReactMarkdown>
                </div>
              )}
            </section>

            {!refused && (
              <section className="footnotes">
                <div className="eyebrow muted-eyebrow">Where this comes from</div>
                {result.sources.map((source) => (
                  <div className="footnote" key={source.number}>
                    <sup className="cite">{source.number}</sup>
                    <div>
                      <div className="footnote-title">
                        {source.document_title}, page {source.page}
                      </div>
                      {source.excerpt && <div className="muted">{source.excerpt}</div>}
                    </div>
                  </div>
                ))}
              </section>
            )}
          </>
        )}
      </div>
    </main>
  );
}

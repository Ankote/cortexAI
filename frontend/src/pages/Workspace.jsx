import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../auth";
import { ENDPOINTS, POLL_INTERVAL_MS } from "../config";
import AskPanel from "../components/AskPanel";
import Library from "../components/Library";
import Logo from "../components/Logo";

// A document is finished when it is ready or failed.
// Anything else (pending, processing, or an unknown status) means "still working".
const FINISHED = ["ready", "failed"];

export default function Workspace() {
  const { username, logout } = useAuth();
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadDocuments = useCallback(async () => {
    try {
      const data = await api.get(ENDPOINTS.documents);
      // Works with a plain list and with DRF pagination ({"results": [...]}).
      setDocuments(Array.isArray(data) ? data : data.results || []);
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  // While a document is being processed, check again every few seconds.
  // An interval keeps going even if one request fails.
  const waiting = documents.some((doc) => !FINISHED.includes(doc.status));
  useEffect(() => {
    if (!waiting) return undefined;
    const timer = setInterval(loadDocuments, POLL_INTERVAL_MS);
    return () => clearInterval(timer);
  }, [waiting, loadDocuments]);

  const hasReady = documents.some((doc) => doc.status === "ready");

  return (
    <div className="shell">
      <header className="topbar">
        <Logo size={32} />
        <nav className="nav" aria-label="Sections">
          <a href="#ask" className="nav-active">Ask</a>
          <a href="#library">Library</a>
        </nav>
        <span className="muted">{username}</span>
        <button className="link-btn" onClick={logout}>Sign out</button>
      </header>

      {error && <div className="alert page-alert" role="alert">{error}</div>}

      <div className="content">
        <AskPanel hasReadyDocuments={hasReady} />
        <Library
          documents={documents}
          loading={loading}
          // After an upload, load the list from the server so we get the real status.
          onUploaded={() => loadDocuments()}
          onRemoved={(id) => setDocuments((current) => current.filter((d) => d.id !== id))}
          onError={setError}
        />
      </div>
    </div>
  );
}
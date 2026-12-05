import { useRef, useState } from "react";
import { api } from "../api";
import { ENDPOINTS, MAX_UPLOAD_MB } from "../config";

const STATUS = {
  ready: { label: "Ready", className: "chip chip-ready" },
  processing: { label: "Processing", className: "chip chip-wait" },
  pending: { label: "Waiting", className: "chip chip-wait" },
  failed: { label: "Failed", className: "chip chip-failed" },
};

const EXTRACTION = {
  digital: "Digital text",
  ocr: "Scanned pages (OCR)",
  hybrid: "Digital and scanned pages",
};

function subtitle(doc) {
  if (doc.status === "failed") return doc.error_message || "This file could not be read.";
  if (doc.status === "processing") return "Reading your file…";
  if (doc.status === "pending") return "Waiting in line…";
  return EXTRACTION[doc.extraction_type] || "Ready to answer questions";
}

function DocumentCard({ doc, onRemove }) {
  const [confirming, setConfirming] = useState(false);
  const status = STATUS[doc.status] || STATUS.pending;

  return (
    <li className="doc-card">
      <div className="doc-main">
        <span className="doc-title">{doc.title}</span>
        <span className="muted small">{subtitle(doc)}</span>
      </div>
      <span className={status.className}>{status.label}</span>
      {confirming ? (
        <span className="doc-actions">
          <button className="link-btn danger" onClick={() => onRemove(doc.id)}>Confirm</button>
          <button className="link-btn" onClick={() => setConfirming(false)}>Cancel</button>
        </span>
      ) : (
        <button
          className="link-btn"
          aria-label={`Remove ${doc.title}`}
          onClick={() => setConfirming(true)}
        >
          Remove
        </button>
      )}
    </li>
  );
}

export default function Library({ documents, loading, onUploaded, onRemoved, onError }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");

  async function upload(file) {
    setMessage("");
    if (!file) return;
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setMessage("Please choose a PDF file.");
      return;
    }
    if (file.size > MAX_UPLOAD_MB * 1024 * 1024) {
      setMessage(`This file is larger than ${MAX_UPLOAD_MB} MB.`);
      return;
    }

    const form = new FormData();
    form.append("title", file.name.replace(/\.pdf$/i, ""));
    form.append("file", file);

    setUploading(true);
    try {
      const doc = await api.post(ENDPOINTS.upload, form);
      onUploaded(doc);
    } catch (err) {
      setMessage(err.message);
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  async function remove(id) {
    try {
      await api.del(ENDPOINTS.remove(id));
      onRemoved(id);
    } catch (err) {
      onError(err.message);
    }
  }

  return (
    <aside className="library" id="library">
      <h2 className="serif">Your library</h2>

      <div
        className={`dropzone${dragging ? " dragging" : ""}`}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          upload(e.dataTransfer.files?.[0]);
        }}
      >
        <strong>Add a PDF</strong>
        <span className="muted small">
          Up to {MAX_UPLOAD_MB} MB and 200 pages. Scans are read with OCR.
        </span>
        <input
          ref={inputRef}
          id="file-input"
          type="file"
          accept="application/pdf,.pdf"
          hidden
          onChange={(e) => upload(e.target.files?.[0])}
        />
        <button
          className="btn btn-outline"
          type="button"
          disabled={uploading}
          onClick={() => inputRef.current?.click()}
        >
          {uploading ? "Uploading and reading…" : "Choose file"}
        </button>
        {uploading && (
          <span className="muted small" role="status">
            Scanned files can take a minute. You can keep this page open.
          </span>
        )}
        {message && <span className="field-error" role="alert">{message}</span>}
      </div>

      {loading ? (
        <p className="muted">Loading your documents…</p>
      ) : documents.length === 0 ? (
        <p className="muted">No documents yet. Add your first PDF above.</p>
      ) : (
        <ul className="doc-list">
          {documents.map((doc) => (
            <DocumentCard key={doc.id} doc={doc} onRemove={remove} />
          ))}
        </ul>
      )}
    </aside>
  );
}

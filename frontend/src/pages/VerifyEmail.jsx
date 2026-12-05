import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import AuthLayout from "../components/AuthLayout";
import { api } from "../api";
import { ENDPOINTS } from "../config";

// The link in the email opens this page. It calls the backend, then shows the result.
export default function VerifyEmail() {
  const { userId, token } = useParams();
  const navigate = useNavigate();
  const [state, setState] = useState({ status: "loading", message: "" });
  const started = useRef(false); // React StrictMode runs effects twice in development

  useEffect(() => {
    if (started.current) return;
    started.current = true;

    api
      .get(ENDPOINTS.verify(userId, token))
      .then(() => {
        setState({ status: "ok", message: "" });
        setTimeout(() => navigate("/login", { state: { verified: true }, replace: true }), 2500);
      })
      .catch((err) => setState({ status: "error", message: err.message }));
  }, [userId, token, navigate]);

  return (
    <AuthLayout
      headline="One last step."
      text="We check that this email address is really yours."
    >
      <div className="auth-form" aria-live="polite">
        {state.status === "loading" && <h1 className="serif">Verifying…</h1>}

        {state.status === "ok" && (
          <>
            <h1 className="serif">Email verified</h1>
            <p className="muted">Your account is active. Taking you to the log in page…</p>
            <Link className="btn btn-primary btn-link" to="/login" state={{ verified: true }}>
              Log in now
            </Link>
          </>
        )}

        {state.status === "error" && (
          <>
            <h1 className="serif">This link did not work</h1>
            <div className="alert" role="alert">{state.message}</div>
            <p className="muted">The link may be old or already used. Try to log in, or sign up again.</p>
            <Link className="btn btn-outline btn-link" to="/login">Go to log in</Link>
          </>
        )}
      </div>
    </AuthLayout>
  );
}

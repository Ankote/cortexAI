import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import AuthLayout, { Field } from "../components/AuthLayout";
import { useAuth } from "../auth";

function loginMessage(err) {
  // SimpleJWT uses one generic sentence for every wrong login.
  if (err.status === 401 && /no active account/i.test(err.message)) {
    return "Wrong email or password.";
  }
  return err.message;
}

export default function Login() {
  const { login } = useAuth();
  const location = useLocation();
  const [email, setEmail] = useState(location.state?.email || "");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      await login(email.trim(), password);
    } catch (err) {
      setError(loginMessage(err));
      setBusy(false);
    }
  }

  return (
    <AuthLayout
      headline="Your documents, with footnotes."
      text="Ask a question in plain words. Get an answer and the exact page it came from."
    >
      <form className="auth-form" onSubmit={handleSubmit}>
        <div>
          <h1 className="serif">Welcome back</h1>
          <p className="muted">Log in to open your library.</p>
        </div>

        {location.state?.verified && (
          <div className="notice" role="status">Your email is verified. You can log in now.</div>
        )}
        {error && <div className="alert" role="alert">{error}</div>}

        <Field
          id="email"
          label="Email"
          type="email"
          autoComplete="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <Field
          id="password"
          label="Password"
          type="password"
          autoComplete="current-password"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button className="btn btn-primary" type="submit" disabled={busy}>
          {busy ? "Logging in…" : "Log in"}
        </button>

        <p className="muted center">
          New here? <Link to="/signup">Create an account</Link>
        </p>
      </form>
    </AuthLayout>
  );
}

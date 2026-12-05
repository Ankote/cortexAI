import { useState } from "react";
import { Link } from "react-router-dom";
import AuthLayout, { Field } from "../components/AuthLayout";
import { useAuth } from "../auth";
import { fieldError } from "../api";

export default function Signup() {
  const { signup } = useAuth();
  const [form, setForm] = useState({
    firstName: "",
    lastName: "",
    email: "",
    username: "",
    password: "",
    confirm: "",
  });
  const [error, setError] = useState(null);
  const [localError, setLocalError] = useState("");
  const [busy, setBusy] = useState(false);
  const [sentTo, setSentTo] = useState("");

  const update = (name) => (e) => setForm({ ...form, [name]: e.target.value });

  async function handleSubmit(event) {
    event.preventDefault();
    setError(null);
    setLocalError("");

    if (form.password.length < 8) {
      setLocalError("Use at least 8 characters for your password.");
      return;
    }
    if (form.password !== form.confirm) {
      setLocalError("The two passwords are not the same.");
      return;
    }

    setBusy(true);
    try {
      const email = form.email.trim();
      await signup({
        email,
        username: form.username.trim(),
        first_name: form.firstName.trim(),
        last_name: form.lastName.trim(),
        password: form.password,
      });
      setSentTo(email);
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  }

  const hasFieldErrors = error && Object.keys(error.fields || {}).length > 0;
  const generalError = localError || (error && !hasFieldErrors ? error.message : "");

  if (sentTo) {
    return (
      <AuthLayout
        headline="Almost there."
        text="One click on the link in your email, and your library is ready."
      >
        <div className="auth-form">
          <h1 className="serif">Check your email</h1>
          <p className="muted">
            We sent a verification link to <strong>{sentTo}</strong>. Open it to activate your
            account, then log in. The email can take a minute to arrive. Look in your spam folder too.
          </p>
          <Link className="btn btn-primary btn-link" to="/login" state={{ email: sentTo }}>
            Go to log in
          </Link>
        </div>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout
      headline="Start your library."
      text="Add a PDF, wait a moment while it is read, then ask it anything."
    >
      <form className="auth-form" onSubmit={handleSubmit}>
        <div>
          <h1 className="serif">Create your account</h1>
          <p className="muted">It takes less than a minute.</p>
        </div>

        {generalError && <div className="alert" role="alert">{generalError}</div>}

        <div className="field-row">
          <Field
            id="first-name"
            label="First name"
            autoComplete="given-name"
            required
            value={form.firstName}
            onChange={update("firstName")}
            error={fieldError(error, "first_name")}
          />
          <Field
            id="last-name"
            label="Last name"
            autoComplete="family-name"
            required
            value={form.lastName}
            onChange={update("lastName")}
            error={fieldError(error, "last_name")}
          />
        </div>
        <Field
          id="email"
          label="Email"
          type="email"
          autoComplete="email"
          required
          value={form.email}
          onChange={update("email")}
          error={fieldError(error, "email")}
        />
        <Field
          id="username"
          label="Username"
          autoComplete="username"
          required
          value={form.username}
          onChange={update("username")}
          error={fieldError(error, "username")}
        />
        <Field
          id="password"
          label="Password"
          type="password"
          autoComplete="new-password"
          required
          value={form.password}
          onChange={update("password")}
          hint="Use at least 8 characters."
          error={fieldError(error, "password")}
        />
        <Field
          id="confirm"
          label="Confirm password"
          type="password"
          autoComplete="new-password"
          required
          value={form.confirm}
          onChange={update("confirm")}
        />

        <button className="btn btn-primary" type="submit" disabled={busy}>
          {busy ? "Creating account…" : "Create account"}
        </button>

        <p className="muted center">
          Already have an account? <Link to="/login">Log in</Link>
        </p>
      </form>
    </AuthLayout>
  );
}

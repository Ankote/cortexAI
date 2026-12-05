import Logo from "./Logo";

// Shared two-column layout for the login and sign-up pages.
export default function AuthLayout({ headline, text, children }) {
  return (
    <div className="auth">
      <div className="auth-side">
        <Logo size={36} />
        <div className="auth-pitch">
          <h2>{headline}</h2>
          <p>{text}</p>
        </div>
        <span className="muted small">Private to your account.</span>
      </div>
      <main className="auth-main">{children}</main>
    </div>
  );
}

export function Field({ id, label, error, hint, ...inputProps }) {
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <input id={id} aria-invalid={Boolean(error)} aria-describedby={`${id}-note`} {...inputProps} />
      <span id={`${id}-note`} className={error ? "field-error" : "muted small"}>
        {error || hint || ""}
      </span>
    </div>
  );
}

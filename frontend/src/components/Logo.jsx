// The CortexAI logo: a "C" with a small dot, like a footnote number, plus the name.
// The mark uses currentColor for the "C" and the accent color for the dot.
export default function Logo({ size = 30, withText = true }) {
  return (
    <span className="logo">
      <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true" focusable="false">
        <g transform="translate(-2.5 1.75)">
          <path
            d="M43.5 22.4A15 15 0 1 0 43.5 41.6"
            fill="none"
            stroke="currentColor"
            strokeWidth="7"
            strokeLinecap="round"
          />
          <circle cx="51" cy="14.5" r="4.5" fill="var(--accent)" />
        </g>
      </svg>
      {withText && (
        <span className="brand">
          Cortex<span className="brand-ai">AI</span>
        </span>
      )}
    </span>
  );
}

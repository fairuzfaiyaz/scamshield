import type { Level } from "../lib/types";

/** A different shape for each result, so it doesn't rely on colour alone. */
export function ResultIcon({ level }: { level: Level }) {
  return (
    <svg viewBox="0 0 64 64" width="64" height="64" aria-hidden="true">
      {level === "high" && (
        <>
          <path d="M21 4h22l17 17v22L43 60H21L4 43V21z" fill="#fff" />
          <path d="M22 22l20 20M42 22L22 42" stroke="#c4121b" strokeWidth="7" strokeLinecap="round" />
        </>
      )}
      {level === "medium" && (
        <>
          <path d="M32 6L60 56H4z" fill="#0a0f1e" stroke="#0a0f1e" strokeWidth="6" strokeLinejoin="round" />
          <path d="M32 24v15M32 48v.5" stroke="#ff9d3b" strokeWidth="7" strokeLinecap="round" />
        </>
      )}
      {(level === "low" || level === "none") && (
        <>
          <circle cx="27" cy="27" r="19" fill="none" stroke="currentColor" strokeWidth="6" />
          <path d="M42 42l15 15" stroke="currentColor" strokeWidth="8" strokeLinecap="round" />
        </>
      )}
    </svg>
  );
}

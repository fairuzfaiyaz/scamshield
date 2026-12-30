import type { Signal } from "../lib/types";

/** Number the notes in the order their marks appear in the message, so they read top to bottom. */
function inReadingOrder(signals: Signal[]) {
  const first = (s: Signal) => Math.min(...s.evidence.map((e) => e.start));
  return [...signals].sort((a, b) => first(a) - first(b));
}

/**
 * The message, marked up like a teacher marks a letter: underlined in red, with numbered notes beside it.
 * Positions count whole characters rather than JavaScript's half-characters, so emoji are safe.
 */
export default function Marked({ message, signals }: { message: string; signals: Signal[] }) {
  const chars = Array.from(message);
  const notes = inReadingOrder(signals);
  const hot = new Array<boolean>(chars.length).fill(false);
  const refs = new Map<number, number[]>();
  notes.forEach((note, n) => {
    for (const e of note.evidence) hot.fill(true, e.start, e.end);
    // One number per note, at the end of its first mark.
    const end = note.evidence.reduce((a, b) => (b.start < a.start ? b : a)).end;
    refs.set(end, [...(refs.get(end) ?? []), n + 1]);
  });

  const parts: { hot: boolean; text: string; refs: number[] }[] = [];
  chars.forEach((c, i) => {
    const last = parts[parts.length - 1];
    if (last && last.hot === hot[i] && !last.refs.length) last.text += c;
    else parts.push({ hot: hot[i], text: c, refs: [] });
    parts[parts.length - 1].refs = refs.get(i + 1) ?? [];
  });

  return (
    <div className={notes.length ? "marked" : "marked plain"}>
      <blockquote>
        {parts.map((p, i) => (
          <span key={i}>
            {p.hot ? <mark>{p.text}</mark> : p.text}
            {p.refs.length > 0 && <sup>{p.refs.join(",")}</sup>}
          </span>
        ))}
      </blockquote>
      {notes.length > 0 && (
        <ol className="notes">
          {notes.map((s) => (
            <li key={s.id}><strong>{s.title}.</strong> {s.why}</li>
          ))}
        </ol>
      )}
    </div>
  );
}

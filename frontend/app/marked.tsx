import type { Signal } from "../lib/types";

/** The message with the suspicious parts highlighted. Positions count whole characters, so emoji are safe. */
export default function Marked({ message, signals }: { message: string; signals: Signal[] }) {
  const chars = Array.from(message);
  const hot = new Array<boolean>(chars.length).fill(false);
  for (const s of signals) for (const e of s.evidence) hot.fill(true, e.start, e.end);
  const parts: { hot: boolean; text: string }[] = [];
  chars.forEach((c, i) => {
    const last = parts[parts.length - 1];
    if (last && last.hot === hot[i]) last.text += c;
    else parts.push({ hot: hot[i], text: c });
  });
  return <p className="bubble">{parts.map((p, i) => (p.hot ? <mark key={i}>{p.text}</mark> : <span key={i}>{p.text}</span>))}</p>;
}

"use client";

import { type FormEvent, useEffect, useRef, useState } from "react";

const MAX = 5000;

type Span = { start: number; end: number };
type Result = {
  level: "high" | "medium" | "low" | "none";
  headline: string;
  signals: { id: string; title: string; why: string; evidence: Span[] }[];
  links: { text: string; kind: string; domain: string; problems: string[] }[];
  advice: Record<Situation, string[]>;
  language_warning: boolean;
  ai_preview: string | null;
};
type Opinion = { verdict: "scam" | "suspicious" | "no_signs"; reasons: string[] };
type Situation = "nothing" | "clicked" | "shared" | "paid";

const SITUATIONS: [Situation, string][] = [
  ["nothing", "Nothing yet"],
  ["clicked", "I clicked a link"],
  ["shared", "I shared details"],
  ["paid", "I sent money"],
];

const EXAMPLES: [string, string][] = [
  ["Delivery text", "USPS: Your package is on hold due to an incomplete address. Update within 24 hours or it will be returned: https://usps-redelivery.top/track"],
  ["“Hi Mum” message", "Hi Mum, I dropped my phone and this is my new number. Can you send £850 to pay a bill? It's urgent, I'll pay you back tomorrow"],
  ["Normal code message", "Your verification code is 482913. Never share this code with anyone. We will never ask for it."],
];

const VERDICT: Record<Opinion["verdict"], string> = {
  scam: "The AI thinks this looks like a scam",
  suspicious: "The AI sees some warning signs",
  no_signs: "The AI didn't find warning signs",
};

const RANK: Result["level"][] = ["none", "low", "medium", "high"];

/** The AI can raise the warning but never lower it, so a message can't talk its way out of one. */
function combine(result: Result, opinion: Opinion | null): Pick<Result, "level" | "headline"> {
  const ai = opinion?.verdict === "scam" ? "high" : opinion?.verdict === "suspicious" ? "medium" : "none";
  if (RANK.indexOf(ai) <= RANK.indexOf(result.level)) return result;
  return { level: ai, headline: ai === "high" ? "This looks like a scam" : "Be careful with this one" };
}

const SUMMARY: Record<Result["level"], string> = {
  high: "Don't click, reply or pay. The reasons are below.",
  medium: "It has signs that scams often use. Check with the sender another way before you act.",
  low: "We found little to worry about, but we can miss things. If it asks for money or private details, check first.",
  none: "That doesn't prove it's genuine. If it asks for money or private details, check with the sender another way.",
};

/** The message, with the suspicious parts marked. Positions count whole characters, so emoji are safe. */
function Marked({ message, result }: { message: string; result: Result }) {
  const chars = Array.from(message);
  const hot = new Array<boolean>(chars.length).fill(false);
  for (const s of result.signals) for (const e of s.evidence) hot.fill(true, e.start, e.end);
  const parts: { hot: boolean; text: string }[] = [];
  chars.forEach((c, i) => {
    const last = parts[parts.length - 1];
    if (last && last.hot === hot[i]) last.text += c;
    else parts.push({ hot: hot[i], text: c });
  });
  return (
    <p className="bubble">
      {parts.map((p, i) => (p.hot ? <mark key={i}>{p.text}</mark> : <span key={i}>{p.text}</span>))}
    </p>
  );
}

function SecondOpinion({ message, preview, opinion, onOpinion }: {
  message: string; preview: string; opinion: Opinion | null; onOpinion: (o: Opinion) => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function ask() {
    setBusy(true);
    setError("");
    try {
      const res = await fetch("/api/ai-check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });
      const data = await res.json();
      if (res.ok) onOpinion(data);
      else setError(data.detail === "limit"
        ? "You've reached the limit for AI checks. Try again in an hour. The result above still stands."
        : data.detail === "key"
        ? "The AI check isn't set up correctly yet: its key was refused. The result above still stands."
        : data.detail === "busy"
        ? "The AI is busy right now. Wait a minute and try again. The result above still stands."
        : "The AI didn't answer. Try again in a minute. The result above still stands.");
    } catch {
      setError("The AI didn't answer. Try again in a minute. The result above still stands.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="band ai" aria-live="polite">
      {opinion ? (
        <>
          <h2>{VERDICT[opinion.verdict]}</h2>
          {opinion.reasons.length > 0 && <ul>{opinion.reasons.map((x, i) => <li key={i}>{x}</li>)}</ul>}
          <p className="small">AI can be wrong, so check with the sender another way before you act.</p>
        </>
      ) : (
        <>
          <h2>Want a second opinion from AI?</h2>
          <p>AI can spot tricks our checks miss. This is exactly what would be sent to Google&apos;s Gemini, which may use it to improve its products:</p>
          <p className="bubble">{preview}</p>
          <p className="small">We hide numbers and most names. If you can still see something private, don&apos;t send it.</p>
          <button type="button" className="go" disabled={busy} onClick={ask}>{busy ? "Asking…" : "Send to AI"}</button>
          {error && <p className="status bad">{error}</p>}
        </>
      )}
    </section>
  );
}

export default function Checker() {
  const [message, setMessage] = useState("");
  const [checked, setChecked] = useState<{ message: string; result: Result } | null>(null);
  const [opinion, setOpinion] = useState<Opinion | null>(null);
  const [busy, setBusy] = useState(false);
  const [slow, setSlow] = useState(false);
  const [error, setError] = useState("");
  const [situation, setSituation] = useState<Situation>("nothing");
  const heading = useRef<HTMLHeadingElement>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  const length = Array.from(message).length;

  // Free hosting sleeps when nobody visits, so wake the checker while people are still reading.
  useEffect(() => {
    fetch("/api/wake").catch(() => {});
  }, []);

  useEffect(() => {
    if (checked) heading.current?.focus();
  }, [checked]);

  async function check(event: FormEvent) {
    event.preventDefault();
    if (busy) return;
    if (!message.trim()) {
      setError("Paste a message first.");
      input.current?.focus();
      return;
    }
    if (length > MAX) {
      setError(`That's too long. Keep it under ${MAX.toLocaleString("en")} characters.`);
      return;
    }
    setBusy(true);
    setError("");
    setChecked(null);
    setOpinion(null);
    const timer = setTimeout(() => setSlow(true), 4000);
    try {
      const send = () => fetch("/api/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });
      let res = await send();
      if (res.status >= 502 && res.status <= 504) {
        // Probably still waking up, so give it one more go.
        await new Promise((done) => setTimeout(done, 3000));
        res = await send();
      }
      if (!res.ok) throw new Error(String(res.status));
      const result: Result = await res.json();
      setSituation("nothing");
      setChecked({ message, result });
    } catch {
      setError("The checker isn't answering, so this message was not checked. Try again in a minute.");
    } finally {
      clearTimeout(timer);
      setSlow(false);
      setBusy(false);
    }
  }

  function reset() {
    setChecked(null);
    setMessage("");
    input.current?.focus();
  }

  const r = checked?.result;
  const overall = r && combine(r, opinion);
  return (
    <>
      <header className="band top">
        <p className="brand">ScamShield</p>
        <div className="hero">
          <div>
            <h1>Not sure about a message? Check it here.</h1>
            <p>Paste a text, email or link. You&apos;ll see the warning signs, why they matter and what to do next.</p>
            <p className="small">We never open the links, and we don&apos;t save your message. Nothing goes to AI unless you ask.</p>
          </div>
          <form onSubmit={check} noValidate>
            <label htmlFor="message">Suspicious message</label>
            <textarea
              id="message"
              ref={input}
              rows={6}
              value={message}
              onChange={(e) => { setMessage(e.target.value); setError(""); }}
              placeholder="Paste the whole message, including any links"
              aria-describedby="status"
              aria-invalid={!!error}
            />
            <div className="row">
              <span className="small">Try one:</span>
              {EXAMPLES.map(([name, text]) => (
                <button key={name} type="button" className="chip" onClick={() => { setMessage(text); setError(""); }}>
                  {name}
                </button>
              ))}
            </div>
            <button className="go" disabled={busy}>{busy ? "Checking…" : "Check message"}</button>
            <p id="status" role="status" className={error ? "status bad" : "status"}>
              {error || (slow ? "The checker is waking up. This can take about a minute." : "")}
            </p>
          </form>
        </div>
      </header>

      {checked && r && overall && (
        <main>
          <section className={`band verdict ${overall.level}`}>
            <h2 ref={heading} tabIndex={-1}>{overall.headline}</h2>
            <p>{SUMMARY[overall.level]}</p>
            {r.language_warning && (
              <p><strong>This may not be in English.</strong> ScamShield only understands English wording for now, so don&apos;t rely on this result.</p>
            )}
          </section>

          <section className="band two">
            <div>
              <h2>The message</h2>
              <Marked message={checked.message} result={r} />
              {r.links.length > 0 && (
                <>
                  <h3>Where the addresses really go</h3>
                  <ul className="links">
                    {r.links.map((l, i) => (
                      <li key={i}>
                        <strong>{l.domain}</strong>
                        <span>{l.problems.length ? l.problems.join(". ") : "Nothing odd in the address itself"}</span>
                      </li>
                    ))}
                  </ul>
                </>
              )}
            </div>
            <div>
              <h2>{r.signals.length ? "Why we flagged it" : "What we looked for"}</h2>
              {r.signals.length ? (
                <ul className="signals">
                  {r.signals.map((s) => (
                    <li key={s.id}><h3>{s.title}</h3><p>{s.why}</p></li>
                  ))}
                </ul>
              ) : (
                <p>Fake or hidden web addresses, threats, deadlines, prizes, and requests for money, codes or passwords. New tricks can get past these checks.</p>
              )}
            </div>
          </section>

          {r.ai_preview !== null && (
            <SecondOpinion message={checked.message} preview={r.ai_preview} opinion={opinion} onOpinion={setOpinion} />
          )}

          <section className="band next">
            <h2>What to do next</h2>
            <fieldset>
              <legend>What have you done so far?</legend>
              <div className="row">
                {SITUATIONS.map(([id, label]) => (
                  <label key={id} className="pick">
                    <input type="radio" name="situation" checked={situation === id} onChange={() => setSituation(id)} />
                    {label}
                  </label>
                ))}
              </div>
            </fieldset>
            <ol>{r.advice[situation].map((a) => <li key={a}>{a}</li>)}</ol>
            <button type="button" className="go" onClick={reset}>Check another message</button>
          </section>
        </main>
      )}

      <footer className="band foot">
        <p>ScamShield uses automatic checks and can be wrong. It can&apos;t confirm that a message is safe.</p>
      </footer>
    </>
  );
}

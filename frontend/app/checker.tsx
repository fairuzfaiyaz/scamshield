"use client";

import Link from "next/link";
import { type FormEvent, useEffect, useRef, useState } from "react";
import type { Level, Opinion, Result, Situation } from "../lib/types";
import { ResultIcon } from "./icons";
import Marked from "./marked";

const MAX = 5000;

const EXAMPLES: [string, string][] = [
  ["Parcel text", "USPS: Your package is on hold due to an incomplete address. Update within 24 hours or it will be returned: https://usps-redelivery.top/track"],
  ["“Hi Mum” message", "Hi Mum, I dropped my phone and this is my new number. Can you send £850 to pay a bill? It's urgent, I'll pay you back tomorrow"],
  ["Login code", "Your verification code is 482913. Never share this code with anyone. We will never ask for it."],
];

const SUMMARY: Record<Level, string> = {
  high: "Don't click, reply or pay.",
  medium: "It has signs that scams often use. Check it another way before you do anything.",
  low: "We only found small things, but we can miss some scams.",
  none: "That doesn't prove it's genuine. We can miss some scams.",
};

// For messages we didn't flag, "don't reply" would be the wrong advice.
const CALM_STEPS = [
  "Weren't expecting it? Take your time before you answer.",
  "Never share codes, passwords or card details, whoever asks.",
  "If it's about money, call the sender on a number you already have.",
];

const TROUBLE: [Exclude<Situation, "nothing">, string][] = [
  ["clicked", "I clicked the link"],
  ["shared", "I gave my details"],
  ["paid", "I sent money"],
];

const VERDICT: Record<Opinion["verdict"], string> = {
  scam: "AI also checked: it looks like a scam",
  suspicious: "AI also checked: it has warning signs",
  no_signs: "AI also checked: it found no warning signs",
};

const RANK: Level[] = ["none", "low", "medium", "high"];

/** The AI can raise the warning but never lower it, so a message can't talk its way out of one. */
function combine(result: Result, opinion: Opinion | null): Pick<Result, "level" | "headline"> {
  const ai: Level = opinion?.verdict === "scam" ? "high" : opinion?.verdict === "suspicious" ? "medium" : "none";
  if (RANK.indexOf(ai) <= RANK.indexOf(result.level)) return result;
  return { level: ai, headline: ai === "high" ? "This looks like a scam" : "Be careful with this one" };
}

const post = (path: string, message: string) => fetch(path, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ message }),
});

function SecondOpinion({ message, preview, onOpinion }: {
  message: string; preview: string; onOpinion: (o: Opinion) => void;
}) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function ask() {
    setBusy(true);
    setError("");
    try {
      const res = await post("/api/ai-check", message);
      const data = await res.json();
      if (res.ok) return onOpinion(data);
      const reasons: Record<string, string> = {
        limit: "You've used your AI checks for this hour. Try again later.",
        key: "The AI check isn't set up correctly right now.",
        busy: "The AI is busy. Wait a minute and try again.",
      };
      setError(reasons[data.detail] ?? "The AI didn't answer. Try again in a minute.");
    } catch {
      setError("The AI didn't answer. Try again in a minute.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="card">
      <h2>Still not sure?</h2>
      <p>AI can catch tricks our checks miss.</p>
      {!open ? (
        <button type="button" className="soft" onClick={() => setOpen(true)}>Ask AI too</button>
      ) : (
        <>
          <p>We&apos;ll send this copy to Google&apos;s Gemini, which may use it to improve its products. Numbers and most names are hidden:</p>
          <p className="bubble">{preview}</p>
          <p className="note">Can you still see something private? Then don&apos;t send it.</p>
          <div className="row">
            <button type="button" disabled={busy} onClick={ask}>{busy ? "Asking…" : "OK, send it"}</button>
            <button type="button" className="soft" disabled={busy} onClick={() => setOpen(false)}>Cancel</button>
          </div>
        </>
      )}
      <p className="error" role="alert">{error}</p>
    </section>
  );
}

function Report({ message, report }: { message: string; report: NonNullable<Result["report"]> }) {
  const [state, setState] = useState<"idle" | "busy" | "done">("idle");
  const [error, setError] = useState("");

  async function send() {
    setState("busy");
    setError("");
    try {
      const res = await post("/api/report", message);
      if (res.ok) return setState("done");
      setError(res.status === 429 ? "You've sent a lot of reports. Try again in an hour." : "That didn't save. Try again in a minute.");
    } catch {
      setError("That didn't save. Try again in a minute.");
    }
    setState("idle");
  }

  return (
    <section className="card">
      <h2>Help warn others</h2>
      {state === "done" ? (
        <p role="status"><strong>Thank you, it&apos;s been counted.</strong> <Link href="/reports">See what scams are going around</Link></p>
      ) : (
        <>
          <p>
            We only save the type of scam ({report.kind.toLowerCase()}){report.site && <> and the site <strong>{report.site}</strong></>}. Never your message or who you are.
          </p>
          <button type="button" className="soft" disabled={state === "busy"} onClick={send}>{state === "busy" ? "Saving…" : "Report this scam"}</button>
        </>
      )}
      <p className="error" role="alert">{error}</p>
    </section>
  );
}

function ResultView({ message, result, onReset }: { message: string; result: Result; onReset: () => void }) {
  const [opinion, setOpinion] = useState<Opinion | null>(null);
  const [trouble, setTrouble] = useState<Situation>("nothing");
  const heading = useRef<HTMLHeadingElement>(null);
  const { level, headline } = combine(result, opinion);
  const flagged = level === "high" || level === "medium";

  useEffect(() => {
    window.scrollTo(0, 0);
    heading.current?.focus({ preventScroll: true });
  }, [level]);

  const quote = (start: number, end: number) => Array.from(message).slice(start, end).join("");
  return (
    <div className="stack">
      <button type="button" className="back" onClick={onReset}>← Check another message</button>

      <section className={`answer ${level}`}>
        <ResultIcon level={level} />
        <div>
          <h1 ref={heading} tabIndex={-1}>{headline}</h1>
          <p>{SUMMARY[level]}</p>
        </div>
      </section>

      {result.language_warning && (
        <section className="card"><p><strong>Is this in English?</strong> We only understand English for now, so don&apos;t rely on this answer.</p></section>
      )}

      <section className="card">
        <h2>What to do</h2>
        <ol className="steps">{(flagged ? result.advice.nothing : CALM_STEPS).map((a) => <li key={a}>{a}</li>)}</ol>
        <h3>Already done something? Tap it for help.</h3>
        <div className="row">
          {TROUBLE.map(([id, label]) => (
            <button key={id} type="button" className="soft" aria-expanded={trouble === id} onClick={() => setTrouble(trouble === id ? "nothing" : id)}>{label}</button>
          ))}
        </div>
        {trouble !== "nothing" && (
          <ol className="steps urgent" aria-live="polite">{result.advice[trouble].map((a) => <li key={a}>{a}</li>)}</ol>
        )}
      </section>

      {opinion && (
        <section className="card" aria-live="polite">
          <h2>{VERDICT[opinion.verdict]}</h2>
          {opinion.reasons.length > 0 && <ul>{opinion.reasons.map((x, i) => <li key={i}>{x}</li>)}</ul>}
          <p className="note">AI can be wrong too.</p>
        </section>
      )}

      {result.signals.length > 0 && (
        <section className="card">
          <h2>{result.signals.length === 1 ? "The sign we found" : `${result.signals.length} signs we found`}</h2>
          <div className="signs">
            {result.signals.map((s) => (
              <details key={s.id}>
                <summary>{s.title}</summary>
                <p>{s.why}</p>
                {s.evidence[0] && <p className="note">In your message: “{quote(s.evidence[0].start, s.evidence[0].end)}”</p>}
              </details>
            ))}
          </div>
        </section>
      )}

      <section className="card">
        <h2>Your message</h2>
        <Marked message={message} signals={result.signals} />
        {result.links.map((l, i) => (
          <p key={i} className="note">The {l.kind === "email" ? "email address" : "link"} belongs to <strong>{l.domain}</strong>. {l.problems.length > 0 && `${l.problems.join(". ")}.`}</p>
        ))}
      </section>

      {result.ai_preview !== null && !opinion && <SecondOpinion message={message} preview={result.ai_preview} onOpinion={setOpinion} />}
      {result.report && flagged && <Report message={message} report={result.report} />}
    </div>
  );
}

export default function Checker() {
  const [message, setMessage] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);
  const [slow, setSlow] = useState(false);
  const [error, setError] = useState("");
  const input = useRef<HTMLTextAreaElement>(null);

  // Free hosting sleeps when nobody visits, so wake the checker while people are still reading.
  useEffect(() => {
    fetch("/api/wake").catch(() => {});
  }, []);

  function write(text: string) {
    setMessage(text);
    setError("");
  }

  async function paste() {
    try {
      const text = await navigator.clipboard.readText();
      if (text.trim()) write(text);
      else setError("There's nothing copied yet. Copy the message first, then tap Paste.");
    } catch {
      setError("Your browser didn't let us paste. Press and hold in the box, then choose Paste.");
      input.current?.focus();
    }
  }

  async function check(event: FormEvent) {
    event.preventDefault();
    if (busy) return;
    if (!message.trim()) {
      setError("Paste a message in the box first.");
      input.current?.focus();
      return;
    }
    if (Array.from(message).length > MAX) {
      setError(`That's too long. Keep it under ${MAX.toLocaleString("en")} characters.`);
      return;
    }
    setBusy(true);
    setError("");
    const timer = setTimeout(() => setSlow(true), 4000);
    try {
      let res = await post("/api/check", message);
      if (res.status >= 502 && res.status <= 504) {
        // Probably still waking up, so give it one more go.
        await new Promise((done) => setTimeout(done, 3000));
        res = await post("/api/check", message);
      }
      if (!res.ok) throw new Error(String(res.status));
      setResult(await res.json());
    } catch {
      setError("Something went wrong and your message was not checked. Try again in a minute.");
    } finally {
      clearTimeout(timer);
      setSlow(false);
      setBusy(false);
    }
  }

  if (result) {
    return <ResultView message={message} result={result} onReset={() => { setResult(null); setMessage(""); window.scrollTo(0, 0); }} />;
  }
  return (
    <div className="stack">
      <div className="intro">
        <h1>Is this message a scam?</h1>
        <p>Paste it below. We&apos;ll check it and tell you what to do.</p>
      </div>
      <form className="card" onSubmit={check} noValidate>
        <div className="label">
          <label htmlFor="message">Your text, email or link</label>
          {message
            ? <button type="button" className="small" disabled={busy} onClick={() => { write(""); input.current?.focus(); }}>Clear</button>
            : <button type="button" className="small" onClick={paste}>Paste</button>}
        </div>
        <textarea id="message" ref={input} rows={6} value={message} readOnly={busy} onChange={(e) => write(e.target.value)} aria-describedby="status privacy" aria-invalid={!!error} />
        <p id="status" role="status" className={error ? "error" : "note"}>
          {error || (slow ? "Our checker was asleep and is waking up. This can take a minute." : "")}
        </p>
        <button className="big" disabled={busy}>{busy ? "Checking…" : "Check message"}</button>
        <p id="privacy" className="note">Private: we don&apos;t save your message or open its links.</p>
      </form>
      <section className="examples">
        <h2>Just looking? Try an example</h2>
        <div>
          {EXAMPLES.map(([name, text]) => (
            <button key={name} type="button" disabled={busy} onClick={() => { write(text); input.current?.scrollIntoView({ block: "center" }); }}>
              <strong>{name}</strong>
              <span>{text}</span>
            </button>
          ))}
        </div>
      </section>
    </div>
  );
}

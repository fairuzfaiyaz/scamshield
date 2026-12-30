"use client";

import { type FormEvent, type ReactNode, useEffect, useRef, useState } from "react";
import type { Level, Opinion, Result, Situation } from "../lib/types";
import Marked from "./marked";

const MAX = 5000;

const post = (path: string, message: string) => fetch(path, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ message }),
});

const SITUATIONS: [Situation, string][] = [
  ["nothing", "done nothing"],
  ["clicked", "clicked the link"],
  ["shared", "given them details"],
  ["paid", "sent money"],
];

const EXAMPLES: [string, string][] = [
  ["a delivery text", "USPS: Your package is on hold due to an incomplete address. Update within 24 hours or it will be returned: https://usps-redelivery.top/track"],
  ["a “Hi Mum” message", "Hi Mum, I dropped my phone and this is my new number. Can you send £850 to pay a bill? It's urgent, I'll pay you back tomorrow"],
  ["a normal login code", "Your verification code is 482913. Never share this code with anyone. We will never ask for it."],
];

const VERDICT: Record<Opinion["verdict"], string> = {
  scam: "The AI thinks this looks like a scam",
  suspicious: "The AI sees some warning signs",
  no_signs: "The AI didn't find warning signs",
};

const RANK: Level[] = ["none", "low", "medium", "high"];

/** The AI can raise the warning but never lower it, so a message can't talk its way out of one. */
function combine(result: Result, opinion: Opinion | null): Pick<Result, "level" | "headline"> {
  const ai = opinion?.verdict === "scam" ? "high" : opinion?.verdict === "suspicious" ? "medium" : "none";
  if (RANK.indexOf(ai) <= RANK.indexOf(result.level)) return result;
  return { level: ai, headline: ai === "high" ? "This looks like a scam" : "Be careful with this one" };
}

const SUMMARY: Record<Level, string> = {
  high: "Don't click, reply or pay. Here's what gives it away.",
  medium: "It has signs that scams often use. Check with the sender another way before you act.",
  low: "There's not much here, but we miss things. If it asks for money or private details, check first.",
  none: "That doesn't prove it's genuine. If it asks for money or private details, check with the sender another way.",
};

function SecondOpinion({ message, preview, opinion, onOpinion }: {
  message: string; preview: string; opinion: Opinion | null; onOpinion: (o: Opinion) => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function ask() {
    setBusy(true);
    setError("");
    try {
      const res = await post("/api/ai-check", message);
      const data = await res.json();
      if (res.ok) onOpinion(data);
      else setError({
        limit: "You've used your AI checks for this hour. Try again later.",
        key: "The AI check isn't set up correctly: its key was refused.",
        busy: "The AI is busy right now. Wait a minute and try again.",
      }[data.detail as string] ?? "The AI didn't answer. Try again in a minute.");
    } catch {
      setError("The AI didn't answer. Try again in a minute.");
    } finally {
      setBusy(false);
    }
  }

  if (opinion) {
    return (
      <section aria-live="polite">
        <h2>{VERDICT[opinion.verdict]}</h2>
        {opinion.reasons.length > 0 && <ul>{opinion.reasons.map((x, i) => <li key={i}>{x}</li>)}</ul>}
        <p className="quiet">This came from Google&apos;s Gemini. It can be wrong too.</p>
      </section>
    );
  }
  return (
    <section>
      <h2>Ask an AI as well</h2>
      <p>It sometimes catches tricks we miss. Google&apos;s Gemini would get the text below and may use it to improve its products.</p>
      <blockquote className="small">{preview}</blockquote>
      <p className="quiet">We&apos;ve hidden numbers and most names. If you can still see something private, don&apos;t send it.</p>
      <button type="button" className="second" disabled={busy} onClick={ask}>{busy ? "Asking…" : "Send this to Gemini"}</button>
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
    <section>
      <h2>Warn other people</h2>
      <p>
        We add one to the count for <strong>{report.kind.toLowerCase()}</strong>
        {report.site && <> and for the site <strong>{report.site}</strong></>}. Your message isn&apos;t saved, and neither is anything about you.
      </p>
      {state === "done"
        ? <p role="status">Counted. <a href="/reports">See what else is going around</a>.</p>
        : <button type="button" className="second" disabled={state === "busy"} onClick={send}>{state === "busy" ? "Saving…" : "Report this scam"}</button>}
      <p className="error" role="alert">{error}</p>
    </section>
  );
}

export default function Checker({ children }: { children: ReactNode }) {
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
      const send = () => post("/api/check", message);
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
      <form onSubmit={check} noValidate>
        <h1>Got a message that doesn&apos;t feel right?</h1>
        <label htmlFor="message">Paste it here before you reply. We underline the parts scammers use and tell you why.</label>
        <textarea
          id="message"
          ref={input}
          rows={5}
          value={message}
          onChange={(e) => { setMessage(e.target.value); setError(""); }}
          aria-describedby="status privacy"
          aria-invalid={!!error}
        />
        <div className="actions">
          <button disabled={busy}>{busy ? "Checking…" : "Check it"}</button>
          <p className="quiet">
            Nothing to paste? Try{" "}
            {EXAMPLES.map(([name, text], i) => (
              <span key={name}>
                {i > 0 && (i === EXAMPLES.length - 1 ? " or " : ", ")}
                <button type="button" className="inline" onClick={() => { setMessage(text); setError(""); }}>{name}</button>
              </span>
            ))}.
          </p>
        </div>
        <p id="status" role="status" className={error ? "error" : "quiet"}>
          {error || (slow ? "The checker was asleep and is waking up. This can take a minute." : "")}
        </p>
        <p id="privacy" className="quiet">We never open the links and never save the message.</p>
      </form>

      {!checked && children}

      {checked && r && overall && (
        <article>
          <div className={`verdict ${overall.level}`}>
            <h2 ref={heading} tabIndex={-1}>{overall.headline}</h2>
            <p>{SUMMARY[overall.level]}</p>
          </div>
          {r.language_warning && (
            <p><strong>This may not be in English.</strong> We only understand English wording for now, so don&apos;t rely on this result.</p>
          )}

          <Marked message={checked.message} signals={r.signals} />

          {r.links.length > 0 && (
            <section>
              <h2>{r.links.length > 1 ? "The addresses in it" : "The address in it"}</h2>
              <dl>
                {r.links.map((l, i) => (
                  <div key={i}>
                    <dt>{l.domain}</dt>
                    <dd>{l.problems.length ? `${l.problems.join(". ")}.` : "Nothing odd in the address itself. We haven't opened it."}</dd>
                  </div>
                ))}
              </dl>
            </section>
          )}

          <section>
            <h2>What to do now</h2>
            <fieldset>
              <legend>So far, I have:</legend>
              {SITUATIONS.map(([id, label]) => (
                <label key={id}>
                  <input type="radio" name="situation" checked={situation === id} onChange={() => setSituation(id)} />
                  {label}
                </label>
              ))}
            </fieldset>
            <ol>{r.advice[situation].map((a) => <li key={a}>{a}</li>)}</ol>
          </section>

          {r.ai_preview !== null && (
            <SecondOpinion message={checked.message} preview={r.ai_preview} opinion={opinion} onOpinion={setOpinion} />
          )}
          {r.report && (overall.level === "high" || overall.level === "medium") && (
            <Report message={checked.message} report={r.report} />
          )}

          <button type="button" className="second" onClick={reset}>Check another message</button>
        </article>
      )}
    </>
  );
}

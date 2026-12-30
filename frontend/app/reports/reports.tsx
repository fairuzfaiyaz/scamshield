"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import Shell from "../shell";
import type { Summary } from "../../lib/types";

const people = (n: number) => `${n.toLocaleString("en")} ${n === 1 ? "report" : "reports"}`;

export default function Reports() {
  const [data, setData] = useState<Summary | null>(null);
  const [problem, setProblem] = useState("");

  useEffect(() => {
    fetch("/api/reports")
      .then(async (res) => {
        const body = await res.json();
        if (res.ok) setData(body);
        else setProblem(body.detail === "off" ? "Reports aren't switched on yet." : "We couldn't load the reports. Refresh the page in a minute.");
      })
      .catch(() => setProblem("We couldn't load the reports. Refresh the page in a minute."));
  }, []);

  const most = data?.kinds[0]?.count ?? 1;
  return (
    <Shell panel={
      <>
        <h1>Scams going around</h1>
        <p>What people reported in the last 30 days.</p>
      </>
    }>
      {problem && <section className="card"><p role="alert">{problem}</p></section>}
      {!data && !problem && <section className="card"><p role="status">Loading. This can take a minute if nobody has visited for a while.</p></section>}
      {data && data.total === 0 && (
        <section className="card">
          <h2>No reports yet</h2>
          <p>Got a suspicious message? Check it first, then you can report it.</p>
          <p><Link href="/">Check a message</Link></p>
        </section>
      )}
      {data && data.total > 0 && (
        <section className="card">
          <h2>{people(data.total)}</h2>
          <ul className="bars">
            {data.kinds.map((k) => (
              <li key={k.name}>
                <span>{k.name}</span>
                <span className="count">{k.count.toLocaleString("en")}</span>
                <i style={{ width: `${(k.count / most) * 100}%` }} />
              </li>
            ))}
          </ul>
          <p className="note">Anyone can report, so this is only a rough guide.</p>
        </section>
      )}
      {data && data.sites.length > 0 && (
        <section className="card">
          <h2>Don&apos;t visit these sites</h2>
          <ul className="sites">
            {data.sites.map((s) => <li key={s.name}><strong>{s.name}</strong>, {people(s.count)}</li>)}
          </ul>
        </section>
      )}
    </Shell>
  );
}

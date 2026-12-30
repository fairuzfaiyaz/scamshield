"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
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
    <article className="reports">
      <h1>Scams going around</h1>
      {problem && <p role="alert">{problem}</p>}
      {!data && !problem && <p role="status" className="quiet">Loading. This can take a minute if nobody has visited for a while.</p>}
      {data && data.total === 0 && (
        <p>Nobody has reported a scam in the last {data.days} days. If you&apos;ve had one, <Link href="/">check it</Link> and you&apos;ll be able to report it.</p>
      )}
      {data && data.total > 0 && (
        <>
          <p>{people(data.total)} in the last {data.days} days. Anyone can report, so treat this as a rough picture.</p>
          <ul className="bars">
            {data.kinds.map((k) => (
              <li key={k.name}>
                <span>{k.name}</span>
                <span className="count">{k.count.toLocaleString("en")}</span>
                <i style={{ width: `${(k.count / most) * 100}%` }} />
              </li>
            ))}
          </ul>
          {data.sites.length > 0 && (
            <section>
              <h2>Addresses to avoid</h2>
              <p>Our checks flagged these and at least two reports named them. Don&apos;t visit them.</p>
              <dl>
                {data.sites.map((s) => (
                  <div key={s.name}><dt>{s.name}</dt><dd>{people(s.count)}</dd></div>
                ))}
              </dl>
            </section>
          )}
        </>
      )}
    </article>
  );
}

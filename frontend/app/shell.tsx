import Link from "next/link";
import type { ReactNode } from "react";
import type { Level } from "../lib/types";

/** Every page is a coloured panel plus a working area: side by side on a computer, stacked on a phone. */
export default function Shell({ tone = "home", panel, children }: { tone?: "home" | Level; panel: ReactNode; children: ReactNode }) {
  return (
    <div className="shell">
      <header className={`panel ${tone}`}>
        <nav>
          <Link href="/" className="name">ScamShield</Link>
          <Link href="/reports">Scams going around</Link>
        </nav>
        <div className="say">{panel}</div>
      </header>
      <div className="work">
        <main>{children}</main>
        <footer>
          <p>ScamShield is automatic and makes mistakes. It can&apos;t tell you a message is safe. <a href="https://github.com/fairuzfaiyaz/scamshield">See how it works</a></p>
        </footer>
      </div>
    </div>
  );
}

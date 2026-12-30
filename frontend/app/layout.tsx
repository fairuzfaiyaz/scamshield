import type { Metadata } from "next";
import Link from "next/link";
import type { ReactNode } from "react";
import "@fontsource-variable/atkinson-hyperlegible-next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ScamShield",
  description: "Paste a suspicious message and see the warning signs, why they matter and what to do next.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="site">
          <Link href="/" className="name">ScamShield</Link>
          <Link href="/reports">Scams going around</Link>
        </header>
        <main>{children}</main>
        <footer>
          <p>ScamShield is an automatic check and it makes mistakes. It can&apos;t tell you a message is safe. <a href="https://github.com/fairuzfaiyaz/scamshield">See how it works</a>.</p>
        </footer>
      </body>
    </html>
  );
}

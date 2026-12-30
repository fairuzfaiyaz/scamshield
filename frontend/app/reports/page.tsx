import type { Metadata } from "next";
import Reports from "./reports";

export const metadata: Metadata = {
  title: "Scams going around | ScamShield",
  description: "The kinds of scam message people reported to ScamShield in the last 30 days.",
};

export default function Page() {
  return <Reports />;
}

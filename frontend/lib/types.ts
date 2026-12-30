export type Level = "high" | "medium" | "low" | "none";
export type Span = { start: number; end: number };
export type Signal = { id: string; title: string; why: string; evidence: Span[] };
export type Situation = "nothing" | "clicked" | "shared" | "paid";
export type Result = {
  level: Level;
  headline: string;
  signals: Signal[];
  links: { text: string; kind: string; domain: string; problems: string[] }[];
  advice: Record<Situation, string[]>;
  language_warning: boolean;
  ai_preview: string | null;
  report: { kind: string; site: string | null } | null;
};
export type Opinion = { verdict: "scam" | "suspicious" | "no_signs"; reasons: string[] };
export type Summary = {
  days: number;
  total: number;
  kinds: { name: string; count: number }[];
  sites: { name: string; count: number }[];
};

// The browser talks to our own routes, and they pass the message to FastAPI.
// These settings stay on the server and are read when the site runs.

/** Forgive common copy-and-paste slips: spaces, quotes around the value. */
const setting = (name: string) => (process.env[name] ?? "").trim().replace(/^["']|["']$/g, "").trim();

function apiAddress() {
  const value = setting("API_URL").replace(/\/+$/, "").replace(/\/health$/, "");
  if (!value) return process.env.VERCEL ? "" : "http://127.0.0.1:8000";
  return /^https?:\/\//.test(value) ? value : `https://${value}`;
}

const API = apiAddress();
const SECRET = setting("PROXY_SECRET");

/** Names the setting that needs fixing, never its value. */
function setupProblem() {
  if (!API) return "API_URL_missing";
  if (!URL.canParse(API)) return "API_URL_invalid";
  if (process.env.VERCEL && !SECRET) return "PROXY_SECRET_missing";
  if (!/^[\x21-\x7e]*$/.test(SECRET)) return "PROXY_SECRET_invalid";
  return null;
}

export async function forward(request: Request, path: string, method: "GET" | "POST" = "POST") {
  const problem = setupProblem();
  if (problem) {
    console.error(`Setup problem: ${problem}`);
    return Response.json({ detail: problem }, { status: 500 });
  }
  try {
    const res = await fetch(`${API}${path}`, {
      method,
      headers: {
        "Content-Type": "application/json",
        "X-Proxy-Secret": SECRET,
        // Vercel sets this itself, so visitors can't fake it. It's only used to count AI checks.
        "X-Visitor-IP": request.headers.get("x-real-ip") ?? "",
      },
      body: method === "POST" ? await request.text() : undefined,
      signal: AbortSignal.timeout(55_000),
      cache: "no-store",
    });
    return new Response(await res.text(), {
      status: res.status,
      headers: { "Content-Type": res.headers.get("Content-Type") ?? "application/json" },
    });
  } catch {
    return Response.json({ detail: "checker_unavailable" }, { status: 503 });
  }
}

export async function wake() {
  try {
    await fetch(`${API}/health`, { signal: AbortSignal.timeout(55_000), cache: "no-store" });
  } catch {
    // The real check reports any problem.
  }
  return new Response(null, { status: 204 });
}

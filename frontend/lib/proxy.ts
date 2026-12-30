// The browser talks to our own routes, and they pass the message to FastAPI.
// These settings stay on the server and are read when the site runs.
const API = (process.env.API_URL ?? "http://127.0.0.1:8000").trim().replace(/\/+$/, "");
const SECRET = (process.env.PROXY_SECRET ?? "").trim();

export async function forward(request: Request, path: string) {
  try {
    const res = await fetch(`${API}${path}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Proxy-Secret": SECRET,
        // Vercel sets this itself, so visitors can't fake it. It's only used to count AI checks.
        "X-Visitor-IP": request.headers.get("x-real-ip") ?? "",
      },
      body: await request.text(),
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

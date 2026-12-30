// The browser talks to our own routes, and they pass the message to FastAPI.
// The FastAPI address stays on the server and is read when the site runs.
const API = process.env.API_URL ?? "http://127.0.0.1:8000";

export async function forward(request: Request, path: string) {
  try {
    const res = await fetch(`${API}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: await request.text(),
      signal: AbortSignal.timeout(55_000),
      cache: "no-store",
    });
    return new Response(await res.text(), {
      status: res.status,
      headers: { "Content-Type": "application/json" },
    });
  } catch {
    return Response.json({ detail: "checker_unavailable" }, { status: 503 });
  }
}

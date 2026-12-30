import { forward } from "../../../lib/proxy";

export const maxDuration = 60;
export const dynamic = "force-dynamic";

export const GET = (request: Request) => forward(request, "/reports", "GET");

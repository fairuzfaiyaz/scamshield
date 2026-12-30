import { forward } from "../../../lib/proxy";

export const maxDuration = 60;

export const POST = (request: Request) => forward(request, "/ai-check");

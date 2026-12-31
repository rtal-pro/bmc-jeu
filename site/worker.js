// Sert la page du jeu : recolle, dans l'ordre et sans les garder en mémoire, les morceaux de site/split.py (D80).
import manifest from "../dist/site_manifest.json";

const HEADERS = {
  "content-type": "text/html; charset=utf-8",
  // Le navigateur garde la page, mais demande à chaque visite si une nouvelle version est en ligne.
  "cache-control": "no-cache",
  etag: `W/"${manifest.version}"`,
};

async function join(env, origin, writable) {
  try {
    for (const part of manifest.parts) {
      const response = await env.ASSETS.fetch(new URL(part, origin));
      if (!response.ok) throw new Error(`${part} : ${response.status}`);
      await response.body.pipeTo(writable, { preventClose: true });
    }
    await writable.close();
  } catch (error) {
    await writable.abort(error).catch(() => {});
  }
}

export default {
  async fetch(request, env, ctx) {
    const { pathname } = new URL(request.url);
    if (pathname === "/bestiole") return Response.redirect(new URL("/bestiole/", request.url), 301);
    if (pathname !== "/bestiole/" && pathname !== "/") return new Response("Page introuvable", { status: 404 });
    if (request.method !== "GET" && request.method !== "HEAD") return new Response(null, { status: 405 });
    if ((request.headers.get("if-none-match") ?? "").includes(manifest.version)) {
      return new Response(null, { status: 304, headers: HEADERS });
    }
    if (request.method === "HEAD") return new Response(null, { headers: HEADERS });
    const { readable, writable } = new IdentityTransformStream();
    ctx.waitUntil(join(env, request.url, writable));
    return new Response(readable, { headers: HEADERS });
  },
};

// Signed config mirror for the TvSiir / Ahmad net Android app.
// Keeps the GitHub-hosted file reachable from networks where raw.githubusercontent.com
// or github.io is blocked, with a short edge cache so config changes propagate fast.
const SOURCES = [
  "https://raw.githubusercontent.com/Null9960/tvsiir-config/main/config.json",
  "https://null9960.github.io/tvsiir-config/config.json"
];

export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (url.pathname !== "/config.json") {
      return new Response("not found", { status: 404 });
    }
    for (const source of SOURCES) {
      try {
        const response = await fetch(source, {
          cf: { cacheTtl: 30, cacheEverything: true }
        });
        if (response.ok) {
          return new Response(response.body, {
            status: 200,
            headers: {
              "content-type": "application/json; charset=utf-8",
              "cache-control": "public, max-age=30",
              "access-control-allow-origin": "*"
            }
          });
        }
      } catch (_) {
        // try the next mirror
      }
    }
    return new Response("upstream unavailable", { status: 502 });
  }
};

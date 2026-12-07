import sitemap from "../sitemap";

export const dynamic = "force-static";

/**
 * /sitemap.txt: the same URLs as sitemap.xml, one per line. Search Console often reports
 * "Couldn't fetch" for XML sitemaps on github.io, so this gives Google a second format.
 */
export function GET() {
  return new Response(sitemap().map((entry) => entry.url).join("\n") + "\n", {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
}

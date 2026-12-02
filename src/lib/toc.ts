import GithubSlugger from "github-slugger";

export type TocItem = { id: string; text: string };

/**
 * Pulls the "##" headings out of a post so the page can show a contents list.
 *
 * The ids have to match the ones rehype-slug puts on the rendered headings, so this uses
 * the same slugger and feeds it every heading level in document order. That is what keeps
 * repeated heading names ("what changes", "what changes-1") in step with the page.
 * Server-only, runs at build time.
 */
export function extractToc(markdown: string): TocItem[] {
  const slugger = new GithubSlugger();
  const items: TocItem[] = [];
  let inFence = false;

  for (const line of markdown.split("\n")) {
    if (line.startsWith("```")) {
      inFence = !inFence;
      continue;
    }
    if (inFence) continue;

    const match = /^(#{1,6})\s+(.+?)\s*#*\s*$/.exec(line);
    if (!match) continue;

    // Heading text as rehype-slug reads it: markup removed, words kept.
    const text = match[2]
      .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
      .replace(/[`*]/g, "")
      .trim();
    const id = slugger.slug(text);

    if (match[1] === "##") items.push({ id, text });
  }

  return items;
}

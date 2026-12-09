"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

type FinancePost = {
  slug: string;
  title: string;
  date: string;
  dateLabel: string;
  tags: string[];
};

/** Topic filtering is client-side, with a shareable URL and the full list in static HTML. */
export function FinancePostList({ posts }: { posts: FinancePost[] }) {
  const counts = new Map<string, number>();
  for (const post of posts) {
    for (const tag of new Set(post.tags)) counts.set(tag, (counts.get(tag) ?? 0) + 1);
  }
  const tags = [...counts.keys()].sort((a, b) => a.localeCompare(b, "en"));
  const [selected, setSelected] = useState<string | null>(null);

  useEffect(() => {
    const sync = () => setSelected(new URLSearchParams(window.location.search).get("tag"));
    sync();
    window.addEventListener("popstate", sync);
    return () => window.removeEventListener("popstate", sync);
  }, []);

  const active = selected && counts.has(selected) ? selected : null;
  const filtered = active ? posts.filter((post) => post.tags.includes(active)) : posts;

  function selectTag(tag: string | null) {
    const url = new URL(window.location.href);
    if (tag) url.searchParams.set("tag", tag);
    else url.searchParams.delete("tag");
    if (url.href !== window.location.href) window.history.pushState(null, "", url);
    setSelected(tag);
  }

  return (
    <>
      {tags.length > 0 && (
        <div className="mb-3 mt-4">
          <div role="group" aria-label="Filter finance articles by topic" className="flex flex-wrap gap-2">
            {[null, ...tags].map((tag) => (
              <button
                key={tag ?? "all"}
                type="button"
                aria-pressed={active === tag}
                onClick={() => selectTag(tag)}
                className={`inline-flex cursor-pointer items-center gap-1.5 rounded-md border px-2.5 py-1.5 text-xs font-medium transition-colors ${active === tag ? "border-foreground bg-foreground text-background" : "text-muted-foreground hover:border-muted-foreground hover:text-foreground"}`}
              >
                {tag ?? "All"}
                <span className="font-mono tabular-nums opacity-75">{tag ? counts.get(tag) : posts.length}</span>
              </button>
            ))}
          </div>
          <p aria-live="polite" className="mt-3 font-mono text-xs text-muted-foreground">
            {filtered.length} {filtered.length === 1 ? "article" : "articles"}{active ? ` · ${active}` : ""}
          </p>
        </div>
      )}
      {filtered.length === 0 ? (
        <p className="py-3 text-base text-muted-foreground">Nothing published yet. Something's in progress.</p>
      ) : (
        <ul className="flex flex-col">
          {filtered.map((post) => (
            <li key={post.slug} className="border-b py-3 last:border-b-0">
              <Link href={`/blog/${post.slug}/`} className="group flex items-baseline justify-between gap-4">
                <span className="text-base transition-colors group-hover:text-link">{post.title}</span>
                <time dateTime={post.date} className="shrink-0 font-mono text-xs tabular-nums text-muted-foreground">{post.dateLabel}</time>
              </Link>
              <div className="mt-1.5 flex flex-wrap gap-x-3 gap-y-1">
                {post.tags.map((tag) => (
                  <button
                    key={tag}
                    type="button"
                    aria-label={`Filter by ${tag}`}
                    onClick={() => selectTag(tag)}
                    className={`cursor-pointer text-xs transition-colors hover:text-link ${active === tag ? "font-medium text-link" : "text-muted-foreground"}`}
                  >
                    {tag}
                  </button>
                ))}
              </div>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}

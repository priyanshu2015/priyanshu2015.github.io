"use client";

import { useEffect, useState } from "react";
import type { TocItem } from "@/lib/toc";

/**
 * Contents list for long posts.
 *
 * Wide screens get a list in the right margin that follows the reader down the page and
 * marks the section they are in. Phones and narrow windows get a closed "In this article"
 * row above the text, so the first screen is still the post and not a menu.
 */
export function PostToc({ items }: { items: TocItem[] }) {
  const [active, setActive] = useState(items[0]?.id ?? "");

  useEffect(() => {
    const headings = items
      .map((item) => document.getElementById(item.id))
      .filter((el): el is HTMLElement => el !== null);
    if (headings.length === 0) return;

    // A heading counts as current once it passes the top fifth of the screen.
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) setActive(entry.target.id);
        }
      },
      { rootMargin: "-20% 0px -70% 0px" },
    );
    headings.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, [items]);

  const list = (
    <ol className="space-y-2 text-sm leading-snug">
      {items.map((item) => (
        <li key={item.id}>
          <a
            href={`#${item.id}`}
            aria-current={active === item.id ? "true" : undefined}
            className={
              active === item.id
                ? "block border-l-2 border-foreground pl-3 font-medium text-foreground"
                : "block border-l-2 border-transparent pl-3 text-muted-foreground transition-colors hover:text-foreground"
            }
          >
            {item.text}
          </a>
        </li>
      ))}
    </ol>
  );

  return (
    <>
      <details className="mb-10 rounded-md border px-4 py-3 xl:hidden">
        <summary className="cursor-pointer select-none font-mono text-xs text-muted-foreground">
          In this article · {items.length} sections
        </summary>
        <nav aria-label="Contents" className="mt-4">
          {list}
        </nav>
      </details>

      <aside className="absolute left-full top-0 ml-10 hidden h-full w-56 xl:block">
        <nav aria-label="Contents" className="sticky top-12 max-h-[calc(100dvh-6rem)] overflow-y-auto pr-2">
          <p className="mb-3 font-mono text-xs text-muted-foreground">On this page</p>
          {list}
        </nav>
      </aside>
    </>
  );
}

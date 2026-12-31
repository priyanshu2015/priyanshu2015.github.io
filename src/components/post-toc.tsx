"use client";

import { useEffect, useState } from "react";
import type { TocItem } from "@/lib/toc";

/**
 * Contents list for posts, with room for a small card under it.
 *
 * Wide screens get a list in the right margin that follows the reader down the page and
 * marks the section they are in. Phones and narrow windows get a closed "In this article"
 * row above the text, so the first screen is still the post and not a menu.
 */
export function PostToc({ items, children }: { items: TocItem[]; children?: React.ReactNode }) {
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

  const hasContents = items.length > 0;

  return (
    <>
      {hasContents ? (
        <details className="mb-10 rounded-md border px-4 py-3 xl:hidden">
          <summary className="cursor-pointer select-none font-mono text-xs text-muted-foreground">
            In this article · {items.length} sections
          </summary>
          <nav aria-label="Contents" className="mt-4">
            {list}
          </nav>
        </details>
      ) : null}

      {/* One copy of the children: a corner card on small screens, under the contents on wide ones. */}
      <aside className="fixed bottom-3 right-3 z-40 xl:absolute xl:bottom-auto xl:left-full xl:right-auto xl:top-0 xl:z-auto xl:ml-10 xl:h-full xl:w-56">
        <div className="xl:sticky xl:top-12 xl:flex xl:max-h-[calc(100dvh-6rem)] xl:flex-col xl:gap-6">
          {hasContents ? (
            <nav aria-label="Contents" className="hidden min-h-0 overflow-y-auto pr-2 xl:block">
              <p className="mb-3 font-mono text-xs text-muted-foreground">On this page</p>
              {list}
            </nav>
          ) : null}
          <div className="shrink-0">{children}</div>
        </div>
      </aside>
    </>
  );
}

"use client";

import { useEffect } from "react";
import { ArrowUpRight, ChevronRight } from "lucide-react";
import { RESOURCES, thumbnailFor, type Resource } from "@/data/resources";

const previousTopics = new Map([
  ["evals", "ai-product"],
  ["ai-engineering", "ai-systems"],
  ["video", "tools"],
]);

export function ResourceLibrary() {
  useEffect(() => {
    function openLinkedTopic() {
      const hash = window.location.hash.slice(1);
      const target = document.getElementById(previousTopics.get(hash) ?? hash);
      if (!(target instanceof HTMLDetailsElement)) return;

      const topic = target.closest('details[name="resource-topics"]');
      if (!(topic instanceof HTMLDetailsElement)) return;

      topic.open = true;
      target.open = true;
      target.scrollIntoView();
    }

    openLinkedTopic();
    window.addEventListener("hashchange", openLinkedTopic);
    return () => window.removeEventListener("hashchange", openLinkedTopic);
  }, []);

  return (
    <section aria-label="Browse by topic" className="divide-y border-y">
      {RESOURCES.map((topic, index) => {
        const [first, ...more] = topic.items;
        const useDefaultSection = !topic.sections && topic.items.length > 3;
        const sections = topic.sections ?? (useDefaultSection
          ? [{ id: `${topic.id}-more`, title: `${more.length} more resources`, items: more }]
          : []);

        return (
          <details
            key={topic.id}
            id={topic.id}
            name="resource-topics"
            open={index === 0}
            className="group/topic scroll-mt-8"
          >
            <summary className="flex cursor-pointer list-none items-center gap-2 py-4 font-medium [&::-webkit-details-marker]:hidden">
              <ChevronRight
                className="size-3.5 shrink-0 text-muted-foreground transition-transform group-open/topic:rotate-90"
                aria-hidden
              />
              {topic.title}
            </summary>
            <div className="mb-5 pl-5.5 text-sm">
              {sections.length > 0 && <p className="mb-2 font-mono text-xs text-muted-foreground">Start with</p>}
              <ul className="space-y-4">
                {(useDefaultSection ? [first] : topic.items).map((resource) => (
                  <ResourceRow key={resource.href} resource={resource} />
                ))}
              </ul>
              {sections.map((section) => (
                <details key={section.id} id={section.id} className="group/more mt-4 scroll-mt-8">
                  <summary className="inline-flex cursor-pointer list-none items-center gap-1 py-1 font-mono text-xs text-muted-foreground hover:text-foreground [&::-webkit-details-marker]:hidden">
                    <ChevronRight
                      className="size-3 shrink-0 transition-transform group-open/more:rotate-90"
                      aria-hidden
                    />
                    {section.title}
                  </summary>
                  <ul className="mt-3 space-y-4">
                    {section.items.map((resource) => (
                      <ResourceRow key={resource.href} resource={resource} />
                    ))}
                  </ul>
                </details>
              ))}
            </div>
          </details>
        );
      })}
    </section>
  );
}

function ResourceRow({ resource }: { resource: Resource }) {
  const thumbnail = thumbnailFor(resource);
  const isBook = resource.format === "Book";

  return (
    <li className="flex items-start gap-3">
      {thumbnail && (
        <a
          href={resource.href}
          target="_blank"
          rel="noopener noreferrer"
          tabIndex={-1}
          aria-hidden="true"
          className="w-20 shrink-0 sm:w-32"
        >
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={thumbnail}
            alt=""
            width={isBook ? 88 : 128}
            height={isBook ? 136 : 72}
            loading="lazy"
            className={
              isBook
                ? "h-auto w-14 rounded border sm:w-20"
                : "aspect-video w-full rounded border object-cover"
            }
          />
        </a>
      )}
      <div className="min-w-0">
        <a
          href={resource.href}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-baseline gap-1 font-medium underline decoration-border underline-offset-4 hover:text-link hover:decoration-link"
        >
          {resource.title}
          <ArrowUpRight className="size-3 shrink-0 self-center" aria-hidden />
        </a>
        <p className="mt-0.5 font-mono text-xs text-muted-foreground">
          {resource.by} · {resource.format}
          {resource.spotify && (
            <>
              {" · "}
              <a
                href={resource.spotify}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={`Listen to ${resource.title} on Spotify`}
                className="text-link underline decoration-border underline-offset-4 hover:decoration-link"
              >
                Spotify
              </a>
            </>
          )}
        </p>
        <p className="mt-1 text-muted-foreground">{resource.note}</p>
      </div>
    </li>
  );
}

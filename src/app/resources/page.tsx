import type { Metadata } from "next";
import { ResourceLibrary } from "@/components/resource-library";
import { RESOURCES, RESOURCES_UPDATED, resourcesIn } from "@/data/resources";
import { breadcrumbJsonLd, collectionJsonLd, serializeJsonLd } from "@/lib/json-ld";

const seoTitle = "AI, Product & Computer Science Resources";
const description =
  "A curated reading list for AI engineering, product management, and computer science, with courses, books, podcasts, and a path for building AI systems.";
const image = { url: "/og/resources.png", width: 1200, height: 630, alt: "Resources" };

export const metadata: Metadata = {
  title: seoTitle,
  description,
  alternates: { canonical: "/resources/" },
  openGraph: { title: seoTitle, description, url: "/resources/", type: "website", images: [image] },
  twitter: { card: "summary_large_image", title: seoTitle, description, images: [image.url] },
};

const items = RESOURCES.flatMap((group) =>
  resourcesIn(group).map((resource) => ({
    name: resource.title,
    url: resource.href,
    description: resource.note,
  }))
);

const updatedDate = new Date(RESOURCES_UPDATED).toLocaleDateString("en-GB", {
  day: "numeric",
  month: "short",
  year: "numeric",
  timeZone: "UTC",
});

export default function ResourcesPage() {
  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: serializeJsonLd(
            collectionJsonLd({ name: seoTitle, description, path: "/resources/", items })
          ),
        }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: serializeJsonLd(breadcrumbJsonLd([{ name: "Resources", path: "/resources/" }])),
        }}
      />

      <header className="mb-10">
        <h1 className="text-3xl font-semibold tracking-tight">Resources</h1>
        <p className="mt-3 text-base leading-relaxed text-muted-foreground">
          Books, courses, and other things I recommend on computer science, building products, and choosing what to work on.
        </p>
      </header>

      <ResourceLibrary />

      <p className="mt-5 flex flex-wrap gap-x-3 gap-y-1 font-mono text-xs text-muted-foreground">
        <span>Last updated <time dateTime={RESOURCES_UPDATED}>{updatedDate}</time></span>
        <a
          href="https://t.me/priyanshuguptaofficial"
          target="_blank"
          rel="noopener noreferrer"
          className="underline decoration-border underline-offset-4 hover:text-foreground hover:decoration-foreground"
        >
          Follow updates on Telegram
        </a>
      </p>
    </>
  );
}
